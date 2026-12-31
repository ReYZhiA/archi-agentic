"""Render-only derivative, run by apercu.py inside Blender."""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

temp = Path(sys.argv[-1])
root = Path(__file__).resolve().parents[1]
scene = bpy.context.scene
measures = json.loads((root/'modele/releve.json').read_text())['mesurees']
width = measures['largeur_pignon']
height = measures['hauteurs_p9']['milieu']
material = bpy.data.materials.new('East gable · Bocard photograph 9')
material.use_nodes = True
texture = material.node_tree.nodes.new('ShaderNodeTexImage')
texture.image = bpy.data.images.load(str(temp/'gable.jpg'))
texture.extension = 'EXTEND'
shader = material.node_tree.nodes.get('Principled BSDF')
shader.inputs['Roughness'].default_value = 1
material.node_tree.links.new(texture.outputs['Color'],shader.inputs['Base Color'])
for ob in [bpy.data.objects['Pignon photographié'], bpy.data.objects['Bardage haut du pignon']]:
    ob.data.materials.append(material)
    uv = ob.data.uv_layers.new(name='Local facade coordinates')
    for face in ob.data.polygons:
        if face.normal.x > 0.99:
            face.material_index = len(ob.data.materials)-1
            for index in face.loop_indices:
                local = ob.data.vertices[ob.data.loops[index].vertex_index].co
                pos = ob.matrix_world @ local
                uv.data[index].uv = (pos.y/width,pos.z/height)

if (temp/'brique.jpg').is_file():
    wall = json.loads((root/'modele/ajustement.json').read_text())['laverie']['belvedere']
    if 'bandeau' in wall:
        p5 = json.loads((root/'modele/laverie.json').read_text())['reperes_mur_p5']
        mur_finishes = [
            ('Belvédère · panneau de brique', 'Brique rectifiée', 'brique.jpg', 'EXTEND',
             wall['y'], [wall['bandeau'][1], wall['mur']]),
            ('Belvédère · soubassement en pierre', 'Moellons échantillonnés', 'moellons.jpg', 'REPEAT',
             [0, p5['dimensions_echantillon_m'][0]], [0, p5['dimensions_echantillon_m'][1]]),
        ]
        for prefix, title, filename, mode, (left,right), (bottom,top) in mur_finishes:
            facade = bpy.data.materials.new(f'{title} · Bocard, page 5')
            facade.use_nodes = True
            tex = facade.node_tree.nodes.new('ShaderNodeTexImage')
            tex.image = bpy.data.images.load(str(temp/filename))
            tex.extension = mode
            bsdf = facade.node_tree.nodes.get('Principled BSDF')
            bsdf.inputs['Roughness'].default_value = .92
            facade.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
            for ob in [ob for ob in scene.objects if ob.name.startswith(prefix)]:
                ob.data.materials.append(facade)
                uv = ob.data.uv_layers.new(name='Façade Est du mur à piliers')
                for face in ob.data.polygons:
                    if face.normal.x > .99:
                        face.material_index = len(ob.data.materials)-1
                        for index in face.loop_indices:
                            vertex = ob.data.vertices[ob.data.loops[index].vertex_index]
                            pos = ob.matrix_world @ vertex.co
                            uv.data[index].uv = ((pos.y-left)/(right-left),(pos.z-bottom)/(top-bottom))

# Subdued reference colours distinguish the reconstructed volumes from the
# measured facade. The original model and its metric coordinates are retained.
for name, colour in {
    'Maçonneries des ateliers':(.58,.55,.49), 'Couvertures des ateliers':(.28,.29,.28),
    'Bardage atelier':(.32,.28,.24),'Couverture':(.31,.25,.21),
    'Montants du pignon':(.065,.057,.05)
}.items():
    bpy.data.materials[name].diffuse_color = (*colour,1)
# Planar UVs in metres give the corrugations a consistent direction down
# each pitch. Tile dimensions are display assumptions for the finish study.
roof_finishes = {}
for key, page in [('grey',8),('rust',10)]:
    mat = bpy.data.materials.new(f'Roof finish sample · photograph {page}')
    mat.use_nodes = True
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(temp/f'{key}.jpg'))
    bsdf = mat.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Roughness'].default_value = .86
    mat.node_tree.links.new(tex.outputs['Color'],bsdf.inputs['Base Color'])
    roof_finishes[key] = mat
for ob in [o for o in scene.objects if o.type=='MESH']:
    roof_faces = [face for face in ob.data.polygons if face.normal.z>.12 and
                  ob.data.materials[face.material_index].name in ('Couverture','Couvertures des ateliers')]
    if not roof_faces:
        continue
    rusty = ob.name.startswith(('Versant halle','Pignon bas','Grand pignon','Auvent','Toit du petit pignon B'))
    ob.data.materials.append(roof_finishes['rust' if rusty else 'grey'])
    uv = ob.data.uv_layers.active or ob.data.uv_layers.new(name='Surface in metres')
    for face in roof_faces:
        normal = face.normal.normalized()
        across = Vector((0,0,1)).cross(normal)
        if across.length < .001:
            across = Vector((1,0,0))
        across.normalize()
        down = across.cross(normal).normalized()
        face.material_index = len(ob.data.materials)-1
        for index in face.loop_indices:
            pos = ob.data.vertices[ob.data.loops[index].vertex_index].co
            uv.data[index].uv = (pos.dot(across)/7, -pos.dot(down)/5)
bpy.ops.export_scene.gltf(filepath=str(root/'modele/Bocard-textured.glb'),export_lights=False,export_cameras=False)
scene.cycles.samples = 32
scene.render.film_transparent = True
scene.render.resolution_percentage = 100
def render(cam, size, name):
    scene.camera = cam
    scene.render.resolution_x,scene.render.resolution_y = size
    scene.render.filepath = str(temp/name)
    bpy.ops.render.render(write_still=True)

render(bpy.data.objects['Photo 9 · ajustée'],(2016,1512),'matched.png')
cam = bpy.data.objects['Vue axonométrique']
# Fit the orthographic frame to the complete stepped building in this view.
direction = Vector((0.82,-1.47,.56)).normalized()
cam.rotation_euler = (-direction).to_track_quat('-Z','Y').to_euler()
rotation = cam.rotation_euler.to_matrix()
corners = [rotation.transposed() @ (ob.matrix_world @ Vector(corner))
           for ob in scene.objects if ob.type=='MESH' for corner in ob.bound_box]
lo = Vector(tuple(min(c[i] for c in corners) for i in range(3)))
hi = Vector(tuple(max(c[i] for c in corners) for i in range(3)))
cam.data.ortho_scale = 1.04*max(hi.x-lo.x,(hi.y-lo.y)*2.5)
cam.location = rotation @ ((lo+hi)/2) + 100*direction
cam.data.clip_end = 200
render(cam,(1950,780),'overview.png')
