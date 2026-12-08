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
            width=[y(l),y(r)]
        else:
            width=list(map(y,a['largeur_est_u']))
            roof=[[s,z(v)] for s,v in zip(span,a['toiture_est_v'])]
        volumes.append(dict(nom=a['nom'],x=span,y=width,sol_xz=ground,toit=a['toit'],profil=roof))
    opening_sources={'Atelier amont':'baies_atelier_amont','Atelier médian':'baies_atelier_median',
                     'Grand pignon intermédiaire':'ouvertures_atelier'}
    openings={name:[[y(l),y(r),z(b),z(t)] for l,t,r,b in points[key]]
              for name,key in opening_sources.items()}
    b=points['mur_belvedere']
    belvedere=dict(x=x(b['x_plan']),y=list(map(y,b['facade_u'])),sol=z(b['pied_v']),
                   mur=z(b['mur_v']),sommet=z(b['piliers_v']),
                   piliers=[[y(l),y(r)] for l,r in b['piliers_u']])
    return dict(traits_plan=count,volumes=volumes,belvedere=belvedere,baies_atelier=openings,
                profondeur_baies=rules['profondeur_baies_atelier_m'],
                epaisseur_mur=rules['epaisseur_mur_belvedere_m'],saillie=rules['saillie_piliers_m'],
                vestiges=[[[x(u),plan_y(v)] for u,v in line] for line in points['vestiges_plan']],
                echelle_z=z_scale,ecarts_raccords_profil_px=(2*ties[:,0]+offset-ties[:,1]).tolist(),
                dimensions_graphiques_halle_m=[(xe-x0)*paper*200,(ve-v0)*paper*200,
                    (right-left)*z_scale,z(points['facade_halle']['faite_v'])],
                observations=data['reperes_photo9_largeur1008'])
