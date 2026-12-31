"""Plan A3 cliquable. Les positions sont des repères graphiques en mètres locaux."""
from pathlib import Path
import csv,math
from xml.etree import ElementTree as ET
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parents[1]
folder=root/'sources/photos'
with (folder/'inventaire.csv').open(encoding='utf-8-sig') as file:
    photos={int(r['numero']):r for r in csv.DictReader(file,delimiter=';')}
# Numéro, légende, station ou bord de cadre, cible, décalage graphique de la pastille (mm).
views=[
(1,'Halle · pignon aval',65.3,6.77,52.66,6.5,0,0),
(2,'Entrée de l’auvent',58,-6,46.54,-5.5,0,0),
(3,'Halle · angle aval',61,16,50,11,0,0),
(4,'Long pan · côté amont',38,19,38,13,0,0),
(5,'Halle depuis le versant',27,19,43,9,0,0),
(6,'Plateforme sud',35.52,-26.81,35,-15,0,0),
(7,'Plateforme et auvent',38.8,-20.4,45,-10,0,0),
(8,'Belvédère · côté cour',19.4,-20,32,-14.5,0,0),
(9,'Belvédère · vue haute',9,-25,19,-15,0,0),
(10,'Belvédère · face aval',32.2,-19.35,22,-17.8,0,0),
(11,'Accès au platelage',-9,-16,-4,-6,0,0),
(12,'Platelage vers l’amont',2.25,-5.62,-6,-7.3,10,5),
(13,'Platelage vers l’aval',-2.27,-7.45,3,-3.85,-6,10),
(14,'Seuil du corps haut',-3.08,4.4,-3.08,-.52,0,0),
(15,'Haut du muret vers l’aval',-.65,1.3,6,1.45,0,0),
(16,'Muret · contre-plongée',10.7,9.3,2.4,1.5,7,5),
(17,'Muret · vue large',10.7,9.3,1,3.55,-4,-9),
(18,'Corps haut en gradins',-12,11,0,-.52,0,0),
(19,'Vestiges au nord',22,15,19.24,6.13,0,0),
(20,'Ensemble du site',-1,-26.8,15,-9,0,0)]
assert {v[0] for v in views}==set(photos)==set(range(1,21))
ink='#183338';teal='#00695F';red='#B6421D';blue='#225583';paper='#F6F6EF';white='#FFFFFF'
c=Canvas(str(root/'output/pdf/Bocard-plan-20-photos.pdf'),pagesize=(420*mm,297*mm))
c.setTitle('Le Bocard | Plan des 20 photographies');c.scale(mm,mm)
for f in ['Regular','Bold']:pdfmetrics.registerFont(TTFont(f,f'/usr/share/fonts/truetype/noto/NotoSans-{f}.ttf'))
def text(x,y,s,size=3.4,color=ink,b=False,align='left'):
    c.setFillColor(color);c.setFont('Bold' if b else 'Regular',size)
    getattr(c,{'left':'drawString','center':'drawCentredString','right':'drawRightString'}[align])(x,297-y,s)
def path(pts,col,w=.25,fill=None):
    p=c.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x,297-y)
    c.setStrokeColor(col);c.setLineWidth(w)
    if fill:c.setFillColor(fill);p.close()
    c.drawPath(p,stroke=bool(w),fill=bool(fill))
def box(x,y,w,h,col):
    c.setFillColor(col);c.rect(x,297-y-h,w,h,stroke=0,fill=1)
def dot(x,y,r,col,border=white):
    c.setFillColor(col);c.setStrokeColor(border);c.setLineWidth(.48);c.circle(x,297-y,r,fill=1,stroke=1)
def xy(x,y):return (109+4*x,117-4*y)
def link(n,x,y,w,h):
    f=photos[n]['fichier'];assert (folder/f).is_file()
    c.linkURL('https://github.com/ReYZhiA/archi-agentic/blob/work/sources/photos/'+f,(x,297-y-h,x+w,297-y),relative=1,thickness=0)
text(14,12,'MINES DE SENTEIN     /     BOCARD     •     BÂTIMENT 06',3.3,teal,True)
text(14,25,'Les 20 prises de vue',8.4,ink,True)
text(406,12,'PLAN DE REPÉRAGE     /     1:250 SUR A3',3.3,teal,True,'right')
text(406,24,'Cliquer sur un numéro ou une légende pour ouvrir la photo.',3.7,ink,False,'right')
box(14,32,392,203,paper)
for a,b,u,v in [(-13.93,2.56,-5.16,-.52),(2.56,13.39,-14.13,-.032),(13.39,21.8,-14.27,1.05),(21.8,33.88,-14.28,2.61),(33.88,42.15,-14.28,0),(32.96,52.66,0,13),(42.15,46.54,-10,-1.18),(17.2,22.12,-20.74,-14.27),(22.36,41.39,-15.15,-14.28)]:
    box(*xy(a,v),(b-a)*4,(v-u)*4,'#D9E7E2' if u>-14.29 else '#B6D7CC')
path([xy(-3.79,-7.66),xy(-3.79,-5.16),xy(2.56,-5.16)],teal,.35,'#9FCDC1')
for l in ET.parse(root/'modele/plan-laverie.svg').iter('{http://www.w3.org/2000/svg}line'):
    path([xy(52.66085+float(l.get('x'+i)),float(l.get('y'+i))) for i in '12'],'#526966',.25)
# Murette du modèle de détail (terrain_mur_nord.py), côté des vues 14 à 17.
box(*xy(.27264,9.56871),4*(.780775-.27264),4*(9.56871+.52),'#719792')
text(108,76,'Muret',3.05,teal,True,'right')
for x,y,s in [(-8,-3,'Corps haut'),(8.7,-8,'Broyeur'),(17.6,-7,'Cuves'),(27.5,-6,'Grand pignon'),(38,-6,'Pignon bas'),(44.4,-5.5,'Auvent'),(43,6,'Halle'),(25.5,7,'Vestiges'),(15,-17.7,'Belvédère'),(-8,-8,'Platelage'),(31,-12,'Plateforme sud')]:
    w=pdfmetrics.stringWidth(s,'Bold',3.05);u,v=xy(x,y)
    box(u-w/2-1.3,v-3,w+2.6,5.6,white);text(u,v+1,s,3.05,ink,True,'center')
text(22,116,'AMONT',3.4,teal,True);text(397,116,'AVAL',3.4,teal,True,'right')
text(390,43,'N',4,ink,True,'center');path([(390,46),(386.8,59),(390,56),(393.2,59)],ink,.3,ink)
for i in range(5):box(22+i*8,225,8,1.6,ink if not i%2 else '#A8B9B2')
for i in (0,5,10):text(22+4*i,223,str(i)+(' m' if i==10 else ''),3.1)
def color(n):return blue if n in (5,20) else red
for n,label,x,y,a,b,dx,dy in views:
    x,y=xy(x,y);a,b=xy(a,b);d=math.hypot(a-x,b-y);u=(a-x)/d;v=(b-y)/d
    end=min(d,8.5 if n in (12,13) else 34 if n in (5,20) else 25);col=color(n)
    def p(i,j=0):return (x+i*u-j*v,y+i*v+j*u)
    for k,w in [(white,2.45),(col,1.18)]:
        path([p(0),p(end-3)],k,w)
        path([p(end),p(end-5,2.35),p(end-5,-2.35)],k,.95 if k==white else 0,k)
    if dx or dy:
        path([(x,y),(x+dx,y+dy)],col,.45);dot(x,y,1.2,col)
for n,label,x,y,a,b,dx,dy in views:
    x,y=xy(x,y);x+=dx;y+=dy;col=color(n)
    dot(x,y,5.05,col);text(x,y+1.32,f'{n:02}',3.7,white,True,'center');link(n,x-5,y-5,10,10)
    r=14+98*((n-1)//5);t=254+7.65*((n-1)%5)
    text(r,t,f'{n:02}',3.5,col,True);text(r+8,t,label,3.5);link(n,r,t-4,86,6)
text(14,243,'Positions indicatives • flèche dans le sens du regard • 16 et 17 au même point.',3.35,ink,True)
text(406,243,'05 et 20   /   Vues lointaines ramenées en bord de plan.',3.35,blue,True,'right')
c.showPage();c.save()
