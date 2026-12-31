"""Extraction orthographique du fichier Blender, arêtes visibles et sol au nu des façades."""
import bpy,bmesh,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
s=bpy.context.scene
terrain=s.objects['Site • surface de présentation']
P=[];T=[];E=[];styles=[]
for ob in s.objects:
    if ob==terrain or ob.type!='MESH' or ob.hide_render:continue
    if ob.name.startswith(('I •','L •','H • sentier','H • talus','Terrain sud','Vestige','Tête de fixation')):continue
    bm=bmesh.new();bm.from_mesh(ob.data);bm.transform(ob.matrix_world);bm.normal_update();bm.verts.index_update();n=len(P)
    P.extend(v.co.copy() for v in bm.verts)
    mat=ob.data.materials[0].name if ob.data.materials else ''
    for f in bm.faces:
        T.append([v.index+n for v in f.verts]);styles.append(1 if mat.startswith(('Couvert','H • tôle')) else 2 if 'Bois' in mat or 'Brique' in mat else 0)
    for e in bm.edges:
        if e.calc_face_angle(1)<.05 or e.calc_length()<.012:continue
        E.append(([v.index+n for v in e.verts],[f.normal.y for f in e.link_faces]))
    bm.free()
bvh=BVHTree.FromPolygons(P,T)
def ground(x,sg):
    if sg>0:
        y=(-.512 if x<2.55718 else -.029 if x<13.39218 else 1.049 if x<21.79752 else 2.608 if x<32.9617 else 13.002 if x<52.661 else 7.765)
    else:
        y=(-5.16 if x<-10.08239 else -8.88 if x<2.55718 else -14.135 if x<13.39218 else -14.268 if x<21.79752 else -14.279 if x<22.35568 else -15.148 if x<41.39245 else -14.279 if x<42.15418 else -10.014 if x<48.746 else -10.012+(x-48.746)*8.514/3.44 if x<52.186 else -.01)
    ok,p,_,_=terrain.ray_cast(Vector((x,y,30)),Vector((0,0,-1)))
    assert ok,(x,y)
    return (x,p.z)
for sg,key in [(1,'nord'),(-1,'sud')]:
    lines=[];hatch=[]
    for (a,b),norms in E:
        if max(z*sg for z in norms)<.00001:continue
        A,B=P[a],P[b];d=B-A;length=math.hypot(d.x,d.z)
        if length<.008:continue
        n=math.ceil(length/.013)
        start=None
        for i in range(n+1):
            t=(i+.5)/n;v=A+d*t
            visible=i<n and not bvh.ray_cast((v.x,v.y+.003*sg,v.z),(0,sg,0),60)[0]
            if visible and start is None:start=A+d*(i/n)
            if not visible and start is not None:
                end=A+d*(i/n)
                lines.append([start.x,start.z,end.x,end.z,int(min(z*sg for z in norms)<=0)])
                start=None
    for j in range(-173,660):
        x=j*.08
        begin=None
        for k in range(1070):
            z=k*.02
            hit=bvh.ray_cast((x,sg*40,z),(0,-sg,0),75)
            tag=styles[hit[2]] if hit[0] else 0
            if begin and tag!=begin[1]:
                if z-begin[0]>.09:hatch.append([x,begin[0],x,z,begin[1]])
                begin=None
            if not begin and tag:begin=z,tag
    groundline=[ground(-17.995+i*.01,sg) for i in range(7800)]
    Path('/tmp/traits-'+key+'.json').write_text(json.dumps([lines,hatch,groundline]))
    print(key,len(lines),len(hatch))
