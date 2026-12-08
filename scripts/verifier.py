"""Contrôle du rendu Blender sur la photo intégrée et recherche de recouvrement."""
from pathlib import Path
import json
import cv2
import fitz
import numpy as np

root=Path(__file__).resolve().parents[1]
out=root/'rendus'
doc=fitz.open(root/'sources/Bocard.pdf')
def photo(page,width):
    xref=doc[page-1].get_images()[0][0]
    raw=np.frombuffer(doc.extract_image(xref)['image'],dtype=np.uint8)
    im=cv2.imdecode(raw,cv2.IMREAD_COLOR)
    return cv2.resize(im,(width,round(width*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)

im=photo(9,1008)
rgba=cv2.imread(str(out/'perspective-p9.png'),cv2.IMREAD_UNCHANGED)
clean=cv2.medianBlur(cv2.cvtColor(rgba[:,:,:3],cv2.COLOR_BGR2GRAY),5)
edges=cv2.Canny(clean,35,75) | cv2.Canny(rgba[:,:,3],80,120)
overlay=im.copy()
overlay[edges>0]=(0,223,255)
cv2.imwrite(str(out/'superposition-p9.jpg'),overlay,[cv2.IMWRITE_JPEG_QUALITY,94])

# Mesurer si les autres vues contiennent suffisamment du pignon connu
# pour transférer le calage. Le masque exclut terrain et végétation.
cv2.setNumThreads(2)
cv2.setRNGSeed(23)
sift=cv2.SIFT_create(nfeatures=3200)
mask=np.zeros(im.shape[:2],np.uint8)
s=json.loads((root/'modele/releve.json').read_text())
obs=s['estimees']['controles_p9']
def xy(point):
    return ((np.array(point)*[1425/1155,740/600]+[575,720])*1008/2600).astype(np.int32)
poly=np.array([xy(obs[k]) for k in ['egout_gauche','sommet','egout_droit','sol_droit','sol_centre','sol_gauche']])
cv2.fillPoly(mask,[poly],255)
points, desc=sift.detectAndCompute(im,mask)
bf=cv2.BFMatcher()
summary=[]
for i in [2,3,4,5,6,7,8,10]:
    target=photo(i,1008)
    kp,des=sift.detectAndCompute(target,None)
    forward=bf.knnMatch(desc,des,k=2)
    reverse=bf.knnMatch(des,desc,k=2)
    back={(a.trainIdx,a.queryIdx) for a,b in reverse if a.distance<.75*b.distance}
    pairs=[a for a,b in forward if a.distance<.75*b.distance and (a.queryIdx,a.trainIdx) in back]
    inliers=0
    coverage=0
    if len(pairs)>=4:
        src=np.float32([points[m.queryIdx].pt for m in pairs])
        dst=np.float32([kp[m.trainIdx].pt for m in pairs])
        hom,valid=cv2.findHomography(src,dst,cv2.RANSAC,3)
        if hom is not None:
            good=src[valid.ravel()>0]
            inliers=len(good)
            coverage=cv2.contourArea(cv2.convexHull(good))/cv2.contourArea(poly)
    summary.append(dict(page=i,appariements=len(pairs),coherents=inliers,part_pignon=coverage))
(root/'modele/recouvrement.json').write_text(json.dumps(summary,indent=2)+'\n')
print(summary)

# Superposition dans les coordonnées de la feuille A2, échelle distincte
# pour chaque vue. La verticale de la façade vient du titre au 1/100.
solution=json.loads((root/'modele/ajustement.json').read_text())
a2=json.loads((root/'modele/laverie.json').read_text())
points=a2['reperes_graphiques']
with fitz.open(root/a2['source']) as pdf:
    page=pdf[0]
    ratio=a2['largeur_reference_px']/page.rect.width
    pix=page.get_pixmap(matrix=fitz.Matrix(ratio,ratio),alpha=False)
    sheet=cv2.cvtColor(np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3),cv2.COLOR_RGB2BGR)

def compare_sheet(name,render_name,crop,projection):
    l,t,r,b=crop
    u,v=np.meshgrid(np.arange(l,r,dtype=float),np.arange(t,b,dtype=float))
    render=cv2.imread(str(out/render_name),cv2.IMREAD_UNCHANGED)
    h,w=render.shape[:2]
    xp,yp=projection(u,v,w,h)
    sample=cv2.remap(render,xp.astype('float32'),yp.astype('float32'),cv2.INTER_LINEAR)
    gray=cv2.medianBlur(cv2.cvtColor(sample[:,:,:3],cv2.COLOR_BGR2GRAY),3)
    outlines=cv2.Canny(sample[:,:,3],80,120)|cv2.Canny(gray,40,85)
    # Renforcement du dessin imprimé très clair avant ajout du contour vert.
    background=np.clip(255.-(255.-sheet[t:b,l:r])*2.4,0,255).astype('uint8')
    background[outlines>0]=(74,119,0)
    cv2.imwrite(str(out/name),background)

left,right=points['facade_halle']['pieds_murs_u']
elevation_m=solution['laverie']['echelle_z']
def project_east(u,v,w,h):
    y=(u-left)*s['mesurees']['largeur_pignon']/(right-left)
    z=(points['facade_halle']['sol_seuil_v']-v)*elevation_m
    return w/2+(y+3.8)*w/38, h/2-(z-10.5)*w/38
compare_sheet('controle-est-a2.png','est.png',(45,1110,1140,1776),project_east)

x0,v0,xe,ve=points['plan_halle']
xf=np.interp(s['estimees']['halle'][2],solution['plan_x'],solution['metres_x'])
def project_plan(u,v,w,h):
    x=xf+(u-xe)*s['mesurees']['longueur_halle']/(xe-x0)
    y=(ve-v)*s['mesurees']['largeur_pignon']/(ve-v0)
    return w/2+(x-18)*w/83,h/2-(y+4)*w/83
compare_sheet('controle-plan-a2.png','dessus.png',(85,132,1203,675),project_plan)
