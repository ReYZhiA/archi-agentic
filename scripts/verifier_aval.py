"""Contrôle du raccord aval et de la circulation en mètres."""
import bpy
from mathutils import Vector
s=bpy.context.scene
g=bpy.context.evaluated_depsgraph_get()
assert s.camera.name=='H • vers aval'
for x in [3.55,3.8,4.1,4.7,5.1,5.45,6,7.3,7.95]:
    for y in [-5.55,-5.85,-6.12,-6.21]:
        ok,p,_,_,o,_=s.ray_cast(g,Vector((x,y,13.3)),Vector((0,0,1)),distance=10)
        assert ok and abs(p.z-(15.037 if x<5.15 else 13.877 if x<7.87 else 16.954))<.001,(x,y,p,o)
        attendu='Appentis supérieur' if y>-5.93333 else 'Annexe sud du broyeur'
        assert o.name==attendu+(' · couverture' if x>7.87 else ''),o.name
for x in [2.67,4.5,6.2,8,8.2,9.3,11,12.7]:
    for y in [-6,-7.2,-8.4,-12,-14]:
        ok,p,_,_,o,_=s.ray_cast(g,Vector((x,y,22)),Vector((0,0,-1)),distance=11)
        assert ok and 'couverture' in o.name,(x,y,p,o)
        if y<-8:assert p.z<15.21
print('Couvertures et passages contrôlés')
