"""Deux vues rapprochées pour comparer les états depuis les mêmes caméras."""
from pathlib import Path
import bpy
from mathutils import Vector

s=bpy.context.scene
d=bpy.data.cameras.new('Contrôle terrain')
o=bpy.data.objects.new('Contrôle terrain',d)
s.collection.objects.link(o)
s.camera=o
s.collection.children['02 • Courbes 1 m'].hide_render=True
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading
sh.light='STUDIO'
sh.color_type='MATERIAL'
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.show_shadows=True
s.display.shadow_focus=.4
s.display.shadow_shift=.12
sh.shadow_intensity=.28
s.display.render_aa='8'
s.render.resolution_percentage=100
s.render.resolution_x=1200
s.render.resolution_y=780
s.render.film_transparent=False
s.render.image_settings.file_format='PNG'
suffix='avant' if Path(bpy.data.filepath).stem=='Bocard-assemblages' else 'apres'
for key,eye,target,lens in [('muret',(12,10,17),(1,3,13.1),39),
                           ('vestiges',(32,18,12),(21,6.6,3.8),36)]:
    o.location=eye
    d.lens=lens
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(Path(__file__).resolve().parents[1]/'rendus'/f'assises-{key}-{suffix}.png')
    bpy.ops.render.render(write_still=True)
