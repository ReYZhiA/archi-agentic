"""Reprise des rives avant fermeture du terrain. Toutes les valeurs sont en m."""
import numpy as np
def corriger(V,F,codes):
    # Ajouter les cassures réelles sur les arêtes, en partageant les
    # sommets des deux triangles. Ne pas élargir les ressauts du profil A2.
    def insert(axis,cut,station,h):
        j=1-axis
        shared={}
        for i in range(len(F)):
            t=F[i]
            for a,b,c in zip(t,t[1:]+t[:1],t[2:]+t[:2]):
                if max(abs(V[u][j]-station) for u in (a,b))>1.e-5:continue
                if (V[a][axis]-cut)*(V[b][axis]-cut)>=0:continue
                key=tuple(sorted((a,b)))
                if key not in shared:
                    shared[key]=len(V);V.append((cut,V[a][1],h) if not axis else (V[a][0],cut,h))
                k=shared[key];F[i]=[a,k,c];F.append([k,b,c]);codes.append(codes[i]);break
        assert len(shared)==1,(cut,station,shared)
    for i,(x,y,z) in enumerate(V):
        if abs(x+13.92515)<.0001 and -5.158<y<-.51:z=17.405
        if abs(y+14.13333)<.0001 and 2.55<x<10:
            z=np.interp(x,[2.55718,3.4,6,8.07318],[12.15,11.67,10.06,8.36])
        if abs(y+14.26667)<.0001 and 13.39<x<17:
            z=6.945 if x<13.4 else 6.43
        if abs(x-13.39218)<.0001 and -.033<=y<=1.048:
            z=6.945 if y>1 else 8.10
        if 13.3922<x<21.798 and abs(y-1.0474)<.0001:
            z=6.35 if x<21.74 else (4.87 if x<21.79 else 4.31)
        if abs(y-2.60644)<.0001 and 13.39<x<17.3:z=6.44
        # Dalle découverte au pied de l’auvent. Arrêt du sol sous sa face supérieure.
        if 46.539<x<52.20 and -10.02<y<-1.49:z=.855
        if abs(x-42.15418)<.0001 and abs(y+10)<.0001:z=.93
        if 42.16<x<46.55 and (abs(y+10)<.0001 or abs(y+1.18)<.0001):z=min(z,.92)
        if abs(x-42.15418)<.0001 and -1.181<y<-.99:z=.93
        if abs(x-52.66085)<.0001 and abs(y-6.5)<.0001:z=0
        # Assise de la plateforme A, discontinue dans la maquette précédente.
        if abs(y+14.27713)<.0001 and 29<x<33.89:z=max(z,2.21)
        V[i]=(x,y,float(z))
    insert(1,-10.045,42.15418,1.175)
    insert(0,13.43,1.0474,6.35)
    insert(0,21.733,1.0474,6.35)
    insert(0,13.43,-14.26667,6.36)
    insert(0,15.95,-14.26667,6.86)
    for x in (52.66085,53.31085):insert(1,6.415,x,0.)
    # La réservation va jusqu’à Y=-10.000 et -1.180, la dalle s’arrête en retrait.
    for i,(x,y,z) in enumerate(V):
        if 42.1541<=x<=46.541:
            if abs(y+10)<1e-5:y=-9.994
            if abs(y+1.18)<1e-5:y=-1.184
        V[i]=(x,y,z)

def appuis(src,sc,path):
    import bpy,tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as tmp:
        obj=Path(tmp)/'est.obj'
        assert 'WT=ok' in sc('eval','--unit','m','--scene',path,'--out',obj)
        lines=obj.read_text().splitlines()
    v=[tuple(map(float,l.split()[1:])) for l in lines if l.startswith('v ')]
    f=[[int(i.split('/')[0])-1 for i in l.split()[1:]] for l in lines if l.startswith('f ')]
    m=bpy.data.meshes.new('Assise du retour est');m.from_pydata(v,[],f);m.update()
    pied=bpy.data.objects.new('Est • assise supposée du retour',m)
    mur=src.objects['Pignon bas intermédiaire']
    m.materials.append(mur.data.materials[0]);mur.users_collection[0].objects.link(pied)
    # Poursuivre la maçonnerie d’assise sur les derniers 65 mm du décrochement.
    base=src.objects['FG • raccord sous atelier estimé']
    for p in base.data.vertices:
        if p.co.x>13.32:p.co.x=13.39218
    base.data.update()
