"""Plan de lecture des rendus de belvedere.py (FINAL=1)."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
data=json.loads((root/'modele/profils-belvedere-briques.json').read_text())
ink='#17353b';teal='#006d65';red='#a34a24';muted='#465c58';white='#faf9f4'
def text(x,y,t,n=25,c=ink,b=False,a='la'):
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else '')+'.ttf',n)
    d.text((x,y),t,c,font=font,anchor=a)
def start(h,num,title,sub):
    global im,d
    im=Image.new('RGB',(1800,h),white);d=ImageDraw.Draw(im)
    text(55,30,'LE BOCARD    /    BELVÉDÈRE                                      TERRAIN SUD     •     '+num+'   /   02',22,teal,True)
    text(52,68,title,51,ink,True);text(56,144,sub,26,muted)
def view(k,x,y,w):
    p=Image.open('/tmp/fg-'+k+'.png').convert('RGBA');assert p.width==1600
    p=p.resize((w,round(.625*w)),Image.Resampling.LANCZOS)
    im.paste(p,(x,y),p)
def save(k):im.save(root/('rendus/Belvedere-briques-'+k+'.png'))
def tag(x,y,t,c=teal):
    d.ellipse((x-21,y-21,x+21,y+21),c,white,3);text(x,y-1,t,23,white,True,'mm')
start(1760,'01','Du versant à la cour','Le terrain amont arrive au bas des briques. Entre les murs, le creux se limite à la hauteur des panneaux de brique.')
view('relief',55,216,1160)
for i,(t,l1,l2) in enumerate([('Talus herbeux','Pente proposée d’après les deux','vues. La clôture est indicative.'),('Entre les murs','Fond à +8,14 m dans le modèle.','Aucun vide sous les briques.'),('Cour et plateforme','Le terrain rejoint le pied du mur','aval et la bande devant les ateliers.')]):
    y=254+i*196;tag(1275,y+17,str(i+1));text(1315,y,t,28,ink,True);text(1256,y+61,l1,24);text(1256,y+99,l2,24)
for i,(u,v) in enumerate([(.30,.49),(.59,.329),(.812,.674)]):tag(55+1160*u,216+725*v,str(i+1))
text(1256,849,'Courbes tous les 0,50 m',25,teal,True);text(1256,893,'Trait fort tous les mètres.',24,muted)
for i,(k,t) in enumerate([('proche','Vue basse   /   côté du belvédère'),('haut','Vue haute   /   vers la cour')]):
    x=55+856*i
    d.rectangle((x,1008,x+832,1528),'#e1e9e9');view(k,x,1008,832);text(x,1545,t,27,ink,True)
text(55,1626,'Les angles de vue sont approximatifs. Le modèle reprend le mur amont par symétrie du mur aval.',25,red,True)
text(55,1674,'Le fond est représenté horizontal. La pente du talus et la forme de la face sous le fond, côté clôture, restent à vérifier.',24,muted)
save('relief')
start(1870,'02','Trois coupes dans la pente','Profils extraits de la maquette en mètres. Même échelle en hauteur et en longueur sur les trois graphiques.')
view('plan',55,215,1000)
def xy(x,y):return (555+(x-17)*1000/34,527.5-(y+23)*1000/34)
for a,b,t,c in [((6,-18.2),(27.6,-18.2),'A',teal),((19,-32.6),(19,-14.28),'B',red),((22.25,-32.6),(22.25,-14.28),'C',ink)]:
    p=xy(*a);q=xy(*b);d.line((p,q),white,7);d.line((p,q),c,4);tag(*p,t,c)
    d.ellipse((q[0]-7,q[1]-7,q[0]+7,q[1]+7),c)
for i,(t,sub,line1,line2,c) in enumerate([('A','Au droit des briques','Le terrain amont rejoint le bas de la','brique à +8,14 m dans la maquette.',teal),('B','Entre les deux murs','Le fond est supposé horizontal. La forme','du retour côté versant reste à relever.',red),('C','Le long du mur aval','Le modèle propose un replat près du mur.','Son étendue reste à mesurer.',ink)]):
    y=249+176*i;tag(1120,y+15,t,c);text(1160,y,sub,28,c,True);text(1101,y+59,line1,24);text(1101,y+96,line2,24)
text(1101,790,'Côté façade en haut du plan.',23,muted)
def graph(x,base,key,label,color,left,right,limit):
    k=33
    p=lambda ab,h:(x+(ab-left)*k,base-k*h)
    text(x,base-378,label,27,color,True)
    for h in range(0,11,2):
        u,v=p(left,h);d.line((u,v,*p(right,h)),'#d7dad3',2);text(x-11,v,str(h),18,muted,False,'rm')
    points=[p(a,h) for a,h in data[key] if left<=a<=right]
    d.polygon([(points[0][0],base),*points,(points[-1][0],base)],'#e4e6d3')
    d.line(points,color,5)
    for yy,l in limit:
        u,v=p(yy,0);d.line((u,v,u,base-287),color,2);text(u,base-304,l,18,color,True,'mm')
    text(x,base+15,'Amont' if key=='briques' else 'Versant',21,muted)
    text(x+(right-left)*k,base+15,'Cour' if key=='briques' else 'Façade',21,muted,False,'ra')
graph(82,1250,'briques','A    /    Coupe à travers les briques',teal,6,27.64,[])
for xx,nom in [(17.2,'Amont'),(21.776,'Aval')]:
    u=82+33*(xx-6)
    d.rectangle((u,1250-8.138*33,u+11.55,1250-2.138*33),'#746c60')
    d.rectangle((u,1250-10.236*33,u+11.55,1250-8.138*33),'#ab593a')
    text(u-12 if nom=='Amont' else u+24,937,nom,19,ink,True,'rm' if nom=='Amont' else 'lm')
text(552,959,'+8,14 m',19,teal,True,'mm')
text(672,1155,'+2,14 m',19,ink,True,'mm')
text(81,1351,'Repères du mur aval',29,ink,True)
text(81,1408,'Du sol nu au bandeau',25);text(734,1408,'6,00 m',26,teal,True,'ra')
text(81,1453,'Du sol nu au sommet des piliers',25);text(734,1453,'9,92 m',26,teal,True,'ra')
text(81,1523,'Le pied du mur est placé à +2,14 m d’après',24,muted)
text(81,1560,'le plan A2. Ce rattachement reste à vérifier.',24,muted)
graph(1010,1250,'19','B    /    Fond entre les murs',red,-32.6,-14.28,[(-20.74,'Bout des murs')])
graph(1010,1740,'22.25','C    /    Pied du mur aval',ink,-32.6,-14.28,[(-20.74,'Bout du mur')])
text(81,1665,'Les courbes traduisent une hypothèse de relief.',24,red,True)
text(81,1710,'Le zéro local correspond au seuil Est.',24,muted)
for x,y in [(82,1323),(1010,1323),(1010,1810)]:
    for i in range(5):d.rectangle((x+33*i,y,x+33*i+33,y+8),fill=ink if i%2==0 else white,outline=ink)
    text(x+179,y+3,'5 m',19,ink,True,'lm')
save('coupes')
im.crop((30,850,840,1310)).save(root/'rendus/Belvedere-contact.png')
