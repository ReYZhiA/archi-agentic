"""Blender 4.3.2, à lancer sur la copie du commit 308f173 après terrain_mur_nord.py."""
import bpy,sys,os,random
from math import *
sys.path.insert(0,os.path.abspath('scripts'))
from terrain_mur_nord import A,B,H,L,mask,low,high,ramp,REVEAL,CAP
from pathlib import Path
D=bpy.data
elev,oblique,bas=D.scenes
def render(s,path,percent=100,samples=12):
    r=s.render
    old=r.filepath,r.resolution_percentage,s.cycles.samples
    r.filepath=os.path.abspath(path)
    r.resolution_percentage=percent
    s.cycles.samples=samples
    bpy.ops.render.render(scene=s.name,write_still=True)
    r.filepath,r.resolution_percentage,s.cycles.samples=old

def ground(name,upper):
    o=D.objects['Nord • '+name]
    vs,fs=[],[]
    for l in Path('/tmp/palier-'+('haut' if upper else 'bas')+'.obj').read_text().splitlines():
        p=l.split()
        if p[0]=='v': vs.append(tuple(map(float,p[1:])))
        else: fs.append(tuple(int(v)-1 for v in p[1:]))
    m=D.meshes.new(o.name)
    m.from_pydata(vs,[],fs)
    for mat in o.data.materials: m.materials.append(mat)
    o.data=m
    g=o.vertex_groups.new(name='Densité • herbacées')
    for i,(x,y,z) in enumerate(vs):
        if z>0: g.add([i],mask(x,y,upper),'REPLACE')
    for p in m.polygons: p.use_smooth=p.normal.z>.6
    m.update()
ground('Fosse et broyeur',False)
ground('Porte haute',True)
rng=random.Random(3017)
u=rng.uniform
def export(o,key):
    with open('/tmp/'+key+'.obj','w') as f:
        for v in o.data.vertices: print('v',*(o.matrix_world@v.co),file=f)
        for p in o.data.polygons: print('f',*(i+1 for i in p.vertices),file=f)
for name,value in [('Corps haut · seuil nord',H),('Broyeur · plancher bas',L)]:
    o=D.objects[name]
    assert abs(max((o.matrix_world@v.co).z for v in o.data.vertices)-value)<.0001
wall=D.objects['Soutènement • moellons côté bas']
# Affleurement des pierres basses au bord du terrain. Joints en retrait.
for i in range(0,len(wall.data.vertices),16):
    front=wall.data.vertices[i+8:i+16]
    x=A if min(v.co.z for v in front)<L+.235 else u(.759,A)
    for v in front: v.co.x=x
crown=next(o for o in D.objects if o.name.startswith('Soutènement • pierres'))
core=D.objects['Soutènement • noyau, pied supposé']
tip=D.objects['Soutènement • tête au nord']
# L'arase suit exactement la rive haute. Préserver les assises enterrées.
for obj in (core,wall,tip):
    for v in obj.data.vertices:
        x,y,z=v.co
        v.co.z+=max(0,(z-L-.30)/(H-L-.30))*(REVEAL-CAP+ramp(y))
for i in range(0,len(crown.data.vertices),12):
    for j,v in enumerate(crown.data.vertices[i:i+12]):
        x,y,z=v.co
        v.co.z=H+ramp(y)+REVEAL+(-CAP if j%6<2 else
                -.022 if j%6 in (2,5) else 0)
# Le raccord longeant la façade reprend le même profil que le palier.
west=D.objects['Nord • Raccord ouest']
xs=sorted(set([round(v.co.x,6) for v in D.objects['Nord • Porte haute'].data.vertices
               if v.co.x < -3.793]+[-3.793]))
row=[(x,high(x,-.065)) for x in xs]+[(-3.793,12.85),(xs[0],12.85)]
n=len(row)
m=D.meshes.new(west.name)
m.from_pydata([(x,y,z) for y in (-.517,-.065) for x,z in row],[],
    [tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
m.materials.append(west.data.materials[0])
west.data=m
bank=D.objects['Nord • Talus ouest']
for v in bank.data.vertices:
    if v.co.z>0: v.co.z=high(v.co.x,0)
for o,key in [(core,'noyau'),(tip,'tete'),(west,'raccord'),(bank,'talus')]:
    export(o,key)
for o,key in [(wall,'moellons'),(crown,'arase'),(D.objects['Nord • Fosse et broyeur'],'bas'),(D.objects['Nord • Porte haute'],'haut')]:
    export(o,key)
# Pierres apparentes sur les 37 cm sous le couronnement.
points,faces,colors=[],[],[]
shade=random.Random(296)
for line in Path('/tmp/rive.obj').read_text().splitlines():
    p=line.split()
    if not p: continue
    if p[0]=='o': tint=shade.randrange(len(wall.data.materials))
    if p[0]=='v':
        x,y,z=map(float,p[1:])
        points.append((x,y,z+ramp(y)))
    if p[0]=='f':
        faces.append([int(k)-1 for k in p[1:]])
        colors.append(tint)
m=D.meshes.new('Assises hautes')
m.from_pydata(points,[],faces)
for mat in wall.data.materials: m.materials.append(mat)
m.polygons.foreach_set('material_index',colors)
lining=D.objects.new('Murette • face du palier haut',m)
wall.users_collection[0].objects.link(lining)
export(lining,'rive-haute')

# Fermer les joints sous la ligne du sol, sans recouvrir les moellons.
def bedding():
    import bmesh
    ground_mesh=D.objects['Nord • Fosse et broyeur'].data
    border=sorted((v.co.y,v.co.z) for v in ground_mesh.vertices if abs(v.co.x-A)<1e-6 and v.co.z>0)
    border=border[:-1]+[(9.51871,L)]
    profile=[(y,z+.005) for y,z in border]+[(9.51871,8.07692),(-.03,8.07692)]
    n=len(profile)
    mesh=D.meshes.new('Mortier du pied')
    mesh.from_pydata([(x,y,z) for x in (A-.05,A) for y,z in profile],[],
        [tuple(range(n)),tuple(reversed(range(n,2*n)))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
    obj=D.objects.new('Mortier • assises enterrées',mesh)
    col=wall.users_collection[0]
    col.objects.link(obj)
    mesh.materials.append(D.objects['Soutènement • noyau, pied supposé'].data.materials[0])
    cutter=wall.copy()
    cutter.data=wall.data.copy()
    col.objects.link(cutter)
    bm=bmesh.new()
    bm.from_mesh(cutter.data)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if min(k.co.z for k in wall.data.vertices[v.index//16*16:v.index//16*16+16])>L+.235],context='VERTS')
    for v in bm.verts:v.co.x+=.01 if v.co.x>A-.025 else -.01
    bm.to_mesh(cutter.data)
    bm.free()
    mod=obj.modifiers.new('Joints','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.object=cutter
    mod.solver='EXACT'
    bpy.context.view_layer.update()
    with bpy.context.temp_override(object=obj,active_object=obj):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    D.objects.remove(cutter,do_unlink=True)
    export(obj,'mortier')
bedding()

# Deux montants à gauche de la porte, repérés par rapport à son jambage.
pieces={}
verts=[]
for line in Path('/tmp/supports.obj').read_text().splitlines():
    p=line.split()
    if not p:continue
    if p[0]=='o':
        key=p[1]
        pieces[key]=[]
    if p[0]=='v': verts.append(tuple(map(float,p[1:])))
    if p[0]=='f': pieces[key].append([int(k)-1 for k in p[1:]])
for key,faces in pieces.items():
    indices=sorted(set(sum(faces,[])))
    mesh=D.meshes.new(key)
    mesh.from_pydata([verts[i] for i in indices],[],[[i-indices[0] for i in f] for f in faces])
    mat=D.materials.new('Nord • '+key)
    mat.diffuse_color={'montant':(.105,.058,.032,1),'console':(.084,.072,.054,1),'isolateur':(.57,.61,.53,1)}[key]
    mesh.materials.append(mat)
    for x in (-1.84,-1.34):
        o=D.objects.new('Support estimé • '+key,mesh)
        wall.users_collection[0].objects.link(o)
        o.location=(x,-.517,16.56)

if 'test' in sys.argv:
    render(bas,'/tmp/test.png',50,6)
    sys.exit()
if 'bare' in sys.argv:
    render(oblique,'/tmp/nu.png',50,8)
    sys.exit()

veg=D.collections.new('05  •  Végétation nord | estimée')
for s in D.scenes: s.collection.children.link(veg)
palette=[]
for label,color in [('Ombre','384123'),('Fougère','697337'),('Lichen','989543'),('Paille','c49f57'),('Sauge','84894e'),('Foin','d0bb79'),('Mousse','505c24')]:
    m=D.materials.new('Nord • '+label)
    m.diffuse_color=tuple((v/255)**2.2 for v in bytes.fromhex(color))+(1,)
    m.roughness=.89
    palette.append(m)
V,F,C=[],[],[]
def finish(label):
    m=D.meshes.new(label)
    m.from_pydata(V,[],F)
    for mat in palette:m.materials.append(mat)
    m.polygons.foreach_set('material_index',C)
    veg.objects.link(D.objects.new(label,m))
    V.clear()
    F.clear()
    C.clear()
def blade(x,y,z,h,w,a,d,c,drop=0):
    dx,dy=cos(a),sin(a)
    k=len(V)
    for t,b in [(0,.45),(.36,1),(.73,.65)]:
        r=d*t**1.65
        for sign in (-1,1):
            V.append((x+dx*r+sign*w*b*dy,y+dy*r-sign*w*b*dx,z+h*t-drop*t*t))
    V.append((x+dx*d,y+dy*d,z+h-drop))
    F.extend([(k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4),(k+4,k+5,k+6)])
    C.extend([c]*3)
for upper,fn in [(False,low),(True,high)]:
    for _ in range(3500):
        d,y=u(.035,1.73),u(.09,9.44)
        x=B-d if upper else A+d
        density=mask(x,y,upper)
        if rng.random()>density: continue
        size=(.19+.57*density)*u(.55,1.32)*(.58 if upper else 1)
        tint=rng.choice([0,1,1,2,3,4,6])
        for j in range(23):
            xx,yy=x+u(-.032,.032),y+u(-.04,.04)
            h=size*u(.45,1.25)
            blade(xx,yy,fn(xx,yy)-.018,h,u(.004,.012),u(0,tau),h*u(.14,.83),
                  tint if j%3 else rng.randrange(6),h*u(.02,.59))
    finish('Touffes • '+('rive haute' if upper else 'pied du broyeur'))
# Plantes suivant les vraies arêtes des assises.
for i in range(0,len(wall.data.vertices),16):
    vs=wall.data.vertices[i+8:i+16]
    x,y,z=max((v.co for v in vs),key=lambda p:p.z)
    if y<.1 or y>9.37:continue
    q=exp(-((y-1.42)/.76)**2)+.8*exp(-((y-6.12)/.65)**2)+.4*exp(-((y-8.8)/.5)**2)
    if rng.random()>q*(.12+.65*exp(-((H-z)/1.2)**2)+.7*exp(-((L-z)/1.35)**2)):continue
    for _ in range(25):
        a=u(-1.48,1.48)
        blade(x-.009,y+u(-.055,.055),z-.01,u(.045,.19),u(.009,.028),a,u(.05,.2),rng.choice([0,1,2,6]),u(.01,.19))
finish('Petites plantes des joints')
for i in range(0,len(crown.data.vertices),12):
    vs=crown.data.vertices[i:i+6]
    if rng.random()<.42:continue
    a,b=vs[4].co,vs[3].co
    for _ in range(140):
        t=u(.08,.94)
        x=u(.35,.715)
        y=a.y*(1-t)+b.y*t
        z=a.z*(1-t)+b.z*t-.009
        blade(x,y,z,u(.023,.078),u(.012,.035),u(0,tau),u(.02,.058),rng.choice([0,1,6,6,2]))
finish('Mousses • pierres de couronnement')
from mathutils import Vector
def detail(label,eye,target,lens):
    camera=D.cameras.new(label)
    camera.lens=lens
    obj=D.objects.new(label,camera)
    wall.users_collection[0].objects.link(obj)
    obj.location=eye
    obj.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    return obj
upper_cam=detail("Murette • depuis la porte haute",(-4.3,1.05,15.87),(.58,4.32,14.41),28)
photo_cam=detail("Mur • contre-plongée photo",(10.7,9.3,9.84),(.78,-.03,16.55),18)
original=bas.camera
for camera,file in [(upper_cam,'mur-nord-haut'),(photo_cam,'mur-nord-photo')]:
    bas.camera=camera
    if 'preview' in sys.argv: render(bas,'/tmp/'+file+'.png',50,5)
    else: render(bas,'rendus/'+file+'.png',100,12)
bas.camera=original
if 'preview' in sys.argv:
    render(bas,'/tmp/look.png',50,6)
    render(oblique,'/tmp/obl.png',50,6)
    sys.exit()
elev.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('modele/Bocard-elevations.blend'),relative_remap=False)
render(bas,'rendus/mur-nord-bas.png',100,16)
render(oblique,'rendus/mur-nord-oblique.png',100,16)
# Isoler le profil nord du talus sud, visible en arrière-plan à l'ouest.
south_bank=D.objects['Sud • Talus ouest']
south_bank.hide_render=True
render(elev,'/tmp/north.png',50,16)
south_bank.hide_render=False
elev.frame_set(2)
render(elev,'/tmp/south.png',50,12)
