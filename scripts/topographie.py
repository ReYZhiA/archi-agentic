"""Blender 4.3 • blender -b modele/Bocard-belvedere-briques.blend --python-exit-code 1 -P scripts/topographie.py"""
from pathlib import Path
import tempfile,subprocess,os,json,math
from mathutils import geometry,Vector
import bpy,bmesh,numpy as np
root=Path(__file__).resolve().parents[1]
src=bpy.data.scenes['Bocard • Sans fond photo']
o=src.objects['Terrain extérieur'];me=o.data
def sc(*args):return subprocess.check_output(['sculta',*args],text=True)
def interp(t,P):return float(np.interp(t,*zip(*P)))
# Tracé interprété du côté nord. Colonnes = distances Y en mètres.
ys=[2.60644,3.35,4.6,6.13,7.3,9.5,12.02,13.65,15.3,18]
profiles={
-18:[18.95,18.9,18.8,18.6,18.5,18.15,17.8,17.6,17.3,16.5],
-14:[17.57,17.5,17.3,17.2,17,16.75,16.35,16.1,15.8,15.3],
-10:[16.56,16.5,16.38,16.22,16.17,15.91,15.44,15.19,14.74,14.18],
-7.35:[14.56,14.6,14.66,14.8,14.89,14.92,14.7,14.46,14,13.5],
-3:[14.06,14.1,14.15,14.3,14.29,14.11,13.82,13.33,12.98,12.35],
1:[14.02,14.07,14.13,14.20,13.86,13.11,12.57,12.05,11.67,11.12],
2.09:[14.02,14.06,14.09,14.12,13.18,12.18,11.95,11.65,11.14,10.76],
2.55718:[11.87,11.68,11.46,11.36,11.79,11.64,11.07,10.95,10.41,10.05],
3.45:[11.19,11.05,10.85,10.68,10.52,10.44,10.31,10.17,9.78,9.36],
6:[9.06,8.94,8.59,8.28,8.17,8.04,7.8,7.64,7.38,6.9],
8.07318:[7.42,7.24,7.0,6.87,6.79,6.55,6.39,6.13,5.91,5.35],
11:[7.56,7.23,6.74,6.53,6.35,5.89,5.47,5.04,4.65,4.12],
13.39:[6.44,6.39,6.22,5.83,5.17,4.67,4.12,3.74,3.36,2.88],
15.4:[6.44,6.08,5.55,4.44,3.86,3.18,2.74,2.34,2.1,1.67],
17.6:[6.33,5.77,4.07,2.27,1.84,1.3,1.12,.96,.78,.65],
19.24:[6.33,5.15,2.77,.52,.33,.23,.17,.13,.06,.02],
20.4:[6.33,4.78,2.26,.48,.20,.12,.08,.04,.02,-.05],
21.72:[6.35,3.98,2.11,.43,.21,.08,.07,.02,-.04,-.09],
21.87:[2.21,1.99,1.55,.43,.21,.08,.07,.02,-.04,-.09],
25.34:[2.21,2.12,1.41,.45,.25,.13,.07,.04,.02,-.06],
29.35:[2.21,2.03,1.71,1.17,.92,.78,.76,.83,.97,1.21],
32.9617:[2.21,1.76,.94,.64,.78,.72,.54,.42,.71,1.77]}
# Après le mur de I, laisser la crête s’évaser. Garder K sur un replat continu.
for u,row in profiles.items():
    if 19.24<=u<=25.34:
        for j in (4,5,6):row[j]=max(row[j],.055)
def nord(x,y):
    # Le décrochement de façade J se dissipe sur le premier mètre de talus.
    return interp(x,[(u,float(np.interp(y,ys,zz)))for u,zz in profiles.items()])
def west(x,y):
    return interp(x,[(-18,interp(y,[(-25,17.8),(-15,18.1),(-9,18.43),(-4,18.64),(2.61,18.95)])),
        (-13.92515,interp(y,[(-25,16.84),(-14,17.03),(-9,17.42),(-5.157,17.75),(-.5258,17.65),(2.61,17.57)])),
        (-10.08239,interp(y,[(-25,15.93),(-17,16.26),(-12,16.01),(-8.877,15.96537),(-5.157,15.96537),(-.5258,16.75),(2.61,16.56)]))])
def level(x,y,h):
    if x<=32.96171 and y>=2.60643:
        if abs(y-2.60644)<.0001 and x>=21.79751:
            return 4.31 if x<21.8 else 2.21
        return nord(x,y)
    # Appuis du broyeur et du retour de façade. Le pied à 8,077 se prolonge
    # jusqu’à la cassure, avant le retour de l’atelier médian.
    if 8.07317<=x<=13.39219 and -.03219<=y<2.60643:
        return interp(y,[(-.03218,8.10),(0,8.10),(1.0474,interp(x,[(8.07318,7.82),(11,7.99),(13.39218,7.65)])),(2.60644,nord(x,2.60644))])
    if 13.39219<x<=21.79753 and 1.04739<=y<2.60643:
        return interp(x,[(13.39218,7.65),(14.6,6.39),(17,6.35),(21.72,6.35),(21.78,6.345),(21.79752,4.31)])
    if 32.96168<x<32.96172 and 4.99<y<5.01:return .83
    if x<=-10.08238:return west(x,y)
    if -10.0824<x<=2.55719 and y<-8.877:
        rim=interp(x,[(-10.08239,15.93),(-7.43,15.66),(-4,14.83),(-1.6,13.85),(0,12.41),(2.55718,11.8)])
        if x<=-1.6:
            contact=interp(x,[(-10.08239,15.96537),(-8.25239,15.48537),(-1.6,15.48537)])
            mid=interp(x,[(-10.08239,16.26),(-8.25,15.83),(-6,15.67),(-3.79,15.32),(-1.6,14.73)])
            return interp(y,[(-25,rim),(-17,mid),(-14.13,.6*mid+.4*contact),(-10,contact+.06),(-8.877,contact)])
        u=interp(y,[(-25,1),(-17,.36),(-14.13333,.14),(-10,0)])
        ref=interp(x,[(-13.92515,15.3),(-7,13.5),(0,11.8),(6,8.3)])
        return h+u*(rim-ref)
    if 2.55719<x<6 and y<=-14.13332:
        return interp(y,[(-25,interp(x,[(2.55718,11.8),(3.4,11.08),(6,8.3)])),(-20.74,interp(x,[(2.55718,12.25),(3.4,11.77),(6,9.38)])),(-14.13333,interp(x,[(2.55718,12.64),(3.4,12.27),(6,11.06)]))])
    if x>=32.96169 and y>=13:
        bank=interp(x,[(32.96,1.35),(36,1.16),(39,.78),(44,.37),(47,.14),(49,0)])
        lip=interp(x,[(32.96,.42),(36,.25),(39,.045),(44,0),(52.66,0),(60,-.1)])
        low=interp(x,[(47,0),(49,.55),(51,1.05),(56,1.05),(58,0)])
        return lip+bank*interp(y,[(13.65,0),(15,.13),(16.4,.69),(18,1)])-low*interp(y,[(15.30,0),(15.72,1)])-.06*interp(y,[(15.72,0),(18,1)])
    if 27.64<x<=41.39246 and -25.01<y<-15.64668:
        apron=interp(x,[(27.64185,2.2823),(33.22351,2.1623),(41.16918,2.0123)])
        outer=interp(x,[(27.64,2.06),(33,1.92),(39,1.59),(41.39,1.34)])
        return interp(y,[(-25,outer),(-20.74,.47*outer+.53*apron),(-17,apron-.035),(-15.64667,apron)])
    if 41.39246<x<52.66084 and y<=-10:
        toe=interp(x,[(41.39,2.0123),(42.15418,1.29),(43.4,1.14),(46.54,.84),(52.66,.62)])
        side=interp(x,[(41.39,2.0123),(42.15418,1.164),(43.4,.99),(46.54,.88),(52.66,.77)])
        return interp(y,[(-25,interp(x,[(41.39,1.34),(45,.88),(50,.48),(52.66,.38)])),(-20.74,toe-.135),(-17,toe-.07),(-15.14667,toe),(-14.27713,side),(-10,side)])
    if x>=53.31086 and y<13:
        inner=interp(y,[(-25,.38),(-14,.62),(-10,.77),(-1,.68),(0,.57),(6.5,0),(13,0)])
        return interp(x,[(53.31085,inner),(56,inner-.035),(57,inner-.095),(60,interp(y,[(-25,-.18),(-10,.18),(0,.11),(6.5,-.06),(13,-.1)]))])
    return h
# Profils de référence fermés et vérifiés avant de trianguler.
source=root/'modele/profils-nord.forma'
source.write_text('\n'.join('nord%02d = extrude2d([(2.60644,-1.5),(18,-1.5),%s],%.6f,%.6f) | rot(90,0,0) | rot(0,0,90)'%(i,','.join('(%.6f,%.6f)'%(y,h)for y,h in reversed(list(zip(ys,row)))),x,x+.005) for i,(x,row)in enumerate(profiles.items()))+'\n')
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'nord.obj'
    log=sc('eval','--unit','m','--scene',source,'--out',path)
    assert log.count('WT=ok')==len(profiles)
    for l in path.read_text().splitlines():
        if l.startswith('o '):u=list(profiles)[int(l[6:])]
        elif l.startswith('v '):
            x,y,h=map(float,l.split()[1:])
            if h>-1:assert abs(nord(u,y)-h)<1e-4
V=[];F=[];codes=[];idx={}
def pt(x,y,h):
    k=(round(x,5),round(y,5))
    if k not in idx:idx[k]=len(V);V.append((x,y,h))
    return idx[k]
def face(t,c):F.append(t);codes.append(c)
def toggle(es,t):
    for a,b in zip(t,t[1:]+t[:1]):
        if (b,a)in es:es.remove((b,a))
        else:es.add((a,b))
border=set()
for f in me.polygons:
    if f.material_index==3:continue
    t=[]
    for i in f.vertices:
        x,y,h=me.vertices[i].co
        z=level(x,y,h)
        # Rejoindre le nu en retrait de la fosse, également sous le seuil.
        if -13.92516<=x<=2.55719 and abs(y+.5258)<.0001:y=-.56
        t.append(pt(x,y,z))
    if all(V[i][0]<=32.96171 and V[i][1]>=2.60643 for i in t):toggle(border,t)
    else:face(t,f.material_index)
bound=sorted({a for a,b in border});lookup={i:j for j,i in enumerate(bound)}
xy=[Vector(V[i][:2])for i in bound]
for x in sorted(set(list(profiles)[1:-1]+[0,2.8,4.65,9.5,12,14.5,16.4,18.8,21,22.7,24,27,30.5,31.9])):
    for y in sorted(ys[1:-1]+[2.95,3.91,5.4,6.5,8.4,10.7,11.67,12.8,14.4,16.8]):
        xy.append(Vector((x,y)))
P,_,T,origin,_,_=geometry.delaunay_2d_cdt(xy,[(lookup[a],lookup[b])for a,b in border],[],1,1e-6)
rem=[bound[j[0]] if j[0]<len(bound) else pt(x,y,nord(x,y))for (x,y),j in zip(P,origin)]
for t in T:face([rem[k]for k in t],2)
# Prolonger la limite du socle au droit du belvédère, sur les deux flancs.
for westside in (True,False):
    row=sorted([i for i,(x,y,h)in enumerate(V) if abs(y+25)<1e-4 and (x<=6.0001 if westside else x>=27.64183)],key=lambda i:V[i][0])
    fixed=row[:]
    for distance,fact in [(1.7,.19),(3,.26),(5.5,.58),(7.7,.90),(9.5,1)]:
        nxt=[]
        for i in fixed:
            x,y,h=V[i]
            rise=interp(x,[(-18,1.31),(-12,1.72),(-6,2.06),(0,2.36),(6,4.4*.68),(27.64185,.18*.68),(31,.06),(39,-.21),(45,-.48),(52,-.62),(60,-.49)])
            nxt.append(pt(x,y-distance,h+fact*rise))
        for a,b,c,d in zip(nxt,nxt[1:],row[1:],row):
            face([a,b,c],2);face([a,c,d],2)
        row=nxt
# Supprimer les points des anciennes surfaces, refermer également les réservations du bâti.
used=sorted(set(i for t in F for i in t));ids={j:i for i,j in enumerate(used)}
V=[V[i]for i in used];F=[[ids[i]for i in t]for t in F]
import sys
sys.path.insert(0,str(root/'scripts'))
from contacts_site import corriger,appuis
appuis(src,sc,root/'modele/appui-est.forma')
corriger(V,F,codes)
edges=set();n=len(V);nt=len(F)
for t in F:toggle(edges,t)
V+= [(x,y,-1.5)for x,y,h in V]
for t in F[:nt]:face([i+n for i in reversed(t)],3)
for a,b in edges:face([b,a,a+n,b+n],3)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'site.obj'
    path.write_text(''.join('v %.8f %.8f %.8f\n'%p for p in V)+''.join('f '+' '.join(str(i+1) for i in t)+'\n'for t in F))
    report=sc('inspect','--unit','m',path);print(report[:250]);assert 'WT=ok' in report
bm=bmesh.new();data=bpy.data.meshes.new('Bocard • relief général')
data.from_pydata(V,[],F);data.update();bm.from_mesh(data)
assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
bm.free()
for m in me.materials:data.materials.append(m)
for f,k in zip(data.polygons,codes):f.material_index=k
o.data=data
def ground(x,y,mesh=o):
    hit,p,_,_=mesh.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
    assert hit,(x,y)
    return p.z
for x in np.linspace(17.08,21.76,31):
    for y in np.linspace(-20.738,-14.27,45):assert abs(ground(x,y)-8.138218)<.001
for x,y,h in [(-3.1,0,13.97468),(52.9,7.765,0),(52.9,0,.57),(27.64185,-15.14667,2.2823),(33.22351,-15.14667,2.1623),(41.16918,-15.14667,2.0123),(22.25,-20.74,2.138218)]:
    assert abs(ground(x,y)-h)<.002,(x,y,ground(x,y))
# Présentation distincte du calque des hypothèses.
s=bpy.data.scenes.new('01 • Topographie générale')
s.world=src.world.copy();s.world.node_tree.nodes.get('Background').inputs[1].default_value=.68
s.unit_settings.system='METRIC';s.unit_settings.scale_length=1
def collection(title):
    c=bpy.data.collections.new(title);s.collection.children.link(c);return c
site=collection('01 • Bâti et abords');isolines=collection('02 • Courbes 1 m');cams=collection('03 • Quatre côtés et plan')
def mat(name,rgb):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);return m
for ob in src.objects:
    if ob==o or ob.hide_render or ob.type!='MESH':continue
    if ob.name.startswith(('H • talus','H • sentier')):
        cp=ob.copy();cp.data=ob.data.copy();cp.data.materials[0]=mat('Terre • accès bois',(.40,.415,.245));site.objects.link(cp)
    else:site.objects.link(ob)
sun=src.objects['Soleil'].copy();sun.data=sun.data.copy();sun.data.energy=2.05;sun.data.angle=.14;site.objects.link(sun)
sun.rotation_euler=Vector((.35,.48,-1)).to_track_quat('-Z','Y').to_euler()
terrain=bpy.data.objects.new('Site • surface de présentation',data.copy());site.objects.link(terrain)
terrain.data.materials.clear()
for name,c in [('Prairie',(.315,.398,.212)),('Cour',(.62,.54,.39)),('Talus',(.42,.46,.25)),('Socle',(.265,.207,.158)),('Replat',(.54,.44,.28)),('Couvert',(.215,.313,.178)),('Bord du chemin',(.472,.422,.298))]:terrain.data.materials.append(mat('Site • '+name,c))
for f,k in zip(terrain.data.polygons,codes):
    x,y,h=f.center
    if k==3:j=3
    elif k==5:j=4
    elif k==0 or k==1:j=1
    elif x>27.64 and y<0 and y>-20.74 and x<53.31:j=1
    elif x>52.65 and -14.27713<y<13.65:j=6
    elif 27.64<x<60 and -25<y<-20.74:j=6
    elif x<2.1 and -.6<y<2.62 and x>-8:j=6
    elif y>4 and 3<x<33 and not (19.24<x<25.35 and 6.13<y<12.02):j=5
    elif y>13 and y<15.31 and x>=33:j=6
    elif y<-25 or x<-10 or y>15:j=2
    else:j=0
    f.material_index=j
for k in (0,1):
    curve=bpy.data.curves.new('Courbes • '+str(k),'CURVE');curve.dimensions='3D';curve.bevel_depth=.024 if k else .012;curve.bevel_resolution=0
    for t,code in zip(F[:nt],codes[:nt]):
        if code==5:continue
        vs=[Vector(V[i])for i in t];lo,hi=min(v.z for v in vs),max(v.z for v in vs)
        if hi-lo>2 and max((a-b).xy.length for a,b in zip(vs,vs[1:]+vs[:1]))<.7:continue
        for z in range(math.ceil(lo),math.ceil(hi)):
            if (z%5==0)!=k:continue
            pp=[]
            for a,b in zip(vs,vs[1:]+vs[:1]):
                if min(a.z,b.z)<=z<max(a.z,b.z):
                    p=a.lerp(b,(z-a.z)/(b.z-a.z));pp.append((p.x,p.y,z+.012,1))
            if len(pp)==2 and pp[0]!=pp[1]:
                sp=curve.splines.new('POLY');sp.points.add(1)
                for q,v in zip(sp.points,pp):q.co=v
    line=bpy.data.objects.new('Courbes • '+('5 m' if k else '1 m'),curve);isolines.objects.link(line)
    curve.materials.append(mat('Tracé • '+str(k),(.089,.12,.064)if k else (.18,.212,.118)))
C={}
def camera(key,vec,target,width):
    c=bpy.data.cameras.new(key);c.type='ORTHO';c.ortho_scale=width;c.clip_end=500
    ob=bpy.data.objects.new('SITE • '+key,c);cams.objects.link(ob)
    ob.location=Vector(target)+Vector(vec);ob.rotation_euler=(-Vector(vec)).to_track_quat('-Z','Y').to_euler();C[key]=ob
for label,x,y in [('sud',0,-1),('nord',0,1),('est',1,0),('ouest',-1,0)]:
    camera(label,(x*110,y*110,0),(21,-8.25,9.5),83)
    camera(label+'-haut',(x*110,y*110,86),(21,-8.25,8.5),100)
camera('plan',(0,0,150),(21,-8.25,0),83)
C['plan'].rotation_euler=(0,0,0)
camera('ensemble',(68,-106,115),(21,-8.25,8),102)
camera('nord-atelier',(4,28,5.5),(12.3,0,8.9),13)
camera('nord-angle',(-6,27,6.5),(30.9,3,2.95),12)
camera('nord-median',(3,24,6),(21.72,1.8,5.15),9)
camera('sud-annexe',(0,-35,7),(7,-14,11),15)
camera('est-dalle',(25,-6,9),(45,-4,1.9),16)
camera('ouest-hauteur',(-24,-8,13),(-12,-3,17),15)
camera('nord-cuves',(3,24,6),(15,1,7.65),10)
bpy.context.window.scene=s
s.camera=C['ensemble'];s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False
s.render.film_transparent=True;s.render.resolution_percentage=100;s.render.image_settings.color_mode='RGBA'
s.render.resolution_x=2000;s.render.resolution_y=1560;s.render.filepath='//../rendus/site-ensemble.png'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=3
        v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.overlay.show_overlays=False;v.shading.show_cavity=True
info=bpy.data.texts.new('SITE • Guide de lecture')
info.write('''LE BOCARD    /    TOPOGRAPHIE • mètres, seuil de la halle à 0,00
La scène 01 présente le terrain au naturel. Les courbes à 1 m et 5 m sont masquables en collection 02.
Les quatre caméras cardinales sont orthographiques. En vue ouest, le terrain masque presque toute la construction.
Sélectionner les vues -haut pour lire les terrasses. La scène Belvédère conserve le code des incertitudes.
Les verts et les tons sable de la scène 01 distinguent les surfaces du modèle, sans valeur de relevé.
H • rive amont à niveau, largeur 2,50 m, appuis supposés. I • sol voisin du seuil.
FG • le sol amont affleure les briques. Fond horizontal proposé à +8,14 m.
K • vestiges à position A2, niveaux du talus, pieds et hauteur des murs à contrôler.
L • contrebas, cote du pied du muret et largeur du replat supposés.
Les profils entre les points de contrôle, le contour extérieur et le socle à -1,50 m sont conventionnels.''')
# Mesures de profils sur le terrain final, sans surélévation graphique.
samples={}
for name,y in [('nord',6.3),('sud',-21.8)]:
    bpy.context.view_layer.update()
    samples[name]=[[float(x),ground(x,y,terrain)]for x in np.linspace(-17.999,59.999,781) if name=='sud' or x<32.96]
(root/'modele/profils-site.json').write_text(json.dumps(samples))
if os.getenv('FINAL'):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'modele/Bocard-quatre-facades.blend'))
for name in os.getenv('VUES',' '.join(list(C)+['bati-'+side for side in ('nord','sud','est','ouest')])).split():
    if name.startswith('bati-'):
        terrain.hide_render=True;isolines.hide_render=True
        name=name[5:]
        prefix='bati-'
    else:
        terrain.hide_render=False;isolines.hide_render=False;prefix=''

    s.camera=C[name];s.render.resolution_percentage=100 if os.getenv('FINAL') else 34
    s.cycles.samples=12 if os.getenv('FINAL') else 3
    s.render.resolution_y=660 if name in ['sud','est','nord','ouest'] else 1360 if name=='plan' else 1560
    s.render.filepath='/tmp/site-'+prefix+name+'.png';bpy.ops.render.render(write_still=True,scene=s.name)
