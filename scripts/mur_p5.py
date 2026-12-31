"""Recalage local des panneaux de brique de la page 5 sur la façade Est."""

import cv2
import numpy as np


def homographie_mur(a2):
    """Transforme la photo au format de référence vers les pixels de l’A2."""
    observations = a2['reperes_mur_p5']
    mur = a2['reperes_graphiques']['mur_belvedere']
    gauche, milieu, droite = mur['piliers_u']
    u = [gauche[1], *milieu, droite[0]]
    facade = [(x, v) for v in (mur['mur_v'], mur['bandeau_v'][0]) for x in u]
    origine = np.float32(observations['haut'] + observations['bandeau'])
    matrice, _ = cv2.findHomography(origine, np.float32(facade), 0)
    if matrice is None:
        raise ValueError('Les panneaux de brique ne définissent pas une homographie.')
    return matrice


def texture_brique(photo, a2):
    mur = a2['reperes_graphiques']['mur_belvedere']
    u0, u1 = mur['facade_u']
    v0, v1 = mur['mur_v'], mur['bandeau_v'][0]
    largeur = 1240
    hauteur = round(largeur * (v1-v0) / (u1-u0))
    su, sv = (largeur-1) / (u1-u0), (hauteur-1) / (v1-v0)
    texture = np.array([[su, 0, -su*u0], [0, sv, -sv*v0], [0, 0, 1]])
    ratio = a2['reperes_mur_p5']['largeur_photo_px'] / photo.shape[1]
    matrice = texture @ homographie_mur(a2) @ np.diag([ratio, ratio, 1])
    return cv2.warpPerspective(photo, matrice, (largeur, hauteur), flags=cv2.INTER_CUBIC)


def texture_moellons(photo, a2):
    observations = a2['reperes_mur_p5']
    ratio = photo.shape[1] / observations['largeur_photo_px']
    origine = np.float32(observations['echantillon_moellons']) * ratio
    cible = np.float32([[0, 0], [299, 0], [299, 719], [0, 719]])
    matrice = cv2.getPerspectiveTransform(origine, cible)
    return cv2.warpPerspective(photo, matrice, (300, 720), flags=cv2.INTER_CUBIC)


def diagnostiquer_implantation(a2, releve, solution, points5, points10, largeur5, largeur10):
    """Teste deux abscisses du plan et deux hypothèses de hauteur à pose fixe."""
    mesures = releve['mesurees']
    plan = a2['reperes_graphiques']
    b = plan['mur_belvedere']
    c = solution['camera_p10']
    appuis = np.float32(points5) * (a2['reperes_mur_p5']['largeur_photo_px']/largeur5)
    cible = np.asarray(points10) * (c['resolution'][0]/largeur10)
    u, v = cv2.perspectiveTransform(appuis[:,None], homographie_mur(a2))[:,0].T
    axe_y_gauche, axe_y_droite = plan['facade_halle']['pieds_murs_u']
    y = (u-axe_y_gauche) * mesures['largeur_pignon'] / (axe_y_droite-axe_y_gauche)
    z_a2 = (plan['facade_halle']['sol_seuil_v']-v) * solution['laverie']['echelle_z']
    belvedere = solution['laverie']['belvedere']
    sol = belvedere['sol']
    cotes_a2 = belvedere.get('cotes_a2', belvedere)
    z_p5 = np.interp(z_a2, [sol, cotes_a2['bandeau'][1], cotes_a2['sommet']],
                     [sol, sol+mesures['sous_bandeau_mur_p5'], sol+mesures['mur_haut_p5']])
    u0, _, u1, _ = plan['plan_halle']
    xf = np.interp(releve['estimees']['halle'][2], solution['plan_x'], solution['metres_x'])
    metres_u = mesures['longueur_halle'] / (u1-u0)
    x_amont = xf + (a2['reperes_mur_p5']['bord_amont_plan_u']-u1) * metres_u
    x_aval = xf + (b['x_plan']-u1) * metres_u
    centre = np.asarray(c['resolution']) / 2
    resultats = []
    for nom_pose, pose in [('toits_plateforme_B', c), ('toits_seuls', c['sans_plateforme_et_B'])]:
        R = np.asarray(pose['R'])
        T = np.asarray(pose['t'])
        for bord, x in [('amont', x_amont), ('aval', x_aval)]:
            for hauteur, z in [('cotes_A2', z_a2), ('cotes_P5_sur_sol_A2', z_p5)]:
                camera = np.column_stack((np.full(len(y), x), y, z)) @ R.T + T
                projection = camera[:, :2] * pose['f'] / camera[:, 2, None] + centre
                erreur = projection - cible
                resultats.append(dict(pose=nom_pose, bord=bord, x_m=x, hauteur=hauteur,
                    rms_px=float(np.sqrt(np.mean(np.sum(erreur**2, axis=1)))),
                    biais_px=np.mean(erreur, axis=0).tolist()))
    return dict(largeur_px=c['resolution'][0], nombre_points=len(cible), variantes=resultats)
