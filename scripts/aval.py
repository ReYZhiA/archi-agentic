"""blender -b modele/Bocard-terrain-photos.blend --python-exit-code 1 -P scripts/aval.py"""
import bpy,bmesh,subprocess,tempfile,os
from pathlib import Path
from mathutils import Vector,Matrix
from math import sin,cos
root=Path(__file__).resolve().parents[1]
s=bpy.context.scene
objs=bpy.data.objects
wall=objs['Annexe sud du broyeur'];roof=objs[wall.name+' · couverture']
with tempfile.TemporaryDirectory() as temp:
    path=Path(temp)/'aval.obj'
    log=subprocess.check_output(['sculta','eval','--unit','m','--scene',root/'modele/aval.forma','--out',path],text=True)
    assert log.count('WT=ok')==8,log
    verts=[];groups={}
    for line in path.read_text().splitlines():
        if line.startswith('v '):verts.append(tuple(map(float,line.split()[1:])))
        if line.startswith('o '):faces=groups[line[2:]]=[]
        if line.startswith('f '):faces.append([int(i)-1 for i in line.split()[1:]])
def mesh(k):
    f=groups[k];a=min(map(min,f));b=max(map(max,f))
    m=bpy.data.meshes.new(k);m.from_pydata(verts[a:b+1],[],[[j-a for j in i] for i in f]);m.update()
    return m
def cut(o,key):
    tool=objs.new(key,mesh(key));s.collection.objects.link(tool)
    mod=o.modifiers.new(key,'BOOLEAN');mod.object=tool;mod.operation='DIFFERENCE';mod.solver='EXACT'
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.modifier_apply(modifier=mod.name)
    objs.remove(tool,do_unlink=True)
before=bool(os.getenv('AVANT'))
if not before:
    for k in ('coupe','ouverture'):cut(wall,k)
    m=roof.data.materials[0];roof.data=mesh('tole');roof.data.materials.append(m)
atelier=objs['Atelier amont']; autre=objs['Atelier amont · couverture']
if not before:cut(atelier,'coupe');autre.data=mesh('toiture');autre.data.materials.append(m)
for o in (wall,roof,atelier,autre):
    bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),o.name;bm.free()
    o['Source']='C486 • pente, ouverture et ligne de bris interprétées. Raccord nord conservé.'
cam=objs['H • vers aval'];s.camera=cam
x,y,z,a,b,r,l=-2.27,-7.45,16.82,.60,-.038,.017,427
forward=Vector((cos(a)*cos(b),sin(a)*cos(b),sin(b)))
right=Vector((sin(a),-cos(a),0));up=right.cross(forward)
cam.matrix_world=Matrix((right,up,-forward)).transposed().to_4x4() @ Matrix.Rotation(r,4,'Z')
cam.location=(x,y,z);cam.data.lens=36*l/1280
cam.data.shift_x=.116
s.render.resolution_x=1280;s.render.resolution_y=960
def finish(name,base,axis,frequency,strength):
    mat=bpy.data.materials.new(name);mat.diffuse_color=(*base,1);mat.use_nodes=True
    nt=mat.node_tree;node=nt.nodes.new;link=nt.links.new
    shader=nt.nodes.get('Principled BSDF')
    shader.inputs["Roughness"].default_value=.84
    uv=node('ShaderNodeTexCoord').outputs['Object']
    wave=node('ShaderNodeTexWave');wave.bands_direction=axis;wave.inputs['Scale'].default_value=frequency
    link(uv,wave.inputs['Vector'])
    bump=node('ShaderNodeBump');bump.inputs['Strength'].default_value=strength;bump.inputs['Distance'].default_value=.009
    link(wave.outputs[0],bump.inputs['Height']);link(bump.outputs[0],shader.inputs['Normal'])
    noise=node('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=4.2;noise.inputs['Detail'].default_value=5
    link(uv,noise.inputs[0]);ramp=node('ShaderNodeValToRGB')
    for el,q in zip(ramp.color_ramp.elements,[.22,1.67]):el.color=tuple(i*q for i in base)+(1,)
    link(noise.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],shader.inputs['Base Color'])
    return mat
metal=finish('H • tôle nervurée',(.123,.078,.082),'X',5.9,.33)
for o in (roof,autre,objs['Couverture basse sud p. 26 · est'],objs['Couverture basse sud p. 26 · ouest']):o.data.materials[0]=metal
wood=finish('H • bois en rive',(.085,.056,.042),'Y',3.3,.55)
for o in [wall,objs['Appentis supérieur']]:
    o.data.materials.append(wood)
    for face in o.data.polygons:
        if face.center.x<3.1 and face.center.z>12 and face.normal.x<-.8:face.material_index=len(o.data.materials)-1
# Fond photographique réservé aux rayons caméra de la vue H.
baseworld=s.world
s.world=s.world.copy();s.world.name='H • paysage C486'
nt=s.world.node_tree;node=nt.nodes.new;link=nt.links.new
img=bpy.data.images.load(str(next(Path('/tmp/codex-remote-attachments').glob('*/C486BF1B-*/*.jpg'))))
img.name='C486 • paysage aval';img.pack()
photo=node('ShaderNodeTexImage');photo.image=img
coord=node('ShaderNodeTexCoord');mapping=node('ShaderNodeMapping')
mapping.inputs['Scale'].default_value=(1,.914,1);mapping.inputs['Location'].default_value=(0,.086,0)
link(coord.outputs['Window'],mapping.inputs[0]);link(mapping.outputs[0],photo.inputs[0])
bg=node('ShaderNodeBackground');link(photo.outputs[0],bg.inputs[0])
mix=node('ShaderNodeMixShader');link(node('ShaderNodeLightPath').outputs[0],mix.inputs[0])
link(nt.nodes.get('Background').outputs[0],mix.inputs[1]);link(bg.outputs[0],mix.inputs[2])
link(mix.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_WORLD').inputs[0])
s.render.film_transparent=False
s.render.resolution_percentage=100;s.cycles.samples=24;s.cycles.use_denoising=True
s.render.filepath='//../rendus/Bocard-aval.png'
s.render.image_settings.color_mode='RGB'
s.render.image_settings.file_format='PNG'
cam['Calage']='Photo C486 • estimation sur poteau, versant et garde-corps. Pas de pose métrique.'
if not before:
    t=bpy.data.texts['TERRAIN • LIRE AVANT MESURE']
    t.from_string(t.as_string().replace('Le volume voisin conservé ferme la perspective aval.','Raccord aval révisé sur la vue C486.')+"""
Vue aval C486 • le fond de vallée est la photo sur les rayons caméra uniquement.
Pour les autres vues, choisir la scène sans fond. Le modèle reste partagé.
La pente transversale, la ligne de bris, la baie et la retombée sur l’atelier sont estimées.
Hauteur de rive sud proposée +15,03 m. Le platelage et les circulations sont inchangés.
""")
    s.name='H • Photo aval'
    neutral=s.copy();neutral.use_fake_user=True;neutral.name='Bocard • Sans fond photo';neutral.world=baseworld
    neutral.render.film_transparent=True;neutral.render.image_settings.color_mode='RGBA'
    neutral.camera=objs['H • accès et trémie'];neutral.render.filepath='//../rendus/aval-detail.png'
    bpy.context.window.scene=s
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=cam
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'modele/Bocard-aval.blend'))
s.render.filepath=str(root/'rendus'/('Bocard-aval-avant.png' if before else 'Bocard-aval.png'))
if not os.getenv('SANS_RENDU'):bpy.ops.render.render(write_still=True)
