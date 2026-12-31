"""Contrôle du fichier photo rouvert, avec les mêmes seuils que Bocard-assises."""
import bpy, json, sys, runpy, math
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here))
out=here.parent/'modele'
assert Path(bpy.data.filepath).stem=='Bocard-20-photos'
src=next(s for s in bpy.data.scenes if s.name.startswith('01 •'))
rows=json.loads((out/'calage-20-photos.json').read_text())['vues']
assert len(rows)==len([s for s in bpy.data.scenes if s.name.startswith('Photo ')])==20
for r in rows:
    s=bpy.data.scenes[r['scene']]
    bpy.context.window.scene=s
    s.view_layers[0].update()
    with bpy.context.temp_override(scene=s,view_layer=s.view_layers[0]):
        dg=bpy.context.evaluated_depsgraph_get()
        cam=s.camera.evaluated_get(dg)
    im=s.camera.data.background_images[0].image
    w,h=r['taille']
    assert im.packed_file and list(im.size)==[w,h]==[s.render.resolution_x,s.render.resolution_y]
    assert Path(im.filepath).name==r['photo']
    assert {o.name for o in src.objects if o.type=='MESH'}=={o.name for o in s.objects if o.type=='MESH'}
    for a in r['reperes']:
        uv=world_to_camera_view(s,cam,Vector(a['xyz']))
        assert math.dist(a['projection'],(uv.x*w*480/max(w,h),(1-uv.y)*h*480/max(w,h)))<.02,(r['numero'],uv,a)
bpy.context.window.scene=src
src.view_layers[0].update()
from assises_site import verifier
avant=json.loads((out/'assemblages.json').read_text())['apres_modificateurs_actifs']
result=verifier(avant)
runpy.run_path(str(here/'verifier_facades.py'))
result['photos_embarquees']=len(rows)
(out/'audit-20-photos.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
