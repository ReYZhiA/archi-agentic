"""Variantes du relief d'après les 17 photos. Coordonnées locales en mètres."""
from math import hypot,atan2,degrees
from pathlib import Path
import tempfile
import bpy,bmesh
import numpy as np
from mathutils import Vector

x0,xm,x1=-3.79239,-1.60,2.55718
nu,z=-5.157,15.48537
w0,wm,w1=2.50,3.43,.46
def largeur(x):return float(np.interp(x,[x0,xm,x1],[w0,wm,w1]))
def interp(x,pts):return float(np.interp(x,*zip(*pts)))

def relief(base,x,y):
    # I : le seuil p. 27 remplace l'ancien pied de maçonnerie A2.
    if -10.08239<x<12 and y>=-.5258:
        h=interp(x,[(-10.08239,base),(-7.35,14.46),(-4.4,14.05),(-3.79239,13.963),
                    (-2.36959,13.963),(-1.66,13.99),(2.09,13.94),(x1,12.55),(3.4,11.98),(8.07318,8.10),(12,8.08)])
        if x<=2.09:
            upper=h+interp(y,[(-.5258,0),(1.05,.035),(5,.21),(6.5,.37)])
        else:
            upper=h+interp(y,[(0,0),(1.05,-.36),(5,-1.18),(6.5,-1.24)])
        fade=interp(x,[(-10.08239,0),(-7.35,1),(8.07318,1),(12,0)])*interp(y,[(6.5,1),(12.02,0)])
        return base+(upper-base)*fade
    # Long pan : bande au pied des baies, remontée amont, contrebas vers le bâtiment voisin.
    if x>=29 and y>=13:
        h=interp(x,[(29,0),(32.9617,.42),(36,.25),(39,.045),(44,0),(52.66085,0),(60,-.1)])
        bank=interp(x,[(29,0),(33,1.35),(37,1.04),(43,.43),(47,.10),(49,0),(60,0)])
        drop=interp(x,[(47,0),(49,.55),(51,1.05),(56,1.05),(58,0)])
        return h+bank*interp(y,[(13.65,0),(15,.12),(16.4,.74),(18,1)])-drop*interp(y,[(15.3,0),(15.72,1)])-.06*interp(y,[(15.72,0),(18,1)])
    # H : accès de plain-pied à l'amont seulement, puis rive libre.
    if -10.08239<x<=x1 and y<=-8.877:
        a=interp(x,[(-10.08239,0),(-7.43239,1),(xm,1),(-1.25,0),(x1,0)])
        b=interp(x,[(xm,0),(-1.25,.84),(0,1.44),(x1,2.12)])
        return base+interp(y,[(-25,0),(-14.13333,.47*a-.67*b),(-10,1.03*a-b),(-8.877,-b)])
    if 2.55718<x<11 and y<=-14.13333:
        return base-interp(x,[(x1,1.42),(8.07318,0)])*interp(y,[(-25,0),(-14.13333,1)])
    # B–C : pied de la plateforme, puis abaissement vers la dalle et le chemin.
    if 41.39245<x<52.66085 and y<=-10:
        h=interp(x,[(41.39245,2.0123),(42.15418,1.29),(43.4,1.14),(46.54,.84),(52.19,.66),(52.66085,.62)])
        return interp(y,[(-25,base),(-20.74,h-.14),(-17,h-.055),(-15.14667,h),(-14.27713,base),(-11.2,base),(-10,base)])
    if 22.35568<x<41.39245 and -25<y<-15.64667:
        return base+interp(y,[(-25,0),(-20.74,-.08),(-17,.035),(-15.64667,0)])
    return base

def classe(k,x,y):
    if -7.35<x<2.09 and -.5258<y<1.0474:return 1
    if 2.09<x<x1 and 0<y<6.5:return 2
    if 33<x<52.66 and 13<y<15:return min(k,1)
    if 41.39245<x<52.66 and -17<y<-10:return 1
    if -7.43239<x<xm and -10<y<-8.877:return 1
    return k

def fabriquer(sculta,collection,mat,land,materials):
    deck=collection('04   H   |   Platelage • vues opposées')
    walls=collection('05   I + L   |   Soutènements • dimensions supposées')
    for o in list(bpy.data.objects):
        if o.name.startswith(('Plateforme triangulaire p. 26','Terrain sud · raccord','Terrain sud · assise','Trémie sud · retour sur bois','Trémie sud · rive du terrain')):
            bpy.data.objects.remove(o,do_unlink=True)
    steel=mat('Fer patiné • plats et brides',(.155,.077,.046))
    rail=mat('Tubes • acier oxydé',(.235,.165,.124))
    nail=mat('Têtes de fixation',(.32,.23,.14))
    wood=[mat('Bois grisé %02d'%i,(.28*t,.249*t,.213*t)) for i,t in enumerate([.81,.94,1.08,.72,1,.9])]
    for m in wood:
        m.use_nodes=True;nt=m.node_tree
        src=nt.nodes.new('ShaderNodeTexCoord');mapping=nt.nodes.new('ShaderNodeVectorMath')
        mapping.operation='MULTIPLY';mapping.inputs[1].default_value=(1.8,58,18)
        grain=nt.nodes.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=1.1
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        for el,f in zip(ramp.color_ramp.elements,[.28,1.55]):
            el.color=tuple(v*f for v in m.diffuse_color[:3])+(1,)
        for u,v in [(src.outputs['Object'],mapping.inputs[0]),(mapping.outputs[0],grain.inputs[0]),(grain.outputs[0],ramp.inputs[0]),(ramp.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])]:nt.links.new(u,v)
    stones=[mat('Schiste • hypothèse %s'%i,(.28*t,.245*t,.207*t)) for i,t in enumerate([1,.81,1.15,.63])]
    commands=[];meta={}
    def part(title,expr,m,group=deck):
        key='piece%04d'%len(commands);commands.append(key+' = '+expr);meta[key]=(title,m,group)
    def prism(title,pts,low,high,m,group=deck):
        xy=','.join('(%.7f,%.7f)'%(a,b) for a,b in pts)
        part(title,f'extrude2d([{xy}],{low:.7f},{high:.7f})',m,group)
    def rect(title,a,b,c,d,lo,hi,m,group=deck):
        prism(title,[(a,c),(b,c),(b,d),(a,d)],lo,hi,m,group)
    def rod(title,p,q,r,m):
        u=(Vector(q)-Vector(p));center=(Vector(p)+Vector(q))/2
        ang=degrees(atan2(u.y,u.x));tilt=degrees(atan2(hypot(u.x,u.y),u.z))
        part(title,'cyl(%.6f,%.6f,segs=12) | rot(0,%.6f,0) | rot(0,0,%.6f) | move(%.7f,%.7f,%.7f)'%(r,u.length,tilt,ang,*center),m)
    # Largeur relevée à la trémie, coude estimé par lecture des vues opposées.
    def span(w):
        return (x0 if w<=w0 else xm-(wm-w)*(xm-x0)/(wm-w0),
                x1 if w<=w1 else xm+(wm-w)*(x1-xm)/(wm-w1))
    for j in range(18):
        a=j*wm/18+.003;b=(j+1)*wm/18-.003
        aa,ab=span(a);ba,bb=span(b)
        poly=[(aa,nu-a),(ba,nu-b),(bb,nu-b),(ab,nu-a)]
        if a<w0<b:poly.insert(1,(x0,nu-w0))
        if a<w1<b:poly.insert(-1,(x1,nu-w1))
        prism('H • lame longitudinale %02d'%(j+1),poly,z-.1,z,wood[(j*7+j//4)%6])
    # Appui local conservant la trémie de l'escalier. Le sous-sol caché reste conventionnel.
    prism('H • appui maçonné supposé',[(x0,nu-w0),(xm,nu-wm),(x1,nu-w1),(x1,nu),(-2.18959,nu),(-2.18959,-6.697),(x0,-6.697)],12.90306,z-.1,stones[1])
    prism('H • sentier au bord du bois',[(-7.43239,-8.877),(xm,-8.877),(xm,nu-wm),(x0,nu-w0),(x0,-6.777),(-7.43239,-6.777)],12.90306,z,materials[1],land)
    # Le talus quitte la rive en aval. Volume par sections verticales en X.
    for i,(l,r,hl,hr) in enumerate([(xm,-1.25,0,.84),(-1.25,0,.84,1.44),(0,x1,1.44,2.12)]):
        # Sections dans le plan YZ, puis permutation XYZ par rotations.
        rings=[]
        for x,h in [(l,hl),(r,hr)]:
            y=nu-largeur(x)
            rings.append('(%.6f,[(-8.877,12.90306),(%.6f,12.90306),(%.6f,%.6f),(-8.877,%.6f)])'%(x,y,y,z-max(.10,h),z-h))
        part('H • talus sous rive %d'%i,'loft(['+','.join(rings)+']) | rot(90,0,0) | rot(0,0,90)',materials[2],land)
    for i,x in enumerate([-3.49,-2.62,-1.86,-1.12,-.12,.84,1.74]):
        w=largeur(x)-.13
        rect('H • bande transversale %d'%(i+1),x-.024,x+.024,nu-w,nu-.065,z,z+.009,steel)
        for j in range(0,18,2):
            d=(j+.5)*wm/18
            if d<w-.012: rod('H • boulon',(x,nu-d,z+.009),(x,nu-d,z+.019),.014,nail)
    def fence(name,p,q,n):
        for j in range(n+1):
            a,b=(Vector(p).lerp(Vector(q),j/n))
            rod(name+' • potelet',(a,b,z),(a,b,z+1.025),.022,rail)
        for i,h in enumerate([.345,.68,1.015]):
            rod(name+' • lisse %d'%(i+1),(*p,z+h),(*q,z+h),.018,rail)
    fence('H • retour trémie',(x0+.067,nu-.11),(x0+.067,nu-w0+.08),2)
    fence('H • escalier',(-7.29239,-6.657),(x0+.067,-6.657),2)
    fence('H • rive aval',(xm+.03,nu-wm+.15),(x1-.08,nu-w1+.071),3)
    # Deux parements interprétés. Leurs cotes restent à relever.
    for zone,start,end,step,top,base,inner,outer in [
        ('I',0,6.5,.27,14.19,10.95,2.09,x1),('L',49,56,.18,.04,-1.16,15.30,15.72)]:
        n=round((top-base)/step)
        for layer in range(n):
            lo=base+(top-base)*layer/n;hi=base+(top-base)*(layer+1)/n
            cuts=[start]+[start+.5*(layer%2)+i*1.07 for i in range(0,8) if start+.1<start+.5*(layer%2)+i*1.07<end-.1]+[end]
            for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
                deep=outer+.012+((j*7+layer*11)%5)*.009
                coords=(inner,deep,a,b) if zone=='I' else (a,b,inner,deep)
                rect(zone+' • mur estimé %02d.%02d'%(layer,j),*coords,lo,hi,stones[(layer+3*j)%4],walls)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'details.forma';obj=path.with_suffix('.obj')
        path.write_text('\n'.join(commands))
        try:report=sculta('eval','--unit','m','--scene',path,'--out',obj)
        except Exception as e:
            print(e.stderr);raise
        assert 'WT=BAD' not in report
        print('Sculta :',len(commands),'pièces',report[:110])
        groups={};points=[]
        for line in obj.read_text().splitlines():
            if line.startswith('o '): faces=groups[line[2:]]=[]
            if line.startswith('v '): points.append(tuple(map(float,line.split()[1:])))
            if line.startswith('f '): faces.append([int(a)-1 for a in line.split()[1:]])
        assert groups.keys()==meta.keys()
        for key,faces in groups.items():
            name,m,col=meta[key];indices=sorted({i for f in faces for i in f})
            me=bpy.data.meshes.new(name)
            me.from_pydata([points[i] for i in indices],[],[[i-indices[0] for i in f] for f in faces])
            me.update();ob=bpy.data.objects.new(name,me);col.objects.link(ob);me.materials.append(m)
            ob['Source']='Photos H dans les deux sens et p. 26 • profil et détails estimés' if col!=walls else 'Mur visible sur photo • position, longueur, appareil et hauteur supposés'
            if col!=land:
                bev=ob.modifiers.new('Arêtes','BEVEL');bev.width=.009 if col==walls else .0025;bev.segments=2
