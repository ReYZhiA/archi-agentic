"""Actualiser la planche A3 à partir du PDF de référence de work."""
import fitz
import subprocess
from terrain_mur_nord import high,end,H,REVEAL

doc=fitz.open(stream=subprocess.check_output(['git','show','308f173:output/pdf/Bocard-elevations.pdf']),filetype='pdf')
for index,file in [(0,'/tmp/north.png'),(2,'rendus/mur-nord-oblique.png')]:
    p=doc[index]
    stream=p.get_contents()[0]
    content=doc.xref_stream(stream)
    if index==0:
        # Projection du bord de coupe nord, hors végétation. Cotes en mm sur A3.
        for base,old in [(224.415,b'378.09 240.1 l 364.7142 229.3 l 343.4642 226.15 l 330.3642 224.415 l 318.5142 224.415 l 307.101 224.415 l'),
                         (104.915,b'378.09 120.6 l 364.7142 109.8 l 343.4642 106.65 l 330.3642 104.915 l 318.5142 104.915 l 307.101 104.915 l')]:
            old=(b'390.0142 244.1 m ' if base>200 else b'390.0142 124.6 m ')+old
            assert old in content
            pts=[-13.92515]+[-13.9+.1*i for i in range(142)]+[.27264]
            new=' '.join(f'{308.4642-5*x:.4f} {base+5*(high(x,end)-13.98306):.4f} l' for x in pts)
            content=content.replace(old,f'390.0142 {base+5*(high(-16.31,end)-H):.4f} m '.encode()+new.encode())
        # Le bord inférieur du masque de hachures suit le nouveau profil.
        old_mask=b'307.101 220.615 l 318.5142 220.615 l 330.3642 220.615 l 343.4642 222.35 l 364.7142 225.5 l 378.09 236.3 l 390.0142 240.3 l'
        assert old_mask in content
        new_mask=' '.join(f'{308.4642-5*x:.4f} {220.615+5*(high(x,end)-H):.4f} l' for x in reversed([-16.31]+pts))
        content=content.replace(old_mask,new_mask.encode())
        top=104.915+5*(high(.27264,end)-H+REVEAL)
        content=content.replace(b'304.56 104.915 l\n307.101 104.915 l',f'304.56 {top:.4f} l\n307.101 {top:.4f} l'.encode())
        content=content.replace(b'304.56 103.505 m',b'304.56 106.465 m 307.101 106.465 l 304.56 104.985 m 307.101 104.985 l 304.56 103.505 m')
        content=content.replace(b'La vue oblique et les deux photos figurent en page 3',b'La murette surplombe le sol haut de 0,50 m. Voir page 3')
    else:
        content=content.replace(rb'Parement et couronnement sch\005matiques',rb'Talus, supports et v\005g\005tation estim\005s sur photos')
        lines=content.splitlines()
        for i,line in enumerate(lines):
            if b'(Le niveau bas reprend' in line:
                lines[i]=line.split(b'(Le niveau bas')[0]+rb'(Le couronnement se trouve 0,50 m au-dessus du sol haut. Au droit de la fa\005ade, il atteint environ +14,48 m.) Tj T* ET'
            if rb'(le d\001nivel' in line:
                lines[i]=line.split(b'(le d')[0]+rb'(Le profil suit une pente douce estim\001e sur photo. Le seuil et le plancher du broyeur restent inchang\001s.) Tj T* ET'
        content=b'\n'.join(lines)+b'\n'
    doc.update_stream(stream,content)
    p.replace_image(p.get_image_info(xrefs=True)[0]['xref'],filename=file)
doc.save('output/pdf/Bocard-elevations.pdf',garbage=4,deflate=True)
doc=fitz.open('output/pdf/Bocard-elevations.pdf')
p=doc[0]
r=fitz.Rect(p.get_image_info()[0]['bbox'])
p.get_pixmap(matrix=fitz.Matrix(2160/r.width,720/r.height),clip=r).save('/tmp/crop.png')
pix=fitz.Pixmap('/tmp/crop.png')
print(pix.width,pix.height)
pix.set_origin(0,0)
target=fitz.Pixmap(fitz.csRGB,fitz.IRect(0,0,2160,720),False)
target.copy(pix,target.irect)
target.save('rendus/nord.png')
