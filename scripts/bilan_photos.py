"""Plan de terrain A3, à partir des murs A2 et du repère métrique Blender."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import hypot
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parents[1]
c=Canvas(str(root/'output/pdf/Bocard-zones-a-preciser.pdf'),pagesize=(420*mm,297*mm))
c.setTitle('Bocard | Prises de vue et relevé du terrain extérieur')
for f in ['Regular','Bold']:
    pdfmetrics.registerFont(TTFont(f,f'/usr/share/fonts/truetype/noto/NotoSans-{f}.ttf'))
ink='#17343b'; blue='#16587D'; red='#B44420'; green='#007565'; grey='#496166'; pale='#E4EBE9'; white='#ffffff'
def t(x,y,s,size=3.45,col=ink,b=False,align='left'):
    f='Bold' if b else 'Regular'
    c.setFont(f,size);c.setFillColor(col)
    getattr(c,{'left':'drawString','right':'drawRightString','center':'drawCentredString'}[align])(x,297-y,s)
def path(pts,col=ink,w=.3,fill=None):
    p=c.beginPath()
    for i,(x,y) in enumerate(pts):(p.lineTo if i else p.moveTo)(x,297-y)
    c.setLineWidth(w);c.setStrokeColor(col)
    if fill:c.setFillColor(fill);p.close()
    c.drawPath(p,stroke=bool(w),fill=bool(fill))
def box(x,y,w,h,col):
    c.setFillColor(col);c.rect(x,297-y-h,w,h,stroke=0,fill=1)
def dot(x,y,r,col,border=white):
    c.setFillColor(col);c.setStrokeColor(border);c.setLineWidth(.48);c.circle(x,297-y,r,fill=1,stroke=1)
def badge(x,y,n,col,r=4.4):
    dot(x,y,r,col);t(x,y+1.35,str(n),3.85,white,True,'center')
def head(n,title,info):
    c.scale(mm,mm)
    t(14,12,'MINES DE SENTEIN     /     BOCARD    •    BÂTIMENT 06                                      RELEVÉ EXTÉRIEUR',3.2,green,True)
    t(406,12,f'{n}   /   2',3.4,ink,True,'right')
    t(14,24,title,7.4,ink,True)
    t(406,23,info,3.55,grey,False,'right')
    path([(14,29),(406,29)],ink,.4)
def xy(x,y):return (121+4.4*x,125-4.4*y)
def rect(a,b,u,v,fill):box(*xy(a,v),(b-a)*4.4,(v-u)*4.4,fill)
head(1,'Terrain extérieur • où manque-t-il des données ?', '8 photos comparées au relevé initial')
# 4,4 mm/m ; seules les distances graphiques relatives servent au repérage.
box(14,34,392,206,'#F7F7F2')
# Secteurs de lecture indicatifs, sans présumer du contour des talus.
for a,b,u,v in [(-14,2.56,-13,-5.16),(33,55,13,16),(52.66,59,-3,13),(42.15,52.66,-13,0),(22.35,42.15,-20,-14.27)]:
    rect(a,b,u,v,'#FBE6BE')
for a,b,u,v in [(-14,2.56,-.52,4),(2.56,13.4,0,6),(13.4,22,1.05,9),(19,27,3,12),(2.56,22.35,-22,-14.13)]:
    rect(a,b,u,v,'#F4C9BE')
for a,b,u,v in [(-13.93,2.56,-5.16,-.52),(2.56,13.39,-14.13,0),(13.39,21.8,-14.27,1.05),(21.8,33.88,-14.28,2.61),(33.88,42.15,-14.28,0),(32.96,52.66,0,13),(42.15,46.54,-10,-1.18)]:
    rect(a,b,u,v,pale)
rect(22.36,41.39,-15.15,-14.28,'#96C6B9')
path([xy(-3.79,-7.66),xy(-3.79,-5.16),xy(2.56,-5.16)],green,.25,'#96C6B9')
for line in ET.parse(root/'modele/plan-laverie.svg').iter('{http://www.w3.org/2000/svg}line'):
    path([xy(52.66085+float(line.get('x'+i)),float(line.get('y'+i))) for i in '12'],'#607579',.23)
def name(x,y,s):
    w=pdfmetrics.stringWidth(s,'Bold',3.15);u,v=xy(x,y)
    box(u-w/2-1.6,v-3.1,w+3.2,5.9,white);t(u,v+1,s,3.15,ink,True,'center')
for v in [(-6,-3,'Corps haut'),(8,-7,'Broyeur'),(17.6,-7,'Cuves'),(27.5,-6,'Grand pignon'),(38,-6,'Pignon bas'),(44.4,-5.5,'Auvent'),(43,6,'Halle'),(26,6,'Vestiges'),(15,-18.5,'Belvédère'),(-9,-8,'Platelage'),(32,-12,'Plateforme sud')]:name(*v)
points=[('A',52.66,7.765,8,0),('B',46.54,-10,8,3),('C',41.17,-15.15,4,7),('D',33.22,-15.15,-1,12),('E',27.64,-15.15,-9,3),('F',22.26,-20.74,-8,6),('G',10,-14.13,-9,6),('H',-3.79,-7.66,9,7),('I',-3.08,-.52,0,-9),('J',13.39,1.05,9,-4),('K',19.24,6.13,-8,0),('L',50.58,13,9,-4)]
for letter,x,y,dx,dy in points:
    x,y=xy(x,y);path([(x,y),(x+dx,y+dy)],green,.4);dot(x,y,1.34,green);badge(x+dx,y+dy,letter,green,3.82)
t(376,92,'±0,00',3.5,green,True,'center')
t(20,44,'AMONT',3.5,grey,True);t(400,44,'AVAL  /  EST',3.5,grey,True,'right')
for i in range(5):box(22+i*8.8,229,8.8,1.7,ink if i%2==0 else '#B6C5C5')
for i in [0,2,5]:t(22+i*8.8,227,str(i*2)+(' m' if i==5 else ''),3.1)
t(398,233,'Fond de plan A2 et maquette Bocard • accès à vérifier sur place',3,grey,False,'right')
def note(x,y,txt,col):
    t(*xy(x,y),txt,3.55,col,True,'center')
note(9,-20.4,'1   Talus et pied des murs',red)
note(5,3.25,'2   Pied des ateliers',red)
note(23.6,10,'3   Talus',red)
note(39,14.05,'Long pan',ink)
note(36,-19,'Cour',ink)
note(-7,-12,'Accès haut',ink)
for x,col,st in [(14,'#F4C9BE','Sol masqué ou hors champ'),(155,'#FBE6BE','Sol visible par endroits, niveaux à relier'),(320,'#007565','Points du plan initial')]:
    box(x,248,8,5,col);t(x+11,252,st,3.65,ink,True)
t(14,266,'À photographier en priorité • Vue 4 entre F et G, puis vues basses entre I et J et de chaque côté du mur K.',4,red,True)
t(14,276,'À mesurer en priorité • Partir du seuil A (±0,00), passer par B et rejoindre C, D et E. Relier ensuite le platelage H à ce même zéro.',3.8,ink,True)
t(14,286,'Les aplats situent les secteurs à vérifier. Leurs limites ne représentent pas des ruptures de pente mesurées. Les zones sans couleur restent à contrôler.',3.38,grey)
c.showPage()
head(2,'Ce que montrent les huit photos','Les numéros de vues renvoient au plan de prises de vue')
from reportlab.lib.utils import ImageReader
items=[
('01-halle-pignon-aval.jpg','Vue 1 • Halle  /  A','Même cadrage que la page 9. Le parvis remonte','vers l’auvent. On voit la porte et les deux angles.','Relever les deux angles par rapport au seuil A','et le dénivelé jusqu’à la dalle de l’auvent.'),
('02-auvent-entree.jpg','Vue 1 • Auvent  /  B','La vue de face distingue la dalle, les murets','et la bordure oblique du premier plan.','Mesurer le dessus de dalle et le sol à ses deux','coins. Localiser le ressaut de 25 cm de la p. 6.'),
('06-plateforme-sud.jpg','Entre 2 et 3 • Plateforme  /  C D E','Même cadrage que la page 10. Les hauteurs','connues sont de 70, 55 et 43 cm de C vers E.','Relier le haut du bord à A, situer les ressauts','et relever le sol à 2 et 5 m vers la cour.'),
('11-bois-acces.jpg','Vue 5 • Accès haut  /  H','Même cadrage que la page 26. On voit le bois,','la trémie et le garde-corps. Le bas reste masqué.','Mesurer le dénivelé entre le bois et le seuil bas,','ainsi que la largeur du passage côté terre.'),
('12-bois-vers-amont.jpg','Depuis H • Vers l’amont','Le chemin longe le platelage. Le contact semble','presque de niveau sur une partie du bord.','Vérifier aux deux bouts la différence terre–bois','et relever la première rupture du talus.'),
('18-corps-haut-gradins.jpg','Entre 6 et 7 • Corps haut  /  I J','Les volumes en gradins sont lisibles. Les ronces','masquent le pied du mur en pierre.','Photographier de côté le pied des murs. Relever','le seuil I, le sol en J et les changements de pente.'),
('19-vestiges-nord.jpg','Vers la vue 8 • Vestiges  /  K','Le mur de pierre se distingue à droite. Son pied','et le raccord aux ateliers restent masqués.','Identifier le mur sur le plan. Relever la terre de','chaque côté et la distance à la façade.'),
('05-halle-vue-haute.jpg','Vue éloignée 7–8 • Halle  /  L','On distingue la bande de sol sous les baies, la','trémie jaune et la pente au premier plan.','Relier L à A et mesurer le pied des trois baies,','puis le début du talus vers la trémie jaune.')]
base=root/'sources/photos'
for i,(file,title,a,b,d,e) in enumerate(items):
    x=14+(i%2)*199;y=36+(i//2)*58
    path([(x,y+53),(x+193,y+53)],'#bdcbc9',.22)
    photo=base/file
    from PIL import Image
    import io
    thumb=Image.open(photo);thumb.thumbnail((850,850));data=io.BytesIO();thumb.save(data,'JPEG',quality=90);data.seek(0)
    c.drawImage(ImageReader(data),x,297-y-48,62,47,preserveAspectRatio=True)
    t(x+66,y+8,title,4.35,ink,True)
    for j,st in enumerate((a,b,d,e)):
        t(x+66,y+18+j*6.2+(4 if j>1 else 0),st,3.6,grey if j<2 else green,j>=2)
t(14,276,'Vue 4 manquante dans cette série • Cadrer ensemble le pied du broyeur, le talus et le mur du belvédère, puis prendre une vue de profil.',3.85,red,True)
t(14,286,'Les vues sont localisées d’après tes indications. Mesurer les reculs à l’horizontale depuis un repère fixe. Si un point est inaccessible, le signaler sur le plan.',3.45,grey)
c.save()
