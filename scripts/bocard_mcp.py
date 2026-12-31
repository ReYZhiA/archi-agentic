"""Passerelle MCP locale pour inspecter et cadrer la maquette Bocard ouverte."""

import asyncio
import fcntl
import hashlib
import json
import os
from itertools import islice
from pathlib import Path
import stat
import time
from uuid import uuid4


bl_info = {
    'name': 'Bocard MCP',
    'description': 'Sélection et cadrage de la maquette du Bocard depuis Codex',
    'version': (1, 0, 0),
    'blender': (4, 3, 0),
    'category': 'Interface',
}

MAQUETTE = Path(__file__).resolve().parents[1] / 'modele' / 'Bocard.blend'
EMPREINTE = hashlib.blake2s(os.fsencode(MAQUETTE), digest_size=8).hexdigest()
DOSSIER = Path(f'/tmp/bocard-mcp-{os.getuid()}-{EMPREINTE}')
DELAI = 5
MAX_REQUETE = 4096
_verrou = None


def dossier_prive():
    DOSSIER.mkdir(mode=0o700, exist_ok=True)
    info = DOSSIER.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        raise RuntimeError(f'Le dossier MCP doit être privé : {DOSSIER}')
    return DOSSIER


def publier(chemin, donnees):
    temporaire = chemin.with_name(f'.{uuid4().hex}.tmp')
    try:
        temporaire.write_text(json.dumps(donnees, ensure_ascii=False), encoding='utf-8')
        temporaire.replace(chemin)
    finally:
        temporaire.unlink(missing_ok=True)


def informations_scene(fenetre):
    import bpy

    objets = fenetre.view_layer.objects
    actif = objets.active
    return {
        'fichier': bpy.data.filepath,
        'scene': fenetre.scene.name,
        'actif': actif.name if actif else None,
        'selection': [
            {'nom': objet.name, 'type': objet.type, 'dimensions_m': [round(d, 3) for d in objet.dimensions]}
            for objet in objets if objet.select_get(view_layer=fenetre.view_layer)
        ],
        'maillages_visibles': sorted(
            objet.name for objet in objets
            if objet.type == 'MESH' and objet.visible_get(view_layer=fenetre.view_layer)
        ),
    }


def cadrer(fenetre, nom):
    import bpy

    calque = fenetre.view_layer
    objet = calque.objects.get(nom)
    if objet is None or objet.hide_select or not objet.visible_get(view_layer=calque):
        raise ValueError(f'Objet absent, masqué ou non sélectionnable : {nom}')
    if bpy.context.mode != 'OBJECT':
        raise ValueError('Passe en mode Objet dans Blender pour cadrer cet élément.')

    zones = [zone for zone in fenetre.screen.areas if zone.type == 'VIEW_3D']
    if not zones:
        raise ValueError('Ouvre une vue 3D dans la fenêtre Blender.')
    zone = max(zones, key=lambda vue: vue.width * vue.height)
    region = next((region for region in zone.regions if region.type == 'WINDOW'), None)
    if region is None or not objet.visible_get(view_layer=calque, viewport=zone.spaces.active):
        raise ValueError(f'Objet non visible dans la vue 3D active : {nom}')

    selection = [courant for courant in calque.objects if courant.select_get(view_layer=calque)]
    actif = calque.objects.active
    with bpy.context.temp_override(window=fenetre, area=zone, region=region):
        if not bpy.ops.view3d.view_selected.poll():
            raise ValueError('La vue 3D ne permet pas le cadrage dans son état actuel.')
        try:
            for courant in selection:
                courant.select_set(False, view_layer=calque)
            objet.select_set(True, view_layer=calque)
            calque.objects.active = objet
            if 'FINISHED' not in bpy.ops.view3d.view_selected():
                raise RuntimeError('Le cadrage a été annulé par Blender.')
        except RuntimeError:
            objet.select_set(False, view_layer=calque)
            for courant in selection:
                courant.select_set(True, view_layer=calque)
            calque.objects.active = actif
            raise
    return {'cadre': objet.name}


def traiter(requete):
    import bpy

    fenetre = bpy.context.window or next(iter(bpy.context.window_manager.windows), None)
    if fenetre is None:
        raise ValueError('Ouvre la maquette dans une fenêtre Blender.')
    if requete['outil'] == 'scene_blender':
        return informations_scene(fenetre)
    if requete['outil'] == 'cadrer_objet' and isinstance(requete.get('nom'), str):
        return cadrer(fenetre, requete['nom'])
    raise ValueError('Requête MCP inconnue.')


def liberer():
    global _verrou
    if _verrou is not None:
        _verrou.close()
        _verrou = None


def sonder_blender():
    import bpy

    global _verrou
    if not bpy.data.filepath or Path(bpy.data.filepath).resolve() != MAQUETTE:
        liberer()
        return .4

    dossier = dossier_prive()
    if _verrou is None:
        verrou = (dossier / 'blender.lock').open('ab')
        try:
            fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            verrou.close()
            return .4
        _verrou = verrou
        for ancien in dossier.glob('*.json'):
            try:
                if time.time() - ancien.stat().st_mtime > 60:
                    ancien.unlink(missing_ok=True)
            except FileNotFoundError:
                continue

    for chemin in islice(dossier.glob('requete-*.json'), 4):
        try:
            with chemin.open(encoding='utf-8') as flux:
                brut = flux.read(MAX_REQUETE + 1)
        except FileNotFoundError:
            continue
        chemin.unlink(missing_ok=True)
        try:
            maintenant = time.monotonic()
            if len(brut) > MAX_REQUETE:
                raise ValueError('Requête MCP trop longue.')
            requete = json.loads(brut)
            if not maintenant <= float(requete['echeance']) <= maintenant + DELAI:
                continue
            reponse = {'resultat': traiter(requete)}
        except (KeyError, TypeError, ValueError, RuntimeError) as erreur:
            reponse = {'erreur': str(erreur)}
        publier(chemin.with_name(chemin.name.replace('requete-', 'reponse-', 1)), reponse)
    return .15


def register():
    import bpy

    if not bpy.app.background and not bpy.app.timers.is_registered(sonder_blender):
        bpy.app.timers.register(sonder_blender, first_interval=.2, persistent=True)


def unregister():
    import bpy

    if bpy.app.timers.is_registered(sonder_blender):
        bpy.app.timers.unregister(sonder_blender)
    liberer()


async def appeler(outil, **parametres):
    dossier = dossier_prive()
    identifiant = uuid4().hex
    entree = dossier / f'requete-{identifiant}.json'
    sortie = dossier / f'reponse-{identifiant}.json'
    echeance = time.monotonic() + DELAI
    publier(entree, {'outil': outil, 'echeance': echeance, **parametres})
    try:
        while time.monotonic() < echeance:
            if sortie.is_file():
                reponse = json.loads(sortie.read_text(encoding='utf-8'))
                if 'erreur' in reponse:
                    raise RuntimeError(reponse['erreur'])
                return reponse['resultat']
            await asyncio.sleep(.075)
        raise RuntimeError('Blender ne répond pas. Ouvre modele/Bocard.blend avec l’extension Bocard MCP activée.')
    finally:
        entree.unlink(missing_ok=True)
        sortie.unlink(missing_ok=True)


def executer_mcp():
    from mcp.server.fastmcp import FastMCP

    mcp = FastMCP('Blender Bocard')

    @mcp.tool()
    async def scene_blender() -> dict:
        """Liste la sélection, l’objet actif et les maillages visibles dans Bocard.blend."""
        return await appeler('scene_blender')

    @mcp.tool()
    async def cadrer_objet(nom: str) -> dict:
        """Sélectionne et cadre un objet visible de Bocard.blend par son nom exact."""
        return await appeler('cadrer_objet', nom=nom)

    mcp.run(transport='stdio')


if __name__ == '__main__':
    executer_mcp()
