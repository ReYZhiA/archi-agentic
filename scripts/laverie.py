"""Lecture des profils de l'A2 dans le repère métrique local de la halle."""
import json
from xml.etree import ElementTree as ET
import fitz
import numpy as np


def profils_metriques(root, mesures):
    data = json.loads((root / 'modele/laverie.json').read_text())
    points = data['reperes_graphiques']
    rules = data['interpretation']
    with fitz.open(root / data['source']) as doc:
        page_width = doc[0].rect.width
        strokes = doc[0].get_cdrawings()
    paper = page_width / data['largeur_reference_px'] * 0.0254 / 72
    z_scale = paper * data['echelles_imprimees']['facade_est']
    x0, v0, xe, ve = points['plan_halle']
    left, right = points['facade_halle']['pieds_murs_u']
    z_zero = points['facade_halle']['sol_seuil_v']
    def x(u):
        return (u-xe)*mesures['longueur_halle']/(xe-x0)
    def y(u):
        return (u-left)*mesures['largeur_pignon']/(right-left)
    def plan_y(v):
        return (ve-v)*mesures['largeur_pignon']/(ve-v0)
    def z(v):
        return (z_zero-v)*z_scale
    # Le profil et le plan correspondent en abscisse. Deux repères indépendants
    # fournissent la translation verticale vers la façade au double d'échelle.
    ties=np.asarray(points['profil']['raccords_profil_facade_v'])
    offset=float(np.mean(ties[:,1]-2*ties[:,0]))
    # Trait noir fort dans le cadre du plan. La sélection conserve aussi les
    # poteaux, les jambages et les abouts de mur, y compris les interruptions.
    svg = ET.Element('svg', xmlns="http://www.w3.org/2000/svg", viewBox="-74 -14 75 37")
    group = ET.SubElement(svg,'g',transform='scale(1,-1)',stroke='#283744')
    count=0
    for stroke in strokes:
        if stroke.get('color')!=(0.,0.,0.) or stroke.get('width',0.)<=.4:
            continue
        l,t,r,b=np.asarray(stroke['rect'])*data['largeur_reference_px']/page_width
        if not (90<=l and t>=140 and r<=1200 and b<=675):
            continue
        for kind,start,end in stroke['items']:
            if kind!='l':
                raise ValueError(f'Trait A2 non linéaire : {kind}')
            (u,v),(ue,ve2)=np.array([start,end])*data['largeur_reference_px']/page_width
            ET.SubElement(group,'line', x1=f'{x(u):.5f}', y1=f'{plan_y(v):.5f}',
                          x2=f'{x(ue):.5f}', y2=f'{plan_y(ve2):.5f}',
                          attrib={'stroke-width':f"{stroke['width']*.0254/72*200:.4f}"})
            count+=1
    ET.ElementTree(svg).write(root/'modele/plan-laverie.svg',encoding='utf-8')
    terrain=np.asarray(points['sol_profil_xv'])
    page10 = points['page_10_bocard']
    mur_plateforme = page10.get('mur_cote_plateforme_v')
    volumes=[]
    for a in points['ailes']:
        span=list(map(x,a['x_plan']))
        u0,u1=a['x_plan']
        samples=[u0,*terrain[(terrain[:,0]>u0)&(terrain[:,0]<u1),0],u1]
        ground=[[x(u),z(2*np.interp(u,terrain[:,0],terrain[:,1])+offset)] for u in samples]
        if a['toit']=='pignon':
            l,vl,r,vr=a['rives_est']
            axis,top=a['sommet_est']
            roof=[[y(l),z(vl)],[y(axis),z(top)],[y(r),z(vr)]]
            rive_facade=roof[0]
            rive_plan = mur_plateforme[1] if a.get('rive_sur_mur_plateforme') else a.get('rive_plan_v')
            if rive_plan is not None:
                # Le plan fixe le nu du mur. Pour le grand atelier, la hauteur
                # de rive lue en façade est liée à la cote de plateforme en photo 10.
                yr=plan_y(rive_plan)
                ye,ze=rive_facade
                yc,zc=roof[1]
                niveau_rive = ze if a.get('conserver_niveau_rive_est') else ze+(yr-ye)*(zc-ze)/(yc-ye)
                roof[0]=[yr,niveau_rive]
            width=[roof[0][0],roof[-1][0]]
        else:
            width=list(map(y,a['largeur_est_u']))
            if 'nu_nord_plan_v' in a:
                width[1] = plan_y(a['nu_nord_plan_v'])
            roof=[[s,z(v)] for s,v in zip(span,a['toiture_est_v'])]
        volume=dict(nom=a['nom'],x=span,y=width,sol_xz=ground,toit=a['toit'],profil=roof)
        if a['toit'] == 'pignon' and rive_plan is not None:
            volume['rive_facade']=rive_facade
        volumes.append(volume)
    opening_sources={'Atelier amont':'baies_atelier_amont','Atelier médian':'baies_atelier_median',
                     'Grand pignon intermédiaire':'ouvertures_atelier'}
    openings={name:[[y(l),y(r),z(b),z(t)] for l,t,r,b in points[key]]
              for name,key in opening_sources.items()}
    b=points['mur_belvedere']
    belvedere=dict(x=x(b['x_plan']),y=list(map(y,b['facade_u'])),sol=z(b['pied_v']),
                   mur=z(b['mur_v']),sommet=z(b['piliers_v']),
                   piliers=[[y(l),y(r)] for l,r in b['piliers_u']])
    if 'bandeau_v' in b:
        belvedere.update(bandeau=list(reversed([z(v) for v in b['bandeau_v']])),
                         piliers_bas=[[y(l),y(r)] for l,r in b['piliers_bas_u']])
    if data['reperes_utilisateur']['page_5']['pied_cote_6_m'] == 'sol_nu' and 'bandeau' in belvedere:
        belvedere['cotes_a2'] = {key: belvedere[key] for key in ('bandeau', 'mur', 'sommet')}
        sol = belvedere['sol']
        bandeau = sol + mesures['sous_bandeau_mur_p5']
        sommet = bandeau + mesures['du_bandeau_au_sommet_p5']
        bas_a2, haut_a2 = belvedere['bandeau']
        belvedere['mur'] = float(np.interp(belvedere['mur'], [haut_a2, belvedere['sommet']], [bandeau, sommet]))
        belvedere.update(bandeau=[bandeau - (haut_a2 - bas_a2), bandeau], sommet=sommet)
    if data['reperes_utilisateur']['page_5'].get('mur_amont_similaire'):
        belvedere['x_mur_amont'] = x(data['reperes_mur_p5']['bord_amont_plan_u'])
    result=dict(traits_plan=count,volumes=volumes,belvedere=belvedere,baies_atelier=openings,
                profondeur_baies=rules['profondeur_baies_atelier_m'],
                epaisseur_mur=rules['epaisseur_mur_belvedere_m'],saillie=rules['saillie_piliers_m'],
                vestiges=[[[x(u),plan_y(v)] for u,v in line] for line in points['vestiges_plan']],
                echelle_z=z_scale,ecarts_raccords_profil_px=(2*ties[:,0]+offset-ties[:,1]).tolist(),
                dimensions_graphiques_halle_m=[(xe-x0)*paper*200,(ve-v0)*paper*200,
                    (right-left)*z_scale,z(points['facade_halle']['faite_v'])],
                observations=data['reperes_photo9_largeur1008'])
    grand, bas = volumes[-2:]
    a, b = page10['plateforme_a'], page10['petit_pignon_b']
    (u_gauche, v_seuil), (u_droite, _) = b['ouverture_uv']
    y_mur = plan_y(mur_plateforme[1] if mur_plateforme else v_seuil)
    # Le faible pendage signalé sur place reste à mesurer. A est horizontale dans le modèle.
    niveau = grand['profil'][0][1] - mesures['egout_au_dessus_plateforme_p10']
    z_faitage = niveau + mesures['petit_pignon_p10']['sommet_depuis_plateforme']
    z_traverse = niveau + mesures['petit_pignon_p10']['traverse_depuis_plateforme']
    y_rive, z_rive = bas['profil'][0]
    y_faite, z_faite = bas['profil'][1]
    recul_par_metre = (y_faite - y_rive) / (z_faite - z_rive)
    raccord_faitage = y_rive + (z_faitage - z_rive) * recul_par_metre
    raccord_rive = y_rive + (z_traverse - z_rive) * recul_par_metre
    result['plateforme_p10'] = dict(
        x=list(map(x,a['intervalle_u'])), y_bord=plan_y(a['bord_exterieur_v']),
        y_nu_exterieur=y_mur, niveau=niveau, ouverture_x=list(map(x,[u_gauche,u_droite])),
        faitage=z_faitage,traverse=z_traverse,raccord_faitage=raccord_faitage,
        raccord_rive=raccord_rive,profondeur=raccord_faitage-y_mur)
    if mur_plateforme:
        result['plateforme_p10']['y_nu_interieur'] = plan_y(mur_plateforme[0])
    fenetre = mesures['fenetre_p8']
    baies = points['baies_long_pan_p8_ordre_photo_u']
    result['baies_long_pan_p8'] = dict(
        x=[list(map(x, intervalle)) for intervalle in baies],
        allege=fenetre['allege'], linteau=fenetre['allege'] + fenetre['hauteur'])
    if 'porte_p2' in points:
        porte = points['porte_p2']
        volume = next(v for v in volumes if v['nom'] == porte['volume'])
        seuil_x = list(map(x, porte['jambages_u']))
        seuil = float(np.interp(np.mean(seuil_x), *np.asarray(volume['sol_xz']).T))
        y_ext, y_int = map(plan_y, porte['jambages_v'])
        result['porte_p2'] = dict(volume=porte['volume'], x=seuil_x, seuil=seuil,
            linteau=seuil + mesures['hauteur_porte_p2'], profondeur=y_ext - y_int,
            retrait_nu_a2=volume['y'][1] - y_ext)
        if 'long_pan_u' in porte:
            result['porte_p2'].update(long_pan_x=list(map(x,porte['long_pan_u'])), y_nu=y_ext)
    if 'auvent' in points:
        a=points['auvent']
        eg_g,eg_d,eg_v=a['egout_est']
        ar_g,ar_d,ar_v=a['raccord_est']
        profil_haut,profil_bas=a['profil_v']
        poutre_haut,poutre_bas=a['hauteur_poutre_v']
        muret_haut,muret_pied=a['muret_est_v']
        bas=next(v for v in volumes if v['nom']=='Pignon bas intermédiaire')
        result['auvent']=dict(
            x_raccord=bas['x'][1], x_egout=x(a['profil_egout_u']),
            longueur_profil=x(a['profil_egout_u'])-x(a['profil_raccord_u']),
            y_egout=[y(eg_g),y(eg_d)], y_raccord=[y(ar_g),y(ar_d)],
            montee=z(ar_v)-z(eg_v), montee_profil=2*(profil_bas-profil_haut)*z_scale,
            poteaux=[[y(g),y(d)] for g,d in a['poteaux_est']],
            hauteur_poutre=(poutre_bas-poutre_haut)*z_scale,
            hauteur_muret=(muret_pied-muret_haut)*z_scale)
    return result
