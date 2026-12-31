"""Intégrer la pente du versant sud et la cote de la terrasse dans les planches."""
import ast, fitz, subprocess
from pathlib import Path
src=Path('output/pdf/Bocard-elevations.pdf')
doc=fitz.open(stream=src.read_bytes(),filetype='pdf')
p=doc[1]
# Relire le tracé coté d'origine à chaque exécution pour éviter les décalages cumulés.
ref=fitz.open(stream=subprocess.check_output(['git','show','308f173:output/pdf/Bocard-elevations.pdf']),filetype='pdf')
s=ref[1].read_contents()
profile=Path('modele/belvedere-elevations.forma').read_text().splitlines()[1]
pts=ast.literal_eval(profile.split('extrude2d(')[1].split('],')[0]+']')[2:][::-1]
def path(nodes,offset):
    return ' '.join(f'{111.5358+5*x:.5f} {offset+5*z:.5f} l' for x,z in nodes).encode()
for start,end,offset in [(b'178.4967 194.45 l',b'223.3142 165.9115 l',154.5),
                        (b'178.4967 74.95 l',b'223.3142 46.4115 l',35)]:
    old=s[s.index(start):s.index(end)]
    assert s.count(old)==2
    s=s.replace(old,path(pts,offset)+b' ')
a=s.index(b'222.165 161.3911 l')
b=s.index(b'178.0358 191.1 l',a)
s=s[:a]+path(pts[::-1],150.7)+b' '+s[b:]
for z in ('165.1911','45.6911'):
    s=s.replace(f'n 197.5358 {z} m 222.165 {z} l'.encode(),b'n')
a=s.index(b'n 210.5358 165.19 m')
b=s.index(b'(+2,14 m) Tj T* ET',a)+len(b'(+2,14 m) Tj T* ET')
# La terrasse se lit derrière le talus, au même niveau que la base de la brique.
s=s[:a]+rb'''n 208.7 195.1911 m 201 180 l 197.8 180 l
S
Q
q
.443137 .266667 .152941 RG
.22 w
[1.1 .7] 0 d
n 199.29 195.1911 m 220.415 195.1911 l S
Q
.25 w
.443137 .266667 .152941 RG
1 1 1 rg
n 209.4 195.1911 m
209.4 195.578 209.087 195.8911 208.7 195.8911 c
208.313 195.8911 208 195.578 208 195.1911 c
208 194.804 208.313 194.4911 208.7 194.4911 c
209.087 194.4911 209.4 194.804 209.4 195.1911 c B*
.137255 .215686 .231373 rg
BT 1 0 0 1 173 180.5 Tm /F3+0 3.104444 Tf 3.725333 TL (Sol du belv\003d\004re) Tj T* ET
.443137 .266667 .152941 rg
BT 1 0 0 1 183.7 176.15 Tm /F2+0 3.316111 Tf 3.979333 TL (+8,14 m) Tj T* ET''' +s[b:]
s=s.replace(b'205.8336 40.5 Tm',b'220.8 40.5 Tm').replace(b'(+2,14) Tj',b'(Pied +2,14) Tj')
idx=s.index(b'BT 1 0 0 1 220.8 40.5')
s=s[:idx]+b'q .552941 .282353 .14902 RG .25 w n 199.29 75.6911 m 220.415 75.6911 l S Q\nBT 1 0 0 1 205 78 Tm /F3+0 3.175 Tf 3.81 TL (+8,14) Tj T* ET\n'+s[idx:]
# Conserver le nom interne de l'image si la page a déjà été révisée.
xref=p.get_contents()[0]
doc.update_stream(xref,s)
p.set_contents(xref)
p.replace_image(p.get_image_info(xrefs=True)[0]['xref'],filename='/tmp/sud-bel.png')
doc.save(src,garbage=4,deflate=True)
doc=fitz.open(src)
p=doc[1]
r=fitz.Rect(p.get_image_info()[0]['bbox'])
pix=p.get_pixmap(matrix=fitz.Matrix(2160/r.width,720/r.height),clip=r)
assert (pix.width,pix.height)==(2160,720)
pix.save('rendus/sud.png')
