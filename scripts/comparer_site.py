"""Album de contrôle hors ligne, avec les fichiers originaux du dépôt."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
dest=root/'rendus/calage'
rows=json.loads((root/'modele/calage-20-photos.json').read_text())['vues']
html="""<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bocard · Contrôle des vingt vues</title>
<style>
*{box-sizing:border-box}body{background:#192322;color:#fbf6ed;font:16px/1.5 system-ui;margin:2.5vw auto;width:94%;max-width:1700px}
header,nav,footer,.row{display:flex;align-items:center;gap:10px;flex-wrap:wrap}header,footer{justify-content:space-between}
h1{font:normal clamp(24px,3vw,44px) Georgia;margin:6px 0 15px}
small,a,label{color:#c3d6c9}b{color:#ffcb8c}button,select{cursor:pointer;border:1px solid #536563;border-radius:4px;padding:8px 12px;color:inherit;background:#253330;font:inherit}
button:hover,button.on{color:#172321;background:#ffcb8c}
nav{margin:12px 0;gap:5px}nav button{flex:1;padding:6px}main{display:flex;justify-content:center;gap:10px;background:#101817;margin:14px 0}
figure{margin:0;position:relative;width:min(100%,calc(64vh * var(--r)));aspect-ratio:var(--r)}
.pair figure{width:min(49%,calc(64vh * var(--r)))}
img,svg{width:100%;height:100%;position:absolute;inset:0}svg{pointer-events:none}
span{position:absolute;bottom:8px;left:8px;background:#12211ed9;padding:2px 8px;font-size:13px}
#second span{left:auto;right:8px}main:not(.pair) #second,.pair #over,[hidden]{display:none}
input{accent-color:#ffcb8c}#mix{width:min(72vw,520px)}p{max-width:90ch}footer{border-top:1px solid #52635f;padding:12px 0}
</style>
<header><div><small>BOCARD &nbsp; / &nbsp; RELEVÉ PHOTOGRAPHIQUE</small><h1 id="titre"></h1></div>
<div class="row"><button id="prev" aria-label="Précédente">←</button><button id="next" aria-label="Suivante">→</button></div></header>
<nav></nav><div class="row"><select id="mode"><option>Côte à côte</option><option>Volet</option><option>Superposition</option></select>
<label><input type="checkbox" id="dots"> Repères</label><input id="mix" type="range" aria-label="Part du rendu" hidden><small id="stat"></small></div>
<main class="pair"><figure><img id="photo" alt="Photo du site"><img id="over" alt=""><svg id="left"></svg><span>Original</span></figure>
<figure id="second"><img id="png" alt="Rendu Blender"><svg id="right"></svg><span>Maquette</span></figure></main>
<footer><b id="place"></b><div class="row"><a id="raw">Photo originale</a><a id="render">Rendu PNG</a><a href="../../modele/Bocard-20-photos.blend">Blender</a></div></footer>
<p id="note"></p>
<small>Les repères orange sont pointés sur la photo. Les bleus indiquent leur projection dans Blender. Les écarts sont exprimés en pixels pour un grand côté de 480 px. Ils incluent les incertitudes de pointage et de perspective. Les focales sont estimées. Les rendus montrent les volumes sans texture photographique.</small>
<script>
const data=DATA, el=id=>document.getElementById(id),mode=el('mode'),mix=el('mix'),main=document.querySelector('main'),nav=document.querySelector('nav')
let n=0
data.forEach((v,i)=>{let b=document.createElement('button');b.textContent=String(i+1).padStart(2,'0');b.onclick=()=>show(i);nav.append(b)})
function show(i){
 n=(i+20)%20
 const v=data[n],r=v.taille[0]/v.taille[1],a=v.reperes,m=mode.selectedIndex
 Array.from(nav.children).forEach((b,k)=>b.classList.toggle('on',k===n))
 el('titre').textContent=v.scene.slice(6).replace(' ','  ·  ')
 el('place').textContent=v.localisation
 el('note').textContent=v.note
 el('photo').src=el('raw').href='../../sources/photos/'+v.photo
 el('over').src=el('png').src=el('render').href=nav.children[n].textContent+'.png'
 el('stat').textContent=a.length+' repères  ·  écart médian '+v.mediane.toFixed(1)+' px  ·  maximum '+Math.max(...a.map(t=>t.ecart)).toFixed(1)+' px'
 main.style.setProperty('--r',r)
 main.classList.toggle('pair',!m)
 mix.hidden=!m
 el('over').style.opacity=m===2?mix.value/100:1
 el('over').style.clipPath=m===1?'inset(0 0 0 '+(100-mix.value)+'%)':'none'
 for(let id of ['left','right']){
 let svg=el(id)
 svg.setAttribute('viewBox','0 0 '+480*Math.min(1,r)+' '+480*Math.min(1,1/r))
 svg.replaceChildren()
 if(el('dots').checked)a.forEach((t,j)=>{
 for(let key of m?['photo','projection']:[id==='left'?'photo':'projection']){
 let [x,y]=t[key],c=document.createElementNS('http://www.w3.org/2000/svg','circle')
 for(let [k,u] of Object.entries({cx:x,cy:y,r:3,stroke:'#101817',fill:key==='photo'?'#ffad38':'#51daff'}))c.setAttribute(k,u)
 svg.append(c)
 }})
 }
}
mode.onchange=mix.oninput=el('dots').onchange=()=>show(n)
el('prev').onclick=()=>show(n-1)
el('next').onclick=()=>show(n+1)
onkeydown=e=>{if(!['SELECT','INPUT'].includes(e.target.tagName)){if(e.key==='ArrowRight')show(n+1);if(e.key==='ArrowLeft')show(n-1)}}
show(0)
</script></html>"""
notes="""Le pignon, les baies et la trémie à droite se recalent ensemble. Le parvis reste plus régulier que sur le site.
Le châssis du pignon et la rive de l’auvent sont repris. L’alignement des socles et la profondeur du fond restent approximatifs.
Le retour de la halle et la dépendance sont visibles. La profondeur de la dépendance et le bord du chemin sont estimés.
La petite baie et les ouvertures voisines sont percées. La pente du toit et la remontée du talus restent à préciser.
La trémie a été positionnée avec les vues 01 et 03. Son couvercle, le chemin et la pente arrière sont simplifiés.
La charpente ouverte et les tôles de la plateforme sont restituées. Les équipements sous le toit restent incomplets.
La lucarne est ouverte et les marches sont visibles. La joue latérale et le muret diffèrent de la photo.
Le retour du mur et le manque de tôle sont repris. Les hauteurs des piles et la pente au premier plan restent incertaines.
Le palier du belvédère se lit devant les toits. Les arbres masquent une partie de la jonction avec le versant.
Le parement de pierre, les briques et deux sorties sont restitués. Le débord de l’atelier à droite et la hauteur des piles divergent.
Le platelage et les garde-corps sont repris. Les assemblages du petit pignon restent simplifiés.
La largeur des planches et la rive sont ajustées. Le raccord au sentier derrière le garde-corps est incertain.
La rive libre du platelage a été élargie. La perspective du toit et du passage reste sensible au décentrement de la caméra.
Les jambages et les fils de la porte sont repris. Le linteau et la charpente haute restent décalés.
Le bardage et les isolateurs ont été ajoutés. Le profil de la murette et le retour de façade restent à préciser.
La petite ouverture et le bardage sont modélisés. Les arbres cachent le bas de la maçonnerie et une partie du rampant.
La station est commune à la vue 16. La pente du sol et le raccord supérieur du mur de soutènement restent incertains.
Les ouvertures des ateliers suivent les gradins. Le pied du mur est masqué et la ligne de toiture reste approximative.
Les travées sont ouvertes. Le décalage entre les toitures et la géométrie des vestiges sous la végétation restent à vérifier.
Le cadrage porte sur l’étagement des bâtiments. La limite du terrain modélisé est visible. Le relief lointain, le village et la forêt sont absents.""".splitlines()
assert len(rows)==len(notes)==20
for i,(row,note) in enumerate(zip(rows,notes),1):
    assert row['numero']==i and (dest/f'{i:02}.png').is_file() and (root/'sources/photos'/row['photo']).is_file()
    row['note']=note
(dest/'index.html').write_text(html.replace('DATA',json.dumps(rows,ensure_ascii=False)))
