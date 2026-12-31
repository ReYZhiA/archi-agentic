"""Appliquer au modèle des élévations le niveau mesuré sur les briques."""
import bpy, subprocess, json, os
from pathlib import Path
from mathutils import Vector
D=bpy.data
s=D.scenes[0]
s.frame_set(2)
def bounds(name):
    obj=D.objects[name]
    return [(min(q),max(q)) for q in zip(*(obj.matrix_world@v.co for v in obj.data.vertices))]
(a,b),(south,_),(_,level)=bounds('Belvédère amont estimé · bandeau')
(c,d),_,(_,top)=bounds('Belvédère · bandeau')
foot=bounds('Belvédère · soubassement en pierre')[2][0]
assert abs(top-level)<1e-5 and abs(level-foot-6)<.0001
for obj in D.objects:
    if obj.name.startswith('Belvédère') and 'panneau de brique' in obj.name:
        assert abs(bounds(obj.name)[2][0]-level)<1e-5
Z=-2.8
edge=13.39218
# Le mur vu de l'est est bordé au sud par un talus qui remonte vers l'ouest.
slope=[(edge,7.99),(14.6,7.60),(15.58,7.66),(16.52,8.05),(a,level),
       (b,level),(18.14,8.03),(18.88,7.44),(19.72,6.21),(20.55,4.52),
       (21.39,3.04),(21.93,2.38),(d,foot)]
parts={}
def prism(key,profile,y0,y1):
    loop=[(profile[0][0],Z),(profile[-1][0],Z)]+profile[::-1]
    parts[key]=f'{key} = extrude2d({loop},{-y1},{-y0}) | rot(90,0,0)'
prism('plateau',[(b,level),(c,level)],south,-14.27)
prism('talus',slope,-23.45,south)
prism('cuves',slope[:5],south,-14.27)
prism('amont',[(a,foot),(b,foot)],south,-14.27)
prism('aval',[(c,foot),(d,foot)],south,-14.27)
prism('retour',[(d,foot),(22.35568,2.2823)],-23.45,-14.28)
path=Path('modele/belvedere-elevations.forma')
path.write_text('\n'.join(parts.values())+'\n')
subprocess.run(['sculta','eval','--unit','m','--scene','--out','/tmp/bel-sud.obj',str(path)],check=True)
collection=D.objects['Sud • Fond du belvédère'].users_collection[0]
material=D.objects['Sud • Fond du belvédère'].data.materials[0]
points=[];faces={}
for line in Path('/tmp/bel-sud.obj').read_text().splitlines():
    p=line.split()
    if not p:continue
    if p[0]=='o': key=p[1];faces[key]=[]
    if p[0]=='v':points.append(tuple(map(float,p[1:])))
    if p[0]=='f':faces[key].append([int(k)-1 for k in p[1:]])
names=dict(plateau='Fond du belvédère',talus='Sol au pied du belvédère',cuves='Talus des cuves',amont='Appui amont du belvédère',aval='Appui aval du belvédère',retour='Retour')
for key,ff in faces.items():
    label='Sud • '+names[key]
    ob=D.objects.get(label)
    first=min(map(min,ff))
    mesh=D.meshes.new(label)
    mesh.from_pydata(points[first:max(map(max,ff))+1],[],[[j-first for j in f] for f in ff])
    mesh.materials.append(material)
    if not ob:
        ob=D.objects.new(label,mesh)
        collection.objects.link(ob)
    else: ob.data=mesh
    if key=='plateau':
        mesh.materials.append(D.objects['Belvédère · soubassement en pierre'].data.materials[0])
        for f in mesh.polygons:
            if f.normal.y<-.9:f.material_index=1
    obj=Path('/tmp/bel-'+key+'.obj')
    with obj.open('w') as stream:
        for v in mesh.vertices:print('v',*v.co,file=stream)
        for f in mesh.polygons:print('f',*(j+1 for j in f.vertices),file=stream)
    inv=json.loads(subprocess.check_output(['sculta','inspect','--unit','m','--json',str(obj)]))['invariants']
    assert inv['watertight'] and not inv['degenerate_faces'] and inv['signed_volume']>0
    print(key,inv['bbox_max'])
assert abs(bounds('Sud • Fond du belvédère')[2][1]-level)<1e-5
# Caméra rapprochée côté aval, à gauche du grand pignon.
cam=D.cameras.new('Belvédère • côté aval')
eye=D.objects.new(cam.name,cam)
collection.objects.link(eye)
eye.location=(32.2,-19.35,4.1)
eye.rotation_euler=(Vector((22,-17.8,7.16))-eye.location).to_track_quat('-Z','Y').to_euler()
cam.lens=29
r=s.render
old=s.camera,r.filepath,r.resolution_percentage,s.cycles.samples,r.resolution_x,r.resolution_y
def render(file):
    r.filepath=os.path.abspath(file)
    bpy.ops.render.render(scene=s.name,write_still=True)
s.frame_set(1)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('modele/Bocard-elevations.blend'),relative_remap=False)
s.frame_set(2)
r.resolution_percentage=50
s.cycles.samples=16
render('/tmp/sud-bel.png')
s.camera=eye
s.timeline_markers.clear()
r.resolution_x,r.resolution_y=2000,2000
render('rendus/belvedere-aval.png')
