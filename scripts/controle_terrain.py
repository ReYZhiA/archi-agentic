"""Après terrain.py, exécuter avec l'environnement bocard (PyMuPDF, Pillow, numpy)."""
from pathlib import Path
import fitz,io,json
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
out=root/'rendus'
d=json.loads((root/'modele/ajustement.json').read_text())
ink='#23373c';rust='#974420';paper='#fbfaf7'
def label(x,y,t,size=24,color=ink,bold=False,anchor='lm'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoSans-'+('Bold' if bold else 'Regular')+'.ttf',size)
    draw.text((x,y),t,font=f,anchor=anchor,fill=color)
def badge(x,y,t):
    draw.rounded_rectangle((x-11,y-22,x+11+len(t)*13,y+22),8,fill=paper)
    label(x,y,t,20,rust,True)
for k,title in [('vue','Le Bocard dans la pente'),('plan','Zones à relever sur place'),('detail','Plateforme sud et seuil de la halle'),('sud','Façade sud et terrain au premier plan')]:
    raw=Image.open('/tmp/bocard-'+k+'.png')
    page=Image.new('RGB',(1800,raw.height+238),paper)
    draw=ImageDraw.Draw(page)
    page.paste(raw,(0,142),raw.getchannel('A'))
    label(64,39,'MINES DE SENTEIN     /     BOCARD     •     BÂTIMENT 06',19,rust,True)
    label(62,92,title,44,ink,True)
    label(1735,85,'Niveaux en mètres    /    Seuil Est  ±0,00',24,ink,False,'rm')
    label(1735,120,'Cotes photo relatives • niveaux recalés sur la maquette • relief orange hypothétique',20,rust,False,'rm')
    for x,col,txt in [(65,'#419b86','Contact issu des photos'),(585,'#e1cfa6','Raccord estimé'),(1050,'#ef995c','Données manquantes • relief supposé')]:
        y=page.height-60
        draw.rectangle((x,y-13,x+55,y+13),col)
        if x==1050:
            for a in range(4):draw.line((x+3+a*13,y+12,x+11+a*13,y-12),rust,2)
        label(x+75,y,txt,24,ink,True)
    if k=='plan':
        for x,y,t in [(-14,6,'?  Amont'),(2,10,'?  Versant nord'),(22,7,'?  Vestiges'),(-6,-18,'?  Talus sud'),(27,-22.7,'?  Cour'),(50,-17,'?  Aval')]:
            badge(900+(x-21)*1800/85,717-(y+3.5)*1800/85,t)
        for x,y,txt in [(-8,-10.7,'P. 26   +15,49'),(26,-17.5,'P. 10   +2,28 à +2,01'),(54,5,'P. 9'),(46,16,'P. 8')]:
            label(900+(x-21)*1800/85,717-(y+3.5)*1800/85,txt,19,ink,True)
    page.save(out/('terrain-'+k+'.png'))
doc=fitz.open(root/'sources/Bocard.pdf')
page=Image.new('RGB',(1128,1220),paper);draw=ImageDraw.Draw(page)
label(60,47,'Vérification des contacts sur les photos',36,ink,True)
label(60,100,'Turquoise   /   pied projeté du modèle      •      Jaune   /   pointages photographiques',22)
for n,y in [(9,190),(10,685)]:
    src=Image.open(io.BytesIO(doc.extract_image(doc[n-1].get_images()[0][0])['image'])).resize((1008,756))
    page.paste(src.crop((0,235,1008,625)),(60,y))
    c=d['camera' if n==9 else 'camera_p10']
    if n==9:
        pts=[[0,.57,0],[6.5,0,0],[13,0,0]]
        obs=json.loads((root/'modele/releve.json').read_text())['estimees']['controles_p9']
        anchors=(np.array([obs['sol_'+k] for k in ('gauche','centre','droit')])*[1425/1155,740/600]+[575,720])*1008/2600
        label(60,y-35,'09    Pignon Est    /    Sol à gauche +0,57 m, seuil et côté droit ±0,00',23,ink,True)
    else:
        pts=[[52.66085+(u-1190)*19.7/300,-15.14667,2.712301-h] for u,h in d['profil_ressauts_plateforme_p10'][1:4]]
        anchors=[v['observe_px_1008'] for v in c['controle_ressauts'].values()]
        label(60,y-35,'10    Plateforme sud    /    Les points jaunes repèrent le dessus de la plateforme',23,ink,True)
    def project(p):
        v=np.array(p)@np.array(c['R']).T+c['t']
        return v[:,:2]/v[:,2:]*c['f']*1008/c['resolution'][0]+[504,378]
    def xy(p):return [(x+60,b+y-235) for x,b in p]
    proj=project(pts)
    draw.line(xy(proj),'#003b3c',6);draw.line(xy(proj),'#33ffea',3)
    if n==10:
        top=project([[x,b,2.712301] for x,b,z in pts])
        for a,b in zip(xy(proj),xy(top)):draw.line([a,b],'#33ffea',2)
        print('Écarts au-dessus des ressauts (px)',np.linalg.norm(top-anchors,axis=1))
    else:print('Écarts pied Est (px)',np.linalg.norm(proj-anchors,axis=1))
    for a,b in xy(anchors):draw.ellipse((a-5,b-5,a+5,b+5),'#ffdf55',ink,2)
label(60,1120,'Les trois ressauts mesurent 0,43 m, 0,55 m et 0,70 m. La végétation masque une partie du pied.',20)
label(60,1164,'Les écarts de projection montrent les limites du calage, surtout à gauche de la photo 10.',20,rust,True)
page.save(out/'terrain-photos.png')
