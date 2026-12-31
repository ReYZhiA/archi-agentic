"""blender -b -P scripts/construire.py (depuis la racine du dépôt)."""
import json
import os
import sys
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

root=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'scripts'))
from interieur import donnees, structure_auvent, structure_pignon
from interieur import ossature_auvent, ossature_nord, ossature_sud
from interieur_implante import APPENTIS, ANNEXE, BROYEUR, CORPS, CUVES, GRAND
from interieur_implante import equipements, fosse, ouvrages, preparer

folder=root/'modele'
sortie=Path(os.environ.get('BOCARD_SORTIE', root))
for dossier in ('modele','rendus'):
    (sortie/dossier).mkdir(parents=True, exist_ok=True)
spec=json.loads((folder/'releve.json').read_text())
sol=json.loads((folder/'ajustement.json').read_text())
releve_interieur=donnees()
revision=releve_interieur['modelisation']
ass=spec['supposees']
meas=spec['mesurees']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=16
sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.render.film_transparent=True
sc.world=bpy.data.worlds.new('Ciel diffus')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.84,0.9,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.view_settings.view_transform='Standard'
sc.render.image_settings.color_mode='RGBA'
bpy.context.preferences.filepaths.save_version=0
def collection(name):
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
hall=collection('Halle et baies · relevé p. 1 et 9')
others=collection('Ateliers · profils interprétés de la planche A2')
toit_p25=collection('Grand pignon · couverture amovible')
toit_pignon_bas=collection('Pignon bas · couverture amovible')
bois_p25=collection('Grand pignon · charpente et baies p. 25')
detail_auvent=collection('Auvent · socles et structure p. 17')
toits_amont=collection('Ateliers amont · couvertures amovibles')
circulations=collection('Ateliers amont · planchers, charpentes et circulations')
fosse_amont=collection('Corps haut · fosse, passerelle et charpente')
machines=collection('Machines principales · volumes simplifiés')
trace=collection('Contours Archicad · page 1')
def material(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    return m
stone=material('Maçonnerie',(.62,.54,.42))
metal=material('Couverture',(.30,.16,.12))
provisional=material('Maçonneries des ateliers',(.43,.50,.53))
zinc=material('Couvertures des ateliers',(.21,.26,.29))
cladding=material('Bardage atelier',(.38,.32,.27))
wood=material('Montants du pignon',(.19,.16,.13))
def mesh(name,verts,faces,mat,group):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    ob=bpy.data.objects.new(name,m)
    group.objects.link(ob)
    ob.data.materials.append(mat)
    return ob
def extrude(name,base,shift,mat,group):
    n=len(base)
    verts=list(base)+[tuple(np.add(v,shift)) for v in base]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,verts,faces,mat,group)
def box(name,x0,y0,z0,x1,y1,z1,mat,group):
    return extrude(name,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,z1-z0),mat,group)
def rect(a):
    x0,v0,x1,v1=a
    x=np.interp([x0,x1],sol['plan_x'],sol['metres_x'])
    y=np.interp([v1,v0],sol['plan_y'],sol['metres_y'])
    return x[0],y[0],x[1],y[1]
def subtract(ob,cutter):
    if ob.data.users>1:
        ob.data=ob.data.copy()
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Découpe','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
def panel(name,points,mat,group):
    return extrude(name,points,(0,0,-ass['epaisseur_toit']),mat,group)

def importer_sculta(geometrie, groupe):
    with TemporaryDirectory(prefix='bocard-blender-') as temporaire:
        fichier=Path(temporaire)/'structure.glb'
        controle=geometrie.exporter(fichier)
        avant=set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(fichier),merge_vertices=True)
        objets=set(bpy.data.objects)-avant
    bpy.context.view_layer.update()
    noms=set()
    maillages=set()
    for objet in sorted(objets,key=lambda objet: objet.name):
        if objet.type!='MESH':
            continue
        identifiant=objet.name
        objet.name=geometrie.noms[identifiant]
        noms.add(identifiant)
        if objet.data not in maillages:
            maillages.add(objet.data)
            # Le GLB scinde les sommets aux arêtes de normales franches.
            bm=bmesh.new()
            bm.from_mesh(objet.data)
            bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-5)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(objet.data)
            bm.free()
            objet.data.update()
        sommets=np.array([objet.matrix_world @ sommet.co for sommet in objet.data.vertices])
        metrique=controle[identifiant]
        if not (np.allclose(sommets.min(axis=0),metrique['bbox_min'],atol=.001,rtol=0)
                and np.allclose(sommets.max(axis=0),metrique['bbox_max'],atol=.001,rtol=0)):
            raise ValueError(f'Emprise modifiée à l’import Blender : {objet.name}')
        groupe.objects.link(objet)
        for ancien in tuple(objet.users_collection):
            if ancien!=groupe:
                ancien.objects.unlink(objet)
    if noms!=set(geometrie.noms):
        raise ValueError('Des éléments Sculta manquent dans Blender.')

x0,y0,xf,y1=rect(spec['estimees']['halle'])
planche=sol['laverie']
a2_data=json.loads((folder/'laverie.json').read_text())
a2=a2_data['reperes_graphiques']
u_amont,v_nord,u_aval,v_sud=a2['plan_halle']
metres_u=meas['longueur_halle']/(u_aval-u_amont)
metres_v=meas['largeur_pignon']/(v_sud-v_nord)

def points_plan(largeur):
    echelle=a2_data['largeur_reference_px']/largeur
    def coordonnees(u,v):
        return xf+(u*echelle-u_aval)*metres_u,(v_sud-v*echelle)*metres_v
    return coordonnees

uv=points_plan(1300)
interieurs=preparer(planche,xf,uv,releve_interieur)

def coupe_rectangulaire(objet, nom, x, y, z):
    subtract(objet,box(nom,x[0],y[0],z[0],x[1],y[1],z[1],stone,others))

def x_plan(u):
    return uv(u,341)[0]

def y_plan(v):
    return uv(1190,v)[1]

def passage_sud():
    passage=interieurs.passage_sud
    return passage.jambages, (y_plan(420),y_plan(405.9)), (
        passage.niveau_bas-.16,passage.niveau_bas+2.10)

def pignon_passage_sud():
    largeur=interieurs.cotes[26]['largeur_du_corps_central']
    gauche=x_plan(330.306)-largeur
    hauteur=interieurs.aile[CORPS]['profil'][0][1]
    return gauche,gauche+largeur,hauteur

def seuil_nord():
    # La cote sol-faîtage p. 2 rejoint à 6 cm le niveau intérieur de la p. 27.
    return interieurs.etroite.niveau

def linteau_nord():
    return seuil_nord()+meas['hauteur_porte_p2']

def ouverture_nord():
    debut,fin=planche['porte_p2']['long_pan_x']
    return (xf+debut+.22,xf+fin-.22), (y_plan(362),y_plan(347)), (
        linteau_nord()+.16,interieurs.aile[CORPS]['profil'][-1][1]-.23)

def couverture_basse_sud():
    gauche,droite,egout=pignon_passage_sud()
    retour=interieurs.cotes[26]['portee_toiture_a_gauche']
    aval=xf+interieurs.aile[CORPS]['x'][1]
    return ((gauche-retour,gauche),(droite,aval)),egout-interieurs.cotes[26]['denivele_entre_rives']

# La brisure ramène les deux égouts au mur, tout en conservant le faîtage A2.
acces=interieurs.passage_sud
nu_sud=acces.triangle[1][1]
pg,pd,egout=pignon_passage_sud()
pc=(pg+pd)/2
faitage_sud=egout+.78
ailes_sud,rive_basse=couverture_basse_sud()
y_raccord_sud=nu_sud+revision['passage_sud_p26']['recul_brisure_toit']
axe_haut=sum(interieurs.etroite.y)/2
pente_sud=(interieurs.aile[CORPS]['profil'][1][1]-egout)/(axe_haut-nu_sud)
haut_raccord=egout+pente_sud*(y_raccord_sud-nu_sud)
pente_bris=(haut_raccord-rive_basse)/(y_raccord_sud-nu_sud)
ep_toit=ass['epaisseur_toit']


def araser_sud(objet,hauteur):
    for l,r in ailes_sud:
        # Supprimer la tête de mur au-dessus du brisis, y compris derrière la poutre.
        coupe=[(nu_sud-.05,rive_basse-ep_toit-.05*pente_bris),
               (y_raccord_sud+.02,haut_raccord-ep_toit+.02*pente_bris),
               (y_raccord_sud+.02,hauteur),(nu_sud-.05,hauteur)]
        vide=extrude('Arase sous la couverture basse',[(l,y,z) for y,z in coupe],
                     (r-l,0,0),stone,others)
        subtract(objet,vide)
        coupe_rectangulaire(objet,'Partie ouverte sous le versant bas sud · p. 26',
            (l,r),(nu_sud-.04,interieurs.etroite.y[0]+.01),
            (rive_basse-1.42,rive_basse-ep_toit+.012))


# La baie reste dans le trumeau central, en retrait du poteau de l’aile ouest.
baie_g,baie_d=x_plan(289),x_plan(307)
haut_baie=acces.niveau_platelage+.86
def baie_sud(objet):
    haut=haut_baie
    coupe_rectangulaire(objet,'Baie basse du petit pignon sud',
        (baie_g,baie_d),(y_plan(420),y_plan(406)),(haut-1.09,haut))


def reserver_salles(objet, nom):
    m=interieurs
    hauteur=peak+30
    if nom in (BROYEUR,APPENTIS,ANNEXE):
        s=m.broyeur
        coupe_rectangulaire(objet,'Salle étroite du broyeur',s.x,s.y,(s.niveau-.006,hauteur))
        s=m.annexe
        coupe_rectangulaire(objet,'Élargissement sud du broyeur',s.x,s.y,(s.niveau-.006,hauteur))
    if nom in (APPENTIS,ANNEXE):
        seuil,axe=m.escalier_24
        cote=m.cotes[24]
        largeur=cote['largeur_libre']
        # La galerie traverse la paroi avant la première volée. Au-delà du linteau,
        # l'évidement est prolongé pour le dégagement de la montée.
        coupe_rectangulaire(objet,'Passerelle p. 24',(seuil-.20,seuil+cote['portee_le_long_de_la_circulation']+.09),
            (axe-largeur/2,axe+largeur/2),(m.galerie-.025,m.galerie+cote['linteau_depuis_palier_bas']))
        coupe_rectangulaire(objet,'Cage de la première volée p. 24',(m.ouest_escalier_24-.48,seuil-.20),
            (axe-largeur/2,axe+largeur/2),(m.galerie-.025,m.galerie+3.46))
    if nom==CUVES:
        s=m.cuves
        coupe_rectangulaire(objet,'Salle des cuves',s.x,s.y,(s.niveau-.006,hauteur))
    if nom in (BROYEUR,CUVES):
        est,ouest,axe=m.escalier_21
        cote=m.cotes[21]
        demi=cote['largeur_libre']/2
        coupe_rectangulaire(objet,'Trémie du passage p. 21',(ouest,est+.02),(axe-demi,axe+demi),
            (m.cuves.niveau-.06,m.cuves.niveau+cote['linteau_depuis_palier_bas']))
        baie=m.cotes[22]
        centre=y_plan(414)
        demi=baie['baie_laterale_largeur']/2
        appui=m.broyeur.niveau+.93
        coupe_rectangulaire(objet,'Baie vers les cuves · p. 22',(m.broyeur.x[1]-.02,m.cuves.x[0]+.02),
            (centre-demi,centre+demi),(appui,appui+baie['baie_laterale_hauteur']))
    if nom in (CUVES,GRAND):
        s=m.niche
        coupe_rectangulaire(objet,'Mur du fond et renfoncement p. 18',s.x,s.y,
            (s.niveau-.02,m.cuves.niveau-.16))
    if nom==CORPS:
        s=m.etroite
        coupe_rectangulaire(objet,'Local étroit de la fosse',s.x,s.y,
            (s.niveau-1.0,hauteur))
        axe=sum(s.y)/2
        demi=m.cotes[28]['largeur_libre_de_l_ouverture']/2
        coupe_rectangulaire(objet,'Ouverture entre les deux chambres p. 28',
            (s.x[1]-.03,m.pente.x[0]+.03),(axe-demi,axe+demi),
            (s.niveau-.03,s.niveau+2.13))
        coupe_rectangulaire(objet,'Porte sud p. 26',*passage_sud())
        if planche.get('porte_p2'):
            coupe_rectangulaire(objet,'Étage ouvert en ossature bois · p. 2',*ouverture_nord())
        gauche,droite,egout=pignon_passage_sud()
        coupe_rectangulaire(objet,'Ossature ouverte sous le petit pignon p. 26',
            (gauche+.12,droite-.12),(y_plan(420),y_plan(406)),
            (egout-1.42,egout-.11))
        araser_sud(objet,hauteur)
        # La baie basse visible sous le pignon garde un linteau maçonné distinct de l'étage en bois.
        baie_sud(objet)
        haut=linteau_nord()+.16-.24
        coupe_rectangulaire(objet,'Baie du corps haut côté nord · A2',
            (x_plan(289),x_plan(303)),(y_plan(361),y_plan(347)),(haut-.78,haut))
    if nom in (CORPS,APPENTIS):
        s=m.pente
        xa,xb=s.x
        ya,yb=s.y
        vide=extrude('Chambre inclinée p. 28–29',[(xa,ya,s.niveau-.015),
            (xb,ya,m.pied_pente-.015),(xb,ya,hauteur),(xa,ya,hauteur)],(0,yb-ya,0),stone,others)
        subtract(objet,vide)
    if nom in (BROYEUR,ANNEXE,CUVES):
        salle=m.cuves if nom==CUVES else m.broyeur
        # Les baies sont circonscrites aux interruptions du mur dessinées sur l'A2.
        travées={BROYEUR:((536,553),(557,578)),ANNEXE:((454,480),),
                 CUVES:((620,647),(654,677),(683,705))}[nom]
        for a,b in travées:
            haut=salle.niveau+5.20
            if nom==CUVES:
                p=m.aile[nom]['profil']
                haut=min(haut,float(np.interp(x_plan(b)-xf,*np.asarray(p).T))-.23)
            coupe_rectangulaire(objet,'Baie au sud d’après le plan A2',(x_plan(a),x_plan(b)),
                (y_plan(557),salle.y[0]+.03),(haut-1.35,haut))

w=y1-y0
eave=meas['hauteurs_p9']['droite']
peak=meas['hauteurs_p9']['milieu']
yc=(y0+y1)/2
t=ass['epaisseur_murs']
# Les cinq baies traversent la façade. Les deux pentes portent sur les murs latéraux.
profile=[(y0,0),(y1,0),(y1,eave),(yc,peak),(y0,eave)]
front=extrude('Pignon photographié',[(xf,y,z) for y,z in profile],(-t,0,0),stone,hall)
for name,(l,r,b,top) in sol['baies_m'].items():
    cutter=box(name,xf-2*t,y0+l,b if b>0 else -.1,xf+t,y0+r,top,stone,hall)
    subtract(front,cutter)
# Bardage du triangle supérieur et dalle de la halle.
bardage=material('Bardage du pignon',(.19,.16,.14))
detail=ass['details_pignon']
base_bardage=sol['baies_m']['porte'][3]+detail['bardage_sur_linteau']
offset=(base_bardage-eave)/(peak-eave)*w/2
skin=extrude('Bardage haut du pignon',[(xf,y0+offset,base_bardage),(xf,y1-offset,base_bardage),(xf,yc,peak)],(detail['bardage_epaisseur'],0,0),bardage,hall)
l,r,b,top=sol['baies_m']['claire_voie']
subtract(skin,box('Réservation',xf-.1,y0+l,b,xf+.1,y0+r,top,bardage,hall))
box('Dalle · épaisseur supposée',x0,y0,-detail['dalle_epaisseur'],xf,y1,0,stone,hall)
rise=eave-meas['hauteurs_p9']['gauche']
extrude('Profil du sol au pied du pignon',[(xf,y0,0),(xf,yc,0),(xf,y0,rise)],(detail['projection_sol'],0,0),stone,hall)
for name,count in detail['montants'].items():
    l,r,b,top=sol['baies_m'][name]
    if name == 'fenetre_droite':
        cadre=meas['largeur_face_cadre_fenetre_droite_p9']
        for cote, bas, haut in [('appui', b, b+cadre), ('traverse', top-cadre, top)]:
            box(f'Cadre fenêtre droite · {cote}',xf-t*.8,y0+l,bas,xf-t*.5,y0+r,haut,wood,hall)
        for cote, gauche, droite in [('gauche', l, l+cadre), ('droit', r-cadre, r)]:
            box(f'Cadre fenêtre droite · montant {cote}',xf-t*.8,y0+gauche,b+cadre,
                xf-t*.5,y0+droite,top-cadre,wood,hall)
        l,r,b,top=l+cadre,r-cadre,b+cadre,top-cadre
    for i in range(1,count+1):
        y=y0+l+(r-l)*i/(count+1)
        box('Montant '+name,xf-t*.8,y-detail['demi_largeur_montant'],b,xf-t*.5,y+detail['demi_largeur_montant'],top,wood,hall)
extrude('Pignon arrière supposé',[(x0,y,z) for y,z in profile],(t,0,0),stone,hall)
for y in [y0,y1-t]:
    mur=box('Long pan',x0+t,y,0,xf-t,y+t,eave,stone,hall)
    if y == y1-t:
        # Le sol local est pris au niveau du seuil de la halle.
        baies=planche['baies_long_pan_p8']
        for gauche,droite in baies['x']:
            subtract(mur,box('Baie du long pan · page 8',xf+gauche,y-t,baies['allege'],
                xf+droite,y+2*t,baies['linteau'],stone,hall))
for y in [y0,y1]:
    panel('Versant halle',[(x0,y,eave),(xf,y,eave),(xf,yc,peak),(x0,yc,peak)],metal,hall)
# Les X de l'A2 sont rapportés au nu du pignon photographié.
porte_amont=planche.get('porte_p2')
pignon_bas='Pignon bas intermédiaire'
volumes=list(planche['volumes'])
appentis=interieurs.aile[APPENTIS]
annexe={**appentis,'nom':ANNEXE,'y':(y_plan(553),y_plan(430)),
        'sol_xz':[(x,interieurs.broyeur.niveau-.16) for x in appentis['x']]}
volumes.append(annexe)
for volume in volumes:
    nom=volume['nom']
    xa,xb=[xf+x for x in volume['x']]
    ya,yb=volume['y']
    profile=volume['profil']
    grand_pignon=nom==GRAND
    amovible=nom in (CORPS,APPENTIS,ANNEXE,BROYEUR,CUVES,pignon_bas)
    if nom==CORPS:
        s=interieurs.etroite
        ya=s.y[0]-.68
        yb=s.y[1]+interieurs.cotes[27]['epaisseur_de_paroi_ou_de_couronnement']
        profile=[(y,z) for y,(_,z) in zip((ya,sum(s.y)/2,yb),profile)]
    if nom==APPENTIS:
        ya=y_plan(430)
    if nom in (BROYEUR,CUVES):
        ya=y_plan(555 if nom==CUVES else 553)
    if amovible:
        groupe_toit=toit_pignon_bas if nom==pignon_bas else toits_amont
        if volume['toit']=='pignon':
            for i,((yg,zg),(yd,zd)) in enumerate(zip(profile,profile[1:]),1):
                if nom==CORPS and i==1:
                    # Remplacer la bande sud au lieu de superposer une seconde couverture.
                    debut=ailes_sud[0][0]
                    panel('Corps haut · retour ouest',[(xa,yg,zg),(debut,yg,zg),
                        (debut,yd,zd),(xa,yd,zd)],zinc,groupe_toit)
                    xa_toit=debut
                    yg,zg=y_raccord_sud,haut_raccord
                else:
                    xa_toit=xa
                panel(f'{nom} · versant {i}',[(xa_toit,yg,zg),(xb,yg,zg),(xb,yd,zd),(xa_toit,yd,zd)],zinc,groupe_toit)
        else:
            zg,zd=(z for _,z in profile)
            panel(f'{nom} · couverture',[(xa,ya,zg),(xb,ya,zd),(xb,yb,zd),(xa,yb,zg)],zinc,toits_amont)
        profile=[(u,z-ass['epaisseur_toit']) for u,z in profile]
    if grand_pignon:
        construction=revision['pignon_p25']
        points_p25=points_plan(construction['largeur_raster_a2'])
        epaisseur_toit_p25=construction['epaisseur_couverture']
        for i,((yg,zg),(yd,zd)) in enumerate(zip(profile,profile[1:]),1):
            panneau=extrude(f'Grand pignon · versant {i}',
                [(xa,yg,zg),(xb,yg,zg),(xb,yd,zd),(xa,yd,zd)],
                (0,0,-epaisseur_toit_p25),zinc,toit_p25)
            subtract(panneau,box('Réservation halle',x0,y0,-1,xf+1,y1+1,peak+30,zinc,toit_p25))
        profile=[(y,z-epaisseur_toit_p25) for y,z in profile]
    verts=[]
    faces=[]
    for rel_x,base in volume['sol_xz']:
        if volume['toit']=='pignon':
            roof=list(reversed(profile))
        else:
            h=np.interp(rel_x,[q[0] for q in profile],[q[1] for q in profile])
            roof=[(yb,h),(ya,h)]
        section=[(ya,base),(yb,base),*roof]
        n=len(section)
        k=len(verts)
        verts.extend((xf+rel_x,y,z) for y,z in section)
        if k:
            faces.extend((k-n+i,k-n+(i+1)%n,k+(i+1)%n,k+i) for i in range(n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    ob=mesh(nom,verts,faces,provisional,others)
    ob.data.materials.append(zinc)
    ob.data.materials.append(cladding)
    for face in ob.data.polygons:
        if volume['toit']=='pignon' and face.normal.x>.99:
            face.material_index=2
        if face.normal.z>.1 and not (grand_pignon or amovible):
            face.material_index=1
    if xb>x0 and yb>y0:
        # Arrêt au long pan de la halle à l'angle rentrant.
        subtract(ob,box('Réservation halle',x0,y0,-1,xf+1,y1+1,peak+30,provisional,others))
    if grand_pignon:
        sol_p25=float(np.median(np.asarray(volume['sol_xz'])[:,1]))
        interieur_amont=xa+construction['profondeur_mur_amont']
        interieur_aval=xb-construction['epaisseur_pignon']
        interieur_sud=planche['plateforme_p10']['y_nu_interieur']
        interieur_nord=yb-construction['epaisseur_long_pan_hors_plateforme']
        axe=profile[1][0]
        y_profil,z_profil=np.asarray(profile).T
        coupe=[(interieur_sud,sol_p25-.002),(interieur_nord,sol_p25-.002)]
        for y in (interieur_nord,axe,interieur_sud):
            coupe.append((y,float(np.interp(y,y_profil,z_profil))+.02))
        vide=extrude('Volume intérieur du grand pignon',[(interieur_amont,y,z) for y,z in coupe],
            (interieur_aval-interieur_amont,0,0),stone,others)
        # Conserver une épaisseur de paroi dans l’angle rentrant mitoyen de la halle.
        retrait=construction['epaisseur_long_pan_hors_plateforme']
        subtract(vide,box('Épaisseur côté halle',x0-retrait,y0-retrait,-1,xf+1,y1+1,peak+30,stone,others))
        subtract(ob,vide)
        coupure=interieurs.coupure_grand
        dalle=box('Grand pignon · plancher haut au niveau A2',
            interieur_amont,interieur_sud,sol_p25-.14,coupure,interieur_nord,sol_p25,stone,others)
        niveau_bas=interieurs.bas_grand
        vide_bas=box('Plancher bas et gradin p. 18',coupure,interieur_sud,niveau_bas-.012,
             interieur_aval,interieur_nord,sol_p25+.029,stone,others)
        subtract(vide_bas,box('Réservation sous le long pan de la halle',
            x0-retrait,y0-retrait,-1,xf+1,y1+1,peak+30,stone,others))
        subtract(ob,vide_bas)
        dalle_basse=box('Grand pignon · plancher bas p. 18',coupure,interieur_sud,niveau_bas-.14,
            interieur_aval,interieur_nord,niveau_bas,stone,others)
        subtract(dalle_basse,box('Réservation du plancher côté halle',
            x0-retrait,y0-retrait,-1,xf+1,y1+1,peak+30,stone,others))
        box('Grand pignon · contremur du plancher haut',coupure-.18,interieur_sud,niveau_bas-.14,
            coupure,interieur_nord,sol_p25,stone,others)
        box('Grand pignon · soubassement sud du gradin',coupure,ya,niveau_bas-.14,
            interieur_aval,interieur_sud,sol_p25,provisional,others)
        box('Grand pignon · soubassement nord du gradin',coupure,interieur_nord,niveau_bas-.14,
            x0-retrait,yb,sol_p25,provisional,others)
        box('Grand pignon · soubassement aval du gradin',interieur_aval,ya,niveau_bas-.14,
            xb,y0,sol_p25,provisional,others)
        z_entrait=niveau_bas+releve_interieur['pages']['18']['cotes']['entrait_depuis_sol_avant']
        importer_sculta(structure_pignon(construction,planche['baies_atelier'][volume['nom']],
            interieur_aval,sol_p25,volume['profil'],points_p25,releve_interieur['pages']['25']['cotes'],
            entrait_mesure=z_entrait,sol_aval=niveau_bas,coupure_sol=coupure),bois_p25)
        for piece in bois_p25.objects:
            if not piece.name.startswith('Charpente'):
                continue
            coins=[piece.matrix_world @ Vector(coin) for coin in piece.bound_box]
            if max(p.x for p in coins)>x0-retrait and max(p.y for p in coins)>y0-retrait:
                subtract(piece,box('Réservation de charpente côté halle',
                    x0-retrait,y0-retrait,-1,xf+1,y1+1,peak+30,stone,others))
    for left,right,bottom,top_z in planche['baies_atelier'].get(volume['nom'],[]):
        depth=planche['profondeur_baies']
        if grand_pignon:
            depth=construction['epaisseur_pignon']+.03
        subtract(ob,box('Baie de l’atelier',xb-depth,left,bottom,xb+depth,right,top_z,stone,others))
    if porte_amont and volume['nom'] == porte_amont['volume']:
        gauche,droite=porte_amont['x']
        nu = yb
        if 'long_pan_x' in porte_amont:
            nu = porte_amont['y_nu']
            debut,fin = porte_amont['long_pan_x']
            subtract(ob,box('Retrait du long pan · A2',xf+debut,nu,-1,xf+fin,yb+1,peak+30,provisional,others))
        coupe_rectangulaire(ob,'Porte nord · p. 2',(xf+gauche,xf+droite),
            (nu-porte_amont['profondeur']-.06,nu+.04),(seuil_nord()-.02,linteau_nord()))
    reserver_salles(ob,nom)
    if nom==pignon_bas:
        sol_pignon_bas=float(np.median(np.asarray(volume['sol_xz'])[:,1]))
        coupe_rectangulaire(ob,'Atelier derrière l’auvent',(xa+.42,xb-.30),(ya+.52,yb-.35),
            (sol_pignon_bas-.006,peak+30))
        box('Pignon bas · dalle intérieure',xa+.42,ya+.52,sol_pignon_bas-.16,
            xb-.30,yb-.35,sol_pignon_bas,stone,others)

importer_sculta(ouvrages(interieurs,uv),circulations)
importer_sculta(fosse(interieurs,uv),fosse_amont)
importer_sculta(equipements(interieurs),machines)
mur_nord_bas=bpy.data.objects['Corps amont · mur bas nord']
bpy.data.objects[CORPS].data.materials[0]=mur_nord_bas.data.materials[0]
est,ouest,axe=interieurs.escalier_21
demi=interieurs.cotes[21]['largeur_libre']/2
coupe_rectangulaire(bpy.data.objects['Broyeur · plancher bas'],'Trémie du plancher p. 21',
    (ouest,est+.02),(axe-demi,axe+demi),(interieurs.broyeur.niveau-.3,interieurs.broyeur.niveau+.03))
mur_sud_bas=bpy.data.objects['Corps amont · mur bas sud']
araser_sud(mur_sud_bas,peak+30)
baie_sud(mur_sud_bas)
coupe_rectangulaire(mur_sud_bas,'Seuil de la porte sud p. 26',*passage_sud())
coupe_rectangulaire(bpy.data.objects['Corps amont · banquette sud'],'Passage bas sous la banquette sud',
    acces.jambages,(y_plan(420),interieurs.etroite.y[0]+.66),
    (acces.niveau_bas-.02,interieurs.etroite.niveau+.02))

if porte_amont:
    porte_g,porte_d=(xf+x for x in porte_amont['x'])
    nu_nord=porte_amont['y_nu']
    coupe_rectangulaire(mur_nord_bas,'Percement du soubassement nord · p. 2',
        (porte_g,porte_d),(nu_nord-porte_amont['profondeur']-.06,nu_nord+.04),
        (seuil_nord()-.02,linteau_nord()))
    coupe_rectangulaire(mur_nord_bas,'Dégagement de l’étage ouvert côté nord',*ouverture_nord())
    (gauche,droite),_,(bas,haut)=ouverture_nord()
    importer_sculta(ossature_nord(gauche,droite,nu_nord,bas,haut,
        porte_g,porte_d,seuil_nord(),linteau_nord()),fosse_amont)

# Noues du petit pignon. Les deux rampants rencontrent le toit principal
# sur la ligne d'intersection exacte des plans, sans couverture superposée.
y_sommet=nu_sud+(faitage_sud-egout)/pente_sud
for side,rive in (('ouest',pg),('est',pd)):
    panel(f'Petit pignon sud p. 26 · versant {side}',[(rive,nu_sud,egout),
        (pc,y_sommet,faitage_sud),(pc,nu_sud,faitage_sud)],zinc,toits_amont)
    panel(f'Petit pignon sud · noue {side}',[(rive,nu_sud,egout),
        (rive,y_raccord_sud,haut_raccord),(pc,y_sommet,faitage_sud)],zinc,toits_amont)
# La brisure rejoint la ligne des noues juste en arrière du sommet.
if y_sommet>y_raccord_sud:
    raise ValueError('Le sommet du petit pignon dépasse la brisure de la couverture.')
if y_sommet<y_raccord_sud:
    panel('Petit pignon sud · raccord arrière',[(pg,y_raccord_sud,haut_raccord),
        (pc,y_sommet,faitage_sud),(pd,y_raccord_sud,haut_raccord)],zinc,toits_amont)
extrude('Petit pignon sud p. 26 · bardage triangulaire',
    [(pg,nu_sud,egout-ep_toit),(pd,nu_sud,egout-ep_toit),(pc,nu_sud,faitage_sud-ep_toit)],
    (0,.075,0),wood,fosse_amont)
for i,x in enumerate(np.linspace(pg+.12,pd-.12,19),1):
    haut=egout-ep_toit+(faitage_sud-egout)*(1-(abs(x-pc)+.074)/(pc-pg))
    box(f'Petit pignon sud · planche {i}',x-.074,nu_sud-.026,egout-ep_toit,
        x+.074,nu_sud,haut,wood,fosse_amont)
for i,abscisse in enumerate((pg+.08,*np.linspace(pc-.32,pd-.49,7),pd-.08),1):
    demi=.072 if i in (1,9) else .026
    box(f'Petit pignon sud p. 26 · montant {i}',abscisse-demi,nu_sud-.025,egout-1.29,
        abscisse+demi,nu_sud+.075,egout-.24,wood,fosse_amont)
for i,h in enumerate((egout-1.42,egout-.24)):
    box(f'Petit pignon sud · traverse {i}',pg,nu_sud-.058,h,pd,nu_sud+.084,h+.13,wood,fosse_amont)

box('Petit pignon sud · linteau de la baie',baie_g-.12,nu_sud-.035,haut_baie,
    baie_d+.12,nu_sud,haut_baie+.11,wood,fosse_amont)
for i,x in enumerate((baie_g,baie_d-.066),1):
    box(f'Petit pignon sud · dormant de la baie {i}',x,nu_sud+.046,haut_baie-1.09,
        x+.066,nu_sud+.13,haut_baie,wood,fosse_amont)
box('Petit pignon sud · appui de la baie',baie_g,nu_sud-.035,haut_baie-1.09,
    baie_d,nu_sud+.046,haut_baie-1.015,wood,fosse_amont)
for cote,(debut,fin) in zip(('ouest','est'),ailes_sud):
    panel(f'Couverture basse sud p. 26 · {cote}',[(debut,y_raccord_sud,haut_raccord),
        (fin,y_raccord_sud,haut_raccord),(fin,nu_sud,rive_basse),(debut,nu_sud,rive_basse)],zinc,toits_amont)
importer_sculta(ossature_sud(ailes_sud,nu_sud,rive_basse,ep_toit),fosse_amont)

# Page 10 : l'ouverture et le bord extérieur de la plateforme sont lus sur l'A2.
plateforme=planche['plateforme_p10']
xa,xb=[xf+x for x in plateforme['x']]
xl,xr=[xf+x for x in plateforme['ouverture_x']]
y_face=plateforme['y_nu_exterieur']
y_bord=plateforme['y_bord']
z_plateforme=plateforme['niveau']
profil_ressauts=sol['profil_ressauts_plateforme_p10']
profil_bas=[(xf+(u-u_aval)*metres_u,y_bord,z_plateforme-h) for u,h in profil_ressauts]
extrude('Plateforme A · page 10',profil_bas+[(xb,y_bord,z_plateforme),(xa,y_bord,z_plateforme)],
        (0,y_face-y_bord,0),stone,others)

# Chaque rive rejoint le versant plus tôt que le faîtage horizontal de B.
z_faitage=plateforme['faitage']
z_traverse=plateforme['traverse']
y_raccord_faitage=plateforme['raccord_faitage']
y_raccord_rive=plateforme['raccord_rive']
details_b=ass['petit_pignon_p10']
montant=details_b['section_montants']
debord=details_b['debord_couverture']
xc=(xl+xr)/2
demi_toit=(xr-xl)/2+montant+debord
epaisseur_toit=ass['epaisseur_toit']
z_coupe_centre=z_faitage-epaisseur_toit
z_coupe_jambage=z_coupe_centre-(z_faitage-z_traverse)*(xr-xl)/(2*demi_toit)
# L'évidement rend le passage lisible dans le volume plein de l'atelier.
tolerance=.02
cutter_y=y_face-tolerance
cutter=extrude('Réservation B',[(xl,cutter_y,z_plateforme-tolerance),
    (xr,cutter_y,z_plateforme-tolerance),(xr,cutter_y,z_coupe_jambage),
    (xc,cutter_y,z_coupe_centre),(xl,cutter_y,z_coupe_jambage)],
    (0,y_raccord_faitage-cutter_y,0),provisional,others)
subtract(bpy.data.objects[pignon_bas],cutter)
box('Seuil du petit pignon B',xl,y_face,z_plateforme-details_b['epaisseur_seuil'],
    xr,y_face+max(tolerance,montant),z_plateforme,stone,others)
for i,(l,r) in enumerate(((xl-montant,xl),(xr,xr+montant)),1):
    box(f'Montant {i} du petit pignon B',l,y_face,z_plateforme,r,y_face+montant,z_traverse,wood,others)
box('Traverse du petit pignon B',xl,y_face,z_traverse,
    xr,y_face+montant,z_traverse+montant/2,wood,others)
# Le triangle de façade s'arrête sous les deux panneaux de couverture.
demi_bardage=demi_toit*(z_coupe_centre-z_traverse)/(z_faitage-z_traverse)
extrude('Bardage du petit pignon B',[(xc-demi_bardage,y_face,z_traverse),
    (xc+demi_bardage,y_face,z_traverse),(xc,y_face,z_coupe_centre)],
    (0,ass['details_pignon']['bardage_epaisseur'],0),wood,others)
for i,x_rive in enumerate((xc-demi_toit,xc+demi_toit),1):
    panel(f'Toit du petit pignon B · pan {i}',[(x_rive,y_face-debord,z_traverse),
        (x_rive,y_raccord_rive,z_traverse),(xc,y_raccord_faitage,z_faitage),
        (xc,y_face-debord,z_faitage)],zinc,others)

b=planche['belvedere']
x=xf+b['x']
thickness=planche['epaisseur_mur']
saillie=planche['saillie']
if 'bandeau' in b:
    pierre_mur=material('Moellons du mur à piliers',(.33,.35,.34))
    brique=material('Brique du mur à piliers',(.51,.28,.21))
    montants_mur=material('Montants du mur à piliers',(.55,.53,.48))
    bas_bandeau,haut_bandeau=b['bandeau']
    murs=[('Belvédère',x,1)]
    if 'x_mur_amont' in b:
        murs.append(('Belvédère amont estimé',xf+b['x_mur_amont'],-1))
    for nom,nu,sens in murs:
        def partie(libelle, profondeur, gauche, droit, bas, haut, materiau):
            xa,xb = sorted(nu + sens * d for d in profondeur)
            return box(f'{nom} · {libelle}',xa,gauche,bas,xb,droit,haut,materiau,others)

        partie('soubassement en pierre',(-thickness,0),*b['y'],b['sol'],bas_bandeau,pierre_mur)
        partie('bandeau',(-thickness,saillie),*b['y'],bas_bandeau,haut_bandeau,montants_mur)
        for gauche,droit in b['piliers_bas']:
            partie('montant bas',(0,saillie),gauche,droit,b['sol'],bas_bandeau,montants_mur)
        for gauche,droit in b['piliers']:
            partie('pilier haut',(-thickness,saillie),gauche,droit,haut_bandeau,b['sommet'],montants_mur)
        for gauche,droit in zip(b['piliers'],b['piliers'][1:]):
            partie('panneau de brique',(-thickness,0),gauche[1],droit[0],haut_bandeau,b['mur'],brique)
else:
    box('Belvédère · restitution de la paroi Est',x-thickness,b['y'][0],b['sol'],x,b['y'][1],b['mur'],provisional,others)
    for left,right in b['piliers']:
        box('Belvédère · pilier',x,left,b['sol'],x+saillie,right,b['sommet'],provisional,others)
a=ass['auvent']
xa,ya,xb,yb=rect(a['rect'])
ya=sol['auvent_ajuste']['y_min']
base=sol['auvent_ajuste']['niveau_sol']
tpost=a['poteau']
xb=sol['auvent_ajuste'].get('axe_x', xb-tpost/2)+tpost/2
if 'auvent' in planche:
    geometrie=planche['auvent']
    axe_poteau=ya+tpost/2
    decalage=axe_poteau-np.mean(geometrie['poteaux'][0])
    gy,dy=np.asarray(geometrie['y_egout'])+decalage
    gr,dr=np.asarray(geometrie['y_raccord'])+decalage
    poteaux=np.asarray(geometrie['poteaux'])+decalage
    raccord=xf+geometrie['x_raccord']
    egout=xf+geometrie['x_egout']
    z_bas=base+sol['auvent_ajuste'].get('hauteur', a['bas'])
    z_haut=z_bas+geometrie['montee']
    avant_gauche=(egout,gy,z_bas)
    avant_droite=(egout,dy,z_bas)
    haut_gauche=(raccord,gr,z_haut)
    haut_droit=(raccord,dr,z_haut)
    panel('Auvent · pan frontal',[avant_gauche,avant_droite,haut_droit,haut_gauche],zinc,others)
    panel('Auvent · pan latéral extérieur',[(raccord,gy,z_bas),avant_gauche,haut_gauche],zinc,others)
    panel('Auvent · pan latéral intérieur',[avant_droite,(raccord,dy,z_bas),haut_droit],zinc,others)
    for xx in (raccord,xb-tpost):
        for gauche,droite in poteaux:
            box('Poteau auvent',xx,gauche,base,xx+tpost,droite,z_bas,provisional,others)
    entre_poteaux=(poteaux[0,1],poteaux[1,0])
    haut_poutre=z_bas+(z_haut-z_bas)*(egout-xb)/(egout-raccord)-ass['epaisseur_toit']
    box('Poutre de rive auvent',xb-tpost,entre_poteaux[0],haut_poutre-geometrie['hauteur_poutre'],
        xb,entre_poteaux[1],haut_poutre,wood,others)
    box('Soubassement interprété de l’auvent',raccord,poteaux[0,0],0,xb,poteaux[1,1],base,provisional,others)
    profil_arriere=interieurs.aile[pignon_bas]['profil']
    niveau_arriere=base+1.30
    ymin,ymax=poteaux[0,0]+.10,poteaux[1,1]-.10
    box('Auvent · pied maçonné du fond',raccord-.31,ymin,base-.12,
        raccord+.018,ymax,sol_pignon_bas+.024,stone,detail_auvent)
    ordonnees=[ymin,profil_arriere[1][0],ymax]
    coupe=[(ymin,niveau_arriere),(ymax,niveau_arriere)]
    yp,zp=np.asarray(profil_arriere).T
    coupe.extend((y,float(np.interp(y,yp,zp))-.24) for y in reversed(ordonnees))
    vide=extrude('Étage ajouré derrière l’auvent · p. 17',[(raccord-.39,y,z) for y,z in coupe],
        (.49,0,0),stone,others)
    subtract(bpy.data.objects[pignon_bas],vide)
    cotes_muret=releve_interieur['pages']['15']['cotes']
    # La mesure de 1,50 m part du nu extérieur du muret jusqu'à la sous-face locale.
    nu_muret_sud=poteaux[0,0]+.01
    sous_face=z_bas+(z_haut-z_bas)*(nu_muret_sud-gy)/(gr-gy)-ass['epaisseur_toit']
    tete_muret=sous_face-cotes_muret['vide_au_dessus_muret']
    importer_sculta(ossature_auvent(raccord,xb-tpost,poteaux,base,tete_muret,
        cotes_muret['haut_muret_depuis_sol_exterieur'],haut_poutre,niveau_arriere,
        profil_arriere,interieurs.aile[pignon_bas]['x'][1]-interieurs.aile[pignon_bas]['x'][0]-.42),detail_auvent)
    construction=revision['auvent_p17']
    points_p17=points_plan(construction['largeur_raster_a2'])
    bord=[(*points_p17(u,v),base) for u,v in construction['bord_dalle_a2']]
    extrude('Auvent · dalle découverte au droit des socles',[
        (xb,bord[0][1],base),*bord,(xb,bord[-1][1],base)],(0,0,-.14),stone,detail_auvent)
    importer_sculta(structure_auvent(construction,points_p17,
        base,haut_poutre,xb-tpost/2,entre_poteaux),detail_auvent)
else:
    panel('Auvent · p. 7',[(xa,ya,base+a['haut']),(xa,yb,base+a['haut']),(xb,yb,base+a['bas']),(xb,ya,base+a['bas'])],zinc,others)
    for xx,zz in [(xa,a['haut']),(xb-tpost,a['bas'])]:
        for yy in (ya,yb-tpost):
            box('Poteau auvent',xx,yy,base,xx+tpost,yy+tpost,base+zz,provisional,others)
    box('Muret auvent',xa+tpost,ya,base,xb-tpost,ya+tpost,base+a['muret'],provisional,others)
    box('Soubassement interprété de l’auvent',xa,ya,0,xb,yb,base,provisional,others)
ruin=ass['laboratoire_effondre']
for line in planche['vestiges']:
    for a,b in zip(line,line[1:]):
        xa,xb=sorted((xf+a[0],xf+b[0]))
        ya,yb=sorted((a[1],b[1]))
        t=ruin['epaisseur']
        box('Vestige · hauteur conventionnelle',xa,ya,0,xb+(t if xa==xb else 0),yb+(t if ya==yb else 0),ruin['hauteur_temoin'],provisional,others)
# Polylignes éditables, sans épaisseur conventionnelle.
for n,ring in enumerate(sol['anneaux_m']):
    curve=bpy.data.curves.new('Contour','CURVE')
    curve.dimensions='3D'
    sp=curve.splines.new('POLY')
    sp.points.add(len(ring)-2)
    for pt,(x,y) in zip(sp.points,ring[:-1]):
        pt.co=(x,y,.01,1)
    sp.use_cyclic_u=True
    trace.objects.link(bpy.data.objects.new(['Contour extérieur','Contour intérieur'][n],curve))
trace.hide_viewport=True
trace_a2=collection('Plan A2 · traits de murs et poteaux')
curve=bpy.data.curves.new('Traits métriques A2','CURVE')
curve.dimensions='3D'
for line in ET.parse(folder/'plan-laverie.svg').iter('{http://www.w3.org/2000/svg}line'):
    sp=curve.splines.new('POLY')
    sp.points.add(1)
    for j,point in enumerate(sp.points,1):
        point.co=(xf+float(line.get(f'x{j}')),float(line.get(f'y{j}')),.01,1)
trace_a2.objects.link(bpy.data.objects.new('Plan de la Laverie au 1/200',curve))
def camera(name):
    c=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,c)
    sc.collection.objects.link(ob)
    return ob
def look(ob,pos,target):
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def render(cam,name,width,height):
    sc.camera=cam
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.resolution_percentage=100
    sc.render.filepath=str(sortie/'rendus'/name)
    bpy.ops.render.render(write_still=True)
sun=bpy.data.lights.new('Soleil','SUN')
sun.energy=2.3
sun.angle=.25
light=bpy.data.objects.new('Soleil',sun)
sc.collection.objects.link(light)
look(light,(55,-24,75),(0,0,0))
iso=camera('Vue axonométrique')
iso.data.type='ORTHO'
iso.data.ortho_scale=86
look(iso,(72,-73,63),(18,-4,6))
top=camera('Dessus')
top.data.type='ORTHO'
top.data.ortho_scale=83
top.location=(18,-4,80)
top.rotation_euler=(0,0,0)
# Cadrage de la façade Est. Le comparateur rééchantillonne ensuite en
# coordonnées PDF pour absorber le faible écart des échelles en Y et Z.
east=camera('Élévation Est · contrôle A2')
east.data.type='ORTHO'
east.data.ortho_scale=38
look(east,(xf+50,-3.8,10.5),(xf,-3.8,10.5))
photo=camera('Photo 9 · ajustée')
c=sol['camera']
R=np.array(c['R'])
T=np.array(c['t'])
basis=np.array([[0,0,1],[1,0,0],[0,1,0]])
mat=np.eye(4)
mat[:3,:3]=basis@R.T@np.diag([1,-1,-1])
mat[:3,3]=np.array([xf,y0,0])-basis@R.T@T
photo.matrix_world=Matrix(mat.tolist())
photo.data.sensor_fit='HORIZONTAL'
photo.data.lens=c['f']*36/4032
if 'camera_p10' in sol:
    photo10=camera('Photo 10 · calage de contrôle')
    c=sol['camera_p10']
    R=np.array(c['R'])
    T=np.array(c['t'])
    mat=np.eye(4)
    mat[:3,:3]=R.T@np.diag([1,-1,-1])
    mat[:3,3]=-R.T@T
    photo10.matrix_world=Matrix(mat.tolist())
    photo10.data.sensor_fit='HORIZONTAL'
    photo10.data.lens=c['f']*36/c['resolution'][0]
coupe_p25=camera('Vue intérieure · grand pignon')
coupe_p25.data.type='ORTHO'
coupe_p25.data.ortho_scale=26
centre_p25=xf+np.mean(next(v['x'] for v in planche['volumes'] if v['nom']=='Grand pignon intermédiaire'))
look(coupe_p25,(centre_p25+13,-39,33),(centre_p25,-6,5))
coupe_ateliers=camera('Vue intérieure · ateliers des cuves et du broyeur')
coupe_ateliers.data.type='ORTHO'
coupe_ateliers.data.ortho_scale=26
look(coupe_ateliers,(21,-34,41),(12.8,-7,11))
coupe_fosse=camera('Vue intérieure · fosse et passerelle amont')
coupe_fosse.data.type='ORTHO'
coupe_fosse.data.ortho_scale=28
look(coupe_fosse,(3,-13,49),(-2.1,-4,14.4))
vue_acces=camera('Corps haut · plateforme et escalier sud')
vue_acces.data.type='ORTHO'
vue_acces.data.ortho_scale=12.65
look(vue_acces,(-6,-13,28),(-3.1,-5.7,15.4))
vue_seuil=camera('Corps haut · coupe de l’entrée basse')
vue_seuil.data.type='ORTHO'
vue_seuil.data.ortho_scale=7.6
look(vue_seuil,(-8,-16,17.55),(-4.86,-5.62,14.29))
exterieur_17=interieurs.reperes[17]
exterieur_26=interieurs.reperes[26]
niveau_26=acces.niveau_platelage
vue_nord_x=xf+sum(porte_amont['x'])/2 if porte_amont else -3.1
vues_facades=[]
for nom,fichier,pos,cible,focale in (
    ('Auvent · élévation latérale sud','auvent-cote-sud.png',
        (44.45,-16.60,2.52),(44.45,-9.90,2.30),28),
    ('Auvent · entrée depuis l’est','auvent-face-est.png',
        (*exterieur_17['appareil'],base+1.50),(*exterieur_17['visee'],base+1.63),24),
    ('Corps haut · façade nord','corps-haut-nord.png',
        (vue_nord_x+.48,6.20,seuil_nord()+1.50),(vue_nord_x-1.42,-.52,seuil_nord()+2.85),24),
    ('Corps haut · petit pignon et passerelle sud','corps-haut-sud.png',
        (*exterieur_26['appareil'],niveau_26+1.56),(pc+.65,nu_sud,niveau_26+1.98),15.6),
):
    vue=camera(nom)
    vue.data.lens=focale
    look(vue,pos,cible)
    vues_facades.append((vue,fichier))
for page,sol_local in ((18,interieurs.bas_grand),(20,interieurs.cuves.niveau),
                       (22,interieurs.broyeur.niveau),(25,interieurs.haut_grand),
                       (27,interieurs.etroite.niveau),(28,interieurs.pente.niveau)):
    camera_reperee=camera(f'Photo {page} · repérage A2')
    source=interieurs.reperes[page]
    look(camera_reperee,(*source['appareil'],sol_local+1.55),(*source['visee'],sol_local+1.55))
    camera_reperee.data.lens=25
# Vérification topologique par solide, puis export glTF et fichier natif.
bad=[]
for ob in (ob for ob in sc.objects if ob.type=='MESH'):
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    aretes_ouvertes=sum(not edge.is_manifold for edge in bm.edges)
    volume_signe=bm.calc_volume(signed=True)
    if aretes_ouvertes or volume_signe<=1e-8:
        bad.append((ob.name,aretes_ouvertes,volume_signe))
    bm.free()
if bad:
    raise ValueError(f'Solides ouverts ou inversés : {bad}')
sc.camera=iso
sc.render.resolution_x=1200
sc.render.resolution_y=800
bpy.ops.wm.save_as_mainfile(filepath=str(sortie/'modele/Bocard.blend'))
bpy.ops.export_scene.gltf(filepath=str(sortie/'modele/Bocard.glb'),export_cameras=False,export_lights=False)
if 'BOCARD_SANS_RENDUS' not in os.environ:
    render(iso,'axonometrie.png',1200,800)
    render(top,'dessus.png',1200,800)
    render(photo,'perspective-p9.png',1008,756)
    render(east,'est.png',1140,720)
    if 'camera_p10' in sol:
        render(photo10,'perspective-p10.png',*sol['camera_p10']['resolution'])
    if porte_amont and 'y_nu' in porte_amont:
        x = xf + np.mean(porte_amont['x'])
        y = porte_amont['y_nu']
        z = (seuil_nord() + linteau_nord()) / 2
        detail = camera('Détail de rendu · porte amont')
        detail.data.type='ORTHO'
        detail.data.ortho_scale=6.5
        look(detail,(x+2,y+8,z+0.45),(x,y,z-0.1))
        render(detail,'detail-porte-p2.png',760,500)
    toit_p25.hide_render=True
    render(coupe_p25,'interieur-grand-pignon.png',1200,850)
    toit_p25.hide_render=False
    toits_amont.hide_render=True
    render(coupe_ateliers,'interieur-ateliers-amont.png',1200,850)
    render(coupe_fosse,'interieur-fosse.png',1200,850)
    sc.cycles.use_denoising=True
    render(vue_acces,'acces-sud.png',1100,800)
    coupe=[o for o in fosse_amont.objects if o.name.startswith(
        ('Terrain sud · raccord','Terrain sud · assise','Trémie sud · joue','Trémie sud · rive','Platelage sud · appui'))]
    for o in coupe:
        o.hide_render=True
    render(vue_seuil,'seuil-sud.png',1120,760)
    for o in coupe:
        o.hide_render=False
    toits_amont.hide_render=False
    sc.cycles.use_denoising=True
    for vue,fichier in vues_facades:
        render(vue,fichier,1000,750)
