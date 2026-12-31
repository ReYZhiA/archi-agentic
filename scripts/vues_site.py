"""Après FINAL=1 et les 14 passes de topographie.py, composer le carnet A3."""
from pathlib import Path
import json,zipfile
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A3,landscape
root=Path(__file__).resolve().parents[1]
out=root/'rendus/topographie';out.mkdir(parents=True,exist_ok=True)
pdf=root/'output/pdf/Bocard-topographie.pdf';pdf.parent.mkdir(parents=True,exist_ok=True)
for f,ext in [('R',''),('B','-Bold')]:fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/dejavu/DejaVuSans'+ext+'.ttf'))
W,H=landscape(A3);c=Canvas(str(pdf),pagesize=(W,H));c.setTitle('Le Bocard   /   Relief et implantation')
ink='#1c3536';green='#17695e';rust='#aa512f';bg='#faf9f4';grey='#526361'
def t(x,y,s,n=12,b=False,col=ink):
 c.setFillColor(HexColor(col));c.setFont('B' if b else 'R',n);c.drawString(x,H-y,s)
def line(x,y,X,Y,col=grey,w=.65):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,H-y,X,H-Y)
def page(i,title,desc):
 c.setFillColor(HexColor(bg));c.rect(0,0,W,H,fill=1,stroke=0)
 t(45,37,'LE BOCARD    /    BÂTIMENT  06                                    RELIEF ET IMPLANTATION',11,True,green)
 t(1093,37,f'0{i}   /   09',11,True,green);line(45,50,W-45,50)
 t(44,91,title,31,True);t(46,117,desc,13,False,grey)
 line(45,799,W-45,799);t(45,821,'RECONSTITUTION PHOTOGRAPHIQUE     /     Niveaux relatifs en mètres     •     Seuil de la halle à 0,00 m',10,True,grey)
 t(967,821,'Géométrie à confirmer sur site',11,False,grey)
def src(key):
 a=Image.open('/tmp/site-'+key+'.png').convert('RGBA');assert a.width==2000,key
 return a
def export(key,a):
 p=out/(key+'.png');a.save(p,compress_level=2);return p
def pic(key,x,y,w,a=None):
 if a is None:
  f=src(key);a=Image.new('RGB',f.size,bg);a.paste(f,mask=f.getchannel('A'))
 h=w*a.height/a.width;export(key,a)
 from io import BytesIO
 from reportlab.lib.utils import ImageReader
 stream=BytesIO();a.save(stream,'JPEG',quality=94,subsampling=0);stream.seek(0)
 c.drawImage(ImageReader(stream),x,H-y-h,w,h)
 return a
def scale(x,y,k):
 for i in range(2):line(x+5*k*i,y,x+5*k*(i+1),y,ink if not i else '#a7b0a7',4)
 for j in (0,5,10):t(x+j*k-3,y+16,str(j)+(' m' if j==10 else ''),10,True)
def note(x,y,label,rows):
 t(x,y,label,14,True,green)
 for j,r in enumerate(rows):t(x,y+21+j*17,r,12)
page(1,'Du versant à la halle','Vue depuis le sud-est    /    Les courbes suivent le terrain modélisé tous les mètres. Le trait est renforcé tous les cinq mètres.')
pic('ensemble',19,137,798)
note(818,184,'01    En amont',['Le chemin rejoint le platelage en bois.','La rive aval reste libre. Les appuis et','le profil sous la pointe restent estimés.'])
note(818,308,'02    Au belvédère',['Le sol amont affleure le bas des briques.','Le creux se limite à leur hauteur. Le fond','horizontal à +8,14 m est une hypothèse.'])
note(818,432,'03    Au nord',['Le talus descend du seuil I aux vestiges K.','La végétation masque le pied des murs','et une partie des ruptures de pente.'])
note(818,556,'04    En aval',['Le parvis rejoint la halle et l’auvent.','La largeur du replat près du long pan','et le dénivelé du muret restent à relever.'])
note(818,680,'Limites de la maquette',['Le socle brun est une coupe conventionnelle.','Les bords du terrain sont extrapolés.'])
c.showPage()
page(2,'Repères et profils du sol','Nord en haut    /    Les lignes colorées situent les deux profils. Les lettres indiquent les secteurs de contrôle.')
pic('plan',40,133,710);k=710/83
def X(x):return 395+(x-21)*k
def Y(y):return 133+710*.34-(y+8.25)*k
for y,end,color in [(6.3,32.9,green),(-21.8,60,rust)]:
 c.setDash(6,3);line(X(-18),Y(y),X(end),Y(y),color,2);c.setDash()
points=[(52.66,7.765,'Halle · seuil aval'),(46.54,-10,'Auvent'),(41.17,-15.15,'Cour aval'),(33.22,-15.15,'Pied de plateforme'),(27.64,-15.15,'Pied de plateforme amont'),(22.26,-20.74,'Belvédère · pied aval'),(10,-14.13,'Broyeur'),(-3.79,-7.66,'Platelage en bois'),(-3.08,-.52,'Seuil haut'),(13.39,1.05,'Cuves'),(19.24,6.13,'Vestiges'),(50.58,13,'Long pan · muret')]
for j,(x,y,name) in enumerate(points):
 l=chr(65+j);c.setFillColor(HexColor(ink));c.setStrokeColor(HexColor(bg));c.setLineWidth(1)
 c.circle(X(x),H-Y(y),9,fill=1);t(X(x)-4,H-(H-Y(y))+3.5,l,10,True,bg)
 t(798,168+j*29,l,13,True,green);t(827,168+j*29,name,13)
scale(802,533,k)
t(797,612,'Lecture des profils',16,True)
for j,(s,col) in enumerate([('Nord   /   Y = +6,30 m',green),('Sud     /   Y = −21,80 m',rust)]):
 line(799,642+24*j,824,642+24*j,col,3);t(835,646+24*j,s,12,True,col)
for j,r in enumerate(['Même échelle sur les deux axes.','Le profil nord s’arrête à la halle.','Le profil sud passe devant le belvédère.','Les pentes entre repères sont estimées.']):t(798,698+18*j,r)
for z in [0,5,10,15,20]:
 y=773-z*k;line(X(-18),y,X(60),y,'#c7ccc7');t(39,y+3,str(z),10)
for name,pts in json.loads((root/'modele/profils-site.json').read_text()).items():
 p=c.beginPath()
 for j,(x,z) in enumerate(pts):(p.lineTo if j else p.moveTo)(X(x),H-773+z*k)
 c.setStrokeColor(HexColor(green if name=='nord' else rust));c.setLineWidth(2);c.drawPath(p)
c.showPage()
sides=[
('sud','Le belvédère et la cour','Le bord sud extrapolé masque une grande partie du belvédère. La cour et l’auvent se trouvent à droite.','Le bas des briques côté amont fixe le niveau du sol.','Le raccord à la cour et la pente extérieure restent estimés.'),
('nord','Du seuil aux vestiges','La halle occupe la gauche. Le terrain remonte vers le seuil I, à droite.','Le talus s’adoucit au voisinage des vestiges K.','La hauteur du mur et le dénivelé entre I et J restent incertains.'),
('est','Le pignon aval','La halle et l’auvent se détachent devant les ateliers étagés sur la pente.','Le seuil de la halle définit le zéro du modèle.','Le pied du muret du long pan et la pente du parvis sont à vérifier.'),
('ouest','Le versant amont','Le versant masque presque tout le bâti en élévation. La superposition en bas à gauche permet de le situer.','La crête au premier plan dépend du terrain extrapolé.','La forme du versant au-delà du chemin reste très incertaine.')]
for i,(key,title,desc,a,b) in enumerate(sides,3):
 page(i,key.capitalize()+'   /   '+title,desc)
 t(48,151,'ÉLÉVATION    /    TERRAIN OPAQUE',11,True,green)
 im=pic(key,84,157,1010);m=1010/83
 for z in [0,5,10,15,20]:
  y=157+1010*.165+(9.5-z)*m;t(49,y+4,str(z)+' m',10);line(79,y,98,y)
 scale(98,497,m)
 t(48,555,'BÂTI EN TRANSPARENCE    /    MÊME AXE',11,True,green)
 f=src('bati-'+key);v=im.copy();v.paste(f,mask=f.getchannel('A'))
 pic(key+'-transparence',44,564,555,Image.blend(im,v,.76))
 t(49,761,a,11,True);t(49,780,b,11,False,grey)
 t(710,513,'VUE PLONGEANTE    /    '+key.upper(),11,True,green)
 pic(key+'-haut',710,519,353)
 c.showPage()
page(7,'Nord   /   Contact du terrain avec les murs','Comparaison à cadrage constant par colonne. Les écarts indiqués sont ceux de la maquette initiale, en mètres.')
for i,(key,title,gap) in enumerate([('angle','Grand pignon et halle','1,86'),('median','Atelier médian','0,33'),('atelier','Atelier amont','0,92')]):
 x=46+i*370
 t(x,158,title,16,True)
 t(x,182,'AVANT     /     Écart maximal de '+gap+' m',11,True,rust)
 a=Image.open('/tmp/avant-'+key+'.png').convert('RGBA')
 before=Image.new('RGB',a.size,bg);before.paste(a,mask=a.getchannel('A'))
 pic('initial-nord-'+key,x,193,354,before)
 t(x,499,'APRÈS     /     Profil repris au pied du mur',11,True,green)
 pic('nord-'+key,x,509,354)
c.showPage()
page(8,'Les quatre côtés   /   Contrôle des raccords','Les cotes indiquent les écarts dans la maquette. La hauteur du terrain et les assises ajoutées restent à confirmer par un relevé.')
for i,(key,title,desc) in enumerate([
 ('nord-cuves','Nord    /    Salle des cuves','Le sol redescend dès le retour du broyeur.'),
 ('sud-annexe','Sud    /    Annexe du broyeur','Le bas de la baie reste au moins 82 cm au-dessus du sol.'),
 ('est-dalle','Est    /    Parvis et auvent','La dalle repose sur le terrain. Le seuil de la halle est à zéro.'),
 ('ouest-hauteur','Ouest    /    Corps haut','Le terrain rejoint le pied du pignon haut à environ +17,41 m.')]):
 x=48+552*(i%2);y=145+324*(i//2)
 t(x,y+7,title,14,True,green)
 a=Image.open('/tmp/avant-'+key+'.png').convert('RGBA')
 before=Image.new('RGB',a.size,bg);before.paste(a,mask=a.getchannel('A'))
 t(x,y+43,'AVANT',11,True,rust);t(x+267,y+43,'APRÈS',11,True,green)
 pic('initial-'+key,x,y+56,259,before);pic(key,x+267,y+56,259)
 t(x,y+282,desc,11)
c.showPage()
page(9,'Atelier médian   /   Niveaux du terrain','Profils longitudinaux à 1 mm devant les deux façades. Abscisses locales et hauteurs en mètres. Même échelle sur les deux axes.')
def rows(name):return json.loads((root/('modele/cuves-'+name+'.json')).read_text())
old=rows('initial');now=rows('actuel')
def xp(x):return 80+(x-13.39222)*113
def yp(z):return 665-(z-4)*113
for z in [4,5,6,7,8]:
 y=yp(z);line(78,y,1032,y,'#ced4ce');t(50,y+4,'+'+str(z),11)
for x in range(14,22):
 line(xp(x),yp(4),xp(x),yp(8.35),'#e1e2db');t(xp(x)-6,684,str(x),11)
def trace(points,col,w):
 p=c.beginPath()
 for j,(x,z) in enumerate(points):(p.lineTo if j else p.moveTo)(xp(x),H-yp(z))
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.drawPath(p)
trace([(13.39222,6.277),(21.79722,6.277)],'#516aa1',1.4)
for data,j,col,width in [(now,1,'#474c48',1.5),(old,2,'#b0603e',1.6),(now,2,green,2.4),(now,3,'#856330',2.2)]:
 if data is old:c.setDash(5,3)
 trace([(r[0],r[j]) for r in data],col,width);c.setDash()
for x,col,label in [(48,green,'Sol nord corrigé'),(241,'#b0603e','Ancien sol nord'),(432,'#856330','Sol sud'),(585,'#474c48','Pied du mur'),(772,'#516aa1','Plancher des cuves   +6,277 m')]:
 line(x,148,x+27,148,col,2);t(x+34,152,label,11,True,col)
t(566,215,'Belvédère    /    +8,14 m au pied des briques',12,True,'#856330')
t(123,456,'Le sol suit le pied du mur jusqu’au décrochement aval.',14,True)
t(123,480,'À l’angle amont, le recouvrement maximal passe de 1,82 m à 0,59 m.',13)
t(123,503,'Le niveau du sol au droit de la façade courante est proche de +6,35 m.',13)
t(48,712,'Lecture du côté sud',14,True,green)
t(48,739,'Au droit du belvédère, le terrain est 1,86 m au-dessus du plancher des cuves. La baie la plus basse garde 78 cm de dégagement.',12)
t(48,763,'Le contact au bas de la brique amont est confirmé. La continuité de ce niveau jusqu’au mur aval demeure une hypothèse.',12)
c.showPage()

c.save()
with zipfile.ZipFile(root/'output/Bocard-vues.zip','w') as archive:
 for p in sorted(out.glob('*.png')):
  if not p.name.startswith('controle-'):archive.write(p,p.name)
