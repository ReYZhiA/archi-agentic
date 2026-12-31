"""Depuis Bocard-topographie.blend, reprendre les caméras de la révision nord."""
import bpy
from pathlib import Path
s=bpy.context.scene
with bpy.data.libraries.load(str(Path(bpy.data.filepath).with_name('Bocard-quatre-facades.blend'))) as (src,dst):
    dst.objects=["SITE • "+key for key in ("nord-cuves","sud-annexe","est-dalle","ouest-hauteur")]
for cam in dst.objects:
    s.collection.objects.link(cam);s.camera=cam
    s.render.resolution_percentage=52;s.cycles.samples=6
    s.render.filepath='/tmp/avant-'+cam.name.split(' • ')[1]+'.png'
    bpy.ops.render.render(write_still=True)
