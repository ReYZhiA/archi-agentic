"""Contrôle du terrain à 1 mm devant les nus nord, par pas de 5 mm au plus."""
import bpy, math, sys
from mathutils import Vector
s=bpy.context.scene
terrain=s.objects['Site • surface de présentation']
def sol(x,y):
    ok,p,_,_=terrain.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
    assert ok,(x,y)
    return p.z
worst=0
for name in ['Appentis supérieur','Atelier amont','Atelier médian','Grand pignon intermédiaire','Long pan.001']:
    ob=s.objects[name];v=[ob.matrix_world@a.co for a in ob.data.vertices];y=max(p.y for p in v)
    edges=[]
    for e in ob.data.edges:
        a,b=sorted([v[i] for i in e.vertices],key=lambda p:p.x)
        if min(a.y,b.y)>y-.0001 and b.x-a.x>1e-6:edges.append((a,b))
    lo=min(a.x for a,b in edges)+.0001;hi=max(b.x for a,b in edges)-.0001
    if name.startswith('Grand'):hi=32.9615
    n=math.ceil((hi-lo)/.005);gaps=[]
    for j in range(n+1):
        x=lo+(hi-lo)*j/n
        base=min(a.z+(b.z-a.z)*(x-a.x)/(b.x-a.x) for a,b in edges if a.x<=x<=b.x)
        gaps.append((base-sol(x,y+.001),x))
    gap,pos=max(gaps);worst=max(worst,gap)
    print(name,n+1,'points, vide maximal %.4f m à X %.3f'%(max(0,gap),pos))
if '--initial' not in sys.argv:assert worst<.001,worst
