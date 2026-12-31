"""Planche vectorielle A1 au 1/100. Exécuter traits_facades.py dans Blender au préalable."""
from pathlib import Path
import json
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parents[1]
for n,style in [('r','Regular'),('b','Bold')]:fm.registerFont(TTFont(n,f'/usr/share/fonts/truetype/noto/NotoSans-{style}.ttf'))
c=Canvas(str(root/'output/pdf/Bocard-elevations-nord-sud.pdf'),pagesize=(841*mm,594*mm))
c.setTitle('La Laverie   /   Élévations nord et sud   •   1:100')
c.scale(mm,mm)
def text(x,y,s,h=4,f='r',gray=.08):
    c.setFillGray(gray);c.setFont(f,h);c.drawString(x,594-y,s)
def line(a,b,d,e,w=.2,gray=.1):
    c.setStrokeGray(gray);c.setLineWidth(w);c.line(a,594-b,d,594-e)
text(30,22,'LA LAVERIE',11);text(30,32,'ÉTAT DES LIEUX    /    BOCARD    •    BÂTIMENT 06',4.2)
text(633,20,'ÉLÉVATIONS NORD ET SUD',6,'b');text(633,31,'A1    /    1:100     •     Niveaux relatifs en mètres',4.3)
line(30,39,811,39,.32)
for name,base,sg in [('nord',254,-1),('sud',507,1)]:
    lines,hatch,sol=json.loads(Path('/tmp/traits-'+name+'.json').read_text())
    X=lambda x:420.5+sg*(x-21)*10
    Y=lambda z:base-z*10
    for a,b,d,e,ty in hatch:line(X(a),Y(b),X(d),Y(e),.095 if ty==1 else .13,.59 if ty==1 else .46)
    c.setLineCap(1)
    for a,b,d,e,ty in lines:line(X(a),Y(b),X(d),Y(e),.32 if ty else .17,.055)
    p=c.beginPath();p.moveTo(X(sol[0][0]),594-Y(sol[0][1]))
    for x,z in sol:p.lineTo(X(x),594-Y(z))
    p.lineTo(X(sol[-1][0]),594-base-11);p.lineTo(X(sol[0][0]),594-base-11);p.close()
    c.setFillGray(1);c.drawPath(p,fill=1,stroke=0)
    for x,z in sol[::23]:line(X(x),Y(z)+.55,X(x)-1.9,Y(z)+2.45,.13,.56)
    p=c.beginPath();p.moveTo(X(sol[0][0]),594-Y(sol[0][1]))
    for x,z in sol[1:]:p.lineTo(X(x),594-Y(z))
    c.setLineWidth(.66);c.setStrokeGray(.05);c.drawPath(p)
    for z in range(0,21,5):
        x=16 if sg<0 else 813
        text(x,Y(z)-1,'±0,00' if z==0 else f'+{z},00',3.3,'r',.35);line(x,Y(z),x+11,Y(z),.18,.4)
    text(31,base+16,'Façade '+name.capitalize()+'   •   1:100',6)
    text(700,base+16,'AMONT À DROITE' if sg<0 else 'AMONT À GAUCHE',3.6,'b',.36)
line(30,542,811,542,.32)
text(30,554,'RECONSTITUTION    /    PLAN A2 ET PHOTOGRAPHIES',4,'b')
text(30,564,'Le trait fort suit le sol au pied des façades et le bord des plateformes. Le terrain éloigné est masqué.',4.2)
text(30,573,'Les raccords entre niveaux, les angles rentrants et les parties cachées sont interprétés. Le seuil de la halle fixe le zéro.',4.2)
text(486,554,'ATELIER MÉDIAN',4,'b')
text(486,564,'Plancher des cuves   +6,28 m',4.2)
text(486,573,'Sol du belvédère au pied des briques   +8,14 m',4.2)
for i in range(10):line(709+i*10,563,719+i*10,563,2,.07 if i%2==0 else .7)
for i in (0,1,5,10):text(707+i*10,572,str(i)+(' m' if i==10 else ''),3.7)
text(709,554,'IMPRESSION À 100 %',4,'b')
c.showPage();c.save()
