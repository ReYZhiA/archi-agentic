"""Raccord des vues 18 à 29 au plan A2. Unités du modèle : mètres."""
from dataclasses import dataclass
from itertools import pairwise
import json
from math import hypot

from interieur import Geometrie, ROOT, nombre, triplet


CORPS = "Corps haut amont"
APPENTIS = "Appentis supérieur"
ANNEXE = "Annexe sud du broyeur"
BROYEUR = "Atelier amont"
CUVES = "Atelier médian"
GRAND = "Grand pignon intermédiaire"


@dataclass(frozen=True)
class Salle:
    x: tuple
    y: tuple
    niveau: float


@dataclass(frozen=True)
class PassageSud:
    jambages: tuple
    niveau_bas: float
    niveau_platelage: float
    epaisseur_platelage: float
    triangle: tuple
    haut_escalier: tuple
    bas_escalier: tuple
    marches: int
    largeur_volee: float


def preparer(plan, origine_x, uv, releve):
    """Les pointages donnent les correspondances; les traits A2 fixent les nus."""
    brut = json.loads((ROOT / "modele/pointages-interieurs.json").read_text())
    if brut["plan"]["largeur_px"] != 1300 or brut["photos"] != releve["source"]:
        raise ValueError("Le repère transmis ne correspond pas à la planche A2.")
    reperes = {
        vue["page"]: {cle: uv(*vue[cle]) for cle in ("appareil", "visee", "repere", "repere2") if cle in vue}
        for vue in brut["reperes"]
    }
    x = lambda u: uv(u, 341)[0]
    y = lambda v: uv(1190, v)[1]
    cotes = {int(p): vue.get("cotes", {}) for p, vue in releve["pages"].items()}
    aile = {v["nom"]: v for v in plan["volumes"]}
    bas_broyeur = aile[BROYEUR]["sol_xz"][0][1]
    bas_cuves = bas_broyeur - cotes[21]["montee_au_palier"]
    galerie = bas_broyeur + cotes[22]["hauteur_au_droit_de_la_poutre_en_haut_de_l_image"]
    est_broyeur = x(590.2)
    broyeur = Salle((est_broyeur - cotes[22]["portee_transversale"], est_broyeur),
                    (y(542), y(344)), bas_broyeur)
    annexe = Salle((x(435), broyeur.x[0] + .10), (y(542), y(435)), bas_broyeur)
    cuves = Salle((x(598.44), x(719.4)), (y(545.10), y(333.79)), bas_cuves)

    centre = y(383.705)
    demi = cotes[27]["largeur_libre"] / 2
    sous_faitage = aile[CORPS]["profil"][1][1] - .10
    niveau_etroite = sous_faitage - cotes[27]["sous_faitage_depuis_niveau_bas"]
    etroite = Salle((x(183.5), x(362.81)), (centre-demi, centre+demi), niveau_etroite)
    chambre_ouest = x(370.54)
    pente = Salle((chambre_ouest, chambre_ouest+cotes[29]["portee_indiquee_sur_la_fosse"]),
                  (y(413.50), y(353.92)), niveau_etroite)
    # Le pied prend le niveau du profil au droit du mur aval. Le dénivelé reste interprété.
    xz_appentis = aile[APPENTIS]["sol_xz"]
    aval = pente.x[1] - origine_x
    x_a, z_a = xz_appentis[0]
    x_b, z_b = xz_appentis[1]
    pied_pente = z_a + (z_b-z_a) * (aval-x_a)/(x_b-x_a)

    sous_faitage_grand = aile[GRAND]["profil"][1][1] - .10
    bas_grand = sous_faitage_grand - cotes[18]["sous_faitage_depuis_sol_avant"]
    haut_grand = aile[GRAND]["sol_xz"][1][1]
    coupure_grand = x(835)
    mur_fond = reperes[18]["repere"][0]
    niche = Salle((mur_fond, x(727)), (y(504), y(409)),
                  bas_cuves - .16 - cotes[18]["mur_du_fond_depuis_son_pied"])
    escalier_21 = (x(598.441), x(573.360), y(360.495))
    escalier_24 = (x(469.52), y(428.975))
    ouest_escalier_24 = x(448.48)
    mesures = cotes[26]
    hypotheses = releve["modelisation"]["passage_sud_p26"]
    jambages = (x(330.306), x(351.973))
    # Le nu construit découle de la largeur libre p. 27 et de la paroi sud.
    nu = etroite.y[0]-.68
    cote_amont = jambages[0]
    pointe_aval = origine_x+aile[CORPS]["x"][1]
    niveau_bas = niveau_etroite - hypotheses["abaissement_du_seuil_depuis_la_banquette"]
    niveau_platelage = (aile[CORPS]["profil"][0][1] - mesures["denivele_entre_rives"]
                        - mesures["rive_basse_depuis_passerelle"])
    # La limite basse de longueur est l'extrémité du toit droit (photo 26).
    triangle = ((cote_amont,nu-mesures["portee_indiquee_sur_passerelle"]),
                (cote_amont,nu), (pointe_aval,nu))
    largeur = hypotheses["largeur_volee"]
    axe_escalier = nu-largeur/2
    marches, giron = hypotheses["nombre_de_marches"], hypotheses["giron"]
    # Dernier giron sous le bois, puis palier dans la largeur de la porte.
    pied = cote_amont+giron
    passage_sud = PassageSud(
        jambages, niveau_bas, niveau_platelage, hypotheses["epaisseur_du_platelage"], triangle,
        (pied-marches*giron,axe_escalier,niveau_platelage),
        (pied,axe_escalier,niveau_bas), marches, largeur)
    return Implantation(reperes, aile, cotes, broyeur, annexe, cuves, galerie,
                              etroite, pente, pied_pente, bas_grand, haut_grand,
                              coupure_grand, niche, escalier_21, escalier_24, ouest_escalier_24, passage_sud)


@dataclass(frozen=True)
class Implantation:
    reperes: dict
    aile: dict
    cotes: dict
    broyeur: Salle
    annexe: Salle
    cuves: Salle
    galerie: float
    etroite: Salle
    pente: Salle
    pied_pente: float
    bas_grand: float
    haut_grand: float
    coupure_grand: float
    niche: Salle
    escalier_21: tuple
    escalier_24: tuple
    ouest_escalier_24: float
    passage_sud: PassageSud




def dalle(g, nom, salle, epaisseur=.16):
    xa, xb = salle.x
    ya, yb = salle.y
    g.boite(nom, (xa, ya, salle.niveau-epaisseur), (xb, yb, salle.niveau), "Béton")


def escalier(g, nom, depart, arrivee, largeur, marches, massif=False):
    """Deux coordonnées sur l'axe du passage, y compris les niveaux finis."""
    dx, dy = (b-a for a, b in zip(depart[:2], arrivee[:2]))
    run = hypot(dx, dy)
    if run <= 0 or arrivee[2] <= depart[2]:
        raise ValueError(f"Géométrie de volée invalide : {nom}")
    nx, ny = -dy/run, dx/run
    giron = run / marches
    levee = (arrivee[2]-depart[2])/marches
    for i in range(marches):
        fraction = (i+.5)/marches
        xc, yc = depart[0]+fraction*dx, depart[1]+fraction*dy
        z = depart[2]+(i+1)*levee
        epaisseur = z-depart[2]+.06 if massif or i==0 else .052
        g.barre(f"{nom} · marche {i+1}", (xc-nx*largeur/2,yc-ny*largeur/2,z-epaisseur/2),
                (xc+nx*largeur/2,yc+ny*largeur/2,z-epaisseur/2),
                (epaisseur,giron), "Béton" if massif or i==0 else "Métal")
    if massif:
        return
    for sens, cote in ((-1,"gauche"),(1,"droit")):
        ecart = sens * (largeur/2-.055)
        axe = [(p[0]+nx*ecart,p[1]+ny*ecart,p[2]-.10) for p in (depart,arrivee)]
        g.barre(f"{nom} · limon {cote}", *axe, (.16,.075), "Métal")


def garde_corps(g, nom, depart, fin):
    for i,h in enumerate((.52,1.02),1):
        g.barre(f"{nom} · lisse {i}", (*depart[:2],depart[2]+h),
                (*fin[:2],fin[2]+h), (.043,.043), "Métal")
    for i,t in enumerate((0,.5,1),1):
        x,y,z = tuple(a+(b-a)*t for a,b in zip(depart,fin))
        g.barre(f"{nom} · montant {i}", (x,y,z), (x,y,z+1.02), (.048,.048), "Métal")


def cylindre(g, nom, rayon, longueur, centre, axe="z"):
    rotation = {"x": (0,90,0), "y": (90,0,0), "z": (0,0,0)}[axe]
    expression = (
        f"cyl({nombre(rayon)},{nombre(longueur)},segs=32)"
        f" | rot({triplet(rotation)}) | move({triplet(centre)})"
    )
    g.solide(nom, expression, "Métal")


def equipements(m):
    """Encombrements lisibles des machines visibles, estimés sur les photos."""
    g = Geometrie()
    z = m.cuves.niveau
    x, y = m.reperes[20]["appareil"]
    cylindre(g, "Cuve principale · p. 20", .92, 1.59, (x+2.10,y-2.6,z+1.075))
    cylindre(g, "Cuve principale · couronne", .96, .08, (x+2.10,y-2.6,z+1.88))
    cylindre(g, "Cuve principale · agitateur", .11, .65, (x+2.10,y-2.6,z+2.16))
    for j in range(3):
        yc = -4.4-2.05*j
        g.boite(f"Cellule de traitement {j+1} · socle", (m.cuves.x[0]+.12,yc-.68,z),
                (m.cuves.x[0]+1.66,yc+.68,z+.35), "Béton")
        g.boite(f"Cellule de traitement {j+1} · corps", (m.cuves.x[0]+.21,yc-.61,z+.35),
                (m.cuves.x[0]+1.54,yc+.61,z+1.79), "Métal")
        cylindre(g, f"Cellule de traitement {j+1} · commande", .125,.35,
                 (m.cuves.x[0]+.85,yc,z+1.96))

    z = m.broyeur.niveau
    x = m.broyeur.x[1] - 2.45
    y = -9.0
    g.boite("Broyeur · socle", (x-1.11,y-1.92,z), (x+1.11,y+1.92,z+.73), "Béton")
    cylindre(g,"Broyeur · tambour", .91,3.10,(x,y,z+1.64),"y")
    for cote, pos in (("amont",y+1.50),("aval",y-1.50)):
        cylindre(g,f"Broyeur · flasque {cote}", 1.01,.15,(x,pos,z+1.64),"y")
    xs = m.broyeur.x[1] - .86
    g.boite("Vis de transport · châssis", (xs-.38,y-2.65,z+.48),
            (xs+.38,y+2.65,z+.79), "Métal")
    cylindre(g,"Vis de transport · arbre",.105,5.05,(xs,y,z+.98),"y")
    for i in range(11):
        cylindre(g,f"Vis de transport · spire simplifiée {i+1}",.33,.06,
                 (xs,y-2.35+i*.47,z+.98),"y")

    z = m.bas_grand
    x = m.reperes[18]["appareil"][0] - 1.02
    c = m.cotes[18]
    gauche = c["socle_gauche"]
    droit = c["socle_droit"]
    g.boite("Socle gauche · p. 18", (x-1.15,-12.1,z), (x+.70,-9.6,z+gauche), "Béton")
    cylindre(g,"Roue du grand atelier",1.24,.39,(x-.26,-10.9,z+gauche+1.21),"x")
    cylindre(g,"Roue du grand atelier · moyeu",.29,.74,(x-.26,-10.9,z+gauche+1.21),"x")
    g.boite("Socle droit · p. 18", (x-1.15,-4.95,z), (x+.9,-2.80,z+droit), "Béton")
    for i in range(2):
        yc=-4.38+1.10*i
        support=x-2.05-i*.28
        for j, xx in enumerate((support-1.67,support+1.15),1):
            g.boite(f"Table de concentration {i+1} · appui {j}", (xx-.1,yc-.43,m.haut_grand),
                    (xx+.1,yc+.43,z+droit+.39), "Bois")
        g.barre(f"Table de concentration {i+1} · plateau",
                (support-1.73,yc,z+droit+.47),(support+1.21,yc,z+droit+.47),
                (.14,.96),"Bois")
    return g


def ouvrages(m, uv):
    g = Geometrie()
    plancher_annexe = Salle((m.annexe.x[0],m.broyeur.x[0]),m.annexe.y,m.annexe.niveau)
    for nom,salle in (("Broyeur · plancher bas",m.broyeur), ("Broyeur · plancher de l’annexe",plancher_annexe),
                      ("Cuves · plancher",m.cuves), ("Grand pignon · dalle du renfoncement",m.niche)):
        dalle(g,nom,salle)

    bas,haut,y = m.escalier_21
    z = m.cuves.niveau
    c = m.cotes[21]
    escalier(g,"Passage des cuves · p. 21",(bas,y,z),(haut,y,z+c["montee_au_palier"]),
             c["largeur_libre"],8)

    x,y = m.escalier_24
    z = m.galerie
    c = m.cotes[24]
    largeur = c["largeur_libre"]
    xa = x+c["portee_le_long_de_la_circulation"]
    dalle(g,"Passerelle vers le passage amont · p. 24",Salle((x,xa),(y-largeur/2,y+largeur/2),z))
    garde_corps(g,"Garde-corps de la passerelle p. 24",(x+.08,y-largeur/2,z),(xa-.05,y-largeur/2,z))
    escalier(g,"Première volée · p. 24",(x,y,z),(m.ouest_escalier_24,y,z+c["montee_de_la_premiere_volee"]),
             largeur,8,True)
    dalle(g,"Palier haut · p. 24",Salle((m.ouest_escalier_24-.48,m.ouest_escalier_24),
                                          (y-largeur/2,y+largeur/2),z+c["montee_de_la_premiere_volee"]))

    # Le grand escalier suit le tracé du profil et les marches sur le plan, u525–575.
    py = uv(0,409.8)[1]
    x_l = uv(525,0)[0]
    x_h = uv(575,0)[0]
    depart=(x_h,py,m.broyeur.niveau)
    arrivee=(x_l,py,z)
    escalier(g,"Escalier métallique du broyeur · p. 22",depart,arrivee,1.05,16)
    for i, ecart in enumerate((-.52,.52),1):
        garde_corps(g,f"Rampe de l’escalier du broyeur {i}",
                    (depart[0],py+ecart,depart[2]),(arrivee[0],py+ecart,arrivee[2]))
    dalle(g,"Broyeur · circulation haute",Salle((xa-.18,x_l+.03),(y-.38,py+.55),z))
    garde_corps(g,"Garde-corps du palier du broyeur",(xa-.08,y-.38,z),(x_l+.02,y-.38,z))

    # La poutre suit les points A/B de la p. 20, centrée sur la portée mesurée de 14 m.
    a,b = (m.reperes[20][cle] for cle in ("repere","repere2"))
    largeur = m.cotes[20]["longueur_annotee_le_long_de_la_poutre"]
    xc,yc = (a[0]+b[0])/2,(a[1]+b[1])/2
    axe = m.cuves.niveau+m.cotes[20]["sous_poutre_depuis_sol_avant"]
    g.boite("Cuves · poutre longitudinale de 14 m", (xc-.115,yc-largeur/2,axe),
            (xc+.115,yc+largeur/2,axe+.27), "Bois")
    haut = m.cuves.niveau+m.cotes[20]["sous_element_haut_depuis_sol_avant"]
    origine=uv(1190,0)[0]
    bout_solive=abscisse_sous_toit(m.aile[CUVES],origine,axe+.032)
    for i,yb in enumerate((-11.8,-9.6,-7.4,-5.2,-3.0,-.8),1):
        g.boite(f"Cuves · solive transverse {i}", (m.cuves.x[0]-.06,yb-.085,axe-.14),
                (bout_solive,yb+.085,axe+.012),"Bois")
        g.barre(f"Cuves · chevron {i}", (m.cuves.x[0],yb,haut+.29),
                (bout_solive-.26,yb,axe+.015),(.12,.13))
    g.boite("Cuves · poutre haute repère p. 20", (m.cuves.x[0]+.16,-11.8,haut),
            (m.cuves.x[0]+.39,.12,haut+.16),"Bois")

    z = m.broyeur.niveau + m.cotes[22]["hauteur_sous_plafond_du_volume_haut"]
    yc1,yc2=m.broyeur.y
    limite=abscisse_sous_toit(m.aile[BROYEUR],origine,z+.18)
    for i,yy in enumerate((-11.8,-9.6,-7.4,-5.2,-3.0,-.8),1):
        g.barre(f"Broyeur · traverse sous plafond {i}",(m.broyeur.x[0],yy,z+.055),
                (limite,yy,z+.055),(.11,.13))
    for i,xx in enumerate((8.15,9.42,10.69,limite-.08),1):
        g.barre(f"Broyeur · lisse du plafond {i}",(xx,yc1,z+.11),(xx,yc2,z+.11),(.10,.09))
    na,nb=m.niche.x
    nl,nr=m.niche.y
    z=m.niche.niveau
    plafond=m.cuves.niveau-.16
    g.boite("Grand pignon · mur de fond p. 18",(na-.42,nl-.32,z-.16),(na,nr+.32,plafond),"Pierre")
    for nom,ya,yb in (("sud",nl-.32,nl),("nord",nr,nr+.32)):
        g.boite(f"Grand pignon · mur du renfoncement {nom}",(na,ya,z-.16),
                (nb,yb,plafond),"Pierre")
    px,py=m.reperes[18]["repere2"]
    g.boite("Grand pignon · pilier p. 18 repère B",(px-.41,py-.38,m.haut_grand),
            (px+.41,py+.38,plafond),"Pierre")
    relief=m.cotes[19]["largeur_face_du_relief"]
    px,py=m.reperes[19]["repere"]
    g.boite("Grand pignon · relief maçonné p. 19",(px-relief/2,nl,z),
            (px+relief/2,min(py+.13,nl+.55),plafond),"Pierre")
    axe=-7.55
    escalier(g,"Gradin du grand atelier · p. 18",
             (m.coupure_grand+1.02,axe,m.bas_grand),(m.coupure_grand,axe,m.haut_grand),
             1.48,5,True)
    return g


def abscisse_sous_toit(volume, origine, altitude):
    """Intersection avec le dessous de l’appentis, à 10 cm du dessus."""
    (xg,zg),(xd,zd)=volume["profil"]
    return origine+xg+(xd-xg)*(altitude+.10-zg)/(zd-zg)


def profil_xz(g, nom, profil, ymin, ymax, mat):
    contour=",".join(f"({nombre(x)},{nombre(z)})" for x,z in profil)
    g.solide(nom,f"extrude2d([{contour}],{nombre(-ymax)},{nombre(-ymin)}) | rot(90,0,0)",mat)


def terrain_a2(volume, debut, fin, origine):
    points = [(x+origine,z) for x,z in volume["sol_xz"]]
    def niveau(x):
        for (xa,za),(xb,zb) in pairwise(points):
            if xa <= x <= xb:
                return za+(zb-za)*(x-xa)/(xb-xa)
        raise ValueError(f"Abscisse hors du profil A2 : {x}")
    return [(debut,niveau(debut)),*((x,z) for x,z in points if debut<x<fin),(fin,niveau(fin))]


def acces_sud(g, passage, banquette, repere, sol_canal):
    a,b,pointe = passage.triangle
    niveau = passage.niveau_platelage
    sous_face = niveau-passage.epaisseur_platelage
    # Les planches sont recoupées sur les deux bords convergents du triangle.
    def bords(t):
        x = a[0]+(pointe[0]-a[0])*t
        return (x,a[1]+(pointe[1]-a[1])*t), (x,b[1]+(pointe[1]-b[1])*t)

    nombre_planches = round((pointe[0]-a[0])/.19)
    demi_joint = .0015/(pointe[0]-a[0])
    for i in range(nombre_planches):
        debut = i/nombre_planches+(demi_joint if i else 0)
        fin = (i+1)/nombre_planches
        gauche_sud,gauche_nord = bords(debut)
        if i+1 == nombre_planches:
            contour = (gauche_sud,pointe,gauche_nord)
        else:
            droite_sud,droite_nord = bords(fin-demi_joint)
            contour = (gauche_sud,droite_sud,droite_nord,gauche_nord)
        polygone = ",".join(f"({nombre(x)},{nombre(y)})" for x,y in contour)
        g.solide(f"Plateforme triangulaire p. 26 · planche {i+1:02}",
                 f"extrude2d([{polygone}],{nombre(sous_face)},{nombre(niveau)})", "Bois")

    # Le garde-corps suit les deux côtés du vide. La diagonale reste libre
    # pour le passage entre le bois et le terrain, de plain-pied.
    bas,haut = passage.bas_escalier,passage.haut_escalier
    largeur = passage.largeur_volee
    nu = b[1]
    rive = nu-largeur
    xg,xd = passage.jambages
    fond = bas[2]-.16
    garde_corps(g,"Trémie sud · retour sur bois",(xg+.072,nu-.085,niveau),
                (xg+.072,a[1]+.09,niveau))
    garde_corps(g,"Trémie sud · rive du terrain",(haut[0]+.14,rive-.10,niveau),
                (xg-.05,rive-.10,niveau))
    # Deux longrines entre le chevêtre et l’appui aval.
    appui = xd+.18
    for i,y in enumerate((nu-.07,rive+.07),1):
        g.boite(f"Platelage sud · longrine {i}",(xg+.14,y-.062,sous_face-.19),
                (appui,y+.062,sous_face),"Bois")
    g.boite("Platelage sud · chevêtre",(xg,rive-.14,sous_face-.19),
            (xg+.14,nu,sous_face),"Bois")
    g.boite("Platelage sud · appui du chevêtre",(xg,rive-.14,fond),
            (appui,rive,sous_face-.19),"Pierre")
    g.boite("Trémie sud · joue extérieure",(haut[0],rive-.22,fond),
            (xg,rive,niveau),"Pierre")
    g.boite("Trémie sud · appui aval",(xd,rive,fond),(appui,nu,sous_face-.19),"Pierre")
    # Terrain local. La diagonale au contact du bois est commune aux deux contours.
    def prisme(nom,contour,z0,z1):
        points = ",".join(f"({nombre(x)},{nombre(y)})" for x,y in contour)
        g.solide(nom,f"extrude2d([{points}],{nombre(z0)},{nombre(z1)})","Terrain")
    bord = a[1]-1.22
    prisme("Terrain sud · raccord au bois",
           [(haut[0],bord),(pointe[0],bord),pointe,a,(xg,rive-.22),(haut[0],rive-.22)],
           fond,niveau)
    prisme("Terrain sud · assise du platelage",
           [(xg,a[1]),pointe,(appui,nu),(appui,rive-.14),(xg,rive-.14)],fond,sous_face)
    profil_xz(g,"Terrain sud · arrivée amont",
              [(haut[0]-2.65,fond),(haut[0],fond),(haut[0],niveau),
               (haut[0]-.82,niveau),(haut[0]-2.65,niveau+.48)],bord,nu,"Terrain")
    escalier(g,"Accès descendant sous la plateforme p. 26",bas,haut,largeur,passage.marches,True)
    dalle(g,"Palier bas de la porte sud p. 26",
          Salle((bas[0],xd),(rive,nu),bas[2]),.16)
    g.boite("Seuil en pierre de la porte sud p. 26",(xg,nu,fond),(xd,banquette,bas[2]),"Pierre")
    # Retour en L sans étranglement du passage vers le point B.
    b_x,b_y = repere
    ep_palier = bas[2]-sol_canal
    dalle(g,"Palier intérieur de la porte sud",Salle((xg,xd),(banquette,banquette+1.47),bas[2]),ep_palier)
    dalle(g,"Retour du palier jusqu’au repère B",
          Salle((xg,b_x+.67),(banquette+1.47,b_y+.24),bas[2]),ep_palier)
    for i,x in enumerate((xg,xd-.075),1):
        g.boite(f"Porte sud · dormant {i}",(x,nu+.06,bas[2]),
                (x+.075,nu+.22,bas[2]+2.01),"Bois")
    g.boite("Porte sud · linteau",(xg,nu+.06,bas[2]+2.01),(xd,nu+.22,bas[2]+2.10),"Bois")


def fosse(m, uv):
    g=Geometrie()
    s=m.etroite
    xl,xr=s.x
    yl,yr=s.y
    z=s.niveau
    # La seconde face de la maçonnerie nord suit la mesure confirmée de 0,70 m.
    ep=m.cotes[27]["epaisseur_de_paroi_ou_de_couronnement"]
    origine=uv(1190,0)[0]
    terrain=terrain_a2(m.aile[CORPS],xl,xr,origine)
    profil=[(xl,z-1.13),(xr,z-1.13),*reversed(terrain)]
    profil_xz(g,"Corps amont · mur bas nord",profil,yr,yr+ep,"Pierre")
    profil_xz(g,"Corps amont · mur bas sud",profil,yl-.68,yl,"Pierre")
    ouest=m.aile[CORPS]["x"][0]+origine
    appuis=terrain_a2(m.aile[CORPS],ouest,xl,origine)
    profil_xz(g,"Corps amont · retour bas ouest",
              [(ouest,z-1.13),(xl,z-1.13),*reversed(appuis)],yl-.68,yr+ep,"Pierre")
    g.boite("Corps amont · fond du canal", (xl,yl,z-1.15), (xr,yr,z-.99), "Béton")
    for cote, ya,yb in (("nord",yr-.76,yr),("sud",yl,yl+.62)):
        dalle(g,f"Corps amont · banquette {cote}",Salle((xl,xr),(ya,yb),z))
    for i,u in enumerate((220,263,301,346,396),1):
        x=uv(u,0)[0]
        if x>xr:
            rz=m.pente.niveau
        else:
            rz=z
        eave=m.aile[CORPS]["profil"][0][1]
        ridge=m.aile[CORPS]["profil"][1][1]
        yc=(yl+yr)/2
        entrait=rz+m.cotes[27]["sous_entrait_depuis_niveau_bas"]
        g.boite(f"Corps haut · entrait {i}", (x-.12,yl,entrait), (x+.12,yr,entrait+.23),"Bois")
        g.barre(f"Corps haut · poinçon {i}",(x,yc,entrait+.18),(x,yc,ridge-.22),(.17,.18))
        for j,y in enumerate((yl,yr),1):
            # Le brisis sud abaisse le pied des arbalétriers des deux ailes.
            pg=m.passage_sud.jambages[0]-m.cotes[26]["largeur_du_corps_central"]
            bas_sud=j==1 and (pg-m.cotes[26]["portee_toiture_a_gauche"]<x<pg or x>m.passage_sud.jambages[0])
            pied_arba=entrait+.18 if bas_sud else eave+.28
            g.barre(f"Corps haut · arbalétrier {i}.{j}",(x,y,pied_arba),(x,yc,ridge-.23),(.16,.18))
            devers=.44 if j==1 else -.44
            g.barre(f"Corps haut · aisselier {i}.{j}",(x,y,entrait-.85),
                    (x,y+devers,entrait+.08),(.12,.13))

    r=m.pente
    a,b=r.x
    ya,yb=r.y
    profil=[(a,r.niveau-.19),(b,m.pied_pente-.19),(b,m.pied_pente),(a,r.niveau)]
    profil_xz(g,"Fosse · radier incliné p. 29",profil,ya,yb,"Béton")
    # Les prolongements en sous-œuvre s'arrêtent contre le dessous du volume A2.
    raccord=m.aile[CORPS]["x"][1]+origine
    for i,(nom,x1,x2) in enumerate(((CORPS,a,raccord),(APPENTIS,raccord,b)),1):
        t=terrain_a2(m.aile[nom],x1,x2,origine)
        # Le supplément s'arrête dès que le radier rejoint le profil aval.
        fond=lambda xx: r.niveau+(m.pied_pente-r.niveau)*(xx-a)/(b-a)-.16
        contour=[(x1,fond(x1)),(x2,fond(x2)),
                 *((xx,max(zz,fond(xx)+.025)) for xx,zz in reversed(t))]
        for cote,l,d in (("sud",ya-.31,ya),("nord",yb,yb+.31)):
            profil_xz(g,f"Fosse · soubassement {cote} {i}",contour,l,d,"Pierre")
    for i,xx in enumerate((a+5.0,a+7.0),1):
        haut=16.48-(i-1)*.84
        for cote,h in (("inférieure",0),("supérieure",.28)):
            g.boite(f"Fosse · poutre {i} semelle {cote}",(xx-.11,ya-.055,haut+h),
                    (xx+.11,yb+.055,haut+h+.035),"Métal")
        g.boite(f"Fosse · poutre {i} âme",(xx-.019,ya-.055,haut+.034),
                (xx+.019,yb+.055,haut+.281),"Métal")
    centre=(yl+yr)/2
    largeur=m.cotes[28]["largeur_libre_de_l_ouverture"]
    appuis=terrain_a2(m.aile[CORPS],xr,a,origine)
    profil=[(xr,z-1.13),(a,z-1.13),*reversed(appuis)]
    for nom,l,d in (("sud",yl-.68,centre-largeur/2),("nord",centre+largeur/2,yr+ep)):
        profil_xz(g,f"Fosse · jambage inférieur {nom} p. 28",profil,l,d,"Pierre")
    dalle(g,"Seuil entre les deux chambres p. 28",Salle((xr,a),(centre-largeur/2,centre+largeur/2),z))
    garde_corps(g,"Garde-corps devant la pente",(a+.09,centre-largeur/2,z),(a+.09,centre+largeur/2,z))

    acces_sud(g,m.passage_sud,yl,m.reperes[26]["repere2"],z-.99)
    return g
