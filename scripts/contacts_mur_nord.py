"""Sonder les faces du soutènement 1 mm sous le sol, jusqu’au départ de la tête nord."""
import bpy
from mathutils.bvhtree import BVHTree

D=bpy.data
for name,edge,sign in [('Nord • Fosse et broyeur',.780775,-1),('Nord • Porte haute',.27264,1)]:
 o=D.objects[name]
 wall=[BVHTree.FromPolygons([a.matrix_world@v.co for v in a.data.vertices],[p.vertices[:] for p in a.data.polygons]) for a in D.objects if a.name.startswith(('Mortier •','Soutènement • noyau','Soutènement • tête','Soutènement • moellons','Soutènement • raccord bas','Nord • Pied du mur'))]
 border=sorted((v.co.y,v.co.z) for v in o.data.vertices if abs(v.co.x-edge)<.00001 and v.co.z>0)
 gaps=[]
 for (y0,z0),(y1,z1) in zip(border,border[1:]):
  for i in range(12):
   t=(i+.5)/12
   y=y0+t*(y1-y0)
   z=z0+t*(z1-z0)
   if y>9.51871:continue
   dist=[m.ray_cast((edge-sign*.1,y,z-.001),(sign,0,0))[3] for m in wall]
   gaps.append((round(min((t for t in dist if t),default=99)-.1,5),round(y,3)))
 assert len(gaps)==955
 assert all(abs(gap)<=.001 for gap,y in gaps), (name,max(gaps),min(gaps))
 print(name,len(gaps),'contacts contrôlés à 1 mm')

# Mesurer sur le dessus de chaque dalle et à la même abscisse sur la rive.
crown=next(o for o in D.objects if o.name.startswith('Soutènement • pierres'))
floor=D.objects['Nord • Porte haute']
def tree(obj):
    return BVHTree.FromPolygons([v.co for v in obj.data.vertices],[p.vertices[:] for p in obj.data.polygons])
top,soil=tree(crown),tree(floor)
heights=[]
for i in range(0,len(crown.data.vertices),12):
    y=sum(crown.data.vertices[i+j].co.y for j in (3,4))/2
    z1=top.ray_cast((.52,y,20),(0,0,-1))[0].z
    z0=soil.ray_cast((.27263,y,20),(0,0,-1))[0].z
    heights.append(z1-z0)
assert len(heights)==22 and all(abs(h-.50)<.001 for h in heights)
print('Hauteurs sur les 22 pierres (m)', min(heights),max(heights))
