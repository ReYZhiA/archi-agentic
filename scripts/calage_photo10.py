"""Caméra latérale et contrôle des repères écartés du calage de la page 10."""

import cv2
import numpy as np
from scipy.optimize import least_squares


def ajuster_photo10(releve, a2, solution):
    mesures = releve['mesurees']
    plan = a2['reperes_graphiques']
    observations = a2['reperes_photo10']
    u0, v0, u1, v1 = plan['plan_halle']
    xf = np.interp(releve['estimees']['halle'][2], solution['plan_x'], solution['metres_x'])
    sx = mesures['longueur_halle'] / (u1 - u0)
    volumes = {volume['nom']: volume for volume in solution['laverie']['volumes']}
    grand = volumes['Grand pignon intermédiaire']
    bas = volumes['Pignon bas intermédiaire']
    y_grande, z_grande = grand['profil'][0]
    y_bas, z_bas = bas['profil'][0]
    y_faite_bas, z_faite_bas = bas['profil'][1]
    x_grand_aval = xf + grand['x'][1]
    x_bas_amont, x_bas_aval = np.asarray(bas['x']) + xf
    plateforme = solution['laverie']['plateforme_p10']
    z_plateforme = plateforme['niveau']
    z_b = plateforme['faitage']
    x_b = xf + np.mean(plateforme['ouverture_x'])
    y_b = plateforme['y_nu_exterieur']
    debord = releve['supposees']['petit_pignon_p10']['debord_couverture']
    auvent = releve['supposees']['auvent']
    geometrie_auvent = solution['laverie']['auvent']
    appui = solution['auvent_ajuste']
    pied_photo9 = np.array([appui['axe_x'], appui['y_min'] + auvent['poteau'] / 2, appui['niveau_sol']])
    points = {
        'rive_grande': [x_grand_aval, y_grande, z_grande],
        'faitage_grand': [x_grand_aval, *grand['profil'][1]],
        'faitage_bas_amont': [x_bas_amont, y_faite_bas, z_faite_bas],
        'faitage_bas_aval': [x_bas_aval, y_faite_bas, z_faite_bas],
        'plateforme_aval': [xf + plateforme['x'][1], plateforme['y_bord'], z_plateforme],
        'pignon_B_sommet': [x_b, y_b - debord, z_b],
        'pignon_B_pied': [x_b, y_b, z_plateforme],
        'rive_basse_amont': [x_bas_amont, y_bas, z_bas],
        'rive_basse_aval': [x_bas_aval, y_bas, z_bas],
        'pignon_B_raccord': [x_b, plateforme['raccord_faitage'], z_b],
    }
    toits = ('rive_grande', 'faitage_grand', 'faitage_bas_amont', 'faitage_bas_aval')
    calage = (*toits, 'plateforme_aval', 'pignon_B_sommet', 'pignon_B_pied')
    centre = observations['largeur_reference_px'] * np.array([.5, .375])
    echelle = 1008 / observations['largeur_reference_px']
    lignes = observations['lignes']

    def unitaire(v):
        return v / np.linalg.norm(v)

    def projeter(monde, p):
        rot = cv2.Rodrigues(p[:3])[0]
        xyz = (np.asarray(monde) - p[3:6]) @ rot.T
        return xyz[..., :2] * p[6] / xyz[..., 2, None] + centre

    def ecart_directions(p):
        matrice = cv2.Rodrigues(p[:3])[0]
        ecarts = []
        for axe, vecteur in [('X', (1, 0, 0)), ('Z', (0, 0, 1))]:
            direction = matrice @ vecteur
            for debut, fin in np.asarray(lignes[axe]):
                observee = unitaire(fin - debut)
                milieu = (debut + fin) / 2
                projetee = unitaire(direction[:2] * p[6] - direction[2] * (milieu-centre))
                ecarts.append(np.linalg.det([observee, projetee]))
        return np.asarray(ecarts)

    def ecarts(p, noms):
        monde = [points[nom] for nom in noms]
        photo = np.asarray([observations['points'][nom] for nom in noms])
        return np.r_[((projeter(monde, p) - photo) / 5).ravel(),
                     50 * ecart_directions(p), (p[6] - 560) / 400]

    bornes_camera = ([-4, -4, -4, 5, -60, -5, 250], [4, 4, 4, 65, -15, 14, 1600])

    def calculer(noms):
        essais = []
        for vue in ([33, -27, 4.1], [38, -36, 3.8], [29, -28, 3.2], [32, -41, 5]):
            cible = [x_grand_aval, -9, 4.9]
            avant = unitaire(np.asarray(cible) - vue)
            droite = unitaire(np.cross(avant, [0, 0, 1]))
            rot = [droite, np.cross(avant, droite), avant]
            depart = np.r_[cv2.Rodrigues(np.asarray(rot))[0].ravel(), vue, 580]
            fit = least_squares(ecarts, depart, args=(noms,), x_scale='jac', loss='soft_l1', f_scale=3,
                                bounds=bornes_camera)
            if fit.success:
                essais.append(fit)
        if not essais:
            raise ValueError(f'La caméra de la page 10 ne converge pas pour {noms}.')
        return min(essais, key=lambda fit: fit.cost).x

    pose_independante = calculer(calage)
    sans_ab = calculer(toits)
    camera9 = solution['camera']
    cible9 = np.asarray(releve['estimees']['poteau_p9']['pixels_largeur_1008'])
    noms_poteau = ['auvent_poteau_tete', 'auvent_poteau_pied']
    cible10 = np.asarray([observations['points'][nom] for nom in noms_poteau])
    _, v_rives = a2['reperes_utilisateur']['page_7']['mesure_entre_rives_uv']
    y_rives = (v1 - v_rives) * mesures['largeur_pignon'] / (v1 - v0)
    z_atelier = float(np.interp(y_rives, *np.asarray(bas['profil']).T))
    ecart_mesure = mesures['ecart_rives_p7']
    y_appui_a2 = np.mean(geometrie_auvent['poteaux'][0])
    y_egout, y_raccord = geometrie_auvent['y_egout'][0], geometrie_auvent['y_raccord'][0]

    def hauteur_auvent_p7(pied, hauteur):
        decalage = pied[1] - y_appui_a2
        fraction = np.clip((y_rives - y_egout - decalage) / (y_raccord - y_egout), 0, 1)
        return float(pied[2] + hauteur + geometrie_auvent['montee'] * fraction)

    def extremites(pied, hauteur):
        return np.array([pied + [0, 0, hauteur], pied])

    def ecarts_poteau(pied, hauteur, camera10):
        monde = extremites(pied, hauteur)
        repere9 = monde[:, [1, 2, 0]] - [0, 0, xf]
        vue9 = repere9 @ np.asarray(camera9['R']).T + camera9['t']
        projection9 = vue9[:, :2] * (camera9['f'] / 4) / vue9[:, 2, None] + [504, 378]
        return np.array([projection9 - cible9, (projeter(monde, camera10) - cible10) * echelle])

    pose, pied, hauteur = pose_independante, pied_photo9, auvent['bas']
    commun = a2['reperes_utilisateur']['page_9'].get('meme_poteau_auvent_pages_9_10', False)
    if commun:
        # Le calage de la façade fixe la photo 9. On réajuste la pose latérale
        # et l'appui commun en conservant le poteau sous la couverture A2.
        x_limite = xf + geometrie_auvent['x_egout'] - auvent['poteau'] / 2
        y_limite = y_appui_a2 + y_rives - y_egout

        def ecarts_communs(p):
            photo9, photo10 = ecarts_poteau(p[7:10], p[10], p[:7])
            ecart_rives = z_atelier - hauteur_auvent_p7(p[7:10], p[10]) - ecart_mesure
            return np.r_[ecarts(p[:7], calage), photo9.ravel() / 3, photo10.ravel() / 4,
                         (p[7] - pied_photo9[0]) / 0.55, (p[10] - auvent['bas']) / 0.30,
                         ecart_rives / 0.13]

        # La hauteur de la page 7 sert de rappel. L'identité de son appui avec
        # celui des deux autres photos n'est pas établie.
        borne_basse = [*bornes_camera[0], -np.inf, -np.inf, 0.01, 0.01]
        borne_haute = [*bornes_camera[1], x_limite, y_limite, np.inf, np.inf]
        depart = np.r_[pose_independante, pied_photo9, hauteur]
        depart[7] = min(depart[7], x_limite)
        depart[8] = min(depart[8], y_limite)
        depart[9] = max(depart[9], borne_basse[9])
        fit = least_squares(ecarts_communs, depart,
                            bounds=(borne_basse, borne_haute), x_scale='jac', loss='soft_l1', f_scale=3)
        if not fit.success:
            raise ValueError(f'Calage conjoint du poteau : {fit.message}')
        pose, pied, hauteur = fit.x[:7], fit.x[7:10], float(fit.x[10])
    points.update(zip(noms_poteau, extremites(pied, hauteur)))
    controle_auvent = dict(
        confirme_commun=commun, pied_retenu=pied.tolist(), photos=[9, 10], extremites=['tete', 'pied'],
        largeur_px=1008, pied_photo9_seule=pied_photo9.tolist(), hauteur_retenue=hauteur,
        ecarts_avant_px=np.linalg.norm(ecarts_poteau(pied_photo9, auvent['bas'], pose_independante), axis=2).tolist(),
        ecarts_finaux_px=np.linalg.norm(ecarts_poteau(pied, hauteur, pose), axis=2).tolist())
    rot = cv2.Rodrigues(pose[:3])[0]
    rot_sans_ab = cv2.Rodrigues(sans_ab[:3])[0]
    if np.any(((np.asarray(list(points.values())) - pose[3:6]) @ rot.T)[:, 2] <= 0):
        raise ValueError('Un repère de la page 10 est derrière la caméra.')
    resultats = {}
    for nom, monde in points.items():
        vu = np.asarray(observations['points'][nom]) * echelle
        projection = projeter(monde, pose) * echelle
        resultat = dict(
            role='calage' if nom in calage or (commun and nom in noms_poteau) else 'controle',
            observe=vu.tolist(),
            projete=projection.tolist(),
            ecart_px=float(np.linalg.norm(projection - vu)),
        )
        if nom in ('rive_basse_amont', 'rive_basse_aval') and 'rive_facade' in bas:
            avant = projeter([monde[0], *bas['rive_facade']], pose) * echelle
            resultat.update(projete_avant=avant.tolist(), ecart_avant_px=float(np.linalg.norm(avant - vu)))
        resultats[nom] = resultat
    rmse = np.sqrt(np.mean([resultats[nom]['ecart_px']**2 for nom in calage]))
    rmse_complet = np.sqrt(np.mean([point['ecart_px']**2 for point in resultats.values()
                                  if point['role'] == 'calage']))
    # Localiser les flèches sur le bord supérieur horizontal de la plateforme.
    # Le résidu mesure la compatibilité avec cette ligne, pas la justesse du sol.
    a = plan['page_10_bocard']['plateforme_a']
    u_amont, u_aval = a['intervalle_u']
    y_bord = points['plateforme_aval'][1]
    ressauts = {}
    for nom, cle in [('amont_visible', 'plateforme_p10'),
                     ('intermediaire', 'ressaut_intermediaire_plateforme_p10'),
                     ('aval', 'ressaut_aval_plateforme_p10')]:
        observe = np.asarray(observations['dessus_ressauts'][nom])

        def ecart(u, p):
            x = xf + (u[0] - u1) * sx
            return projeter([x, y_bord, z_plateforme], p) - observe

        ajustement = least_squares(ecart, [(u_amont + u_aval) / 2], args=(pose,))
        u = float(ajustement.x[0])
        alt = least_squares(ecart, [u], args=(sans_ab,))
        fraction = float(np.clip((u - u_amont) / (u_aval - u_amont), 0, 1))
        courant = np.interp(fraction, [0, 1], [mesures['plateforme_p10'], mesures['ressaut_aval_plateforme_p10']])
        ressauts[nom] = dict(u_a2=u, u_a2_toits_seuls=float(alt.x[0]), v_a2=a['bord_exterieur_v'],
                            observe_px_1008=(observe * echelle).tolist(),
                            ecart_tete_px_1008=float(np.linalg.norm(ajustement.fun) * echelle),
                            hauteur_mesuree_m=mesures[cle], hauteur_avant_pointage_m=float(courant))
    camera = dict(resolution=[1008, 756], R=rot.tolist(), t=(-rot @ pose[3:6]).tolist(),
                position_m=pose[3:6].tolist(), f=pose[6]*echelle,
                rms_calage_px=float(rmse), rms_calage_complet_px=float(rmse_complet),
                points=resultats, controle_ressauts=ressauts,
                sans_plateforme_et_B=dict(f=sans_ab[6]*echelle, position_m=sans_ab[3:6].tolist(),
                                R=rot_sans_ab.tolist(), t=(-rot_sans_ab@sans_ab[3:6]).tolist()))
    z_auvent = hauteur_auvent_p7(pied, hauteur)
    controle_rives = dict(y_m=y_rives, hauteur_auvent_m=z_auvent, hauteur_atelier_m=z_atelier,
                          ecart_modele_m=z_atelier-z_auvent, ecart_mesure_m=ecart_mesure)
    return camera, controle_auvent, controle_rives
