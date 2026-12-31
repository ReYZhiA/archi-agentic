"""Profil du pied de la salle des cuves et coupe au droit de la dernière fenêtre."""
import bpy, json
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene
o=s.objects['Site • surface de présentation']
def sol(x,y):
    ok,p,_,_=o.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
    assert ok,(x,y)
    return p.z
b=s.objects['Atelier médian']
v=[b.matrix_world@p.co for p in b.data.vertices]
edges=[]
for e in b.data.edges:
    a,d=sorted([v[i] for i in e.vertices],key=lambda p:p.x)
    if min(a.y,d.y)>1.0473 and d.x-a.x>1e-6:edges.append((a,d))
def pied(x):return min(a.z+(d.z-a.z)*(x-a.x)/(d.x-a.x) for a,d in edges if a.x<=x<=d.x)
prof=[]
for i in range(1682):
    x=13.39222+i*.005
    prof.append([x,pied(x),sol(x,1.0484),sol(x,-14.2677)])
name='initial' if 'topographie-nord' in bpy.data.filepath else 'actuel'
(Path(__file__).resolve().parents[1]/'modele'/('cuves-'+name+'.json')).write_text(json.dumps(prof))
