"""Contrôle du rendu Blender sur la photo intégrée et recherche de recouvrement."""
from pathlib import Path
import json
import cv2
import fitz
import numpy as np
from mur_p5 import diagnostiquer_implantation

root=Path(__file__).resolve().parents[1]
out=root/'rendus'
doc=fitz.open(root/'sources/Bocard.pdf')
def photo(page,width):
    xref=doc[page-1].get_images()[0][0]
    raw=np.frombuffer(doc.extract_image(xref)['image'],dtype=np.uint8)
    im=cv2.imdecode(raw,cv2.IMREAD_COLOR)
    return cv2.resize(im,(width,round(width*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_AREA)

def contours_rendu(rendu):
    propre=cv2.medianBlur(cv2.cvtColor(rendu[:,:,:3],cv2.COLOR_BGR2GRAY),5)
    return cv2.Canny(propre,35,75) | cv2.Canny(rendu[:,:,3],80,120)

im=photo(9,1008)
rgba=cv2.imread(str(out/'perspective-p9.png'),cv2.IMREAD_UNCHANGED)
edges=contours_rendu(rgba)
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

if 'camera_p10' in solution:
    c=solution['camera_p10']
    comparaison=photo(10,c['resolution'][0])
    rendu=cv2.imread(str(out/'perspective-p10.png'),cv2.IMREAD_UNCHANGED)
    comparaison[contours_rendu(rendu)>0]=(205,227,35)
    # Les deux extrémités de rive étaient réservées au contrôle de la géométrie.
    for nom in ('rive_basse_amont','rive_basse_aval'):
        rive=c['points'][nom]
        vu=tuple(np.rint(rive['observe']).astype(int))
        final=tuple(np.rint(rive['projete']).astype(int))
        cv2.circle(comparaison,vu,6,(255,255,255),2,cv2.LINE_AA)
        if 'projete_avant' in rive:
            avant=tuple(np.rint(rive['projete_avant']).astype(int))
            cv2.drawMarker(comparaison,avant,(45,153,255),cv2.MARKER_TILTED_CROSS,12,2,cv2.LINE_AA)
        cv2.drawMarker(comparaison,final,(205,227,35),cv2.MARKER_CROSS,10,2,cv2.LINE_AA)
    cv2.imwrite(str(out/'superposition-p10.jpg'),comparaison,[cv2.IMWRITE_JPEG_QUALITY,94])

# Le mur de la page 5 se voit aussi de biais sur les pages 6 et 10.
# Vérifier les appariements uniquement dans les zones désignées du mur.
if 'zones_mur_p5' in a2:
    zones=a2['zones_mur_p5']
    cv2.setRNGSeed(12)
    sift_mur=cv2.SIFT_create(nfeatures=6500)
    source=photo(5,1050)
    kp_source,desc_source=sift_mur.detectAndCompute(source,None)
    raccords=[]

    def dans_zone(points, image, page):
        haut_gauche,bas_droite=np.asarray(zones[str(page)]).reshape(2,2)
        normalises=points/np.asarray(image.shape[1::-1])
        return ((normalises>=haut_gauche)&(normalises<=bas_droite)).all(axis=1)

    for page in [6,10]:
        cible=photo(page,1400)
        kp_cible,desc_cible=sift_mur.detectAndCompute(cible,None)
        aller=bf.knnMatch(desc_source,desc_cible,k=2)
        retour=bf.knnMatch(desc_cible,desc_source,k=2)
        reciproques={(m.trainIdx,m.queryIdx) for m,n in retour if m.distance<.74*n.distance}
        bons=[m for m,n in aller if m.distance<.74*n.distance and (m.queryIdx,m.trainIdx) in reciproques]
        points_source=np.float32([kp_source[m.queryIdx].pt for m in bons]).reshape(-1,2)
        points_cible=np.float32([kp_cible[m.trainIdx].pt for m in bons]).reshape(-1,2)
        retenus=dans_zone(points_source,source,5)&dans_zone(points_cible,cible,page)
        source_mur,cible_mur=points_source[retenus],points_cible[retenus]
        resultat=dict(page=page,appariements=int(len(source_mur)),points_coherents=0)
        if len(source_mur)>=4:
            H,valides=cv2.findHomography(source_mur,cible_mur,cv2.RANSAC,3,maxIters=10000,confidence=.999)
            if H is not None:
                valides=valides.ravel()>0
                depart,arrivee=source_mur[valides],cible_mur[valides]
                projections=cv2.perspectiveTransform(depart[:,None],H)[:,0]
                ecarts=np.linalg.norm(projections-arrivee,axis=1)
                resultat.update(points_coherents=len(depart),positions_distinctes=len(np.unique(depart,axis=0)),
                                rms_px=float(np.sqrt(np.mean(ecarts**2))),
                                points_page5=depart.tolist(),points_page_cible=arrivee.tolist())
        raccords.append(resultat)
    resultat=dict(page_reference=5,largeur_page5=1050,largeur_pages_cibles=1400,raccords=raccords)
    paire10=next(r for r in raccords if r['page']==10)
    if paire10['points_coherents']>=4 and 'reperes_mur_p5' in a2 and 'camera_p10' in solution:
        resultat['implantation_p10']=diagnostiquer_implantation(
            a2,s,solution,paire10['points_page5'],paire10['points_page_cible'],1050,1400)
    (root/'modele/recouvrement-mur-p5.json').write_text(json.dumps(resultat,indent=2)+'\n')
