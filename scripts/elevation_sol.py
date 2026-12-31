"""Planche A3 à partir du profil vectoriel A2. Dépendances : reportlab et pypdf."""
from pathlib import Path
import json
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

root=Path(__file__).resolve().parents[1]
plan=json.loads((root/'modele/ajustement.json').read_text())['laverie']
src=PdfReader(root/'sources/A2 Laverie.pdf').pages[0]
unit=float(src.mediabox.width)/1300
h=float(src.mediabox.height)
sx=19.7*5/300
sy=10*plan['echelle_z']
X=lambda u: 210+(u-650)*sx
Y=lambda v: 206+(v-1081)*sy
Z=lambda z: 206-5*z
ink,muted,soil,blue,ochre='#202F36','#53666B','#9B4824','#006B80','#F0E4D4'
for f in ['Regular','Bold']:
    pdfmetrics.registerFont(TTFont(f,f'/usr/share/fonts/truetype/noto/NotoSans-{f}.ttf'))
buf=BytesIO()
c=Canvas(buf,pagesize=(420*mm,297*mm))
c.scale(mm,mm)
def label(x,y,s,size=3.3,color=ink,b=False,right=False):
    c.setFillColor(color)
    c.setFont('Bold' if b else 'Regular',size)
    (c.drawRightString if right else c.drawString)(x,297-y,s)
def path(points,color=ink,w=.3,dash=(),fill=None):
    c.setStrokeColor(color)
    c.setLineWidth(w)
    c.setDash(list(dash))
    p=c.beginPath()
    p.moveTo(points[0][0],297-points[0][1])
    for x,y in points[1:]:p.lineTo(x,297-y)
    if fill:
        p.close()
        c.setFillColor(fill)
    c.drawPath(p,stroke=bool(w),fill=bool(fill))
def line(x,y,r,t,*args):path([(x,y),(r,t)],*args)
label(18,16,'MINES DE SENTEIN     /     LAVERIE     /     BÂTIMENT  06',3.4,soil,True)
label(402,16,'ÉLÉVATION LONGITUDINALE      •      1 : 200  SUR  A3',3.4,ink,True,True)
label(18,32,'Le Bocard dans la pente',10,ink,True)
label(402,31,'Niveaux en mètres   /   ±0,00 au seuil Est de la halle',3.8,muted,False,True)
line(18,40,402,40,ink,.4)
label(18,54,'AMONT',3.5,muted,True)
label(402,54,'AVAL    /    EST',3.5,muted,True,True)
for y,col,dash,s in [(67,soil,(),'Terrain estimé d’après le pied de façade A2'),(76,blue,(2,1),'Sols intérieurs projetés depuis la maquette'),(85,'#806228',(4,1,1,1),'Plateforme sud projetée à +2,71 m')]:
    line(264,y,281,y,col,.85,dash)
    label(285,y+1.2,s,3.55)
label(264,96,'La teinte sable indique ce que le terrain masque en façade.',3.35,muted)
label(264,102,'Les ressauts et les raccords du terrain restent à vérifier sur place.',3.35,muted)
# Ruptures du pied de façade, pointées sur les traits du PDF d’origine.
uv=[(74,706),(176,762),(176,812),(182,810),(182,802.5),(249,802.5),(249,813.5),(277,813.5),(277,844),(363,844),(363,840.5),(377,840.5),(377,847),(503.5,956.5),(592,956.5),(592,993),(598.5,991),(598.5,983.3),(720,983.3),(720,1047.5),(904.5,1047.5),(904.5,1063.5),(1218,1063.5)]
ground=[(X(u),Y(v)) for u,v in uv]
path(ground+[(X(1218),221),(X(74),221)],w=0,fill=ochre)
path(ground,soil,.85)
for u,v,s in [(200,802.5,'+18,03'),(289,844,'+15,31'),(512,956.5,'+8,08'),(619,983.3,'+6,33'),(742,1047.5,'+2,20'),(1030,1063.5,'+1,16')]:
    label(X(u),Y(v)+(4.1 if u in (289,1030) else 6),s,3.45,soil,True)
for a,b,z in [(183.5,362.81,13.983),(435,590.2,8.077),(598.44,719.4,6.277),(721,835,2.197),(835,899,1.062),(906,1029,1.163),(890,1190,0)]:
    line(X(a),Z(z),X(b),Z(z),blue,.72,(2,1))
line(X(835),Z(2.197),X(835),Z(1.062),blue,.56,(1,.6))
line(X(728.5),Z(plan['plateforme_p10']['niveau']),X(1018.4),Z(plan['plateforme_p10']['niveau']),'#806228',.68,(4,1,1,1))
for u,z,s in [(198,13.983,'Banquette   +13,98'),(428,8.077,'Broyeur   +8,08'),(608,6.277,'Cuves   +6,28'),(818,1.062,'Bas   +1,06'),(1040,0,'Halle   ±0,00')]:
    label(X(u),Z(z)+(11 if u in (428,608) else 6),s,3.3,blue,True)
for u,v,s in [(203,739,'Corps haut'),(530,815,'Broyeur'),(620,860,'Cuves'),(741,903,'Grand pignon'),(922,956,'Pignon bas')]:
    label(X(u),Y(v),s,3.4,ink,True)
line(18,231,402,231,ink,.35)
for x,title,lines in [
(18,'01    La pente devant le broyeur',['Le terrain passe de +15,31 à +8,08 m.','Il cache une partie du mur de pierre avant','de rejoindre le sol du broyeur.']),
(150,'02    Le gradin du grand pignon',['Avec ce profil, le terrain à +2,20 m masquerait','environ 1,14 m de façade au-dessus du','plancher bas situé à +1,06 m.']),
(282,'03    Le seuil de la halle',['Le palier à +1,16 m se projette devant la halle.','Le seuil Est fixe le zéro de la maquette.','Le raccord entre les deux reste à relever.'])]:
    label(x,242,title,4.35,ink,True)
    for i,s in enumerate(lines): label(x,251+5.6*i,s,3.65,muted)
line(18,272,402,272,muted,.2)
label(18,280,'Sources : A2 Laverie, profil médian et façade Est · Maquette Bocard, relevés intérieurs p. 18 à 29.',3.1,muted)
label(18,286,'Profil recalé sur les toitures. Niveaux indicatifs, à vérifier sur site. Les planchers sont projetés à différentes profondeurs.',3.1,muted)
for i in range(5):
    c.setFillColor(ink if i%2==0 else '#BBC7C6')
    c.rect(352+i*10,12,10,1.5,fill=1,stroke=0)
for i in [0,2,5]:label(352+i*10,281,str(i*2)+(' m' if i==5 else ''),3,ink,False,i==5)
c.save()
out=PdfWriter()
page=out.add_blank_page(420*mm,297*mm)
src.cropbox.lower_left=(74*unit,h-1072*unit)
src.cropbox.upper_right=(1218*unit,h-698*unit)
from pypdf.generic import NameObject as N, DictionaryObject, DecodedStreamObject
form=DecodedStreamObject()
form.set_data(src.get_contents().get_data())
form.update({N('/Type'):N('/XObject'),N('/Subtype'):N('/Form'),N('/BBox'):src.cropbox,N('/Resources'):src['/Resources'].clone(out)})
page[N('/Resources')]=DictionaryObject({N('/XObject'):DictionaryObject({N('/A2'):out._add_object(form.flate_encode())})})
stream=DecodedStreamObject()
stream.set_data(f'q {sx*mm/unit} 0 0 {sy*mm/unit} {X(0)*mm} {(297-Y(0))*mm-h*sy*mm/unit} cm /A2 Do Q'.encode())
page[N('/Contents')]=out._add_object(stream)
page.merge_page(PdfReader(buf).pages[0])
out.write(root/'output/pdf/Bocard-elevation-sol.pdf')
