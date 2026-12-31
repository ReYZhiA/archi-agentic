"""Depuis la racine : blender -b modele/Bocard.blend -P scripts/terrain.py"""
import bpy, bmesh, json, subprocess, tempfile
import numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
import os,sys
sys.path.insert(0,str(root/'scripts'))
revision=bool(os.getenv('BOCARD_PHOTOS'))
if revision:import relief_photos as rp
folder=root/'modele'
s=bpy.context.scene
bpy.context.preferences.filepaths.save_version=0
assert not bpy.data.objects.get('Terrain extérieur')
# Profils de référence contrôlés puis relus en mètres depuis Sculta.
def sculta(*args):
    return subprocess.run(['sculta',*args],capture_output=True,text=True,check=True).stdout
with tempfile.TemporaryDirectory() as tmp:
    obj=Path(tmp)/'points.obj'
    print(sculta('eval','--unit','m','--scene',folder/'contacts-terrain.forma','--out',obj))
    controls={}
    for l in obj.read_text().splitlines():
        if l.startswith('o '): pts=controls[l[2:]]=[]
        if l.startswith('v '):
            x,y,z=map(float,l.split()[1:])
            if z>=0: pts.append((x,y,z))
south=sorted(set((x,z) for x,y,z in controls['sud']))
east=sorted(set((y,z) for x,y,z in controls['est']))
def interp(u,points):
    return float(np.interp(u,*zip(*points)))
def collection(name):
    col=bpy.data.collections.new(name)
    s.collection.children.link(col)
    return col
land=collection('01   TERRAIN   |   m • zéro au seuil Est')
tags=collection('02   LACUNES   |   ? = données manquantes')
cams=collection('03   VUES   |   implantation')
def mat(name,col):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*col,1)
    return m
materials=[mat('01 • Contact photographique · altitude recalée',(.055,.36,.29)),
           mat('02 • Raccord interpolé',(.55,.48,.32)),
           mat('03 • DONNÉES MANQUANTES · hypothèse',(.84,.34,.145)),
           mat('04 • Tranche conventionnelle du socle',(.24,.175,.125))]
# Hachures en coordonnées locales, également lisibles sur une impression monochrome.
m=materials[2];m.use_nodes=True
nodes=m.node_tree.nodes
def link(a,b):m.node_tree.links.new(a,b)
coord=nodes.new('ShaderNodeTexCoord')
dot=nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
dot.inputs[1].default_value=(5,-3,0)
link(coord.outputs['Object'],dot.inputs[0])
wave=nodes.new('ShaderNodeMath');wave.operation='SINE'
link(dot.outputs['Value'],wave.inputs[0])
test=nodes.new('ShaderNodeMath');test.operation='GREATER_THAN';test.inputs[1].default_value=.94
link(wave.outputs[0],test.inputs[0])
mix=nodes.new('ShaderNodeMixRGB')
mix.inputs[1].default_value=(.85,.405,.198,1);mix.inputs[2].default_value=(.52,.185,.07,1)
link(test.outputs[0],mix.inputs[0]);link(mix.outputs[0],nodes['Principled BSDF'].inputs['Base Color'])
for o in bpy.data.objects:
    if o.name.startswith('Terrain sud'):
        o.data.materials[0]=materials[1 if 'arrivée' in o.name else 0]
        o['Source']='Photo 26 • contact avec le bois à +15,485 m. Approche et assise interprétées.'
        for c in list(o.users_collection): c.objects.unlink(o)
        land.objects.link(o)
# Remplacé par le profil complet, pas de double peau à la porte.
old=bpy.data.objects['Profil du sol au pied du pignon']
old.hide_render=True;old.hide_viewport=True
# Découpes du massif : volumes de la maquette, trémie et terrain local existant.
A,B,C,D,E,F,G,H,I,J,K,L,M,N,O=(-13.92515,-10.08239,2.55718,8.07318,13.39218,21.79752,22.35568,32.9617,41.39245,42.15418,46.54,52.19,52.66085,33.88018,29.34918)
holes=[(A,C,-5.157,-.5258),(B,C,-8.877,-5.157),(C,D,-14.13333,-.03218),
       (D,E,-14.13333,-.03218),(E,F,-14.26667,1.0474),(F,N,-14.27713,2.60644),
       (N,J,-14.27713,0),(H,M,0,13),(J,K,-10,-1.18)]
# Chaque profil est local. Les profils nord et sud divergent de part et d'autre des ateliers.
north=[(-18,19.1),(A,17.65),(-10,16.75),(-7.35,15.31),(-4.4,15.31383),(-2.37,15.31383),
       (0,14.81),(C,12.53),(D,8.08),(12,8.08),(E,7.23),(14.6,6.33),(21.72,6.33),
       (21.87,2.20),(N,2.20),(M,0),(60,0)]
front=[(-18,19.1),(A,17.75),(B,15.96537),(-8.25239,15.48537),(C,15.48537),
       (D,9.25),(11,8.08),(E,7.13),(14.6,6.4),(17.12,6.27),(21.78,2.14),*south,(J,1.22),(K,.88),(M,.57),(60,.11)]
edge=[(-18,16.6),(A,15.3),(-7,13.5),(0,11.8),(6,8.3),(12,5.1),(17,3.8),(22,2.11),
      (29,2.05),(36,1.87),(42,1.36),(48,.8),(53,.34),(60,-.18)]
def height(x,y):
    if x>=M:
        f=interp(y,east)
        near=interp(y,[(-25,.38),(-14,.62),(-10,.77),(-1,.68),(0,.57)]) if y<0 else f
        return interp(x,[(M,near),(53.31085,near),(60,interp(y,[(-25,-.18),(0,.11),(6.5,-.06),(13,-.1),(18,-.21)]))])
    if y>=0 or (x<=C and y>=-.5258):
        if x>=H:return interp(y,[(0,.57),(6.5,0),(13.65,0),(18,-.21)])
        h=interp(x,north)
        if x<=14:return interp(y,[(1.05,h),(5,h-.32),(12.02,h-1.3),(18,h-2.6)])
        # Z des ruines du laboratoire conventionnel, aucun relevé autour des vestiges.
        return interp(y,[(2.60644,h),(5,interp(x,[(14,6.01),(19,.02),(25,.02),(H,0)])),
                         (12.02,interp(x,[(14,5.03),(19,.02),(25,.02),(H,0)])),(18,interp(x,[(14,3.73),(19,-.18),(H,-.21)]))])
    h=interp(x,front)
    if x>=J:
        if x<=43.4 and y<=0:
            # Sous le retour du pignon bas, le soubassement n'est pas relevé.
            foot=interp(x,[(J,1.164),(43.4,.83)])
            return interp(y,[(-25,interp(x,edge)),(-15.14667,h),(-14.27713,foot),(-10,foot),(-1.18,foot),(0,.57)])
        return interp(y,[(-25,interp(x,edge)),(-15.14667,h),(-10,.83 if x<=L else .77),
                         (-1.5,.83 if x<=L else .68),(0,.57)])
    if x<=C:
        return interp(y,[(-25,interp(x,edge)),(-8.877,h),(-5.157,h),(-.5258,interp(x,north))])
    if x<=17.12:
        return interp(y,[(-25,interp(x,edge)),(-14.13333,h),(-8.877,15.48537 if x==C else h)])
    if x<F:
        # Retour du talus entre les deux murs du belvédère, invisible sur la photo 5.
        return interp(y,[(-25,interp(x,edge)),(-20.74,2.14),(-15.64667,h),(-14.26667,max(h,interp(x,[(17.12,6.34),(21.72,6.34),(F,4.27)])))])
    return interp(y,[(-25,interp(x,edge)),(-20.74,2.14 if x<=22.25 else .45*interp(x,edge)+.55*h),(-15.64667,h),(-15.14667,h),(-14.27713,h)])
def status(x,y):
    if M<=x<=53.31085 and 0<=y<=13:return 0
    if 27.64185<=x<=41.39245 and -15.64667<y<-15.14667:return 0
    if G<x<I and -20.74<y<-14.27713:return 1
    if M<=x<57 and 0<y<13:return 1
    if 49.57<x<51.594 and 13<y<13.65:return 0
    if 36<x<M and 13<y<15:return 1
    if -7.35<x<-2.37 and -.5258<y<1.0474:return 1
    if 22.25<x<G and -20.74<y<-14.27:return 1
    if 43.4<x<M and -11.2<y<0:return 1
    return 2
xs=sorted({-18,60,-7.43239,-3.79,19,25,22.25,36,53.31085,57,43.4,49.57,51.594,L,21.78,17.55,17.2,
           *(p[0] for p in north+front+edge),*(x for r in holes for x in r[:2])})
ys=sorted({-25,-20.74,-17,-15.64667,-15.14667,-11.2,-1.5,5,6.5,12.02,13.65,15,18,*(y for r in holes for y in r[2:])})
if revision:
    rp.fabriquer(sculta,collection,mat,land,materials)
    origine,classes=height,status
    def height(x,y):return rp.relief(origine(x,y),x,y)
    def status(x,y):return rp.classe(classes(x,y),x,y)
    xs=sorted(set(xs+[-3.79239,-2.36959,-1.66,-1.6,-1.25,2.09,3.4,29,37,39,43,47,49,51,56,58]))
    ys=sorted(set(ys+[15.30,15.72,16.4]))
verts=[];idx={};faces=[];codes=[];boundary={}
def pt(x,y):
    if (x,y) not in idx:
        idx[x,y]=len(verts);verts.extend([(x,y,height(x,y)),(x,y,-1.5)])
    return idx[x,y]
def face(v,k):
    faces.append(v);codes.append(k)
for a,b in zip(xs,xs[1:]):
    for c,d in zip(ys,ys[1:]):
        x,y=(a+b)/2,(c+d)/2
        if any(l<x<r and u<y<v for l,r,u,v in holes):continue
        vs=[pt(a,c),pt(b,c),pt(b,d),pt(a,d)]
        for i,j in zip(vs,vs[1:]+vs[:1]):
            if (j,i) in boundary:del boundary[j,i]
            else:boundary[i,j]=True
        for tri in [vs[:3],[vs[0],*vs[2:]]]:
            face(tri,status(x,y));face([i+1 for i in tri[::-1]],3)
for i,j in boundary:face([j,i,i+1,j+1],3)
with tempfile.TemporaryDirectory() as tmp:
    obj=Path(tmp)/'terrain.obj'
    obj.write_text(''.join('v %f %f %f\n'%v for v in verts)+''.join('f '+' '.join(str(i+1) for i in f)+'\n' for f in faces))
    check=sculta('inspect','--unit','m',obj)
    print(check[:275]);assert 'WT=ok' in check
mesh=bpy.data.meshes.new('Terrain • emprises évidées')
mesh.from_pydata(verts,[],faces);mesh.update()
bm=bmesh.new();bm.from_mesh(mesh)
assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
bm.free()
terrain=bpy.data.objects.new('Terrain extérieur',mesh);land.objects.link(terrain)
for m in materials:mesh.materials.append(m)
for p,k in zip(mesh.polygons,codes):p.material_index=k
for key,desc in [('Est • p. 9','2,61 − 2,04 = 0,57 m côté auvent. Centre et droite au zéro du seuil.'),
                 ('Sud • p. 10','Plateforme +2,712 m estimée. Ressauts 0,43 / 0,55 / 0,70 m. Profondeur verte symbolique.'),
                 ('Nord • p. 2 et 8','P. 8 : allège 1,13 m au-dessus du sol. Z local supposé nul. P. 2 : seuil du modèle, pente inconnue.'),
                 ('Orange • lacunes','Surfaces hypothétiques. Profil A2 utilisé ponctuellement au contact. Limite et fond du socle arbitraires.'),
                 ('Auvent • p. 6, 7, 9, 17','Dalle et appuis existants conservés. Terrain périphérique supposé, ressaut de 25 cm non attribué.')]:terrain[key]=desc
for x,z in south:assert abs(height(x,-15.14667)-z)<1e-5
for y,z in east:assert abs(height(M,y)-z)<1e-5
for x in ([B,-8.25239,-7.43239] if revision else [B,-8.25239,-7.43239,C]):assert abs(height(x,-8.877)-interp(x,front))<1e-5
def camera(name,target,offset,width):
    data=bpy.data.cameras.new(name);data.type='ORTHO';data.ortho_scale=width
    cam=bpy.data.objects.new(name,data);cams.objects.link(cam)
    cam.location=Vector(target)+Vector(offset)
    cam.rotation_euler=(-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    data.clip_end=400
    return cam
general=camera('Terrain • vue sud-est',(20,-3,6),(44,-100,62),96)
plan=camera('Terrain • carte des lacunes',(21,-3.5,0),(0,0,100),85)
plan.rotation_euler=(0,0,0)
side=camera('Terrain • pente sud',(20,-5,9),(0,-110,13),85)
detail=camera('Terrain • pied des ateliers',(37,-9,4),(40,-65,39),51)
# Les repères restent lisibles en vue de dessus, hors des ouvertures.
dark=mat('Repères • terre sombre',(.115,.033,.01))
for i,(x,y,txt) in enumerate([(-10,6,'?   AMONT'),(7,9,'?   VERSANT NORD'),(25,8,'?   VESTIGES'),
                             (3,-19,'?   TALUS SUD'),(32,-23,'?   COUR'),(54,-16,'?   AVAL')],1):
    font=bpy.data.curves.new(txt,'FONT');font.body=txt;font.size=1.15
    font.align_x='CENTER';font.align_y='CENTER';font.extrude=.01
    ob=bpy.data.objects.new(txt,font);tags.objects.link(ob)
    ob.location=(x,y,height(x,y)+.55)
    ob.show_in_front=True;ob.hide_render=True
    font.materials.append(dark)
    ob['À relever']='Altitude du sol nu, distance au mur, ruptures de pente.'
for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        v=area.spaces.active;v.region_3d.view_perspective='CAMERA'
        v.region_3d.view_camera_zoom=8;v.region_3d.view_camera_offset=(0,0)
        v.shading.type='SOLID';v.shading.color_type='MATERIAL';v.overlay.show_overlays=False
        v.shading.show_cavity=True;v.shading.cavity_type='WORLD'
s.camera=general
s.render.resolution_percentage=100;s.render.resolution_x=1800;s.render.resolution_y=1150
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False
s.render.threads_mode='AUTO';s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.render.filepath='//../rendus/terrain-vue.png'
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.82
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active=terrain
# Option de lecture par faces. La désactivation du modificateur restaure le massif fermé.
ng=bpy.data.node_groups.new('Terrain • conserver contacts et raccords','GeometryNodeTree')
for io in ['INPUT','OUTPUT']:
    ng.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
src=ng.nodes.new('NodeGroupInput');src.location=(-460,140)
dst=ng.nodes.new('NodeGroupOutput');dst.location=(230,140)
idx_node=ng.nodes.new('GeometryNodeInputMaterialIndex');idx_node.location=(-460,-75)
cmp=ng.nodes.new('FunctionNodeCompare');cmp.data_type='INT';cmp.operation='GREATER_THAN'
cmp.inputs[3].default_value=1;cmp.location=(-240,-75)
delete=ng.nodes.new('GeometryNodeDeleteGeometry');delete.domain='FACE';delete.location=(0,140)
for socket,target in [(src.outputs[0],delete.inputs['Geometry']),(idx_node.outputs[0],cmp.inputs[2]),
                      (cmp.outputs[0],delete.inputs['Selection']),(delete.outputs[0],dst.inputs[0])]:
    ng.links.new(socket,target)
mod=terrain.modifiers.new('Masquer les lacunes et le socle','NODES');mod.node_group=ng
mod.show_render=False;mod.show_viewport=False
terrain['Calage des repères • 1008 px']='Photo 9 : écarts de 1 à 3 px. Photo 10 : 60, 27 et 17 px en tête, de gauche à droite. Implantation incertaine.'
readme=bpy.data.texts.new('TERRAIN • LIRE AVANT MESURE')
readme.write("""Le Bocard   /   Terrain extérieur en mètres
Vert : contact de hauteur contraint par les photos, largeur graphique.
Sable : raccord interpolé. Orange hachuré au rendu : données manquantes.
Les ? sont des annotations de travail masquables dans la collection 02.
Activer l’icône écran du modificateur « Masquer les lacunes et le socle » pour isoler les contacts et les raccords.
Masquer aussi la collection 02 pour enlever les annotations. La vue complète est activée par défaut.
Photo 10 : décalage des trois repères sur le bord supérieur de 60, 27 et 17 pixels à 1008 px de large.
Les cotes photo sont relatives. Le rattachement au seuil Est reste interprété.
L'A2 sert pour les emprises et le relief provisoire des zones orange.
Le fond à -1,50 m et les limites latérales ne sont pas des données du site.
""")
if revision:
    import vues_photos
    vues_photos.sortie(s,root,camera,general,plan,terrain,readme,height)
    raise SystemExit(0)
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Bocard-terrain.blend'))
import os
if os.getenv('TERRAIN_SANS_RENDU'):raise SystemExit(0)
for cam,name in [(general,'vue'),(plan,'plan'),(side,'sud'),(detail,'detail')]:
    s.camera=cam
    s.render.resolution_y=810 if cam==side else 1150
    s.render.filepath='/tmp/bocard-'+name+'.png'
    bpy.ops.render.render(write_still=True)
