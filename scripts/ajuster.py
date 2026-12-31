"""Depuis la racine du dépôt : python scripts/ajuster.py"""
import json
from pathlib import Path

from laverie import profils_metriques
from calage_photo10 import ajuster_photo10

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
def lens_residual(p, eye_height):
    error = (projected(p)-observed).ravel()/9
    rotation = cv2.Rodrigues(p[:3])[0]
    eye = -rotation.T @ p[3:6]
    return np.r_[error, (eye[1]-eye_height)/0.35]
planche = profils_metriques(root, meas)
def sommet_volume(v):
    u,z=v['profil'][1]
    return np.array([[u,z,v['x'][1]]])
haut,bas=map(sommet_volume,planche['volumes'][-2:])
def sommet_proj(pts,p):
    return cv2.projectPoints(pts,p[:3],p[3:6],K(p[6]),None)[0].ravel()/4
def residual_3d(p,eye_height):
    # Le point arrière a une profondeur issue du plan et un niveau lu à l'échelle.
    # Poids plus faible que pour les points de la façade au premier plan.
    cible=planche['observations']['sommet_atelier_haut']
    return np.r_[lens_residual(p,eye_height),(sommet_proj(haut,p)-cible)/3]
fit = least_squares(residual_3d,guess,args=(data['supposees']['hauteur_camera_p9'],),
                    bounds=bounds,x_scale='jac',max_nfev=2000)
p = fit.x
for key,pts in [('sommet_atelier_haut',haut),('sommet_atelier_bas',bas)]:
    planche[key+'_projete']=sommet_proj(pts,p).tolist()
    planche[key+'_ecart_px']=float(np.linalg.norm(sommet_proj(pts,p)-planche['observations'][key]))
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
# Page 9 : l'allège est cotée depuis le sol indiqué plat à droite du seuil.
allege_photo = openings['fenetre_droite'][2]
openings['fenetre_droite'][2] = meas['allege_fenetre_droite_p9']
solution = dict(laverie=planche,plan_x=xs.tolist(),metres_x=xm.tolist(),plan_y=ys,metres_y=ym,
    anneaux_m=[plan(r).round(5).tolist() for r in rings],baies_m=openings,
    camera=dict(f=p[6],R=rot.tolist(),t=p[3:6].tolist(),resolution=[4032,3024]),
    ecart_controles_px=np.linalg.norm(projected(p)-observed,axis=1).tolist(),
    rms_initial_px=float(np.sqrt(np.mean(np.sum((projected(guess)-observed)**2,axis=1)))),
    rms_final_px=float(np.sqrt(np.mean(np.sum((projected(p)-observed)**2,axis=1)))),
    ecarts_porte_m=(np.array(photo_door)-openings['porte'][:2]).tolist(),
    ecart_allege_fenetre_droite_m=float(allege_photo-openings['fenetre_droite'][2]),
    ecarts_travees_m=(np.interp(spans[:,1],xs,xm)-np.interp(spans[:,0],xs,xm)-spans[:,2]).tolist())
# La superposition localise le poteau extérieur trop bas et trop à gauche.
# Garder l'abscisse longitudinale issue du plan, estimer sa cote de sol
# et sa position transversale en transférant la hauteur mesurée page 7.
canopy=data['supposees']['auvent']
post_width=canopy['poteau']
axe_x=np.interp(canopy['rect'][2],xs,xm)-post_width/2
relative_x=axe_x-np.interp(est['halle'][2],xs,xm)
original_y=np.interp(canopy['rect'][3],ys,ym)+post_width/2
post_obs=np.array(est['poteau_p9']['pixels_largeur_1008'])
def post_error(v):
    y,z=v
    pts=np.array([[y,z+canopy['bas'],relative_x],[y,z,relative_x]])
    return (cv2.projectPoints(pts,p[:3],p[3:6],K(p[6]),None)[0][:,0,:]/4-post_obs).ravel()
post_fit=least_squares(post_error,[original_y,0])
solution['auvent_ajuste']={'axe_x':axe_x,'y_min':post_fit.x[0]-post_width/2,'niveau_sol':post_fit.x[1]}
# Sensibilité à la hauteur supposée de l'appareil, en conservant les mêmes repères.
solution['sensibilite_camera']=[]
for height in [1.2,2.0]:
    test=least_squares(residual_3d,p,args=(height,),bounds=bounds,x_scale='jac')
    rms=np.sqrt(np.mean(np.sum((projected(test.x)-observed)**2,axis=1)))
    solution['sensibilite_camera'].append(dict(hauteur_supposee=height,focale_px=test.x[6],rms_px=rms))
a2 = json.loads((folder/'laverie.json').read_text())
solution['camera_p10'], solution['controle_auvent'], solution['controle_rives_p7'] = ajuster_photo10(data, a2, solution)
x_appui, y_appui, z_appui = solution['controle_auvent']['pied_retenu']
solution['auvent_ajuste'].update(axe_x=x_appui, y_min=y_appui-post_width/2, niveau_sol=z_appui,
                                hauteur=solution['controle_auvent']['hauteur_retenue'])
reperes = a2['reperes_utilisateur']
graphique = a2['reperes_graphiques']
plateforme = graphique['page_10_bocard']['plateforme_a']
u_amont, u_aval = plateforme['intervalle_u']
u_ressauts = [u for u, _ in reperes['page_10']['ressauts_uv_ordre_amont_aval']]
if not u_amont < u_ressauts[0] < u_ressauts[1] < u_ressauts[2] < u_aval:
    raise ValueError('Les trois ressauts doivent suivre le bord de la plateforme dans l’ordre amont-aval.')
mesures_ressauts = [meas['plateforme_p10'], meas['ressaut_intermediaire_plateforme_p10'],
                   meas['ressaut_aval_plateforme_p10']]
# Les prolongements hors des points mesurés gardent le ressaut le plus proche.
solution['profil_ressauts_plateforme_p10'] = list(zip(
    [u_amont, *u_ressauts, u_aval], [mesures_ressauts[0], *mesures_ressauts, mesures_ressauts[-1]]))

(folder/'ajustement.json').write_text(json.dumps(solution,indent=2,ensure_ascii=False)+'\n')
print({k:v for k,v in solution.items() if k.startswith(('rms','ecart'))}, 'focale px',p[6])
