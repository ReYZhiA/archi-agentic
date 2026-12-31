"""Plan de terrain A3, à partir des murs A2 et du repère métrique Blender."""
from pathlib import Path
from xml.etree import ElementTree as ET
from math import hypot
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parents[1]
c=Canvas(str(root/'output/pdf/Bocard-releve-terrain.pdf'),pagesize=(420*mm,297*mm))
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
head(1,'Où prendre les photos ?', 'Plan de repérage • implantation indicative • orientation de la maquette')
# 4,4 mm/m ; seules les distances graphiques relatives servent au repérage.
box(14,34,392,206,'#F7F7F2')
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
def arrow(x,y,a,b,n):
    x,y=xy(x,y);a,b=xy(a,b);l=hypot(a-x,b-y);u=(a-x)/l;v=(b-y)/l
    color=red if n<=5 else blue
    def p(i,j):return (x+i*u-j*v,y+i*v+j*u)
    end=l-3
    path([p(4,0),p(end-3,0)],color,.92)
    path([p(end,0),p(end-5,2.25),p(end-5,-2.25)],color,0,color)
    badge(x,y,n,color,5.25)
for v in [(60,-6,51,0,1),(47,-21,34,-15.15,2),(24,-23,30,-15.15,3),(8,-22,13,-14.2,4),(-11,-16,-4,-8,5),(-17,6,-5,-.5,6),(6,11,12,0,7),(30.5,16,20,4,8),(51,19,42,13,9)]:arrow(*v)
points=[('A',52.66,7.765,8,0),('B',46.54,-10,8,3),('C',41.17,-15.15,4,7),('D',33.22,-15.15,-1,12),('E',27.64,-15.15,-9,3),('F',22.26,-20.74,-8,6),('G',10,-14.13,-9,6),('H',-3.79,-7.66,9,7),('I',-3.08,-.52,0,-9),('J',13.39,1.05,9,-4),('K',19.24,6.13,-8,0),('L',50.58,13,9,-4)]
for letter,x,y,dx,dy in points:
    x,y=xy(x,y);path([(x,y),(x+dx,y+dy)],green,.4);dot(x,y,1.34,green);badge(x+dx,y+dy,letter,green,3.82)
t(376,92,'±0,00',3.5,green,True,'center')
t(20,44,'AMONT',3.5,grey,True);t(400,44,'AVAL  /  EST',3.5,grey,True,'right')
for i in range(5):box(22+i*8.8,229,8.8,1.7,ink if i%2==0 else '#B6C5C5')
for i in [0,2,5]:t(22+i*8.8,227,str(i*2)+(' m' if i==5 else ''),3.1)
t(398,233,'Fond de plan A2 et maquette Bocard • accès à vérifier sur place',3,grey,False,'right')
for x,n,col,txt in [(19,'1',red,'1 à 5   •   Vues prioritaires'),(144,'6',blue,'6 à 9   •   Vues complémentaires'),(284,'A',green,'A à L   •   Points à mesurer')]:
    badge(x,251,n,col);t(x+8,252.3,txt,3.9,ink,True)
t(14,266,'Place-toi au rond numéroté et vise dans le sens de la flèche. Le petit point vert indique l’emplacement précis de la cote.',3.85,ink,True)
t(14,276,'À chaque station, prends une vue large puis deux vues décalées qui se recouvrent. Garde le pied du mur, le sol et un repère de taille connue dans le cadre.',3.55)
t(14,286,'Les positions sont indicatives. Reste sur un accès autorisé et stable. Si la vue est bloquée, décale-toi et marque ta position réelle sur le plan.',3.55,grey)
c.showPage()
head(2,'Quelles cotes relever ?', 'Date   ____________________        Équipe   __________________________')
t(14,40,'Prendre le milieu du seuil Est de la halle (A) pour zéro. Relever les dénivelés en mètres, positifs vers le haut et négatifs vers le bas.',3.9,ink,True)
t(14,49,'Si le seuil est hors de vue, passer par un point fixe commun à deux mesures. Noter le point de départ de chaque dénivelé local et photographier le repère.',3.48,grey)
box(14,56,392,10,ink)
for x,st in [(18,'Vue'),(38,'À cadrer'),(131,'Cotes manquantes  /  sol nu au pied du mur'),(322,'Mesures en m  /  notes')]:t(x,62.6,st,3.5,white,True)
rows=[
('Seuil Est et angle de l’auvent','Relier le parvis à la dalle et au poteau.','A = 0. Mesurer le sol aux deux angles du pignon et en B.','En B, relever aussi le dessus de dalle et le sol à 2 m du bord.','B ______    dalle ______','Angles ______ / ______'),
('Plateforme depuis l’aval','Montrer le retour vers l’auvent.','En C et D, mesurer le dessus du bord puis le sol juste dessous.','Vérifier où se trouve la marche de 25 cm de la photo 6.','C haut ____   sol ____','D haut ____   sol ____'),
('Plateforme depuis le belvédère','Recouper la vue 2 au milieu du bord.','En E, relever le haut et le pied. Mesurer les distances C–D et D–E.','En C, D et E, relever aussi le sol à 2 m et 5 m vers la cour.','E haut ____   sol ____','CD ______   DE ______'),
('Talus sous le broyeur','Inclure le mur de brique et son pied.','Relever F et G, puis le haut et le bas du talus entre eux.','À chaque rupture, noter le recul horizontal et le dénivelé.','F ______    G ______','Recul ____   ΔZ ____'),
('Accès au platelage sud','Montrer le contact terre / bois.','En H, relever le bois et la terre à son bord. Suivre la diagonale','jusqu’à la pointe. Mesurer le sol à 2 m et 5 m vers le talus.','H bois ____   sol ____','2 m ____    5 m ____'),
('Porte amont de la photo 2','Voir les deux angles du corps haut.','En I, mesurer le seuil et le sol devant la porte. Relever les deux','angles du mur et le sol à 2 m perpendiculairement à la façade.','I seuil ____   sol ____','Angles ____ / ____'),
('Façade nord des ateliers','Voir les changements de niveau.','En J, relever le pied du décrochement et les pieds des baies','voisines. Noter la position et la hauteur des ressauts vers I.','J ______   ΔZ ______','Distance ______'),
('Vestiges et façade arrière','Inclure le retour du mur isolé.','En K, relever le sol des deux côtés du mur et le niveau du sol','au pied du grand pignon. Mesurer la distance entre les deux.','K ext. ____   int. ____','Pignon ____   dist. ____'),
('Long pan de la halle, photo 8','Inclure la petite fenêtre et l’angle Est.','En L, relever le sol sous la fenêtre et la hauteur de son appui.','Relever le pied des deux autres baies et le sol à 2 m du mur.','L sol ____   appui ____','Baies ____ / ____')]
for i,row in enumerate(rows):
    y=66+i*20
    if i%2==0:box(14,y,392,20,'#EFF3F1')
    badge(23,y+10,i+1,red if i<5 else blue)
    for x,k in [(38,0),(131,2),(322,4)]:
        for j in [0,1]:
            st=row[k+j];size=min(3.55,(92 if k==0 else 186 if k==2 else 81)/pdfmetrics.stringWidth(st,'Bold' if k==j==0 else 'Regular',1))
            t(x,y+8+6*j,st,size,ink if k!=4 else green,k==j==0)
    path([(14,y+20),(406,y+20)],'#B7C7C4',.16)
t(14,257,'Si tu manques de temps, privilégie la liaison A–B–C–D–E, puis F–G et H.',4,red,True)
t(14,267,'Pour les profils, mesure les reculs à l’horizontale depuis le mur ou le bord, jamais le long de la pente. Note la distance réelle si 2 m ou 5 m sont inaccessibles.',3.45)
t(14,276,'Sur la photo 10, les ressauts mesurent 70 cm en C, 55 cm en D et 43 cm en E. Il manque leur position exacte et le niveau du bord par rapport à A.',3.45)
t(14,286,'Nomme les photos par station, par exemple 03a, 03b et 03c. Ajoute un croquis coté des ruptures et signale les points inaccessibles.',3.45,grey)
c.save()
