"""Contrôles en mètres, depuis la scène 01. Pour le diagnostic initial ajouter -- --initial."""
import bpy,math,sys,json
from mathutils import Vector
from pathlib import Path
s=bpy.context.scene
o=s.objects['Site • surface de présentation']
results=[];missing=[];initial='--initial' in sys.argv
photos = Path(bpy.data.filepath).stem == 'Bocard-20-photos'
assises = photos or Path(bpy.data.filepath).stem == 'Bocard-assises'
def appui(x,y,z):
    # Ne prolonger le profil que par une chaîne de solides en contact.
    for prefix in ('Belvédère · ', 'Belvédère amont estimé · '):
        for suffix in ('soubassement en pierre','bandeau'):
            ob=s.objects[prefix+suffix]
            hit,base,_,_=ob.ray_cast((x,y,-2),(0,0,1))
            if hit and abs(base.z-z)<=.001:
                ok,haut,_,_=ob.ray_cast((x,y,15),(0,0,-1))
                assert ok
                z=haut.z
    return z

def sol(x,y):
    ok,p,_,_=o.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
    if not ok and initial:
        missing.append((x,y));return None
    assert ok,(x,y)
    return p.z
def ctl(face,label,a,b,fix,low,high=None,step=.005):
    count=math.ceil((b-a)/step)+1
    rows=[]
    terre=[]
    soutenu=assises and face=='S' and label in ('Atelier médian','Grand pignon intermédiaire')
    for j in range(count):
        v=a+(b-a)*j/(count-1)
        z=sol(v,fix) if face in 'NS' else sol(fix,v)
        if z is None:continue
        bot=low(v) if callable(low) else low
        top=high(v) if callable(high) else high
        if soutenu:
            terre.append((bot-z,z))
            z=appui(v,fix,z)
        rows.append((v,z,bot-z,None if top is None else z-top,z-bot))
    if not rows:
        results.append(dict(face=face,zone=label,n=count,valides=0));return
    gap=max(rows,key=lambda r:r[2]);bury=max(rows,key=lambda r:r[4]);excess=max(rows,key=lambda r:r[3] or 0)
    print(face,label,count,'vide',round(gap[2],4),'à',round(gap[0],3),'recouvrement',round(bury[4],3),'à',round(bury[0],3),'excès',round(excess[3] or 0,4))
    results.append(dict(face=face,zone=label,n=count,valides=len(rows),vide=max(0,gap[2]),recouvrement=bury[4],position=bury[0],exces=excess[3],max_sol=max(r[1] for r in rows)))
    if terre:
        results[-1].update(vide_sur_terre_seule=max(0,max(d for d,_ in terre)),
                           sondages_sur_maconnerie=sum(r[1]-p[1]>.001 for r,p in zip(rows,terre)))
def mur(face,name,a,b,high=None,extra=()):
    axis=1 if face in 'NS' else 0;sgn=1 if face in 'NE' else -1
    edges=[]
    for obj in [name,*extra]:
        if not s.objects.get(obj):continue
        ob=s.objects[obj];v=[ob.matrix_world@p.co for p in ob.data.vertices]
        y=sgn*max(sgn*p[axis] for p in v)
        if obj==name:fix=y+.001*sgn
        for e in ob.data.edges:
            u,w=sorted([v[i] for i in e.vertices],key=lambda p:p[1-axis])
            if max(abs(u[axis]-y),abs(w[axis]-y))<.0001 and w[1-axis]-u[1-axis]>1e-6:
                edges.append((u[1-axis],w[1-axis],u.z,w.z))
    def base(x):return min(l+(r-l)*(x-u)/(w-u) for u,w,l,r in edges if u<=x<=w)
    ctl(face,name,a,b,fix,base,high)
mur('N','Atelier médian',13.39222,21.79748,lambda x:6.377 if x>=13.43 else 6.96)
mur('S','Atelier médian',13.39222,21.79748,8.139)
mur('S','Annexe sud du broyeur',2.5573,8.073,12.25)
mur('S','Atelier amont',8.0733,13.3921,8.46,['FG • raccord sous atelier estimé'])
mur('S','Grand pignon intermédiaire',21.798,22.3556,8.139)
mur('S','Plateforme A · page 10',22.356,41.392,2.38)
mur('S','Pignon bas intermédiaire',41.393,42.154,2.03)
mur('S','Long pan',42.155,52.48,1.19)
mur('S','Corps amont · mur bas sud',-13.432,-10.083,17.42)
mur('S','Soubassement interprété de l’auvent',42.155,46.539,.975)
mur('E','Pignon photographié',.001,12.999,.571,['Dalle · épaisseur supposée'])
mur('E','Pignon bas intermédiaire',-14.276,-9.997,1.19,['Est • assise supposée du retour'])
mur('E','Pignon bas intermédiaire',-1.18,-.001,.975,['Est • assise supposée du retour'])
mur('E','Soubassement interprété de l’auvent',-9.994,-1.185,.975)
mur('W','Corps amont · retour bas ouest',-5.156,-.561,17.42)
mur('W','Annexe sud du broyeur',-14.132,-8.878,13.45)
mur('W','Pignon arrière supposé',2.608,12.999,2.22)
for a,b,h in [(4.33,6.038,11.927),(9.715,10.831,11.927),(11.094,12.473,11.927),(15.231,17.004,10.127),(17.464,18.974,9.519),(19.368,20.813,8.919)]:
    ctl('S','Baie '+str(a),a,b,-14.135 if a<13 else -14.268,0,h)
for a,b,h in [(1.078,5.726,1.426),(6.43,9.1,0),(9.504,10.126,.103),(10.366,12.395,1.2)]:ctl('E','Ouverture '+str(a),a,b,52.662,0,h)
for a,b in [(41.442,43.169),(43.474,46.218),(49.572,51.594)]:ctl('N','Baie '+str(a),a,b,13.001,0,1.13)
for y in [-10.011,-9,-8,-7,-6,-5,-4,-3,-2,-1.499]:
    ctl('S','Dalle '+str(y),46.545,48.745+(y+10.012)*3.44/8.514,y,.835,.975,.02)
print('Total',sum(r['n'] for r in results),'valides',sum(r['valides'] for r in results),'manquants',len(missing))
initial='--initial' in sys.argv
out=Path(__file__).resolve().parents[1]/'modele'
assemblages = Path(bpy.data.filepath).stem == 'Bocard-assemblages'
fichier='controle-avant.json' if initial else 'controle-facades.json'
if assemblages:fichier='controle-assemblages.json'
if assises:fichier='controle-assises.json'
if photos:fichier='controle-20-photos.json'
(out/fichier).write_text(json.dumps(dict(controles=results,absents=missing),indent=2,ensure_ascii=False))
if not initial:assert all(r['vide']<=.001 and (r['exces'] or 0)<=.001 for r in results)
