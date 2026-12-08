"""blender -b -P scripts/construire.py (depuis la racine du dépôt)."""
import json
from xml.etree import ElementTree as ET
from pathlib import Path
import bpy
import bmesh
import numpy as np
from mathutils import Matrix, Vector

root=Path(__file__).resolve().parents[1]
folder=root/'modele'
spec=json.loads((folder/'releve.json').read_text())
sol=json.loads((folder/'ajustement.json').read_text())
ass=spec['supposees']
meas=spec['mesurees']
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
sc.render.engine='CYCLES'
sc.cycles.samples=16
sc.cycles.use_denoising=False
sc.render.threads_mode='FIXED'
sc.render.threads=3
sc.render.film_transparent=True
sc.world=bpy.data.worlds.new('Ciel diffus')
sc.world.use_nodes=True
sc.world.node_tree.nodes['Background'].inputs[0].default_value=(0.8,0.84,0.9,1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.view_settings.view_transform='Standard'
sc.render.image_settings.color_mode='RGBA'
bpy.context.preferences.filepaths.save_version=0
def collection(name):
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
hall=collection('Halle et baies · relevé p. 1 et 9')
others=collection('Ateliers · profils interprétés de la planche A2')
trace=collection('Contours Archicad · page 1')
def material(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    return m
stone=material('Maçonnerie',(.62,.54,.42))
metal=material('Couverture',(.30,.16,.12))
provisional=material('Maçonneries des ateliers',(.43,.50,.53))
zinc=material('Couvertures des ateliers',(.21,.26,.29))
cladding=material('Bardage atelier',(.38,.32,.27))
wood=material('Montants du pignon',(.19,.16,.13))
def mesh(name,verts,faces,mat,group):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    bm=bmesh.new()
    bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    ob=bpy.data.objects.new(name,m)
    group.objects.link(ob)
    ob.data.materials.append(mat)
    return ob
def extrude(name,base,shift,mat,group):
    n=len(base)
    verts=list(base)+[tuple(np.add(v,shift)) for v in base]
    faces=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    return mesh(name,verts,faces,mat,group)
def box(name,x0,y0,z0,x1,y1,z1,mat,group):
    return extrude(name,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],(0,0,z1-z0),mat,group)
def rect(a):
    x0,v0,x1,v1=a
    x=np.interp([x0,x1],sol['plan_x'],sol['metres_x'])
    y=np.interp([v1,v0],sol['plan_y'],sol['metres_y'])
    return x[0],y[0],x[1],y[1]
def subtract(ob,cutter):
    bpy.context.view_layer.objects.active=ob
    mod=ob.modifiers.new('Découpe','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
def panel(name,points,mat,group):
    return extrude(name,points,(0,0,-ass['epaisseur_toit']),mat,group)

x0,y0,xf,y1=rect(spec['estimees']['halle'])
w=y1-y0
eave=meas['hauteurs_p9']['droite']
peak=meas['hauteurs_p9']['milieu']
yc=(y0+y1)/2
t=ass['epaisseur_murs']
# Les cinq baies traversent la façade. Les deux pentes portent sur les murs latéraux.
profile=[(y0,0),(y1,0),(y1,eave),(yc,peak),(y0,eave)]
front=extrude('Pignon photographié',[(xf,y,z) for y,z in profile],(-t,0,0),stone,hall)
for name,(l,r,b,top) in sol['baies_m'].items():
    cutter=box(name,xf-2*t,y0+l,b if b>0 else -.1,xf+t,y0+r,top,stone,hall)
    subtract(front,cutter)
# Bardage du triangle supérieur et dalle de la halle.
bardage=material('Bardage du pignon',(.19,.16,.14))
detail=ass['details_pignon']
base_bardage=sol['baies_m']['porte'][3]+detail['bardage_sur_linteau']
offset=(base_bardage-eave)/(peak-eave)*w/2
skin=extrude('Bardage haut du pignon',[(xf,y0+offset,base_bardage),(xf,y1-offset,base_bardage),(xf,yc,peak)],(detail['bardage_epaisseur'],0,0),bardage,hall)
l,r,b,top=sol['baies_m']['claire_voie']
subtract(skin,box('Réservation',xf-.1,y0+l,b,xf+.1,y0+r,top,bardage,hall))
box('Dalle · épaisseur supposée',x0,y0,-detail['dalle_epaisseur'],xf,y1,0,stone,hall)
rise=eave-meas['hauteurs_p9']['gauche']
extrude('Profil du sol au pied du pignon',[(xf,y0,0),(xf,yc,0),(xf,y0,rise)],(detail['projection_sol'],0,0),stone,hall)
for name,count in detail['montants'].items():
    l,r,b,top=sol['baies_m'][name]
    for i in range(1,count+1):
        y=y0+l+(r-l)*i/(count+1)
        box('Montant '+name,xf-t*.8,y-detail['demi_largeur_montant'],b,xf-t*.5,y+detail['demi_largeur_montant'],top,wood,hall)
extrude('Pignon arrière supposé',[(x0,y,z) for y,z in profile],(t,0,0),stone,hall)
for y in [y0,y1-t]:
    box('Long pan',x0+t,y,0,xf-t,y+t,eave,stone,hall)
for y in [y0,y1]:
    panel('Versant halle',[(x0,y,eave),(xf,y,eave),(xf,yc,peak),(x0,yc,peak)],metal,hall)
# Les X de l'A2 sont rapportés au nu du pignon photographié.
planche=sol['laverie']
for volume in planche['volumes']:
    xa,xb=[xf+x for x in volume['x']]
    ya,yb=volume['y']
    profile=volume['profil']
    verts=[]
    faces=[]
    for rel_x,base in volume['sol_xz']:
        if volume['toit']=='pignon':
            roof=list(reversed(profile))
        else:
            h=np.interp(rel_x,[q[0] for q in profile],[q[1] for q in profile])
            roof=[(yb,h),(ya,h)]
        section=[(ya,base),(yb,base),*roof]
        n=len(section)
        k=len(verts)
        verts.extend((xf+rel_x,y,z) for y,z in section)
        if k:
            faces.extend((k-n+i,k-n+(i+1)%n,k+(i+1)%n,k+i) for i in range(n))
    faces.extend((tuple(reversed(range(n))),tuple(range(len(verts)-n,len(verts)))))
    ob=mesh(volume['nom'],verts,faces,provisional,others)
    ob.data.materials.append(zinc)
    ob.data.materials.append(cladding)
    for face in ob.data.polygons:
        if volume['toit']=='pignon' and face.normal.x>.99:
            face.material_index=2
        if face.normal.z>.1:
            face.material_index=1
    if xb>x0 and yb>y0:
        # Arrêt au long pan de la halle à l'angle rentrant.
        subtract(ob,box('Réservation halle',x0,y0,-1,xf+1,y1+1,peak+30,provisional,others))
    for left,right,bottom,top_z in planche['baies_atelier'].get(volume['nom'],[]):
        depth=planche['profondeur_baies']
        subtract(ob,box('Baie de l’atelier',xb-depth,left,bottom,xb+depth,right,top_z,stone,others))
b=planche['belvedere']
x=xf+b['x']
thickness=planche['epaisseur_mur']
box('Belvédère · restitution de la paroi Est',x-thickness,b['y'][0],b['sol'],x,b['y'][1],b['mur'],provisional,others)
for left,right in b['piliers']:
    box('Belvédère · pilier',x,left,b['sol'],x+planche['saillie'],right,b['sommet'],provisional,others)
a=ass['auvent']
xa,ya,xb,yb=rect(a['rect'])
ya=sol['auvent_ajuste']['y_min']
base=sol['auvent_ajuste']['niveau_sol']
panel('Auvent · p. 7',[(xa,ya,base+a['haut']),(xa,yb,base+a['haut']),(xb,yb,base+a['bas']),(xb,ya,base+a['bas'])],zinc,others)
tpost=a['poteau']
for xx,zz in [(xa,a['haut']),(xb-tpost,a['bas'])]:
    for yy in (ya,yb-tpost):
        box('Poteau auvent',xx,yy,base,xx+tpost,yy+tpost,base+zz,provisional,others)
box('Muret auvent',xa+tpost,ya,base,xb-tpost,ya+tpost,base+a['muret'],provisional,others)
box('Soubassement interprété de l’auvent',xa,ya,0,xb,yb,base,provisional,others)
ruin=ass['laboratoire_effondre']
for line in planche['vestiges']:
    for a,b in zip(line,line[1:]):
        xa,xb=sorted((xf+a[0],xf+b[0]))
        ya,yb=sorted((a[1],b[1]))
        t=ruin['epaisseur']
        box('Vestige · hauteur conventionnelle',xa,ya,0,xb+(t if xa==xb else 0),yb+(t if ya==yb else 0),ruin['hauteur_temoin'],provisional,others)
# Polylignes éditables, sans épaisseur conventionnelle.
for n,ring in enumerate(sol['anneaux_m']):
    curve=bpy.data.curves.new('Contour','CURVE')
    curve.dimensions='3D'
    sp=curve.splines.new('POLY')
    sp.points.add(len(ring)-2)
    for pt,(x,y) in zip(sp.points,ring[:-1]):
        pt.co=(x,y,.01,1)
    sp.use_cyclic_u=True
    trace.objects.link(bpy.data.objects.new(['Contour extérieur','Contour intérieur'][n],curve))
trace.hide_viewport=True
trace_a2=collection('Plan A2 · traits de murs et poteaux')
curve=bpy.data.curves.new('Traits métriques A2','CURVE')
curve.dimensions='3D'
for line in ET.parse(folder/'plan-laverie.svg').iter('{http://www.w3.org/2000/svg}line'):
    sp=curve.splines.new('POLY')
    sp.points.add(1)
    for j,point in enumerate(sp.points,1):
        point.co=(xf+float(line.get(f'x{j}')),float(line.get(f'y{j}')),.01,1)
trace_a2.objects.link(bpy.data.objects.new('Plan de la Laverie au 1/200',curve))
def camera(name):
    c=bpy.data.cameras.new(name)
    ob=bpy.data.objects.new(name,c)
    sc.collection.objects.link(ob)
    return ob
def look(ob,pos,target):
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def render(cam,name,width,height):
    sc.camera=cam
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.resolution_percentage=100
    sc.render.filepath=str(root/'rendus'/name)
    bpy.ops.render.render(write_still=True)
sun=bpy.data.lights.new('Soleil','SUN')
sun.energy=2.3
sun.angle=.25
light=bpy.data.objects.new('Soleil',sun)
sc.collection.objects.link(light)
look(light,(55,-24,75),(0,0,0))
iso=camera('Vue axonométrique')
iso.data.type='ORTHO'
iso.data.ortho_scale=86
look(iso,(72,-73,63),(18,-4,6))
top=camera('Dessus')
top.data.type='ORTHO'
top.data.ortho_scale=83
top.location=(18,-4,80)
top.rotation_euler=(0,0,0)
# Cadrage de la façade Est. Le comparateur rééchantillonne ensuite en
# coordonnées PDF pour absorber le faible écart des échelles en Y et Z.
east=camera('Élévation Est · contrôle A2')
east.data.type='ORTHO'
east.data.ortho_scale=38
look(east,(xf+50,-3.8,10.5),(xf,-3.8,10.5))
photo=camera('Photo 9 · ajustée')
c=sol['camera']
R=np.array(c['R'])
T=np.array(c['t'])
basis=np.array([[0,0,1],[1,0,0],[0,1,0]])
mat=np.eye(4)
mat[:3,:3]=basis@R.T@np.diag([1,-1,-1])
mat[:3,3]=np.array([xf,y0,0])-basis@R.T@T
photo.matrix_world=Matrix(mat.tolist())
photo.data.sensor_fit='HORIZONTAL'
photo.data.lens=c['f']*36/4032
# Vérification topologique par solide, puis export glTF et fichier natif.
bad=[]
for ob in [*hall.objects,*others.objects]:
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    if any(not edge.is_manifold for edge in bm.edges) or bm.calc_volume(signed=True)<=1e-8:
        bad.append(ob.name)
    bm.free()
if bad:
    raise ValueError(f'Solides ouverts ou inversés : {bad}')
sc.camera=iso
sc.render.resolution_x=1200
sc.render.resolution_y=800
bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Bocard.blend'))
bpy.ops.export_scene.gltf(filepath=str(folder/'Bocard.glb'),export_cameras=False,export_lights=False)
render(iso,'axonometrie.png',1200,800)
render(top,'dessus.png',1200,800)
render(photo,'perspective-p9.png',1008,756)

render(east,'est.png',1140,720)
