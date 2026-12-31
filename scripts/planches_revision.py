"""Après BOCARD_PHOTOS=1 blender -b modele/Bocard.blend -P scripts/terrain.py"""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from pathlib import Path
out=Path(__file__).resolve().parents[1]/'rendus'
ink='#172F36';accent='#08796F';paper='#F8F7F1';rust='#A84520'
def txt(x,y,t,n=26,c=ink,b=False,a='la'):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
    d.text((x,y),t,c,font=f,anchor=a)
def start(n,title,desc,h):
    global im,d
    im=Image.new('RGB',(1800,h),paper);d=ImageDraw.Draw(im)
    txt(56,30,'LE BOCARD    /    RECONSTITUTION PHOTOGRAPHIQUE                                 '+n+'    /    03',21,accent,True)
    txt(52,68,title,51,ink,True);txt(56,143,desc,26)
def view(k,x,y,w,h):
    p=Image.open('/tmp/rev-'+k+'.png').convert('RGBA')
    assert p.width==1800,k
    p=ImageOps.fit(p,(w,h),Image.Resampling.LANCZOS)
    im.paste(p,(x,y),p)
def save(k):
    im.save(out/('Bocard-photos-'+k+'.png'))
start('01','Plateforme en bois   /   H','La largeur de 2,50 m à la trémie reprend la cote de la page 26. La longueur de 6,35 m reste provisoire.',1640)
view('bois',55,210,1690,720)
for x,k,t in [(55,'amont','Vers l’amont   /   accès et trémie'),(910,'aval','Vers l’aval   /   rive libre et garde-corps')]:
    view(k,x,950,835,485);txt(x,1452,t,28,ink,True)
txt(55,1526,'À vérifier',26,rust,True)
txt(230,1526,'Le coude de la rive, la largeur en bout, le nombre de lames et les appuis sous le bois sont estimés.')
txt(230,1568,'Le volume voisin masque la vue aval dans Blender. La photo montre une toiture plus basse.')
save('bois')
start('02','Terrain extérieur   /   du seuil à la cour','Les profils et les soutènements proposés traduisent les dénivelés visibles. Les altitudes sont relatives au modèle.',1710)
view('ensemble',50,185,1025,652)
view('mur',1090,212,655,420)
txt(1090,655,'I   /   Vue depuis le contrebas',28,ink,True)
txt(1090,711,'Le mur sépare le palier du talus végétalisé.',25)
txt(1090,753,'Sa longueur et son pied restent à relever.',25)
for x,k,t,u in [(55,'cour','B – C   /   Plateforme sud','Descente vers la dalle de l’auvent et le chemin.'),(910,'halle','L   /   Long pan de la halle','Bande au pied des baies et muret vers l’aval.')]:
    view(k,x,853,835,425);txt(x,1298,t,28,ink,True);txt(x,1346,u,25)
d.line((55,1410,1745,1410),ink,2)
txt(55,1440,'I   /   Profil schématique',31,ink,True)
txt(55,1504,'Coupe à Y = 0 m, au droit du retour du mur.',24)
txt(55,1544,'Seuil voisin projeté. Hauteurs et distances',24)
txt(55,1584,'issues de la maquette, à confirmer sur site.',24)
def p(x,z):return (990+80*x,1510+(14-z)*25)
pts=[p(x,z) for x,z in [(-3.1,13.975),(-2.37,13.975),(-1.66,14),(2.09,13.95),(2.557,12.55),(3.4,11.98),(8.07,8.1)]]
d.polygon(pts+[(pts[-1][0],1675),(pts[0][0],1675)],'#E3CFAC');d.line(pts,accent,5)
d.rectangle([p(2.09,14.19),p(2.59,10.95)],'#7C7168')
txt(747,1456,'Seuil +13,98 m',23,accent,True)
txt(1127,1456,'Mur',23,ink,True)
txt(1260,1504,'Pied estimé +12,55 m',23,rust,True)
txt(1570,1610,'+8,10 m',23,rust,True)
save('terrain')
start('03','Zones à préciser   /   vue en plan','Les photos contraignent surtout les abords immédiats du bâtiment. La majeure partie du versant reste hypothétique.',1440)
view('plan',0,157,1800,1150)
for x,y,lx,ly,label in [(2.3,3.5,395,247,'I – J    Pied du mur'),(19.2,6,908,247,'K    Vestiges'),(52,15.5,1480,247,'L    Muret aval'),(-2,-8,296,1210,'H    Rive et appuis'),(14,-15,688,1210,'F – G    Talus masqué'),(32,-18,1110,1210,'C – E    Pente de cour'),(46,-11,1510,1210,'B    Dalle et chemin')]:
    a=900+(x-21)*1800/85;b=732-(y+3.5)*1800/85
    d.line((a,b,lx,ly),ink,3);d.ellipse((a-10,b-10,a+10,b+10),ink,paper,3)
    d.rounded_rectangle((lx-177,ly-30,lx+177,ly+30),10,ink);txt(lx,ly,label,24,'white',True,'mm')
for x,c,t in [(65,'#389E91','Contact contraint par photo'),(620,'#D6C49D','Raccord interpolé'),(1065,'#EDAD7E','Relief supposé, hachuré en orange')]:
    d.rectangle((x,1298,x+36,1334),c);txt(x+55,1299,t,25,ink,True)
txt(65,1372,'Les cotes photo sont relatives. Les murs gris en I et L sont estimés. Les bords de la maquette sont conventionnels.',25)
save('plan')
