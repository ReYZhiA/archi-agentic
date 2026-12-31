"""Planche de contrôle des contacts et des vues depuis le broyeur."""
import fitz,subprocess
from terrain_mur_nord import low,high,A,B,L,H,REVEAL
doc=fitz.open()
page=doc.new_page(width=1200,height=860)
ink=(.1,.2,.22)
def label(x,y,t,size=13):
    page.insert_text((x,y),t,fontsize=size,color=ink,fontname='hebo' if size>14 else 'helv')
label(35,42,'Bocard   /   Murette nord et pente du terrain',24)
label(35,68,'Le couronnement dépasse le sol haut de 50 cm. La pente est estimée sur photo. Les niveaux de la porte et du broyeur sont conservés.',14)
for i,(title,src) in enumerate([('01    État de départ',subprocess.check_output(['git','show','308f173:rendus/mur-nord-bas.png'])),('02    Terrain seul',open('/tmp/test.png','rb').read()),('03    Terrain et végétation',open('rendus/mur-nord-bas.png','rb').read())]):
    x=35+i*382
    label(x,104,title,16)
    page.insert_image(fitz.Rect(x,119,x+366,363),stream=src)
label(35,408,'Depuis le palier haut',17)
page.insert_image(fitz.Rect(35,427,570,821),filename='rendus/mur-nord-haut.png')
label(615,408,'Coupes du terrain perpendiculaires au mur',17)
for j,y in enumerate([1.1,3.8,5.7]):
    ox=688+184*j
    def p(x,z): return fitz.Point(ox+47*(.52-x),775-47*(z-L))
    page.draw_rect(fitz.Rect(p(A,L),p(B,L-.35)),color=None,fill=(.9,.88,.81))
    ground=high(B,y)
    top=ground+REVEAL
    page.draw_rect(fitz.Rect(p(A,top),p(B,L)),fill=(.75,.71,.64),color=ink,width=.7)
    for fn,x,step,level in [(low,A,.028,L),(high,B,-.028,H)]:
        pts=[p(x+step*i,fn(x+step*i,y)) for i in range(47)]
        page.draw_polyline(pts+[p(x+step*46,L-.35),p(x,L-.35)],color=None,fill=(.9,.88,.81))
        page.draw_polyline(pts,color=(.52,.26,.1),width=1.5,closePath=False)
    label(ox-26,439,('y = %.1f m'%y).replace('.',','))
    label(ox-56,762,'+8,08',10)
    for z in [ground,top]:
        page.draw_line(p(B,z),p(B-.48,z),color=ink,width=.55)
    page.draw_line(p(B-.39,ground),p(B-.39,top),color=ink,width=.55)
    label(ox+36,p(B,top).y+15,'50 cm',11)
    label(ox+22,p(B,ground).y+17,('+%.2f'%ground).replace('.',','),10)
label(615,820,'Enveloppe du mur et sol nu en mètres. Même échelle sur les deux axes.',12)
page.get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save('rendus/controle-mur-nord.png')
