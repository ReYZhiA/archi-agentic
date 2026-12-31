"""Depuis Bocard-assises.blend. PHOTOS=1,2... pour rendre une sélection."""
from pathlib import Path
import bpy,sys,os,json,csv,math
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from poses_site import ROOT,points,calage,project,basis,np

source=bpy.context.scene
assert Path(bpy.data.filepath).stem=="Bocard-assises" and source.name.startswith("01 •")
photos=ROOT/'sources/photos'
out=ROOT/'rendus/calage'
out.mkdir(exist_ok=True)
with (photos/'inventaire.csv').open(encoding='utf-8-sig') as file:
    rows={int(r['numero']):r for r in csv.DictReader(file,delimiter=';')}
poses=calage()
sel=[int(k) for k in os.getenv('PHOTOS',','.join(map(str,poses))).split(',')]
final=os.getenv('FINAL')=='1'
size=int(os.getenv("SIZE","1280" if final else "480"))
folder=out if final else Path('/tmp/presite')
folder.mkdir(exist_ok=True)

def setup(s):
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='STUDIO'
    sh.color_type='MATERIAL'
    sh.show_cavity=True
    sh.cavity_type='BOTH'
    sh.show_shadows=True
    sh.shadow_intensity=.32
    sh.background_type='WORLD'
    s.world.color=(.55,.65,.76)
    s.display.render_aa='8' if size>500 else 'FXAA'
    s.render.resolution_percentage=100
    s.render.film_transparent=False
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.view_settings.view_transform='Standard'

def create(i,p):
    r=rows[i]
    label=r['fichier'][:-4].replace('-',' ')
    d=bpy.data.cameras.new(label)
    o=bpy.data.objects.new('Vue '+label,d)
    o.matrix_world=Matrix.Translation(Vector(p[:3]))@Matrix(basis(p).T).to_4x4()
    d.sensor_fit='AUTO'
    d.lens=math.exp(p[6])
    if i==13:d.shift_x=.116
    d.clip_start=.035
    d.clip_end=1500
    d.display_size=.45
    s=bpy.data.scenes.new('Photo '+label)
    s.world=world
    s.unit_settings.system='METRIC'
    for c in source.collection.children:
        if not c.name.startswith(('02 •','03 •')):
            s.collection.children.link(c)
    s.collection.objects.link(o)
    s.camera=o
    setup(s)
    w,h=int(r['largeur_px']),int(r['hauteur_px'])
    s.render.resolution_x=min(w,round(w*size/max(w,h)))
    s.render.resolution_y=min(h,round(h*size/max(w,h)))
    s.render.filepath=str(folder/f'{i:02}.png')
    return s

if os.getenv("DETAILS") or final:
    from details_site import construire
    details=construire(source)
world=source.world.copy()
records=[]
if final:assert sorted(sel)==list(range(1,21))
for i in sel:
    s=create(i,poses[i])
    bpy.context.window.scene=s
    bpy.ops.render.render(write_still=True,scene=s.name)
    if final:
        from bpy_extras.object_utils import world_to_camera_view
        row=rows[i]
        d=s.camera.data
        bg=d.background_images.new()
        bg.image=bpy.data.images.load(str(photos/row['fichier']),check_existing=False)
        bg.image.pack()
        bg.alpha=.4
        bg.display_depth='FRONT'
        bg.frame_method='FIT'
        d.show_background_images=False
        w,h=bg.image.size
        s.render.filepath=f'//../rendus/calage/{i:02}.png'
        s.render.resolution_x=w
        s.render.resolution_y=h
        s.view_layers[0].update()
        anchors=[]
        for x,y,*xyz in points[i][-1]:
            uv=world_to_camera_view(s,s.camera,Vector(xyz))
            a,b=uv.x*w*480/max(w,h),(1-uv.y)*h*480/max(w,h)
            assert uv.z>0 and np.linalg.norm(project(i,poses[i],[xyz])[0]-[a,b])<.02,(i,a,b,xyz)
            anchors.append(dict(photo=[x,y],xyz=xyz,projection=[round(a,2),round(b,2)],ecart=round(math.hypot(x-a,y-b),2)))
        records.append(dict(numero=i,scene=s.name,photo=row['fichier'],localisation=row['localisation'],
            taille=[w,h],matrice_monde=[list(r) for r in s.camera.matrix_world],focale_mm=d.lens,
            decalage_x=d.shift_x,mediane=float(np.median([r['ecart'] for r in anchors])),reperes=anchors))
if final:
    bpy.context.window.scene=bpy.data.scenes[records[0]['scene']]
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.use_local_camera=False
            v.camera=bpy.context.scene.camera
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=0
            v.shading.type='SOLID'
            v.shading.color_type='MATERIAL'
            v.overlay.show_overlays=False
    bpy.data.texts.new('Lire • vues photographiques').write("""Choisir une scène Photo 01 à Photo 20. Pavé numérique 0 pour la vue caméra.
Dans les propriétés de la caméra, activer Images de fond pour superposer la photo embarquée à 40 %.
F12 rend uniquement la maquette. Les vues partagent la géométrie. Les positions et focales sont estimées.
Voir rendus/calage/index.html pour les repères et les limites de chaque restitution.""")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'modele/Bocard-20-photos.blend'),compress=True,relative_remap=False)
    (ROOT/'modele/calage-20-photos.json').write_text(json.dumps(dict(grand_cote_px=480,unite='m',vues=records),ensure_ascii=False,indent=2))
