"""Contrôle métrique de la scène ouverte avec Blender, en mètres."""
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

racine = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(racine / "scripts"))
from interieur import donnees
from interieur_implante import preparer

s = json.loads((racine / "modele/ajustement.json").read_text())
xf = s["metres_x"][-2]
def uv(u, v):
    return xf + (u-1190)*(19.70/300), (341-v)*(13/195)

m = preparer(s["laverie"], xf, uv, donnees())
p = m.passage_sud
objets = bpy.context.scene.objects
graphe = bpy.context.evaluated_depsgraph_get()


def bornes(o):
    points = [o.matrix_world @ v.co for v in o.data.vertices]
    return [(min(v[a] for v in points), max(v[a] for v in points)) for a in range(3)]


def proche(a, b):
    assert abs(a-b) < .001, (a, b)


def impact(x, y, z, direction=-1):
    ok, pt, _, _, ob, _ = bpy.context.scene.ray_cast(
        graphe, Vector((x,y,z)), Vector((0,0,direction)), distance=8)
    assert ok, (x,y,z)
    return pt.z, ob.name


bois = sorted((o for o in objets if o.name.startswith("Plateforme triangulaire p. 26 · planche")),
              key=lambda o: bornes(o)[0][0])
a, b, pointe = p.triangle
nu = b[1]
z = p.niveau_platelage
if not bois:
    import relief_photos as rp
    bois=sorted([o for o in objets if o.name.startswith("H • lame longitudinale")],key=lambda o:bornes(o)[0][1])
    assert len(bois)==18
    for o in bois:
        proche(bornes(o)[2][1],z)
        for v in o.data.vertices:
            x,y,_=o.matrix_world@v.co
            assert nu-y<=rp.largeur(x)+.0001
    proche(rp.largeur(a[0]),2.50)
    for x in [-3.6,-3.15,-2.31,-1.92]:
        y=nu-rp.largeur(x)
        h,n=impact(x,y-.01,z+.025)
        assert n.startswith('H • sentier'),n
        proche(h,z)
    for x in [-1.17,-.55,.55,1.9]:
        h,n=impact(x,nu-rp.largeur(x)-.10,z+.02)
        assert n.startswith('H • talus') and h<z-.3,(x,n,h)
    for x in [-3.65,-3.1,-2.5]:
        proche(impact(x,-.45,14.4)[0],13.983057)
        proche(impact(x,0,14.4)[0],13.97468)
    print("H • 18 lames, largeur p. 26, sentier et vide aval contrôlés. I • palier vérifié.")
else:
    proche(bornes(bois[0])[1][1]-bornes(bois[0])[1][0], 2.50)
    largeurs = []
    for o in bois:
        (xl,xr), (yl,yr), (_,haut) = bornes(o)
        largeurs.append(yr-yl)
        proche(haut,z)
        x = (xl+xr)/2
        y = a[1]+(x-a[0])*(pointe[1]-a[1])/(pointe[0]-a[0])
        for offset, prefixe in ((-.002,"Terrain sud"),(.002,"Plateforme triangulaire")):
            sol, nom = impact(x,y+offset,z+.012)
            assert nom.startswith(prefixe), (x,y,nom)
            proche(sol,z)
    assert all(i>j for i,j in zip(largeurs,largeurs[1:]))
    print(f"{len(bois)} planches. Contact terrain et bois de niveau sur toute la diagonale.")

for cote in ("est","ouest"):
    bas = bornes(objets["Couverture basse sud p. 26 · "+cote])
    haut = bornes(objets["Petit pignon sud p. 26 · versant "+cote])
    proche(bas[1][0],nu)
    proche(haut[1][0],nu)
    proche(haut[2][0]-bas[2][0],1.70)
    proche(bas[2][0]+.10-z,1.65)
    if cote=="est":
        proche(bas[0][1],bornes(bois[-1])[0][1])
        proche(bas[0][1],bornes(objets["Corps haut amont"])[0][1])
    else:
        proche(bas[0][1]-bas[0][0],3.)
pg,pd = bornes(objets["Petit pignon sud p. 26 · bardage triangulaire"])[0]
proche(pd-pg,3.30)
for i in (1,2):
    poutre = objets[f"Corps haut · poutre de rive basse sud {i}"]
    for j in (1,2):
        o = objets[f"Corps haut · poteau vertical sous la rive sud {i}.{j}"]
        bx,by,bz = bornes(o)
        proche(bx[1]-bx[0],.17)
        proche(by[1]-by[0],.18)
        proche(bz[1],bornes(poutre)[2][0])
        # Interroger la maçonnerie seule au droit de la base du poteau.
        appuis = []
        for mur in ("Corps haut amont","Corps amont · mur bas sud"):
            ob = objets[mur]
            inv = ob.matrix_world.inverted()
            ok, pt, _, _ = ob.ray_cast(inv @ Vector((sum(bx)/2,sum(by)/2,bz[0]+.1)),
                                      inv.to_3x3() @ Vector((0,0,-1)))
            if ok:
                appuis.append((ob.matrix_world @ pt).z)
        proche(max(appuis),bz[0])
print("Rives au nu du mur, poteaux sur maçonnerie, niveaux et largeurs conformes.")

debut,fin = p.haut_escalier,p.bas_escalier
hauteur = (z-p.niveau_bas)/p.marches
giron = (fin[0]-debut[0])/p.marches
degagements = []
for i in range(-1,p.marches):
    niveau = z-max(0,i)*hauteur
    for fraction in (.12,.50,.88):
        x = debut[0]+(i+fraction)*giron
        for offset in (-.62,0,.62):
            y = debut[1]+offset
            sol, nom = impact(x,y,niveau+.05)
            proche(sol,niveau)
            if x>a[0]:
                plafond, nom = impact(x,y,niveau+.05,1)
                degagements.append(plafond-sol)
assert min(degagements)>1.95
print(f"{p.marches} hauteurs de {hauteur:.4f} m. Dégagement minimal sous le bois {min(degagements):.3f} m.")
# Le palier extérieur tourne vers le nord et se poursuit au même niveau jusqu'à B.
x0,y0,z0 = fin
xb,yb = m.reperes[26]["repere2"]
for x in (x0+.055,(x0+p.jambages[1])/2,p.jambages[1]-.12):
    for i in range(65):
        y = y0+(m.etroite.y[0]+1.4-y0)*i/64
        sol, nom = impact(x,y,z0+.05)
        proche(sol,z0)
        # Un rayon peut traverser le joint entre lames. Vérifier tout obstacle sous 2 m.
        ok, pt, _, _, ob, _ = bpy.context.scene.ray_cast(graphe,Vector((x,y,z0+.05)),Vector((0,0,1)),distance=8)
        if not ok: continue
        plafond, nom = pt.z, ob.name
        assert plafond-z0>=2., (x,y,plafond,nom)
for i in range(41):
    y = m.etroite.y[0]+1.4+(yb-m.etroite.y[0]-1.4)*i/40
    proche(impact(xb,y,z0+.05)[0],z0)
print(f"Palier, seuil et repère B continus à +{z0:.3f} m.")
