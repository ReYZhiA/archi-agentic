"""Construit dans Sculta les éléments de structure du nouveau relevé."""
import argparse
import json
from itertools import pairwise
from math import atan2, degrees, dist, hypot
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from unicodedata import normalize

ROOT = Path(__file__).resolve().parents[1]
COULEURS = {
    "Bois": (.43, .32, .22),
    "Métal": (.28, .31, .33),
    "Béton": (.64, .62, .57),
    "Pierre": (.56, .53, .48),
    "Terrain": (.32, .33, .28),
}


def donnees():
    return json.loads((ROOT / "modele/releve-interieur.json").read_text())


def nombre(valeur):
    return f"{valeur:.8f}"


def triplet(point):
    return ",".join(map(nombre, point))


class Geometrie:
    def __init__(self):
        self.lignes = ['units("m")']
        self.noms = {}

    def solide(self, nom, expression, materiau):
        ascii_nom = normalize("NFKD", nom).encode("ascii", "ignore").decode()
        identifiant = re.sub(r"[^a-z0-9]+", "_", ascii_nom.lower()).strip("_")
        if identifiant in self.noms:
            raise ValueError(f"Nom de solide déjà utilisé : {nom}")
        self.noms[identifiant] = nom
        couleur = triplet(COULEURS[materiau])
        self.lignes.append(f'{identifiant} = {expression} | mat("{materiau}",color=({couleur}))')

    def boite(self, nom, debut, fin, materiau):
        dimensions = tuple(b - a for a, b in zip(debut, fin))
        if min(dimensions) <= 0:
            raise ValueError(f"Dimensions invalides pour {nom} : {dimensions}")
        centre_xy = tuple((a + b) / 2 for a, b in zip(debut[:2], fin[:2]))
        expression = f"box({triplet(dimensions)},z0=0) | move({triplet((*centre_xy, debut[2]))})"
        self.solide(nom, expression, materiau)

    def barre(self, nom, debut, fin, section, materiau="Bois"):
        dx, dy, dz = (b - a for a, b in zip(debut, fin))
        longueur = dist(debut, fin)
        inclinaison = degrees(atan2(hypot(dx, dy), dz))
        azimut = degrees(atan2(dy, dx))
        centre = tuple((a + b) / 2 for a, b in zip(debut, fin))
        expression = (
            f"box({triplet((*section, longueur))},z0={nombre(-longueur / 2)})"
            f" | rot(0,{nombre(inclinaison)},0) | rot(0,0,{nombre(azimut)})"
            f" | move({triplet(centre)})"
        )
        self.solide(nom, expression, materiau)

    def exporter(self, fichier, rendu=None, vue="iso"):
        with TemporaryDirectory(prefix="bocard-sculta-") as temporaire:
            source = Path(temporaire) / "structure.forma"
            source.write_text("\n".join(self.lignes) + "\n")
            commande = ["sculta", "eval", "--unit", "m", "--scene", "--strict", "--json",
                        "--out", str(fichier)]
            if rendu is not None:
                commande += ["--render", str(rendu), "--view", vue, "--size", "1024"]
            resultat = subprocess.run([*commande, str(source)], check=True, capture_output=True, text=True)
        controle = json.loads(resultat.stdout)
        if set(controle["parts"]) != set(self.noms):
            raise ValueError("Des solides manquent dans l’export Sculta.")
        for nom, solide in controle["parts"].items():
            if not (solide["watertight"] and solide["consistent_winding"] and solide["signed_volume"] > 0):
                raise ValueError(f"Solide non valide : {self.noms[nom]}")
        return controle["parts"]


def structure_pignon(construction, baies, dos_du_pignon, sol, profil, plan_en_metres, cotes,
                     entrait_mesure=None, sol_aval=None, coupure_sol=None):
    """Les axes des appuis viennent du plan A2 et le dessin des fermes de la p. 25."""
    g = Geometrie()
    x = dos_du_pignon - .15
    pied_traverse = sol_aval if sol_aval is not None else sol
    ya, yb = baies[0][0] - .12, baies[-1][1] + .12
    sous_poutre = sol + cotes["sous_ouvrage_bois"]
    g.boite("Pignon · traverse basse en bois, p. 25",
            (x - .10, ya, sous_poutre), (x + .10, yb, sous_poutre + .22), "Bois")
    for cote, y in (("gauche", ya + .08), ("droit", yb - .08)):
        g.barre(f"Pignon · montant {cote} de la traverse", (x, y, pied_traverse),
                (x, y, sous_poutre), (.20, .20))
        vers_centre = .75 if cote == "gauche" else -.75
        g.barre(f"Pignon · aisselier {cote} de la traverse", (x, y, sous_poutre - .65),
                (x, y + vers_centre, sous_poutre), (.12, .13))

    for i, (gauche, droite, bas, haut) in enumerate(baies, 1):
        nb_rangees = 7 if i in (1, 4) else 3
        profil_cadre = .065
        centre = dos_du_pignon + construction["epaisseur_pignon"] * .50
        nu_int, nu_ext = centre - .035, centre + .035
        nom = f"Pignon · baie {i}"
        for cote, debut, fin in (("gauche", gauche, gauche + profil_cadre),
                                ("droit", droite - profil_cadre, droite)):
            g.boite(f"{nom} · jambage {cote}", (nu_int, debut, bas),
                    (nu_ext, fin, haut), "Bois")
        for j in range(3):
            y = gauche + (droite - gauche) * (j + 1) / 4
            g.boite(f"{nom} · montant {j + 1}", (nu_int, y - .018, bas),
                    (nu_ext, y + .018, haut), "Bois")
        niveaux = [bas, *(bas + (haut - bas) * j / nb_rangees - .014
                          for j in range(1, nb_rangees)), haut - profil_cadre]
        for j, niveau in enumerate(niveaux):
            hauteur = profil_cadre if j in (0, len(niveaux) - 1) else .028
            g.boite(f"{nom} · traverse {j + 1}", (nu_int, gauche + profil_cadre, niveau),
                    (nu_ext, droite - profil_cadre, niveau + hauteur), "Bois")

    (yg, zg), (yc, zc), (yd, zd) = profil
    pente_g = (zc - zg) / (yc - yg)
    pente_d = (zd - zc) / (yd - yc)
    epaisseur_toit = construction["epaisseur_couverture"]
    for i, (abscisse, ordonnees) in enumerate(construction["axes_appuis_a2"], 1):
        xa = plan_en_metres(abscisse, 0)[0]
        niveau_sol = sol_aval if coupure_sol is not None and xa >= coupure_sol else sol
        axes_y = sorted(plan_en_metres(abscisse, y)[1] for y in ordonnees)
        for j, y in enumerate(axes_y, 1):
            g.boite(f"Charpente · dés d’appui {i}.{j}", (xa - .16, y - .16, niveau_sol),
                    (xa + .16, y + .16, niveau_sol + .20), "Pierre")
        if len(axes_y) == 1:
            y = axes_y[0]
            z = zc + (pente_g if y < yc else pente_d) * (y - yc)
            niveau = z - epaisseur_toit - .11 * abs(pente_g if y < yc else pente_d)
            g.barre(f"Charpente · poteau isolé {i}", (xa, y, niveau_sol + .20),
                    (xa, y, niveau), (.22, .22))
            continue
        ymin, ymax = axes_y
        z_entrait = min(zg + pente_g * (ymin - yg), zc + pente_d * (ymax - yc)) - .27
        if i == 2 and entrait_mesure is not None:
            z_entrait = entrait_mesure
        g.barre(f"Charpente · entrait {i}", (xa, ymin, z_entrait), (xa, ymax, z_entrait), (.26, .24))
        g.barre(f"Charpente · poinçon {i}", (xa, yc, z_entrait), (xa, yc, zc - .25), (.21, .22))
        for j, (y, rive, hauteur, pente) in enumerate(
            ((ymin, yg, zg, pente_g), (ymax, yd, zd, pente_d)), 1
        ):
            g.barre(f"Charpente · poteau {i}.{j}", (xa, y, niveau_sol + .2),
                    (xa, y, z_entrait - .12), (.22, .23))
            # L'about entre dans le mur sans traverser le parement extérieur.
            retrait = .18 if rive == yg else -.18
            g.barre(f"Charpente · arbalétrier {i}.{j}", (xa, rive + retrait, hauteur + pente * retrait - .23),
                    (xa, yc, zc - .23), (.20, .22))
            milieu = (y + yc) / 2
            g.barre(f"Charpente · contrefiche {i}.{j}", (xa, yc, z_entrait + .12),
                    (xa, milieu, hauteur + pente * (milieu - rive) - .23), (.16, .15))
            g.barre(f"Charpente · jambe de force {i}.{j}", (xa, y, z_entrait - 1.35),
                    (xa, y + (yc - y) * .28, z_entrait - .12), (.15, .16))

    x0 = plan_en_metres(construction["axes_appuis_a2"][0][0], 0)[0]
    for j, ((a, b), pente) in enumerate(zip(pairwise(profil), (pente_g, pente_d)), 1):
        for k in range(1, 5):
            y, z = (val_a + (val_b - val_a) * k / 5 for val_a, val_b in zip(a, b))
            niveau = z - epaisseur_toit - .085 - .09 * abs(pente)
            g.barre(f"Charpente · panne {j}.{k}", (x0, y, niveau),
                    (dos_du_pignon, y, niveau), (.17, .18))
    niveau = zc - epaisseur_toit - .095 - .115 * max(abs(pente_g), abs(pente_d))
    g.barre("Charpente · panne faîtière", (x0, yc, niveau),
            (dos_du_pignon, yc, niveau), (.19, .23))
    return g


def structure_auvent(construction, plan_en_metres, sol, rive, x_poutre, y_poutre):
    g = Geometrie()
    for i, (u0, v0, u1, v1) in enumerate(construction["socles_auvent_a2"], 1):
        x0, y1 = plan_en_metres(u0, v0)
        x1, y0 = plan_en_metres(u1, v1)
        centre = (x0 + x1) / 2
        g.solide(f"Auvent · socle de béton {i}", (
            f"loft([({nombre(sol)},[({nombre(x0)},{nombre(y0)}),({nombre(x1)},{nombre(y0)}),"
            f"({nombre(x1)},{nombre(y1)}),({nombre(x0)},{nombre(y1)})]),"
            f"({nombre(sol + construction['hauteur_socle_auvent'])},"
            f"[({nombre(centre - .085)},{nombre(y0 + .045)}),"
            f"({nombre(centre + .085)},{nombre(y0 + .045)}),"
            f"({nombre(centre + .085)},{nombre(y1 - .045)}),"
            f"({nombre(centre - .085)},{nombre(y1 - .045)})])])"
        ), "Béton")
    ymin, ymax = y_poutre
    for i, (y, direction) in enumerate(((ymin, 1), (ymax, -1)), 1):
        g.barre(f"Auvent · jambe de force {i}", (x_poutre, y, rive - .83),
                (x_poutre, y + direction * .88, rive - .18), (.13, .16))
    z = rive - .10
    yc = (ymin + ymax) / 2
    g.boite("Auvent · éclisse de la poutre de rive", (x_poutre + .15, yc - .40, z - .07),
            (x_poutre + .17, yc + .40, z + .07), "Métal")
    return g


def ossature_auvent(raccord, rive, poteaux, sol, tete_muret, hauteur_exterieure,
                    traverse, plancher, profil, profondeur):
    g = Geometrie()
    a, b = raccord + .13, rive
    bord_sud = poteaux[0][0]
    pied = tete_muret - hauteur_exterieure
    ressaut = sol + .14
    g.boite("Auvent · soubassement du muret sud", (a,bord_sud-.12,pied),
            (b,bord_sud+.38,ressaut-.12), "Pierre")
    g.boite("Auvent · tablette basse du muret sud", (a,bord_sud-.19,ressaut-.12),
            (b,bord_sud+.42,ressaut), "Béton")
    g.boite("Auvent · muret latéral sud", (a,bord_sud+.01,ressaut),
            (b,bord_sud+.31,tete_muret), "Béton")
    nord = poteaux[1][1]
    g.boite("Auvent · retour latéral nord", (a,nord-.30,sol),
            (b,nord-.03,plancher), "Pierre")

    ya, yb = poteaux[0][0]+.10, poteaux[1][1]-.10
    x = raccord-.14
    tirant = traverse-.13
    g.boite("Auvent · sablière basse au fond", (x-.10,ya,plancher),
            (x+.10,yb,plancher+.14), "Bois")
    g.barre("Auvent · traverse du fond", (x,ya,tirant),(x,yb,tirant),(.19,.20))
    montants = [ya+.08+(yb-ya-.16)*i/4 for i in range(5)]
    for i, y in enumerate(montants,1):
        haut = hauteur_profil(profil,y)-.25
        g.barre(f"Auvent · montant du fond {i}", (x,y,plancher+.12),(x,y,haut),(.15,.16))
    for i, y in enumerate((montants[0],montants[-1]),1):
        ecart=.65 if i==1 else -.65
        g.barre(f"Auvent · aisselier du fond {i}",(x,y,tirant-.63),(x,y+ecart,tirant),(.13,.12))
    for i,fraction in enumerate((.33,.68),1):
        xx=raccord-profondeur*fraction
        g.barre(f"Petit pignon · entrait visible {i}",(xx,ya,tirant),(xx,yb,tirant),(.19,.20))
        centre=profil[1][0]
        g.barre(f"Petit pignon · poinçon visible {i}",(xx,centre,tirant),(xx,centre,profil[1][1]-.24),(.15,.16))
        for j,y in enumerate((ya,yb),1):
            g.barre(f"Petit pignon · arbalétrier visible {i}.{j}",(xx,y,hauteur_profil(profil,y)-.23),
                    (xx,centre,profil[1][1]-.23),(.16,.18))
    return g


def hauteur_profil(profil, y):
    (ya,za),(yc,zc),(yb,zb)=profil
    if y <= yc:
        return za+(zc-za)*(y-ya)/(yc-ya)
    return zc+(zb-zc)*(y-yc)/(yb-yc)


def ossature_nord(gauche, droite, nu, bas, haut, porte_g, porte_d, seuil, linteau):
    g = Geometrie()
    y = nu-.115
    g.boite("Corps haut · seuil nord", (porte_g,nu-.77,seuil-.15),
            (porte_d,nu+.46,seuil), "Pierre")
    g.boite("Corps haut · linteau maçonné nord", (porte_g-.16,nu-.50,linteau),
            (porte_d+.16,nu+.026,bas), "Pierre")
    g.barre("Corps haut · traverse de l’étage ouvert nord",(gauche,y,haut-.06),
            (droite,y,haut-.06),(.16,.16))
    g.barre("Corps haut · sablière du mur nord",(gauche,y,bas+.055),
            (droite,y,bas+.055),(.11,.18))
    axes = [gauche+.10+(droite-gauche-.20)*i/8 for i in range(9)]
    for i,x in enumerate(axes,1):
        g.barre(f"Corps haut · montant de l’étage nord {i}",(x,y,bas+.07),(x,y,haut),(.17,.18))
    for i,(l,r) in enumerate(((axes[1],axes[2]),(axes[4],axes[5]),(axes[6],axes[7])),1):
        g.barre(f"Corps haut · décharge du mur nord {i}",(l,y-.04,bas+.16),
                (r,y-.04,haut-.10),(.125,.115))
    for i,(l,r) in enumerate(((axes[0],axes[1]),(axes[-3],axes[-2])),1):
        for j in range(6):
            x=l+.10+(r-l-.20)*(j+.5)/6
            g.boite(f"Corps haut · planche basse nord {i}.{j+1}",(x-.058,nu-.024,bas+.09),
                    (x+.058,nu+.014,bas+.67), "Bois")
    return g


def ossature_sud(ailes, nu, z_rive, epaisseur):
    """Les poteaux verticaux portent la rive depuis la tête de la maçonnerie."""
    g=Geometrie()
    sous_face = z_rive-epaisseur
    bas_poutre = sous_face-.17
    pied = z_rive-1.42
    for i,(a,b) in enumerate(ailes,1):
        g.boite(f"Corps haut · poutre de rive basse sud {i}", (a,nu,bas_poutre),
                (b,nu+.18,sous_face),"Bois")
        for j,x in enumerate((a+.105,b-.105),1):
            g.boite(f"Corps haut · poteau vertical sous la rive sud {i}.{j}",(x-.085,nu,pied),
                    (x+.085,nu+.18,bas_poutre),"Bois")
        for j in range(1,5):
            x=a+(b-a)*j/5
            g.boite(f"Corps haut · montant sous couverture basse {i}.{j}",
                    (x-.045,nu+.06,pied),(x+.045,nu+.16,bas_poutre),"Bois")
        g.boite(f"Corps haut · traverse sud {i}",(a+.19,nu+.08,pied+.27),
                (b-.19,nu+.16,pied+.35),"Bois")
    return g


def escaliers(releve):
    """Deux géométries dans des repères locaux, avec leur palier bas à zéro."""
    g = Geometrie()
    for page, x in (("21", 0), ("24", 3.0)):
        cote = releve["pages"][page]["cotes"]
        hypothese = releve["modelisation"]["escaliers_locaux"][page]
        largeur = cote["largeur_libre"]
        levee = cote.get("montee_au_palier", cote.get("montee_de_la_premiere_volee"))
        nombre_marches = hypothese["contremarches"]
        giron = hypothese["giron"]
        longueur = nombre_marches * giron
        linteau = cote["linteau_depuis_palier_bas"]
        nom = f"p. {page}"
        for i in range(nombre_marches):
            haut = (i + 1) * levee / nombre_marches
            y = i * giron
            betonne = page == "24" or i == 0
            g.boite(f"{nom} · marche {i + 1}", (x, y, 0 if betonne else haut - .055),
                    (x + largeur, y + giron, haut), "Béton" if betonne else "Métal")
        if page == "21":
            for j, offset in enumerate((.05, largeur - .05), 1):
                g.barre(f"{nom} · limon {j}", (x + offset, .05, .02),
                        (x + offset, longueur, levee - .10), (.12, .08), "Métal")
        for sens, gauche, droite in (("gauche", x - .26, x), ("droit", x + largeur, x + largeur + .26)):
            g.boite(f"{nom} · jambage {sens}", (gauche, 0, 0),
                    (droite, longueur + .32, linteau + .24), "Pierre")
        g.boite(f"{nom} · linteau", (x, 0, linteau),
                (x + largeur, .25, linteau + .24), "Pierre")
        g.boite(f"{nom} · palier haut", (x, longueur, levee - .19),
                (x + largeur, longueur + .48, levee), "Béton")
        if page == "24":
            approche = cote["portee_le_long_de_la_circulation"]
            g.boite(f"{nom} · plancher de la circulation", (x, -approche, -.16),
                    (x + largeur, 0, 0), "Béton")
            for z in (.52, .98):
                g.barre(f"{nom} · lisse du garde-corps {z:.2f}", (x + .025, -approche, z),
                        (x + .025, -.04, z), (.045, .045), "Métal")
            for i, y in enumerate((-approche + .04, -approche / 2, -.06), 1):
                g.barre(f"{nom} · montant du garde-corps {i}", (x + .025, y, 0),
                        (x + .025, y, .98), (.045, .045), "Métal")
    return g


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Exporter les détails d’escalier en repères locaux.")
    parser.add_argument("--out", type=Path, default=ROOT / "modele/Bocard-escaliers.glb")
    parser.add_argument("--rendu", type=Path)
    args = parser.parse_args()
    pieces = escaliers(donnees())
    pieces.exporter(args.out, args.rendu)
    print(f"{len(pieces.noms)} solides fermés · {args.out}")
