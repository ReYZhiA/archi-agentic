"""Depuis Blender 4.3, sur la scène 01. Dépendance manifold3d 4.0."""
import bpy, bmesh, json, sys, os
import numpy as np
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.environ.get('BOCARD_LIBS', ''))
from manifold3d import Mesh64, Manifold

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'modele'
SITE = 'Site • surface de présentation'
SCENE = bpy.context.scene
LIMIT = 1e-6  # m³


def solides(evalue=False):
    dg = bpy.context.evaluated_depsgraph_get()
    result = {}
    for ob in SCENE.objects:
        if ob.type != 'MESH':
            continue
        o = ob.evaluated_get(dg) if evalue else ob
        m = o.data
        verts = np.array([o.matrix_world @ v.co for v in m.vertices], dtype=float)
        faces = np.array([t.vertices[:] for t in m.loop_triangles], dtype=np.uint64)
        try:
            a = Manifold(Mesh64(verts, faces))
        except Exception as exc:
            raise ValueError(o.name) from exc
        assert not a.is_empty() and a.volume() > 0, (o.name, a.status())
        result[o.name] = a
    return result


def conflits(parts):
    bounds = {n: a.bounding_box() for n,a in parts.items()}
    active = []
    for n in sorted(parts, key=lambda n: bounds[n][0]):
        box = bounds[n]
        active = [k for k in active if bounds[k][3] > box[0]]
        for k in active:
            b = bounds[k]
            if any(box[i] >= b[i+3] or b[i] >= box[i+3] for i in (1,2)):
                continue
            v = (parts[n] ^ parts[k]).volume()
            if v > LIMIT:
                yield n, k, v
        active.append(n)


def audit(parts):
    pairs = list(conflits(parts))
    bati = [p for p in pairs if SITE not in p]
    print('Bâti', len(bati), sum(p[2] for p in bati), 'terrain', len(pairs)-len(bati),flush=True)
    return dict(objets=len(parts), bati=bati, terrain=[p for p in pairs if SITE in p])


def retailler(parts, pairs):
    # Priorité aux couvertures continues. En cas de fort encastrement,
    # ménager la réservation dans la masse porteuse.
    cuts = {}
    for n,k,v in pairs:
        if all(name.startswith("Corps haut · arbalétrier") for name in (n,k)):
            droite, gauche = sorted((n,k),reverse=True)
            parts[droite],parts[gauche] = (parts[n]+parts[k]).split_by_plane((0,1,0),-2.847)
            cuts.setdefault(n,[])
            cuts.setdefault(k,[])
            continue
        petit, grand = sorted((n,k),key=lambda name:parts[name].volume())
        if v > .15*parts[petit].volume() or petit.startswith(('Versant','Auvent · pan')):
            petit,grand = grand,petit
        if petit == 'H • rive aval • potelet' or petit.startswith('Corps haut · poinçon') and grand.startswith('Corps haut · arbalétrier'):
            petit,grand = grand,petit
        cuts.setdefault(petit,[]).append(grand)
    for n, outils in cuts.items():
        a = parts[n]
        for k in sorted(outils,key=lambda k:'poinçon' not in k):
            # Deux réservations voisines peuvent se croiser. Toujours
            # soustraire la matière encore présente chez le voisin.
            a = a - parts[k]
        if n == 'Corps amont · fond du canal':
            # Plan du nu intérieur du mur, sans le bruit de la matrice d’origine.
            y = parts['Corps amont · mur bas sud'].bounding_box()[4]
            a = a.trim_by_plane((0,1,0), y)
        a = a.simplify(.000002)
        assert a.volume() > .5*parts[n].volume(), n
        parts[n] = a
        obj = SCENE.objects[n]
        old = obj.data
        new = bpy.data.meshes.new(n+' • ajusté')
        mesh = a.to_mesh64()
        appliquer = not (obj.modifiers or obj.parent or obj.children or obj.constraints)
        inv = Matrix.Identity(4) if appliquer else obj.matrix_world.inverted()
        new.from_pydata([inv @ Vector(p) for p in mesh.vert_properties], [], mesh.tri_verts.tolist())
        new.update()
        b = bmesh.new()
        b.from_mesh(new)
        bmesh.ops.dissolve_degenerate(b, edges=list(b.edges), dist=.000003)
        for f in list(b.faces):
            if f.is_valid and f.calc_area() < 1e-9:
                edge = max(f.edges, key=lambda e:e.calc_length())
                bmesh.ops.dissolve_edges(b,edges=[edge],use_verts=False)
        bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
        b.to_mesh(new)
        b.free()
        new.update()
        for mat in old.materials:
            new.materials.append(mat)
        if len(old.materials)>1:
            tree = BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get(),deform=False,cage=False)
            for f in new.polygons:
                f.material_index = old.polygons[tree.find_nearest(obj.matrix_world.inverted() @ f.center if appliquer else f.center)[2]].material_index
        obj.data = new
        if appliquer:
            obj.matrix_world = Matrix.Identity(4)
    bpy.context.view_layer.update()
    # Conserver l’angle rentrant vif au droit du chevêtre.
    appui = SCENE.objects['H • appui maçonné supposé']
    group = appui.vertex_groups.new(name='Arêtes dégagées')
    group.add([v.index for v in appui.data.vertices
               if abs(v.co.x+2.18959)>.0001 or abs(v.co.y+6.697)>.0001], 1, 'REPLACE')
    bevel = appui.modifiers[0]
    bevel.limit_method = 'VGROUP'
    bevel.vertex_group = group.name
    bpy.context.view_layer.update()
    return len(cuts)


def controle(evalue=False):
    dg = bpy.context.evaluated_depsgraph_get()
    errors = []
    for o in SCENE.objects:
        if o.type != 'MESH':
            continue
        b = bmesh.new()
        b.from_mesh(o.evaluated_get(dg).data if evalue else o.data)
        b.transform(o.matrix_world)
        if any(not e.is_manifold or not e.is_contiguous for e in b.edges) or any(f.calc_area()<1e-9 for f in b.faces):
            errors.append((o.name,min(f.calc_area() for f in b.faces)))
        b.free()
    print('Défauts',len(errors),errors[:20])
    return errors


if __name__ == '__main__':
    assert Path(bpy.data.filepath).name == 'Bocard-quatre-facades.blend'
    parts = solides()
    report = dict(avant=audit(parts), avant_modificateurs_actifs=audit(solides(True)), seuil_m3=LIMIT)
    report['retouches'] = retailler(parts,report['avant']['bati'])
    sys.path.insert(0,str(ROOT/'scripts'))
    from halle_sculta import ajouter
    report['sculta'] = ajouter(SCENE)
    bpy.context.view_layer.update()
    report['apres'] = audit(solides())
    # Les biseaux de 2,5 mm s’écrasent dans les entailles du garde-corps.
    report['biseaux_desactives'] = []
    for name, _ in controle(True):
        obj = SCENE.objects[name]
        assert name.startswith('H •') and len(obj.modifiers)==1 and obj.modifiers[0].type=='BEVEL'
        obj.modifiers[0].show_viewport = False
        obj.modifiers[0].show_render = False
        report['biseaux_desactives'].append(name)
    bpy.context.view_layer.update()
    report['defauts_evalues'] = controle(True)
    assert not report['defauts_evalues']
    report['apres_modificateurs_actifs'] = audit(solides(True))
    report['defauts'] = controle()
    assert not report['defauts']
    for key in ('apres','apres_modificateurs_actifs'):
        assert not report[key]['bati'], report[key]['bati'][:3]
        assert report[key]['objets'] == len(parts)+report['sculta']
    camera = bpy.data.objects.new('SITE • Halle aval', bpy.data.cameras.new('Halle aval'))
    SCENE.collection.children['03 • Quatre côtés et plan'].objects.link(camera)
    camera.data.lens = 41
    camera.location = (73,19,8.7)
    camera.rotation_euler = (Vector((46,6,2.4))-camera.location).to_track_quat('-Z','Y').to_euler()
    SCENE.camera = camera
    SCENE.render.filepath = '//../rendus/halle-aval.png'
    (OUT/'assemblages.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Bocard-assemblages.blend'))
