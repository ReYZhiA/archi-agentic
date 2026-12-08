"""Depuis la racine du dépôt : python scripts/ajuster.py"""
import json
from pathlib import Path

import cv2
import fitz
import numpy as np
from scipy.optimize import least_squares

root = Path(__file__).resolve().parents[1]
folder = root / 'modele'
data = json.loads((folder / 'releve.json').read_text())
meas, est = data['mesurees'], data['estimees']
doc = fitz.open(root / data['source'])
page = doc[0]
# Tracé Archicad de l'enveloppe, rempli de gris, avec son anneau intérieur.
path, = [d for d in page.get_drawings() if d['type'] == 'f' and
         0.834 < d['fill'][0] < 0.836 and d['rect'].width > 500]
rings = []
for kind, a, b in path['items']:
    if kind != 'l':
        raise ValueError('Segment inattendu dans le contour')
    if not rings or rings[-1][-1] != list(a):
        rings.append([list(a)])
    rings[-1].append(list(b))
assert len(rings) == 2 and all(r[0] == r[-1] for r in rings)
rings = [np.array(r) * (1450 / page.rect.width) for r in rings]
# Réseau de travées en X. Faible rappel à l'échelle nominale pour
# répartir les longueurs là où aucune cote ne ferme la chaîne.
spans = np.array(meas['travees_x'])
knots = np.unique(spans[:, :2])
nominal = page.rect.width / 1450 * 0.0254 / 72 * 300
def residual(increments):
    coords = np.r_[0, np.cumsum(increments)]
    delta = np.interp(spans[:,1], knots, coords) - np.interp(spans[:,0], knots, coords)
    return np.r_[(delta-spans[:,2])/0.05, (increments-np.diff(knots)*nominal)/2]
x = np.r_[0, np.cumsum(least_squares(residual, np.diff(knots)*nominal).x)]
xs = np.r_[0,knots,1450]
xm = np.r_[x[0]-knots[0]*nominal,x,x[-1]+(1450-knots[-1])*nominal]
ys = [0,360,520,1025]
scale = data['supposees']['m_par_pixel_y_hors_halle']
ym = [13+360*scale,13,0,-505*scale]
def plan(r):
    return np.column_stack((np.interp(r[:,0],xs,xm),np.interp(r[:,1],ys,ym)))
# Conserver aussi les deux contours dans le repère graphique exact de la page.
svgpaths = ['M '+' L '.join(f'{a:.3f},{b:.3f}' for a,b in ring)+' Z' for ring in rings]
(folder/'contours.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1450 1025"><path d="'+' '.join(svgpaths)+'" fill="#424a52" fill-rule="evenodd"/></svg>\n')

# Caméra locale. U vers la droite dans la façade, V vers le haut, W vers le spectateur.
h = meas['hauteurs_p9']
w = meas['largeur_pignon']
features = np.array([[0,h['droite'],0],[0,h['droite']-h['gauche'],0],[w/2,h['milieu'],0],
                     [w/2,0,0],[w,h['droite'],0],[w,0,0]], np.float64)
crop_scale = np.array([1425/1155,740/600])
def pixels(pts):
    return (np.asarray(pts)*crop_scale + [575,720])*4032/2600
observed = pixels([est['controles_p9'][k] for k in ('egout_gauche','sol_gauche','sommet','sol_centre','egout_droit','sol_droit')])
def K(f):
    return np.array([[f,0.,2016],[0.,f,1512],[0.,0.,1.]])
def projected(p):
    return cv2.projectPoints(features,p[:3],p[3:6],K(p[6]),None)[0][:,0,:]
guess = np.r_[np.pi,0.,0.,-w/2,2.,18.,2700.]
bounds = ([-5,-4,-4,-40,-20,3,900],[5,4,4,40,20,90,9000])
fit = least_squares(lambda p:(projected(p)-observed).ravel(),guess,bounds=bounds,x_scale='jac',max_nfev=2000)
p = fit.x
rot = cv2.Rodrigues(p[:3])[0]
hom = K(p[6]) @ np.column_stack((rot[:,:2],p[3:6]))
def on_face(uv):
    v=np.linalg.solve(hom,np.r_[uv,1.])
    return v[:2]/v[2]
openings={}
for name, pair in est['baies_p9'].items():
    if name == 'note':
        continue
    (left,top),(right,bottom) = [on_face(q) for q in pixels(pair)]
    openings[name]=[left,right,max(0.,bottom),top]
# La porte a une largeur et un retrait cotés, indépendants du calage photo.
photo_door = openings['porte'][:2]
right=w-meas['porte_retrait_depuis_droite']
openings['porte'][:2]=[right-meas['porte_largeur_plan'],right]
openings['porte'][2]=0
solution = dict(plan_x=xs.tolist(),metres_x=xm.tolist(),plan_y=ys,metres_y=ym,
    anneaux_m=[plan(r).round(5).tolist() for r in rings],baies_m=openings,
    camera=dict(f=p[6],R=rot.tolist(),t=p[3:6].tolist(),resolution=[4032,3024]),
    ecart_controles_px=np.linalg.norm(projected(p)-observed,axis=1).tolist(),
    rms_initial_px=float(np.sqrt(np.mean(np.sum((projected(guess)-observed)**2,axis=1)))),
    rms_final_px=float(np.sqrt(np.mean(np.sum((projected(p)-observed)**2,axis=1)))),
    ecarts_porte_m=(np.array(photo_door)-openings['porte'][:2]).tolist(),
    ecarts_travees_m=(np.interp(spans[:,1],xs,xm)-np.interp(spans[:,0],xs,xm)-spans[:,2]).tolist())
(folder/'ajustement.json').write_text(json.dumps(solution,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in solution.items() if k.startswith(('rms','ecart'))}, 'focale px',p[6])
