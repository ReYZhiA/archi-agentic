"""Restitutions métriques des éléments identifiables dans les vues du site."""
from pathlib import Path
import tempfile,subprocess
import bpy, bmesh, numpy as np
from mathutils.bvhtree import BVHTree
from assemblages import Manifold, Mesh64, solides, ROOT, SITE

palette={'Schiste':(.248,.231,.209),'Bois':(.155,.103,.071),'Fer':(.115,.082,.068),'Rouille':(.29,.127,.066),
         'Bardage':(.226,.153,.104),'Ocre':(.73,.385,.066),'Pierre':(.34,.31,.262),
         'Tole':(.29,.156,.125),'Porcelaine':(.73,.72,.61),'Ombre':(.041,.032,.026),
         'Brique':(.40,.16,.105),'Talus':(.28,.335,.16),'Chemin':(.44,.38,.28)}
def dessins():
    noms=[]
    def add(nom,matiere,expr):
        noms.append((nom,matiere,expr))
    def box(nom,matiere,x,X,y,Y,z,Z):
        assert x<X and y<Y and z<Z,nom
        add(nom,matiere,f'box({X-x:.8f},{Y-y:.8f},{Z-z:.8f}) | move({(x+X)/2:.8f},{(y+Y)/2:.8f},{(z+Z)/2:.8f})')
    def profil(nom,mat,pts,y,Y):
        add(nom,mat,f'extrude2d({pts},{-Y},{-y}) | rot(90,0,0)')
    def yz(nom,mat,pts,x,X):
        add(nom,mat,f'extrude2d({pts},{x},{X}) | rot(90,0,0) | rot(0,0,90)')
    # 04 et 05. Ouverture isolée et retour ajouré à l'extrémité amont.
    for a,b,h,t in [(39.21,40.11,1.005,1.99),(34.18,36.69,1.41,2.32),(46.55,48.96,1.13,2.28)]:
        box('Long pan.001',None,a,b,12.76,13.05,h,t)
        box('Halle · appui','Pierre',a,b,12.82,13.06,h,h+.055)
        box('Halle · traverse','Bois',a,b,12.91,12.98,t-.05,t)
        for u in [a,b-.05]:
            box('Halle · dormant','Bois',u,u+.05,12.91,12.98,h+.055,t-.05)
        if a>46:
            for j in range(1,8):
                u=a+j*(b-a)/8
                box('Halle · barreau','Fer',u-.014,u+.014,12.92,12.96,h+.055,t-.05)
    # 02. Le pignon au-dessus de l'auvent est bardé, avec un châssis central.
    for j in range(30):
        a=-8.82+j*.22
        b=a+.213
        top=min(6.7+.402*(a+5.213),6.70-.402*(b+5.213))
        bottom=6.22 if a< -4.85 and b> -6.17 else 5.29
        if top>bottom+.02:
            box('Auvent · volige','Bardage',42.15418,42.18918,a,b,bottom,top)
    for j in range(5):
        a=-6.17+.33*j
        box('Auvent · montant','Bois',42.15418,42.19,a,a+.033,5.29,6.22)
    for h in [5.55,5.86,6.18]:
        box('Auvent · carreau','Fer',42.19,42.213,-6.17,-4.817,h,h+.025)
    # 06, 07, 08 et 10. Baies du grand atelier sur la plateforme.
    for a,b,sill in [(22.62,25.79,3.54),(26.03,29.24,2.73),(29.46,32.87,2.73),(33.06,33.56,3.23)]:
        box('Grand pignon intermédiaire',None,a,b,-14.38,-13.52,sill,6.49)
        box('Atelier sud · sablière','Bois',a,b,-14.31,-14.09,6.29,6.49)
        if b-a>1:
            box('Atelier sud · lisse','Bois',a,b,-14.29,-14.16,4.96,5.09)
            for u in [a+.03,b-.16]:
                box('Atelier sud · poteau','Bois',u,u+.13,-14.16,-14.03,sill,6.29)
            for j in range(6):
                u=a+.24+.162*j
                box('Atelier sud · planche','Bardage',u,u+.147,-14.33,-14.29,5.06,6.29)
    # Le toit du petit pignon traverse la couverture basse, la baie est ouverte.
    box('Pignon bas intermédiaire · versant 1',None,40.065,41.25,-14.4,-9.02,2.99,5.21)
    box('Pignon bas intermédiaire',None,40.065,41.25,-14.4,-13.5,2.713,4.65)
    # 08. Retour visible au premier plan entre les piles de rive.
    box('Belvédère · retour sud','Pierre',17.55085,21.77584,-20.7388,-20.44,8.138218,10.26)
    for j in range(9):
        box('Belvédère · lit de pierre','Pierre',17.55,21.7758,-20.759,-20.7388,8.15+j*.234,8.37+j*.234)
    # 10. Réservations des deux sorties et cadres métalliques au pied de la maçonnerie.
    for u in [-18.02,-16.13]:
        box('Belvédère · soubassement en pierre',None,21.95,22.26,u-.30,u+.30,3.55,4.43)
        box('Sortie · fond','Ombre',21.95,21.965,u-.30,u+.30,3.55,4.43)
        for a,b in [(u-.36,u-.3),(u+.3,u+.36)]:
            box('Sortie · fer','Rouille',22.12585,22.20,a,b,3.55,4.49)
        box('Sortie · chapeau','Rouille',22.12585,22.20,u-.30,u+.30,4.43,4.49)
    for a,b in [(-20.19,-17.38),(-16.82,-14)]:
        for j in range(17):
            box('Belvédère · rang de briques','Brique',22.12585,22.143,a,b,8.142+.122*j,8.253+.122*j)
    # 14. Fils visibles dans la porte haute.
    for z in [14.43,14.8,15.18,15.57]:
        box('Seuil haut · fil','Fer',-3.792,-2.37,-.499,-.489,z,z+.012)
    # 15–19. Bardage du volume de la fosse, petite ouverture et ferrures.
    box('Appentis supérieur',None,5.69,6.29,-.94,.04,13.52,14.25)
    for j in range(32):
        a=2.55718+.172*j
        b=a+.164
        z=18.18614-(b-2.55718)*1.26/5.516
        box('Fosse · bardage vertical','Bardage',a,b,-.032178,.006,15.62,z)
    box('Fosse · bandeau','Pierre',2.55718,8.07318,-.032178,.045,15.48,15.62)
    for x in [2.83,3.53,4.23]:
        box('Fosse · plat porte-isolateurs','Fer',x,x+.068,-.032178,.02,14.35,15.48)
        for z in [14.48,14.85,15.22]:
            box('Fosse · console','Fer',x,x+.068,.02,.334,z,z+.04)
            add('Fosse · isolateur','Porcelaine',f'revolve([(0,0),(.049,0),(.036,.054),(.06,.069),(.039,.101),(.043,.13),(0,.13)],segs=16) | rot(180,0,0) | move({x+.034},.262,{z})')
    for nom,x1,x2,y,z1,z2,base in [('Atelier amont',8.4,13.11,-.032178,16.56,13.78,12.37),
                                  ('Atelier médian',13.79,21.48,1.0474,12.46,9.98,8.33)]:
        for j in range(3):
            a=x1+j*(x2-x1)/3
            b=x1+(j+1)*(x2-x1)/3-.16
            h=z1+(z2-z1)*(b-x1)/(x2-x1)
            box(nom,None,a,b,y-.68,y+.05,base,h)
            box(nom+' · traverse','Bois',a,b,y-.13,y,base+.46,base+.54)
            box(nom+' · montant','Bois',a,a+.085,y-.23,y-.13,base,h)
    # 01, 03 et 05. Trémie restituée à l'intersection des directions des trois vues.
    x,y=41.118,26.845
    def rect(a,b):return [(x-a,y-b),(x+a,y-b),(x+a,y+b),(x-a,y+b)]
    add('Trémie · entonnoir','Rouille',f'loft([(1.57,{rect(.68,.75)}),(3.72,{rect(1.46,2.44)})])')
    box('Trémie · caisse','Ocre',x-1.46,x+1.46,y-2.44,y+2.44,3.72,5.75)
    box('Trémie · couvercle','Rouille',x-1.55,x+1.55,y-2.53,y+2.53,5.75,5.81)
    for side in (-1,1):
        a=x+side*1.52
        for j in range(4):
            b=y-2.39+4.78*j/3
            box('Trémie · montant','Fer',a-.06,a+.06,b-.054,b+.054,-1.2 if j in (0,3) else 3.64,5.75)
        box('Trémie · longeron','Fer',a-.06,a+.06,y-2.336,y+2.336,3.50,3.64)
    # Dépendance située au premier plan de 03. Le pignon et le retour
    # sont visibles, la profondeur de l'édifice reste estimée.
    box('Dépendance · façade','Pierre',54.72,55,24,30,-1.2,1.05)
    for a,b,lo,hi in [(24.54,25.09,-1.2,.72),(26.42,26.99,.16,.76),(28.18,28.76,.16,.76)]:
        box('Dépendance · façade',None,54.67,55.08,a,b,lo-.01,hi)
    for y0 in (24,29.74):
        box('Dépendance · retour','Pierre',49.2,54.72,y0,y0+.26,-1.2,1.05)
    box('Dépendance · fond','Pierre',48.94,49.2,24,30,-1.2,1.05)
    for j in range(10):
        y0=23.76+j*.65
        profil('Dépendance · toit','Tole',[(48.72,1.49),(55.22,1.05),(55.22,1.12),(48.72,1.56)],y0,y0+.649)
    # Les flancs inclinés de la trémie restent visibles sous la caisse.
    for a in (39.482,42.698):
        for lo,hi in [(24.48,29.21),(29.21,24.48)]:
            yz('Trémie · diagonale','Rouille',[(lo,-1.16),(hi,3.55),(hi,3.64),(lo,-1.07)],
               a+(.03 if lo>hi else 0),a+(.03 if lo>hi else 0)+.026)
    # Rives observées en 02 et 14.
    box('Auvent · rive basse','Bois',46.58911,46.84,-10.22,-.92,3.966,4.07)
    for j in range(44):
        u=-10.2+j*.21
        box('Auvent · bout de panne','Bois',46.564,46.83,u,u+.065,3.895,3.966)
    for j in range(23):
        x=-13.92+j*.716
        yz('Corps haut · avant-toit','Tole',[(-.517,18.735367),(-.095,18.437),(-.095,18.537),(-.517,18.835367)],x,x+.715)
    # Recouvrement des feuilles de tôle des deux grands pans sud.
    for a,b,lo,hi,n in [(22.247,33.88,6.752301,10.112298,14),(33.881,42.154,3.155297,6.816916,10)]:
        for i in range(n):
            x=a+(b-a)*i/n
            X=a+(b-a)*(i+1)/n-.002
            for j in range(4):
                if a>30 and x<41.39 and X>39.92 and j<3:
                    continue
                y1=-14.277133+9.064262*j/4
                y2=y1+9.064262/4-.002
                z1=lo+(hi-lo)*j/4+.000005
                z2=z1+(hi-lo)*(y2-y1)/9.064262
                if i==10 and j==1 and a<30:
                    box('Grand pignon · versant 1',None,x,X,y1,y2,6.6,10.2)
                    continue
                yz('Ateliers · tôle sud','Tole',[(y1,z1),(y2,z2),(y2,z2+.009),(y1,z1+.021)],x,X)
    # Garde-corps de plateforme, interrompu à l'entrée.
    for a,b in [(29.87,33.67),(34.16,38.04)]:
        for j in range(4):
            x=a+(b-a)*j/3
            box('Plateforme · fer vertical','Rouille',x,x+.048,-14.96,-14.91,2.71230,3.61)
        for z in [3.15,3.55]:
            box('Plateforme · lisse','Fer',a,b+.048,-15,-14.96,z,z+.045)
    # Chevronnage de la joue du petit pignon, visible depuis la cour.
    for x in (40.165,41.064):
        yz('Petit pignon · limon','Bois',[(-14.21,2.713),(-11.15,4.17),(-11.15,4.34),(-14.21,2.883)],x,x+.084)
    for j in range(9):
        y=-14.18+.33*j
        z=2.90+.157*j
        box('Petit pignon · marche','Bois',40.249,41.064,y,y+.32,z,z+.046)
    # Les vues opposées 12 et 13 donnent une rive moins fuyante que
    # l'ancienne pointe de 46 cm. Conserver les 2,50 m de la trémie.
    for j in range(18):
        def span(w):
            left=-3.79239 if w<=2.5 else -1.60-(3.43-w)*2.19239/.93
            right=2.55718 if w<=2.04 else -1.60+(3.43-w)*4.15718/1.39
            return left,right
        a=j*3.43/18+.003
        b=(j+1)*3.43/18-.003
        aa,ab=span(a)
        ba,bb=span(b)
        poly=[(aa,-5.157-a),(ba,-5.157-b),(bb,-5.157-b),(ab,-5.157-a)]
        if a<2.5<b:poly.insert(1,(-3.79239,-7.657))
        if a<2.04<b:poly.insert(-1,(2.55718,-7.197))
        add(f'H • lame longitudinale {j+1:02d}','Remplacer',f'extrude2d({poly},15.38537,15.48537)')
    # Les deux solives portent le prolongement.
    for x in [.62,2.24]:
        y=-8.587+(x+1.60)*2.97/4.15718
        box('Platelage · console','Bois',x,x+.11,y-1.42*(x+1.6)/4.15718,y,15.17,15.38537)
    # Planches sous la rive basse vue du platelage.
    for j in range(15):
        x=-.09+.16*j
        box('Platelage · retombée','Bardage',x,x+.152,-5.185,-5.157,16.78,17.03536)
    # Moellons des parements visibles en 10, 11 et 14 à 19.
    # Les reliefs et les hauteurs d'assise sont interprétés.
    import random
    rng=random.Random(631)
    def moellons(a,b,h,t,nu,side,nom):
        z=h
        while z<t-.05:
            top=min(t,z+rng.uniform(.134,.236))
            if t-top<.085:top=t
            x=a
            while x<b-.05:
                end=min(b,x+rng.uniform(.28,.65))
                if b-end<.14:end=b
                u=x+.005
                w=end-.005
                q=rng.uniform(.012,.036)
                d=rng.uniform(.015,.038)
                pts=[(u,z+.022),(u+q,z+.005),(w-q,z+.005),(w,z+.028),
                     (w,top-.026),(w-q,top-.004),(u+q,top-.004),(u,top-.021)]
                if side=='est':
                    yz(nom,'Schiste',pts,nu,nu+d)
                else:
                    profil(nom,'Schiste',pts,min(nu,nu+side*d),max(nu,nu+side*d))
                x=end
            z=top
    for a,b in [(-20.09,-19.11),(-18.46,-17.42),(-16.77,-15.75),(-15.09,-14.10)]:
        moellons(a,b,4.50 if -19<a<-16 else 2.85,7.93,22.12585,'est','Belvédère · schiste')
    for a,b in [(-4.87,-3.80),(-2.36,-1.69)]:
        moellons(a,b,14.36,16.9,-.517,1,'Seuil · jambage')
    moellons(-7.07,-3.82,16.46,17.4,-5.157,-1,'Trémie bois · schiste')
    moellons(-5.31,-3.82,15.53,16.46,-5.157,-1,'Trémie bois · schiste')
    moellons(2.61,8.05,12.58,13.50,-.032178,1,'Fosse · schiste')
    moellons(2.61,5.68,13.50,14.29,-.032178,1,'Fosse · schiste')
    moellons(6.3,8.05,13.50,14.29,-.032178,1,'Fosse · schiste')
    moellons(4.44,8.05,14.29,15.47,-.032178,1,'Fosse · schiste')
    moellons(8.15,13.28,10.05,12.35,-.032178,1,'Broyeur · schiste')
    return noms

def construire(scene):
    collection=bpy.data.collections.new('05 • Restitutions photographiques')
    scene.collection.children.link(collection)
    mats={}
    for name,color in palette.items():
        m=bpy.data.materials.new('Site • '+name)
        m.diffuse_color=(*color,1)
        mats[name]=m
    def piece(n,mat,v,f):
        m=bpy.data.meshes.new(n)
        m.from_pydata(v,[],f)
        if mat in ('Tole','Bardage','Brique','Schiste'):
            k=(len(collection.objects)*13+len(collection.objects)**2*7)%11
            key=f'{mat}-{k}'
            if key not in mats:
                mats[key]=mats[mat].copy()
                mats[key].diffuse_color=(*(c*(.65+.07*k) for c in palette[mat]),1)
            mat=key
        m.materials.append(mats[mat])
        m.update()
        o=bpy.data.objects.new(n,m)
        collection.objects.link(o)
        return o

    def volume(o):
        return Manifold(Mesh64(np.array([v.co[:] for v in o.data.vertices],float),
                               np.array([t.vertices[:] for t in o.data.loop_triangles],np.uint64)))

    def reprise(o,a):
        assert a.volume()>0 and o.matrix_world.is_identity,o.name
        old=o.data
        m=bpy.data.meshes.new(o.name+' · reprises')
        data=a.simplify(.000002).to_mesh64()
        m.from_pydata(data.vert_properties.tolist(),[],data.tri_verts.tolist())
        m.update()
        for mat in old.materials:m.materials.append(mat)
        if len(old.materials)>1:
            tree=BVHTree.FromPolygons([v.co for v in old.vertices],[f.vertices[:] for f in old.polygons])
            for f in m.polygons:f.material_index=old.polygons[tree.find_nearest(f.center)[2]].material_index
        o.data=m

    specs=dessins()
    path=ROOT/'modele/details-photos.forma'
    path.write_text(''.join(f'p{i:03d} = {expr}\n' for i,(_,_,expr) in enumerate(specs)))
    cuts={}
    pierres={}
    with tempfile.TemporaryDirectory() as tmp:
        obj=Path(tmp)/'pieces.obj'
        log=subprocess.check_output(['sculta','eval','--unit','m','--scene','--strict',path,'--out',obj],text=True)
        assert log.count('WT=ok')==len(specs)
        offset=0
        for block in obj.read_text().split('\no ')[1:]:
            label,*lines=block.splitlines()
            v=[tuple(map(float,l.split()[1:])) for l in lines if l.startswith('v ')]
            f=[[int(i)-1-offset for i in l.split()[1:]] for l in lines if l.startswith('f ')]
            offset+=len(v)
            n,mat,_=specs[int(label[1:])]
            if mat=='Remplacer':
                ob=scene.objects[n]
                m=bpy.data.meshes.new(n)
                m.from_pydata(v,[],f)
                m.materials.append(ob.data.materials[0])
                m.update()
                ob.data=m
            elif mat=='Schiste':
                g,h=pierres.setdefault((n,int(label[1:])%9),([],[]))
                h.extend([[j+len(g) for j in indices] for indices in f])
                g.extend(v)
            elif mat:
                piece(n,mat,v,f)
            else:
                cutter=piece('Outil','Fer',v,f)
                cuts.setdefault(n,[]).append(volume(cutter))
                bpy.data.objects.remove(cutter,do_unlink=True)
    for (name,k),(verts,faces) in pierres.items():
        piece(name,'Schiste',verts,faces)
    bpy.context.view_layer.update()
    for ob in scene.objects:
        if ob.name.startswith('H • rive aval •'):
            assert ob.matrix_world.is_identity
            for v in ob.data.vertices:
                v.co.y-=(v.co.x+1.57)*1.58/4.15718
            ob.data.update()
        if ob.name.startswith('H • bande transversale'):
            x=min(v.co.x for v in ob.data.vertices)
            if x> -1.6:
                for v in ob.data.vertices:
                    if v.co.y<-5.25:
                        v.co.y-=(x+1.60)*1.58/4.15718
                ob.data.update()
    for n,tools in cuts.items():
        ob=scene.objects[n]
        a=volume(ob)
        for t in tools:a=a-t
        reprise(ob,a)
    # Prolongements interprétés hors du contour initial, séparés du relevé.
    # Chaque ligne de départ reprend exactement la tranche du terrain existant.
    def terrain(n,mat,rows):
        vertices=[p for row in rows for p in row]
        cols=len(rows[0])
        triangles=[]
        for j in range(len(rows)-1):
            for i in range(cols-1):
                k=j*cols+i
                triangles.extend([(k,k+1,k+cols),(k+1,k+cols+1,k+cols)])
        edges=set()
        for t in triangles:
            for a,b in zip(t,t[1:]+t[:1]):
                if (b,a) in edges:edges.remove((b,a))
                else:edges.add((a,b))
        count=len(vertices)
        faces=triangles+[tuple(i+count for i in reversed(t)) for t in triangles]
        faces.extend((b,a,a+count,b+count) for a,b in sorted(edges))
        vertices+=[(x,y,-2.5) for x,y,z in vertices]
        piece(n,mat,vertices,faces)
    v=scene.objects[SITE].data.vertices
    bord=sorted((p.co.x,18,p.co.z) for p in v if p.co.y==18 and p.co.z>-1.49 and p.co.x>=19)
    terrain('Versant nord · prolongement estimé','Talus',[bord]+[
        [(x,y,z) for x,_,_ in bord] for y,z in [(23,-1.2),(30,-1.2),(36,1.3),(46,2)]])
    bord=sorted((60,p.co.y,p.co.z) for p in v if p.co.x==60 and p.co.z>-1.49)
    bord.extend([(60,23,-1.2),(60,30,-1.2),(60,36,1.3),(60,46,2)])
    terrain('Parvis · prolongement estimé','Chemin',[[(60,y,z),(78,y,z-.3)] for _,y,z in bord])
    bpy.context.view_layer.update()
    from assemblages import audit,controle
    parts=solides()
    br=audit(parts)
    # Tailler le parement contre les volumes existants, y compris le terrain.
    for a,b,v in br['bati']+br['terrain']:
        if not a.startswith(('Seuil · jambage', 'Trémie bois · schiste','Belvédère · schiste')):
            a,b=b,a
        assert a.startswith(('Seuil · jambage', 'Trémie bois · schiste','Belvédère · schiste')), (a,b)
        parts[a]=parts[a]-parts[b]
        reprise(scene.objects[a],parts[a])
    bpy.context.view_layer.update()
    br=audit(solides())
    assert not br['bati'] and not br['terrain'],str(br)[:900]
    assert not controle(True)
    return collection
