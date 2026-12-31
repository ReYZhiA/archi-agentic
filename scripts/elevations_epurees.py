import fitz
src=fitz.open('output/pdf/Bocard-elevations.pdf')
out=fitz.open()
mm=72/25.4
p=out.new_page(width=420*mm,height=297*mm)
ink=(.13,.22,.24)
def title(x,y,t,size,font='helv',right=False):
 face=fitz.Font(fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if font=='hebo' else '')+'.ttf')
 p.insert_font(fontname='D'+font,fontbuffer=face.buffer)
 if right:x-=face.text_length(t,fontsize=size)/mm
 p.insert_text((x*mm,y*mm),t,fontsize=size,fontname='D'+font,color=ink)
title(30,14,'LA LAVERIE    /    BOCARD',12,'hebo')
title(390,14,'1/200    ·    A3 à 100 %',11,'hebo',True)
p.draw_line((30*mm,19*mm),(390*mm,19*mm),width=.7,color=ink)
for i,y in enumerate((22,152)):
 page=src[i]
 s=page.read_contents()
 a=s.index(b'q\n360 0 0 120')
 b=s.index(b'\nq\n.137255 .215686 .231373 RG\n.22 w',s.index(b'(Halle)' if not i else b'(Auvent)'))
 content=s[a:b]
 start=content.index(b'.552941 .282353 .14902 rg')
 stop=content.index(b'.137255 .215686 .231373 rg\n.18 w',start)
 content=content[:start]+content[stop:]
 xref=page.get_contents()[0]
 src.update_stream(xref,b'q\n2.834646 0 0 2.834646 0 0 cm\n'+content+b'\nQ')
 page.set_contents(xref)
 p.show_pdf_page(fitz.Rect(30*mm,y*mm,390*mm,(y+120)*mm),src,i,clip=fitz.Rect(30*mm,30*mm,390*mm,150*mm))
title(30,284,'±0,00 m au seuil est de la halle',10)
title(390,284,'Terrain estimé',10,right=True)
out.set_metadata({'title':'Bocard — Élévations nord et sud au 1/200'})
out.subset_fonts()
out.save('output/pdf/Bocard-elevations-epurees.pdf',garbage=4,deflate=True)
