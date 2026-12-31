"""Reprise de la scène 01 sur Bocard-assemblages.blend, unités en mètres."""
import bpy, bmesh, json, math, sys, tempfile, subprocess
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemblages import SCENE, SITE, OUT, ROOT, LIMIT, solides, audit, controle, Manifold

sol = SCENE.objects[SITE]
I = 'I • mur estimé'
L = 'L • mur estimé'
K = 'Vestige · hauteur conventionnelle'


def zsol(x,y):
    ok,p,_,_ = sol.ray_cast((x,y,30),(0,0,-1))
    assert ok,(x,y)
    return p.z


def profils():
    # Sections de contrôle des assises I et L, puis emprises A2 de K.
    # Le dessus de K est conventionnel. Les redans évitent de prolonger
    # à l'horizontale la cote de la crête sur tout le versant.
    def profil(points,lo,hi):
        return f'extrude2d({points},{lo},{hi}) | rot(90,0,0) | rot(0,0,90)'
    rows = ['nord = '+profil([(0,10.95),(6.5,10.95),(6.5,14.60006),(0,14.48306)],2.09,2.55718),
            'chemin = '+profil([(15.3,-1.16),(15.72,-1.16),(15.72,.04),(15.3,.04)],49,56)]
    for j in range(3):
        name = K+('.%03d'%j if j else '')
        x,y,_,u,v,_ = initial[name].bounding_box()
        if j==0:
            pts=[(y,1.8),(v,1.8)]
            for a,b in [(4.1,v),(3.7,4.1),(3.3,3.7),(2.9,3.3),(y,2.9)]:
                h=round(zsol((x+u)/2,(a+b)/2)+1,3)
                pts.extend([(b,h),(a,h)])
            rows.append('vestige0 = '+profil(pts,x,u))
        else:
            h=1.28 if j==1 else 1.10
            rows.append(f'vestige{j} = '+profil([(y,0),(v,0),(v,h),(y,h)],x,u))
    path=OUT/'assises-site.forma'
    path.write_text('\n'.join(rows)+'\n')
    with tempfile.TemporaryDirectory() as tmp:
        obj=Path(tmp)/'site.obj'
        log=subprocess.check_output(['sculta','eval','--unit','m','--scene','--strict',path,'--out',obj],text=True)
        assert log.count('WT=ok')==len(rows)
        offset=0
        for block in obj.read_text().split('\no ')[1:]:
            label,*lines=block.splitlines()
            verts=[tuple(map(float,l.split()[1:])) for l in lines if l.startswith('v ')]
            faces=[[int(i)-1-offset for i in l.split()[1:]] for l in lines if l.startswith('f ')]
            offset+=len(verts)
            if label.startswith('vestige'):
                j=int(label[-1])
                o=SCENE.objects[K+('.%03d'%j if j else '')]
                m=bpy.data.meshes.new(label)
                m.from_pydata(verts,[],faces)
                m.materials.append(o.data.materials[0])
                m.update()
                o.data=m


def paliers():
    # I conserve l'implantation de la scène 01. Reprise des 50 cm vus
    # depuis le haut et de la pente estimée dans l'étude de la façade nord.
    for p in sol.data.vertices:
        x,y,z=p.co
        # Recaler les rives arrondies à cinq décimales au nu Blender.
        for axis,values in enumerate(((-13.9251509,-10.0823908,8.0731821,42.1541824,-2.369591),
                                      (-14.1333332,-14.277133,-.0321782))):
            for target in values:
                if abs(p.co[axis]-target)<.000006:
                    p.co[axis]=target
        if abs(x-2.09)<.00001 and 0<=y<=6.5 and z>0:
            p.co.z=13.98306+.018*y
    sol.data.update()
    for o in SCENE.objects:
        if o.name.startswith(I):
            for p in o.data.vertices:
                x,y,z=p.co
                if x>2.5 and z<12.85:
                    p.co.x=2.58718
                p.co.z=10.95+(z-10.95)*(14.48306+.018*y-10.95)/3.24
            o.data.update()
    bpy.context.view_layer.update()


def remplacer(o,volume):
    data=volume.to_mesh64()
    mesh=bpy.data.meshes.new(o.name+' • assise')
    mesh.from_pydata(data.vert_properties.tolist(),[],data.tri_verts.tolist())
    mesh.update()
    b=bmesh.new()
    b.from_mesh(mesh)
    bmesh.ops.dissolve_degenerate(b,edges=list(b.edges),dist=.000001)
    # Au nu du mur, trois points successifs peuvent être colinéaires.
    for f in list(b.faces):
        if f.is_valid and f.calc_area()<1.e-9:
            edge=max(f.edges,key=lambda e:e.calc_length())
            bmesh.ops.dissolve_edges(b,edges=[edge],use_verts=False)
    bmesh.ops.triangulate(b,faces=[f for f in b.faces if len(f.verts)>3])
    b.to_mesh(mesh)
    b.free()
    mesh.update()
    for mat in o.data.materials:
        mesh.materials.append(mat)
    if o==sol:
        old=o.data
        tree=BVHTree.FromPolygons([v.co for v in old.vertices],[f.vertices[:] for f in old.polygons])
        for f in mesh.polygons:
            point,_,i,d=tree.find_nearest(f.center)
            f.material_index=old.polygons[i].material_index if d<.0001 else 3
    o.data=mesh


def ajuster():
    parts=solides()
    terrain=parts[SITE]
    for n,a in parts.items():
        if n.startswith(K):
            remplacer(SCENE.objects[n],(a-terrain).simplify(.000005))
    # Les biseaux des pierres restent dans l'enveloppe des assises.
    # Tailler le lit de pose au nu brut sans recopier leurs chanfreins.
    x,y,z,*_=parts[I+' 00.00'].bounding_box()
    terrain=terrain-Manifold.cube((parts[I+" 00.00"].bounding_box()[3]-x,6.5,4)).translate((x,y,z))
    for n,a in parts.items():
        if n==SITE or n.startswith(K):
            continue
        if (a ^ terrain).volume()>LIMIT:
            terrain=terrain-a
    print('Terrain',terrain.volume(),terrain.num_tri(),flush=True)
    remplacer(sol,terrain.simplify(.000008))
    bpy.context.view_layer.update()


def courbes():
    # Tracer uniquement les facettes de surface. Les lits de pose et les
    # joues de réservation du socle ne sont pas des courbes du versant.
    for k in (1,5):
        courbe=SCENE.objects[f'Courbes • {k} m'].data
        courbe.splines.clear()
        for f in sol.data.polygons:
            if f.material_index in (3,4) or f.normal.z<=0:
                continue
            vs=[sol.data.vertices[i].co for i in f.vertices]
            low,high=min(v.z for v in vs),max(v.z for v in vs)
            if high-low>2 and max((a-b).xy.length for a,b in zip(vs,vs[1:]+vs[:1]))<.7:
                continue
            for z in range(math.ceil(low),math.ceil(high)):
                if (z%5==0)!=(k==5):
                    continue
                pts=[a.lerp(b,(z-a.z)/(b.z-a.z)) for a,b in zip(vs,vs[1:]+vs[:1])
                     if min(a.z,b.z)<=z<max(a.z,b.z)]
                if len(pts)==2 and (pts[0]-pts[1]).length>.00001:
                    sp=courbe.splines.new('POLY')
                    sp.points.add(1)
                    for q,v in zip(sp.points,pts):
                        q.co=(v.x,v.y,z+.012,1)


def inspection():
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'terrain.obj'
        with path.open('w') as stream:
            for v in sol.data.vertices:
                print('v',*v.co,file=stream)
            for f in sol.data.polygons:
                print('f',*(i+1 for i in f.vertices),file=stream)
        log=subprocess.check_output(['sculta','inspect','--unit','m',path],text=True)
        assert 'WT=ok NM=0 B=0' in log
        return log.splitlines()[1]


def cote(name,x,y):
    ok,p,_,_=SCENE.objects[name].ray_cast((x,y,30),(0,0,-1))
    assert ok,(name,x,y)
    return p.z


def niveaux():
    ecarts={}
    def tester(label,reel,attendu):
        d=abs(reel-attendu)
        assert d<.001,(label,reel,attendu)
        r=ecarts.setdefault(label,dict(n=0,max_m=0))
        r['n']+=1
        r['max_m']=max(r['max_m'],d)
    for j in range(65):
        y=-20.73+6.45*j/64
        for i in range(43):
            tester('plateau',zsol(17.56+4.21*i/42,y),8.138218)
        for x,nom in [(17.3758,'Belvédère amont estimé'),(21.9508,'Belvédère')]:
            tester('assise',zsol(x,y),2.138218)
            tester('pierre',cote(nom+' · soubassement en pierre',x,y),7.938218)
            tester('bandeau',cote(nom+' · bandeau',x,y),8.138218)
    tester('pied aval',zsol(22.25,-20.74),2.138218)
    tester('seuil halle',zsol(52.9,7.765),0)
    tester('parvis',zsol(52.9,0),.57)
    tester('seuil nord',cote('Corps haut · seuil nord',-3.1,-.3),13.98306)
    for ob in SCENE.objects:
        if ob.name.startswith(I+' 11.'):
            y=sum(v.co.y for v in ob.data.vertices)/len(ob.data.vertices)
            tester('murette',cote(ob.name,2.3,y)-zsol(2.0899,y),.5)
    return ecarts


def verifier(avant):
    parts=solides(True)
    terrain=parts[SITE]
    assert len(terrain.decompose())==1
    bilan=dict(seuil_m3=LIMIT,sculta=inspection(),niveaux=niveaux(),contacts=[],
               apres=audit(parts),brut=audit(solides()))
    for r in (bilan['apres'],bilan['brut']):
        assert not r['terrain'] and not r['bati'],r
    assert not controle(False) and not controle(True)
    for n,k,v in avant['terrain']:
        nom=n if k==SITE else k
        a=parts[nom]
        appui=SITE
        if nom.startswith(I+' 11.'):
            appui=min((x for x in parts if x.startswith(I+' 10.')),
                      key=lambda x:a.min_gap(parts[x],.01))
        gap=a.min_gap(parts[appui],.01)
        assert gap<.001,(nom,appui,gap)
        bilan['contacts'].append(dict(piece=nom,avant_m3=v,apres_m3=max(0,(terrain^a).volume()),
                                       appui=appui,jeu_min_m=gap))
    return bilan


if __name__=='__main__':
    check='--verifier' in sys.argv
    assert Path(bpy.data.filepath).stem==('Bocard-assises' if check else 'Bocard-assemblages')
    if check:
        avant=json.loads((OUT/'assemblages.json').read_text())['apres_modificateurs_actifs']
    else:
        initial=solides()
        avant=audit(solides(True))
        # Isoler les objets des autres scènes avant de reprendre I et K.
        for ob in list(SCENE.objects):
            if ob.name.startswith((I,K)):
                autres=[c for c in ob.users_collection if c not in list(SCENE.collection.children)]
                if autres:
                    copie=ob.copy()
                    copie.data=ob.data.copy()
                    for c in autres:
                        c.objects.link(copie)
                        c.objects.unlink(ob)
        profils()
        paliers()
        ajuster()
        courbes()
    bilan=verifier(avant)
    if not check:
        bpy.context.preferences.filepaths.save_version=0
        SCENE.render.filepath='//../rendus/assises-ensemble.png'
        SCENE.camera=SCENE.objects['SITE • ensemble']
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Bocard-assises.blend'))
    (OUT/'audit-assises.json').write_text(json.dumps(bilan,ensure_ascii=False,indent=2))
