"""Parement, couverture et menuiseries de la halle, photos 01, 03 et 04."""
import json
import math
import subprocess
import tempfile
from pathlib import Path
import bpy

ROOT = Path(__file__).resolve().parents[1]
MODEL = ROOT / 'modele'


def profils(scene):
    baies = json.loads((MODEL/'ajustement.json').read_text())['baies_m']
    x = max(p.co.x for p in scene.objects['Pignon photographié'].data.vertices)
    debut = min(p.co.x for p in scene.objects['Versant halle'].data.vertices)
    pente = 4.24 / 6.5
    def toit(y):
        return 6.85 - pente * abs(y-6.5)

    def extrusion(points, start, end):
        contour = ','.join(f'({a:.8f},{b:.8f})' for a,b in points)
        return f'extrude2d([{contour}],{start:.8f},{end:.8f})'

    def yz(points, start, end):
        return extrusion(points,start,end) + ' | rot(90,0,0) | rot(0,0,90)'

    def rectangle(a,b,h,t):
        return [(a,h),(b,h),(b,t),(a,t)]

    # Les joints laissent voir la peau de fond. Découpes au droit de la claire-voie.
    l,r,b,t = baies['claire_voie']
    bas = baies['porte'][3]+.28
    rive = (bas-2.61)/pente
    for a,c,nb in [(rive,l,19),(l,r,28),(r,13-rive,20)]:
        for i in range(nb):
            u,v = a+(c-a)*i/nb+.004, a+(c-a)*(i+1)/nb-.004
            h = t if a==l else bas
            points = [(u,h),(v,h),(v,toit(v))]
            if u<6.5<v:
                points.append((6.5,6.85))
            points.append((u,toit(u)))
            yield 'Volige', yz(points,x+.035,x+.051)
            if a==l:
                yield 'Volige', yz(rectangle(u,v,bas,b),x+.035,x+.051)

    # Encadrements rapportés, sans réduction des dimensions de passage.
    for nom,(a,c,h,z) in baies.items():
        nu = x+.051 if nom=='claire_voie' else x
        for u,v in [(a-.065,a),(c,c+.065)]:
            yield 'Dormant', yz(rectangle(u,v,max(h,.012),z),nu,nu+.045)
        yield 'Linteau', yz(rectangle(a-.09,c+.09,z,z+.08),nu,nu+.065)
        if nom.startswith('fenetre') or nom=='claire_voie':
            yield 'Appui', yz(rectangle(a-.09,c+.09,h-.055,h),nu,nu+.08)

    xs = sorted({round(p.co.x,6) for p in scene.objects['Long pan.001'].data.vertices
                 if abs(p.co.z-1.13)<1e-5})
    assert len(xs)==6
    for a,c,count in zip(xs[::2],xs[1::2],[5,8,6]):
        for h,z in [(1.13,1.19),(2.22,2.28)]:
            yield 'Traverse', extrusion(rectangle(a,c,h,z),-12.965,-12.895)+' | rot(90,0,0)'
        for i in range(count+2):
            u = a + (c-a-.038)*i/(count+1)
            yield 'Meneau', extrusion(rectangle(u,u+.038,1.19,2.22),-12.965,-12.895)+' | rot(90,0,0)'

    # Profil ondulé sur les deux pans, arrêté contre le faîtage.
    angle = math.degrees(math.atan(pente))
    longueur = math.hypot(6.5,4.24)
    for cote in [1,-1]:
        for i in range(24):
            u = debut+(x-debut)*i/24
            v = debut+(x-debut)*(i+1)/24
            courbe = [(u+(v-u)*j/88,.012-.009*math.cos(math.pi*j/4)) for j in range(88,-1,-1)]
            for j in range(4):
                a = -.16 + (longueur+.09)*j/4
                if cote==1 and j==0 and u<42.15418:
                    a = .014
                c = -.16 + (longueur+.09)*(j+1)/4
                start,end = sorted((-c*cote,-a*cote))
                yield 'Tole', (extrusion([(u,0),(v,0)]+courbe,start,end)
                               +f' | rot({90+cote*angle},0,0) | move(0,{0 if cote==1 else 13},2.61)')
    yield 'Faitiere', yz([(6.4415,toit(6.4415)),(6.5,6.85),(6.5585,toit(6.5585)),
                           (6.5585,toit(6.5585)+.055),(6.5,6.905),(6.4415,toit(6.4415)+.055)],debut,x+.105)
    for a,c in [(-.14,6.5),(6.5,13.14)]:
        yield 'Rive', yz([(a,toit(a)-.16),(c,toit(c)-.16),(c,toit(c)),(a,toit(a))],x+.051,x+.105)


def ajouter(scene):
    collection = bpy.data.collections.new('04 • Halle | restitution photos 01, 03, 04')
    scene.collection.children.link(collection)
    lines = [f'{nom}{i:03d} = {expr}' for i,(nom,expr) in enumerate(profils(scene))]
    palette = {'Tole':(.26,.235,.22),'Faitiere':(.17,.15,.14),'Rive':(.15,.105,.075),
               'Volige':(.12,.086,.061),'Dormant':(.19,.16,.135),'Meneau':(.22,.19,.15),
               'Linteau':(.29,.25,.20),'Appui':(.33,.31,.26),'Traverse':(.17,.15,.13)}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'halle.forma'
        obj = path.with_suffix('.obj')
        path.write_text('\n'.join(lines)+'\n')
        check = subprocess.check_output(['sculta','eval','--strict','--scene','--unit','m',
                                         str(path),'--out',str(obj)],text=True)
        assert check.count('WT=ok')==len(lines)
        raw = obj.read_text()
    offset = 0
    for block in raw.split('\no ')[1:]:
        name,*records = block.splitlines()
        family = name[:-3]
        verts = [tuple(map(float,l.split()[1:])) for l in records if l.startswith('v ')]
        faces = [[int(v)-1-offset for v in l.split()[1:]] for l in records if l.startswith('f ')]
        offset += len(verts)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(verts,[],faces)
        mesh.update()
        piece = bpy.data.objects.new('Halle • '+name,mesh)
        collection.objects.link(piece)
        idx = int(name[-3:])
        tone = (idx*17+idx//4*3+idx*idx*13)%7 if family in ('Tole','Volige') else 3
        label = f'Halle • {family} {tone}'
        mat = bpy.data.materials.get(label) or bpy.data.materials.new(label)
        mat.diffuse_color = (*(c*(.805+tone*.065) for c in palette[family]),1.)
        mat.roughness = .77
        mesh.materials.append(mat)
    assert len(collection.objects)==len(lines)
    return len(lines)
