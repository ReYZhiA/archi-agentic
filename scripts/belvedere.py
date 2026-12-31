"""Depuis le dépôt, blender -b modele/Bocard-aval.blend --python-exit-code 1 -P scripts/belvedere.py"""
import bpy,bmesh,subprocess,tempfile,os,json
import numpy as np
from pathlib import Path
from mathutils import Vector,geometry
root=Path(__file__).resolve().parents[1]
def sc(*args):return subprocess.check_output(['sculta',*args],text=True)
s=bpy.data.scenes['Bocard • Sans fond photo'].copy()
s.name='Belvédère • Relief sud';s.use_fake_user=True
bpy.context.window.scene=s
o=s.objects['Terrain extérieur'];me=o.data
def collection(title):
    c=bpy.data.collections.new(title);s.collection.children.link(c);return c
lines=collection('06   FG  |  Courbes tous les 0,50 m')
clot=collection('07   FG  |  Clôture indicative')
cameras=collection('08   FG  |  Vues du talus')
def mat(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
# Stations suivant Y, de la limite graphique sud vers la façade.
Y=[-25,-23.6,-22,-20.74,-19.35,-17,-15.65,-14.27713]
X=[6,8.07318,11,13.39218,14.6,16,17.2,17.55,19,20.6,21.776,22.25,22.35568,25,27.64185]
Z=[
[8.3,8.66,9.06,9.38,9.74,10.33,10.68,11.02],
[9.08,9.06,8.78,8.48,8.38,8.55,8.86,9.22],
[8.97,8.69,8.07,7.78,7.54,7.51,7.82,8.05],
[8.36,8.04,7.37,7.02,6.83,6.81,6.94,7.1],
[8.03,7.72,7.02,6.74,6.38,6.16,6.17,6.37],
[7.41,7.07,6.33,6.04,5.91,5.86,6.04,6.29],
[6.88,6.51,5.82,5.49,5.35,5.51,5.94,6.28],
[6.71,6.32,5.65,5.29,5.12,5.27,5.87,6.34],
[5.90,5.40,4.76,4.28,4.06,4.39,5.22,6.33],
[4.62,4.12,3.54,3.02,2.96,3.34,4.37,6.32],
[3.74,3.16,2.60,2.138218,2.18,2.24,2.47,5.1],
[3.48,2.86,2.38,2.138218,2.15,2.22,2.26,2.26],
[3.43,2.83,2.35,2.2,2.23,2.26,2.2823,2.2823],
[2.43,2.27,2.17,2.11,2.19,2.29,2.2823,2.2823],
[2.06,2.07,2.09,2.1,2.18,2.29,2.2823,2.2823]]
# Observation de terrain : le vide se limite à la hauteur des briques.
def bas_brique(prefix):
    return min((ob.matrix_world@v.co).z for ob in s.objects if ob.name.startswith(prefix+' · panneau de brique') for v in ob.data.vertices)
niveau=bas_brique('Belvédère amont estimé')
assert abs(niveau-bas_brique('Belvédère'))<.001
def z(x,y):
    low=float(np.interp(x,X,[np.interp(y,Y,row) for row in Z]))
    amont=np.interp(x,[13.39218,15.3,16.7,17.0,17.55,19,21.8,22.12],[0,.58,.96,1,.95,.66,.07,0])
    talus=low+amont*(niveau-low)
    # Retour en bout et retombée noyée dans le mur aval. Parement inconnu.
    part=np.interp(x,[17.0,21.8,22.12],[1,1,0])*np.interp(y,[-20.78,-20.74],[0,1])
    if 17.0<=x<=21.8 and y>=-20.74:return niveau
    if x<17:return float(talus)
    return float(talus+part*(niveau-talus))
Xg=sorted(X[1:-1]+[17.08,21.8,22.12])
Yg=sorted(Y+[-20.78])
# Sculta produit les gabarits de coupe et les poteaux de clôture en mètres.
posts=[(x,float(np.interp(x,[7,12,16,19,22,25],[-22.4,-21.6,-21.94,-22.34,-22.86,-23.6]))) for x in [7.6,10,12.4,14.8,17.2,19.6,22,24.4]]
forma=['socle = extrude2d([(10.89,6.9),(13.327,6.9),(13.327,8.077),(10.89,8.077)],13.81,14.13333) | rot(90,0,0)']
for i,x in enumerate(Xg):
    poly=','.join('(%s,%.6f)'%(y,z(x,y))for y in Yg[::-1])
    forma.append(f'coupe{i} = extrude2d([(-25,-1.5),(-14.27713,-1.5),{poly}],{x},{x+.008}) | rot(90,0,0) | rot(0,0,90)')
for i,(x,y) in enumerate(posts):
    forma.append(f'piquet{i} = cyl(.024,1.42,segs=10) | move({x},{y},{z(x,y)+.56})')
path=root/'modele/belvedere-briques.forma';path.write_text('\n'.join(forma)+'\n')
with tempfile.TemporaryDirectory() as tmp:
    obj=Path(tmp)/'rep.obj';result=sc('eval','--unit','m','--scene',path,'--out',obj)
    assert result.count('WT=ok')==len(forma),result
    pts=[];parts={}
    for l in obj.read_text().splitlines():
        if l.startswith('o '):faces=parts[l[2:]]=[]
        if l.startswith('v '):pts.append(tuple(map(float,l.split()[1:])))
        if l.startswith('f '):faces.append([int(i)-1 for i in l.split()[1:]])
    for i,x in enumerate(Xg):
        pp=[pts[j] for f in parts['coupe%d'%i]for j in f]
        # Certains sommets colinéaires du profil peuvent être fusionnés.
        profile=sorted(set((b,c) for _,b,c in pp if c>0))
        for y in Yg:
            assert abs(np.interp(y,*zip(*profile))-z(x,y))<1e-4
def item(name,v,f,m,c):
    data=bpy.data.meshes.new(name);data.from_pydata(v,[],f);data.update();data.materials.append(m)
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);return ob
q=parts['socle'];a=min(map(min,q));b=max(map(max,q))
foot=item('FG • raccord sous atelier estimé',pts[a:b+1],[[j-a for j in t]for t in q],s.objects['Atelier amont'].data.materials[0],o.users_collection[0])
green=mat('Clôture • position interprétée',(.025,.135,.108))
for i,p in enumerate(posts):
    f=parts['piquet%d'%i];a=min(map(min,f));b=max(map(max,f))
    item('FG • piquet estimé %d'%i,pts[a:b+1],[[j-a for j in q] for q in f],green,clot)
def line(name,paths,m,w,c):
    data=bpy.data.curves.new(name,'CURVE');data.dimensions='3D';data.bevel_depth=w;data.bevel_resolution=1
    for path in paths:
        sp=data.splines.new('POLY');sp.points.add(len(path)-1)
        for t,p in zip(sp.points,path):t.co=(*p,1)
    ob=bpy.data.objects.new(name,data);c.objects.link(ob);data.materials.append(m)
for h in [.22,.68,1.15]:line('FG • fil indicatif',[[(x,y,z(x,y)+h)for x,y in posts]],green,.009,clot)
# Le contour est repris sommet pour sommet. La jupe suit le nouveau bord extérieur.
V=[tuple(v.co)for v in me.vertices];F=[];codes=[];border=set()
for f in me.polygons:
    ids=list(f.vertices)
    if all(5.99999<=V[i][0]<=27.64186 and V[i][1]<=-14.27712 and V[i][2]>-1 for i in ids):
        for i,j in zip(ids,ids[1:]+ids[:1]):
            if (j,i) in border:border.remove((j,i))
            else:border.add((i,j))
    else:F.append(ids);codes.append(f.material_index)
bound=sorted({i for i,j in border});lookup={i:j for j,i in enumerate(bound)}
xy=[Vector(V[i][:2])for i in bound]
for i in bound:
    x,y,h=V[i]
    if y<-24.99 or (13.40<x<22.13 and y>-14.29):V[i]=(x,y,z(x,y))
for i,(x,y,h) in enumerate(V):
    if 13.40<x<22.13 and -14.27714<y<-14.26 and h>0:V[i]=(x,y,z(x,y))
for x in sorted(set(Xg+[7.2,9.4,12,15.3,16.6,16.92,17.0,17.12,18.3,19.8,21.3,21.7,21.9,23.5,26.3])):
    for y in sorted(Yg[1:-1]+[-24.4,-22.8,-21.4,-20,-18.2,-16.3,-15.14667,-14.65,-14.35]):
        xy.append(Vector((x,y)))
constraints=[(lookup[i],lookup[j])for i,j in border]
for axis,value,a,b in [(0,17,-20.74,-14.35),(0,21.8,-20.74,-14.35),(1,-20.74,17,21.8),(1,-14.35,17,21.8)]:
    ids=sorted((p[1-axis],i)for i,p in enumerate(xy) if abs(p[axis]-value)<.00001 and a-.00001<=p[1-axis]<=b+.00001)
    constraints.extend((i,j)for (_,i),(_,j) in zip(ids,ids[1:]))
points,edges,tri,orig,_,_=geometry.delaunay_2d_cdt(xy,constraints,[],1,1e-6)
remap=[]
for pt,inds in zip(points,orig):
    i=inds[0];x,y=pt
    if i<len(bound):remap.append(bound[i])
    else:remap.append(len(V));V.append((x,y,z(x,y)))
F0=len(F)
for t in tri:
    face=[remap[i] for i in t];F.append(face)
    x,y,h=sum((Vector(V[i])for i in face),Vector())/3
    codes.append(0 if x>27.64185 and -15.64667<y<-15.14667 else 1 if x>22.35567 and y>-20.74 else 5 if 17.55<x<22.12 and y>-20.78 else 4)
# Premier plan extrapolé en amont de la clôture. Prolongement fermé du même massif.
south=sorted((p[0],i)for i,p in enumerate(V) if abs(p[1]+25)<1e-4 and p[2]>0 and 5.9999<=p[0]<=27.642)
bottom={round(x,4):i for i,(x,y,h)in enumerate(V)if abs(y+25)<1e-4 and h<0}
base=[bottom[round(x,4)] for x,i in south]
outside={i for x,i in south}|set(base)
for i in reversed(range(F0)):
    if set(F[i])<=outside:
        assert codes[i]==3
        F.pop(i);codes.pop(i);F0-=1
rows=[[i for x,i in south]]
for distance,factor in [(1.7,.19),(3,.26),(5.5,.58),(7.7,.90),(9.5,1)]:
    rows.append([])
    for x,i in south:
        dz=np.interp(x,[6,11,15,19,22,25,27.64185],[4.4,3.8,3.25,2.93,2.65,1.1,.18])
        rows[-1].append(len(V));V.append((x,-25-distance,V[i][2]+factor*dz*.68))
    for j in range(len(south)-1):
        a,b=rows[-1][j:j+2];d,c=rows[-2][j:j+2]
        F.extend([[a,b,c],[a,c,d]]);codes.extend([6,6])
for j in range(len(south)):
    V.append((south[j][0],-34.5,-1.5))
lower=list(range(len(V)-len(south),len(V)))
for j in range(len(south)-1):
    a,b=lower[j:j+2];d,c=rows[-1][j:j+2]
    F.extend([[a,b,c,d],[base[j],base[j+1],b,a]]);codes.extend([3,3])
for j in [0,-1]:
    face=[base[j],lower[j]]+[row[j]for row in rows[::-1]]
    F.append(face[::-1] if j==-1 else face);codes.append(3)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp)/'massif.obj'
    path.write_text(''.join('v %.8f %.8f %.8f\n'%v for v in V)+''.join('f '+' '.join(str(i+1)for i in f)+'\n'for f in F))
    result=sc('inspect','--unit','m',path);print(result[:230]);assert 'WT=ok' in result
new=bpy.data.meshes.new('Terrain • reprise locale FG');new.from_pydata(V,[],F);new.update()
for m in list(me.materials)+[mat('FG • pente interprétée',(.35,.47,.23)),mat('FG • niveau du bas des briques',(.59,.30,.15)),mat('FG • versant extrapolé',(.455,.49,.28))]:new.materials.append(m)
for f,k in zip(new.polygons,codes):f.material_index=k
bm=bmesh.new();bm.from_mesh(new);assert all(e.is_contiguous and e.is_manifold for e in bm.edges);bm.free()
o.data=new
ink=mat('Courbe maîtresse',(.10,.125,.043));fine=mat('Demi-niveau',(.23,.275,.123))
for n in range(5,29):
    lvl=n/2;paths=[]
    for f in F[F0:]:
        if len(f)!=3 or max(V[i][2]for i in f)-min(V[i][2]for i in f)>1.5:continue
        hits=[]
        for i,j in zip(f,f[1:]+f[:1]):
            a,b=Vector(V[i]),Vector(V[j])
            if min(a.z,b.z)<=lvl<max(a.z,b.z):
                p=a.lerp(b,(lvl-a.z)/(b.z-a.z));hits.append((p.x,p.y,lvl+.012))
        if len(hits)==2:paths.append(hits)
    if paths:line('FG • +%.2f m'%lvl,paths,fine if n%2 else ink,.008 if n%2 else .018,lines)
def cam(name,pos,target,width=None,lens=30):
    data=bpy.data.cameras.new(name);ob=bpy.data.objects.new(name,data);cameras.objects.link(ob)
    ob.location=pos;ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
    data.clip_end=350
    if width:data.type='ORTHO';data.ortho_scale=width
    else:data.lens=lens
    return ob
cams={'relief':cam('FG • ensemble',(29,-49,42),(17.2,-20,6.1),33),
      'proche':cam('FG • 01 au ras du talus',(12.6,-29.3,11.02),(19.9,-20.85,8.95),lens=26),
      'haut':cam('FG • 02 depuis la pente',(10.25,-33.5,13.48),(20,-21.5,10.15),lens=26),
      'plan':cam('FG • plan',(17,-23,60),(17,-23,0),34)}
s.camera=cams['relief']
s.render.resolution_x=1600;s.render.resolution_y=1000
s.render.resolution_percentage=100;s.cycles.samples=16;s.cycles.use_denoising=False
s.render.filepath='//../rendus/Belvedere.png'
s.render.film_transparent=True
s.render.image_settings.color_mode='RGBA'
for a in bpy.context.screen.areas:
    if a.type=='VIEW_3D':
        v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.region_3d.view_camera_zoom=5
        v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
note=bpy.data.texts.new('FG • Relief du belvédère')
note.write("""Deux vues depuis le versant, EC357237. Pente et clôture indicatives. Les caméras 01 et 02 restituent des directions de regard approximatives.
Vert olive = pente proposée. Brun = fond au niveau du bas des briques amont. Continuité horizontale supposée jusqu’au mur aval. Le reste du versant hachuré est inchangé.
Courbes espacées de 0,50 m, trait fort au mètre. Les masquer en désactivant la collection 06. Clôture en 07.
Le mur aval p.5 conserve 6,00 m et 9,92 m au-dessus du sol de référence A2. Ne pas transférer ces cotes au mur amont, toujours hypothétique.
Le creux est limité aux briques. La forme du retour en bout, le remplissage et le profil du talus restent à vérifier. Au-delà de Y = −25 m, le premier plan est extrapolé jusqu’à −34,50 m.""")
o['FG • EC357237']='Hypothèse de relief. Lire la note FG. Sol au pied des briques amont confirmé. Cote locale issue du modèle.'
# Contrôles sur le maillage final
for x in [17.08,17.2,17.55,17.56,18,19,20.6,21.76]:
    for y in np.linspace(-20.738,-14.27,45):
        hit,p,_,_=o.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
        assert hit and abs(p.z-niveau)<.003,(x,y,p.z,niveau)
print('Contact amont et fond contrôlés',niveau)
sections={}
for x in [10,17,19,22.25,22.3,25]:
    profile=[]
    for y in np.linspace(-34.499,-14.28,221):
        hit,p,_,_=o.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
        assert hit
        profile.append([y,p.z])
    sections[str(x)]=profile
sections['traverse']=[]
sections['briques']=[]
for x in np.linspace(6.01,27.63,1200):
    hit,p,_,_=o.ray_cast(Vector((x,-18.2,30)),Vector((0,0,-1)))
    assert hit
    if 17.08<x<21.78:assert abs(p.z-niveau)<.001
    sections['briques'].append([x,p.z])
for x in np.linspace(6.01,27.63,340):
    hit,p,_,_=o.ray_cast(Vector((x,-21.8,30)),Vector((0,0,-1)))
    assert hit
    sections['traverse'].append([x,p.z])
(root/'modele/profils-belvedere-briques.json').write_text(json.dumps(sections))
if os.getenv('FINAL'):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'modele/Bocard-belvedere-briques.blend'))
for name,ob in cams.items():
    s.camera=ob
    s.render.resolution_percentage=100 if os.getenv('FINAL') else 42
    s.cycles.samples=16 if os.getenv('FINAL') else 3
    s.render.filepath='/tmp/fg-'+name+'.png'
    bpy.ops.render.render(write_still=True,scene=s.name)
