"""Générer les deux paliers en mètres avec Sculta, depuis la racine du dépôt."""
from math import exp, sin, cos
from pathlib import Path
import subprocess

L,H=8.076923,13.98306
A,B=.780775,.27264
end=9.56871

def bump(t):
    return exp(-t*t)

REVEAL=.50
CAP=.13

def rise(y):
    return (.115*bump((y-1.3)/1.36)+.075*bump((y-5.8)/1.42)
            +.034*bump((y-8.1)/.83))*min(1,max(0,(end-y)*2))

def low(x,y):
    return L+rise(y)*bump((x-A)/1.28)

def ramp(y):
    # La pente part du bord de la façade.
    return .018*(y+.065)

def high(x,y):
    # Rampe de 10 % après le palier, départ arrondi sur 2 m.
    t=max(0,-x-4.38)
    return H+.10*(t*t/4 if t<2 else t-1)+ramp(y)*max(0,1-((B-x)/2.5)**2)**2

def mask(x,y,upper):
    d=B-x if upper else x-A
    patches=.47+.27*cos(2.18*y+.68)+.17*sin(4.5*y+3*d)+.13*sin(9*y-6*d)
    if upper: patches*=.74*min(1,max(0,(y-.35)*2))
    else: patches+=.63*bump((y-.91)/1.12)+.31*bump((y-6)/.83)
    return min(1,max(0,patches)*bump(d/(.74+.28*cos(y*1.17))))

if __name__=='__main__':
    for name,xs,y0,fn in [
        ('bas',[A+i*.1 for i in range(46)]+[13.31,13.39218],-.03,low),
        ('haut',sorted([-13.92515,-11.25,-4.38,-6.38]+[-13.9+i*.1 for i in range(142)]+[B]),-.065,high)]:
        rows=[]
        for j in range(81):
            y=y0+(end-y0)*j/80
            pts=[(round(x,6),round(-fn(x,y),6) if x<13.39 else -6.91) for x in xs]
            pts.extend([(xs[-1],2.8),(xs[0],2.8)])
            rows.append((round(y,6),pts))
        path=Path('/tmp')/('palier-'+name)
        # Le loft rééchantillonne le contour. Garder les arêtes de coupe exactes.
        n=len(pts)
        with path.with_suffix('.obj').open('w') as f:
            for y,row in rows:
                for x,z in row:
                    print('v',x,y,-z,file=f)
            for j in range(len(rows)-1):
                for i in range(n):
                    a,b=j*n+i+1,j*n+(i+1)%n+1
                    print('f',a,b,b+n,a+n,file=f)
            print('f',*range(n,0,-1),file=f)
            print('f',*range(80*n+1,81*n+1),file=f)
        with path.with_suffix('.json').open('w') as out:
            subprocess.run(['sculta','inspect','--unit','m','--json',str(path)+'.obj'],stdout=out,check=True)
    subprocess.run(['sculta','eval','--unit','m','--scene','--out','/tmp/supports.obj','modele/supports-nord.forma'],check=True)
    # Les deux rangs visibles depuis le haut restent distincts du noyau.
    import random
    rng=random.Random(125)
    blocks=[]
    for row in range(2):
        y=-.065
        while y<9.5187:
            stop=min(9.51871,y+rng.uniform(.31,.64))
            if 9.51871-stop<.24: stop=9.51871
            depth=rng.uniform(.024,.043)
            z=H+.094+row*.182
            blocks.append(f'p{len(blocks)} = box({depth},{stop-y-.012},.171) | bevel(all,.008) | move({B-depth/2},{(y+stop)/2},{z})')
            y=stop
    Path('/tmp/rive.forma').write_text('\n'.join(blocks))
    subprocess.run(['sculta','eval','--unit','m','--scene','--out','/tmp/rive.obj','/tmp/rive.forma'],check=True)
