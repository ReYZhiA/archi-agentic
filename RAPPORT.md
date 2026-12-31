# Reconstruction du Bocard, bâtiment 6

## Relief extérieur et vues des quatre côtés

[Maquette Blender](modele/Bocard-quatre-facades.blend) · [Carnet A3](output/pdf/Bocard-topographie.pdf) · [Vues PNG](output/Bocard-vues.zip)

[Élévations nord et sud au 1:100 sur A1](output/pdf/Bocard-elevations-nord-sud.pdf) · [Avant et après](rendus/topographie/controle-facades.png) · [Profil des cuves](rendus/topographie/controle-cuves.png) · [Version précédente](modele/Bocard-topographie-nord.blend)

![Élévations nord et sud](rendus/Bocard-elevations-nord-sud.png)

La scène **01 • Topographie générale** présente le terrain avec des courbes de niveau tous les mètres. Les élévations sont orthographiques et à la même échelle. Les vues en transparence superposent une seconde passe sans terrain. Les pentes sont interprétées à partir des photos et des cotes disponibles.

Le sol amont du belvédère arrive au bas des briques. La profondeur du creux se limite à la hauteur des briques. Le fond horizontal proposé à +8,14 m, le pied du talus entre I et J, les niveaux autour des vestiges K, le muret L et les limites extérieures restent à vérifier. Les profils nord et sud du carnet sont extraits du maillage à Y = +6,30 m et −21,80 m. Le zéro est le seuil de la halle.

### Vérification des quatre côtés

Les points contrôlés sont des échantillons de la maquette. La précision numérique ne vaut pas précision du relevé. Les profils au droit des murs sont distincts des vues lointaines où le premier plan masque le bâti. Le PDF des façades reprend le dessin au trait de la planche A2 La Laverie, au 1:100 sur A1 pour loger les deux élévations. Imprimer à 100 % et vérifier que la barre de 10 m mesure 100 mm.

| Secteur | Résultat et hypothèse |
| --- | --- |
| Cuves, nord | Le recouvrement local maximal du soubassement passe de 1,82 à 0,59 m. Le sol courant à +6,35 m suit le pied du mur à +6,33 m. Le plancher est à +6,277 m. La cassure à la jonction du broyeur reste estimée. |
| Cuves, sud | Le belvédère atteint +8,14 m, environ 1,86 m au-dessus du plancher. La baie basse conserve 0,78 m de dégagement. La pente adjacente et le fond horizontal sont hypothétiques. |
| Annexe et broyeur, sud | L’appui de fenêtre de l’annexe passe de 0,09 m à 0,82 m au-dessus du terrain. L’assise sous le broyeur suit le dernier décrochement de 65 mm de largeur. |
| Parvis, est | Une assise supposée reprend le vide de 0,59 m sous le retour du pignon bas. Ajustement au seuil, au bord de la dalle et aux angles de l’auvent. |
| Corps haut, ouest | Le terrain a été abaissé de 0,25 à 0,35 m au droit du pignon. Le soubassement reste enterré dans le versant. La portion aveugle de l’annexe, sous le chemin, reste particulièrement incertaine. |

Le [contrôle final](modele/controle-facades.json) compte 29 851 points valides sur 29 851 prévus. La [comparaison initiale](modele/controle-avant.json) est partielle avec 879 rayons sans sol au bord de l’auvent. Les limites hautes hors baies sont des hypothèses de raccord. Les recouvrements des fondations, des dalles et des murs contre terre ne représentent pas une hauteur de façade habitable occultée. Le contrôle complémentaire du nord couvre 9 956 points, dont certains recoupent les points précédents.

Pour régénérer les vues depuis la racine avec Sculta, Blender 4.3 et Python (Pillow, ReportLab et polices DejaVu Sans et Noto Sans, avec Poppler pour les aperçus), lancer les commandes suivantes. Les passes intermédiaires sont écrites dans `/tmp/site-*.png`.

```sh
FINAL=1 VUES="nord-cuves est-dalle ouest-hauteur sud-annexe nord-atelier nord-median nord-angle nord sud est ouest bati-nord bati-sud bati-est bati-ouest ensemble plan nord-haut sud-haut est-haut ouest-haut" blender -b modele/Bocard-belvedere-briques.blend --python-exit-code 1 -P scripts/topographie.py
blender -b modele/Bocard-quatre-facades.blend --python-exit-code 1 -P scripts/verifier_nord.py
blender -b modele/Bocard-topographie.blend --python-exit-code 1 -P scripts/avant_nord.py
blender -b modele/Bocard-topographie-nord.blend --python-exit-code 1 -P scripts/avant_facades.py -P scripts/coupes_cuves.py -P scripts/verifier_facades.py -- --initial
blender -b modele/Bocard-quatre-facades.blend --python-exit-code 1 -P scripts/coupes_cuves.py -P scripts/verifier_facades.py -P scripts/traits_facades.py
python3 scripts/elevations_NS.py
pdftoppm -scale-to 3200 -png -singlefile output/pdf/Bocard-elevations-nord-sud.pdf rendus/Bocard-elevations-nord-sud
python3 scripts/vues_site.py
pdftoppm -f 8 -l 8 -singlefile -scale-to 2000 -png output/pdf/Bocard-topographie.pdf rendus/topographie/controle-facades
pdftoppm -f 9 -l 9 -singlefile -scale-to 2000 -png output/pdf/Bocard-topographie.pdf rendus/topographie/controle-cuves
pdftoppm -f 7 -l 7 -singlefile -scale-to 2000 -png output/pdf/Bocard-topographie.pdf rendus/topographie/controle-nord
```

### Détails du bâti et versions antérieures

La planche A2 situe les ateliers en gradins au-dessus de la halle et fournit les nus corrigés de plusieurs murs. La maquette réunit les observations des photos 9 et 10 autour d’un même poteau d’auvent, confirmé par l’utilisateur. Elle comprend le mur aval photographié et une restitution indicative du mur amont du belvédère. Le sommet du pignon bas, réservé au contrôle, se projette à 9,8 px du sommet photographié page 9 sur une image de 1008 px de large. [Superposition sur la photographie](rendus/superposition-p9.jpg)

## Relevé intérieur, pages 15 à 29

Les 15 pointages transmis donnent les positions et les directions des prises de vue dans le repère du plan A2 ramené à 1300 px de large. Ils situent les éléments visibles. Les traits du plan et les cotes photographiées fixent les dimensions lorsque leurs extrémités concordent. Les six caméras intérieures de la scène reprennent ces directions avec une hauteur d’œil conventionnelle. Le seuil du pignon Est reste à Z = 0. [Pointages transmis](modele/pointages-interieurs.json) · [PDF complémentaire](sources/Bocard-pages-15-29.pdf) · [Cotes transcrites](modele/releve-interieur.json)

**Grand pignon, pages 18, 19 et 25.** Les deux vues principales regardent le même volume en sens opposés. Le plancher bas est déduit des **8,95 m sous faîtage** et se trouve à **+1,062 m**. Le plateau haut à **+2,197 m** reprend le profil A2. Le gradin, la position du renfoncement au repère A et son raccord sous la salle des cuves sont interprétés. Le mur de fond reprend la hauteur de **4,30 m**, la ferme proche la cote d’entrait de **6,24 m** et le pilier suit le repère B. Les quatre baies traversantes conservent leurs niveaux A2 pendant que leur référence de sol photographique reste à préciser. Les tables, la roue et les socles sont représentés en volumes simplifiés. [Vue avec versants masqués](rendus/interieur-grand-pignon.png)

**Cuves et broyeur, pages 20 à 24.** Les deux salles communiquent par le passage de la page 21, large de **0,90 m**, avec une montée de **1,80 m** entre les niveaux **+6,277 m** et **+8,077 m**. La poutre de l’atelier des cuves mesure **14,00 m**, à **3,86 m** sous poutre. La largeur libre modélisée de cet atelier est de **7,94 m** suivant les parois A2. La photographie indique **8,34 m** et les deux extrémités de cette cote restent à préciser. Le broyeur occupe une salle à décroché, large de **5,40 m** dans sa partie étroite et longue de **13,20 m**. Son escalier dessert la galerie à **+11,577 m**, niveau estimé en rattachant la cote de **3,50 m** à la circulation. La passerelle de **3,20 m** rejoint la première volée de la page 24, large de **0,80 m**, d’une montée de **1,60 m**. Les courses des deux volées cotées suivent les marches dessinées sur l’A2. La volée suivante de la page 24 reste à relever. La cuve, les cellules, le broyeur et la vis de transport sont des volumes simplifiés. [Vue des ateliers](rendus/interieur-ateliers-amont.png) · [GLB des deux escaliers cotés](modele/Bocard-escaliers.glb)

**Façade sud, photo 26.** Les deux pans bas s’arrêtent au nu du mur. Le décrochement de **1,70 m** se mesure entre leurs rives et celles du petit pignon de **3,30 m**, de chaque côté. Le faîtage A2 est conservé. La position de la brisure et le profil des noues sont interprétés. Le platelage, à **1,65 m** sous la rive basse, mesure **2,50 m** perpendiculairement au mur à son extrémité large. La pointe rejoint le bout du toit droit, soit **6,35 m** le long du mur dans la maquette. Cette longueur est un minimum déduit de l’emprise, son prolongement éventuel reste inconnu. La version topographique comporte 18 lames longitudinales, avec un accès de plain-pied en amont et une rive libre en aval. Le profil de l’approche et la hauteur de la baie basse sont estimés. [Comparaison avec la photo et coupe de l’accès](output/pdf/Bocard-facade-sud.pdf) · [Vue plongeante](rendus/acces-sud.png)

**Entrée sous le bois.** Le départ de la volée est pris au niveau du platelage, à **+15,485 m**. La dernière marche est sous le chevêtre. Le palier extérieur tourne vers la porte, le seuil en pierre et le passage intérieur jusqu’au repère B, à **+13,063 m**. Le seuil reste estimé à **0,92 m** sous la banquette de la fosse. Il en résulte une descente de **2,42 m**, répartie par hypothèse en 14 hauteurs de 17,3 cm pour des girons de 28 cm. Le contrôle dans la scène donne **1,96 m** sous le chevêtre, **2,32 m** sous les planches au milieu du palier et **2,01 m** sous le linteau de la porte. La photo ne permet pas de confirmer le nombre de marches ni le niveau du seuil. [Coupe de l’accès](rendus/seuil-sud.png)

**Fosse, pages 27 à 29.** Le local étroit reprend **3,26 m** de passage et **0,70 m** de mur nord. L’ouverture de **1,32 m** mène à la chambre inclinée. Ses nus intérieurs sur l’A2 concordent avec les **8,74 m** de la page 29, interprétés comme longueur horizontale. Le dénivelé modélisé de **5,94 m** découle du raccord au profil et reste provisoire. Les **9,70 m** de la page 28 sont proches de la longueur extérieure graphique de **9,76 m**. [Vue de la fosse et de la passerelle](rendus/interieur-fosse.png)

**Auvent, pages 15 à 17.** La vue latérale de la page 15 montre le muret au sud. La face Est est ouverte autour des trois socles, dont les emprises suivent l’A2. Le muret sud présente un soubassement en pierre, une tablette saillante et un panneau haut. Il atteint **2,00 m** depuis le pied extérieur et laisse **1,50 m** jusqu’à la sous-face de la couverture au nu du mur. À l’ouest, le fond vu page 17 est la façade du pignon bas. Les poteaux et les aisseliers surmontent sa maçonnerie basse. La baie donne dans un volume intérieur avec plancher, couverture et fermes. La hauteur du soubassement arrière et les sections de bois sont estimées. [Côté sud](rendus/auvent-cote-sud.png) · [Entrée depuis l’Est](rendus/auvent-face-est.png)

**Corps haut amont, pages 2, 26 et 27.** Le long pan nord comporte un soubassement maçonné et un étage ouvert, avec des montants en bois, des décharges et quelques planches basses. La porte de **2,92 m** reprend l’ouverture A2 et rejoint le niveau intérieur **+13,983 m** déduit de la page 27. Avec ce seuil, les **6,56 m** de la page 2 conduisent à un faîtage à **+20,543 m**, à **6 cm** du faîtage lu sur l’A2. Ce rapprochement soutient le niveau retenu pour la porte. La cote voisine de **4,03 m** demande encore un rattachement à son point de départ. Côté sud, le petit pignon photographié est bordé de deux couvertures plus basses. La différence de rive de **1,70 m** reprend la photo. La rive basse est à **1,65 m** au-dessus du platelage à sa face supérieure. Des poteaux verticaux portent les poutres de rive. Leurs sections et leur implantation le long des ouvertures sont estimées. [Façade nord](rendus/corps-haut-nord.png) · [Petit pignon et passerelle sud](rendus/corps-haut-sud.png)

## Sources

La planche A2 « La Laverie – État des lieux » contient trois vues vectorielles sur une page. Les intitulés donnent le plan au 1/200 et la façade Est au 1/100. Le profil intermédiaire se lit en correspondance avec ces vues. L’empreinte SHA-256 du PDF de 2 079 313 octets est `cc17c58dbd980be6219879904716026cd04bfd81a5103e2043b0d2f634767642`. [Planche A2](<sources/A2 Laverie.pdf>)

Le PDF 1.7 occupe 32 615 125 octets. Son empreinte SHA-256 est `086649ba442988f053b7ea42862e762d0b75338b01be9d7b9cd4382e6fc784f6`. Les neuf photographies sont incorporées en pleine résolution, grand côté de 4032 px. Leurs annotations forment des tracés distincts. Aucune focale exploitable n’a été trouvée dans les EXIF des images extraites. [Document source](sources/Bocard.pdf)

| Page | Observation | Usage dans le modèle |
|---|---|---|
| 1 | Plan Archicad au 1/300, cotes manuscrites, mention « laboratoire effondré », rails, cheminée et belvédère | Extraction des deux anneaux fermés du trait de contour. Les cotes annotées guident le passage au mètre. |
| 2 | Soubassement maçonné, porte de 2,92 m et étage ouvert | Porte restituée dans l’ouverture jugée probable sur l’A2. |
| 3 et 4 | Corps haut enduit et aile basse en pente | Jonction repérée approximativement près de la rupture entre les ateliers amont et médian. |
| 5 | Mur de pierre et de brique, poteaux saillants, annotation de 9,92 m | Hauteurs cotées depuis le sol nu. Le bord aval de la saillie reste l’implantation retenue à titre provisoire. |
| 6 et 7 | Auvent, poteaux, muret et dénivelé | Hauteur du poteau, muret et contrôle de l’écart entre les deux couvertures. Le ressaut de 0,25 m est localisé près de l’angle du pignon bas. |
| 8 | Long pan en maçonnerie et baies successives sous tôle | Trois baies placées d’après l’A2. La petite fenêtre donne les hauteurs. |
| 9 | Pignon, porte, deux fenêtres, petite ouverture et claire-voie supérieure | Ajustement de la caméra, restitution des cinq percements et cadre de la fenêtre droite. |
| 10 | Échelonnement des toitures, plateforme et petit ouvrage à deux pans | Implantations et profil du bord de plateforme renseignés par l’utilisateur. Raccord de toiture estimé. |

## Confrontation des deux relevés

La façade Est de l’A2 et la page 9 du Bocard ont en commun la porte décentrée, les deux fenêtres basses, le passage étroit, la claire-voie et le pied de façade en pente. Le plan montre aussi la saillie du belvédère et le mur en retour du laboratoire effondré. Ces correspondances fondent le rattachement au même bâtiment.

| Longueur | Annotation du Bocard | Lecture à l’échelle imprimée de l’A2 | Écart A2 − annotation |
|---|---:|---:|---:|
| Longueur de la halle en plan | 19,70 m | 19,38 m | −0,32 m |
| Largeur de la halle en plan | 13,00 m | 12,60 m | −0,40 m |
| Largeur entre pieds de murs en façade | 13,00 m | 13,05 m | +0,05 m |
| Faîtage au-dessus du seuil | 6,85 m | 7,17 m | +0,32 m |

Les dimensions du Bocard sont des cotes manuscrites sur le document, de précision inconnue. Les valeurs A2 sont des estimations graphiques entre points identifiés. Le modèle garde 19,70 × 13,00 m et 6,85 m pour la halle. X suit la droite du plan, Y le haut et Z part du seuil central. La mise en correspondance du plan A2 utilise une échelle par axe liée aux deux cotes. La façade Est est alignée sur les pieds des murs, puis les hauteurs sont lues au 1/100. [Cotes et hypothèses](modele/releve.json) · [Pointages de l’A2](modele/laverie.json)

Le plan métrique A2 conserve **721 segments vectoriels** de trait noir fort dans le cadre bâti. Cette sélection restitue notamment les murs interrompus, les jambages et les poteaux. Les hachures et des détails dessinés en trait fin sont exclus par le filtre. Les segments sont disponibles dans le SVG et comme courbe Blender. Les deux anneaux du plan initial du Bocard restent consultables dans une collection masquée en vue de travail. [Plan A2 vectorisé](modele/plan-laverie.svg) · [Contour du Bocard](modele/contours.svg)

## Volumes, niveaux et incertitudes

Les abscisses des changements de toiture viennent du plan et du profil médian. Les rives, les sommets et les baies sont pointés sur la façade Est. Six volumes restituent le corps haut, trois appentis successifs et deux ateliers à pignon. Le faîtage du corps amont atteint environ **+20,5 m** par rapport au seuil aval. Les faîtages intermédiaires se trouvent à **+10,1 m** et **+6,8 m**. La maquette comprend aussi quatre baies traversantes dans le grand pignon, un bandeau de baies à l’amont et les deux murs à piliers du belvédère. Les profondeurs de ces baies et des piliers sont conventionnelles. [Vue axonométrique](rendus/axonometrie.png) · [Élévation Est](rendus/est.png)

Le profil médian ne porte pas d’échelle propre. Le rapport vertical retenu est de deux pixels en élévation pour un pixel sur le profil. Le décalage d’origine est ajusté aux deux lignes de toiture des ateliers. Les désaccords aux deux raccords valent −1 et +1 px sur la feuille de travail de 1300 px de large. Le pied apparent est interpolé aux ruptures de pente puis prolongé transversalement sous chaque atelier. Les niveaux transversaux et les raccords masqués restent estimés dans les zones dépourvues de cote.

Les contours verts des contrôles sont extraits des rendus Blender. Le nu nord de l’atelier médian a été reculé de **1,56 m** jusqu’au trait de l’A2. Côté plateforme, la face du grand atelier a été avancée de **0,83 m** jusqu’au nu extérieur. Les deux traits de ce mur sont espacés de **0,67 m** sur l’A2. Ces comparaisons documentent le calage effectué avant l’ouverture des ateliers. Le laboratoire reste représenté par un témoin de mur de hauteur conventionnelle. [Comparaison des emprises avant et après correction](rendus/audit-emprises-a2.png) · [Contrôle en plan](rendus/controle-plan-a2.png) · [Contrôle en élévation](rendus/controle-est-a2.png)

L’utilisateur a confirmé le segment de la plateforme photographiée page 10 sur le plan A2, soit environ 19 m dans le repère du modèle. La plateforme se prolonge derrière les buissons à gauche de la photo. Le petit ouvrage couvert correspond à l’ouverture du mur située entre les deux carrés les plus à droite. L’ouverture fait environ 1 m sur le plan. La photo donne 2,05 m sous la traverse et 2,63 m au sommet, mesurés depuis la plateforme. La cote de 4,04 m est rattachée à l’égout du grand pignon intermédiaire, hypothèse qui place la plateforme à **+2,71 m** au-dessus du seuil de la halle. Avec un faîtage horizontal de B à +5,34 m orienté perpendiculairement à l’ouverture, le raccord au versant bas se situe à **environ 5,4 m de profondeur** depuis le nu extérieur du mur. La profondeur dépend du niveau estimé de la plateforme et de la pente restituée. [Pointages de l’A2](modele/laverie.json) · [Cotes et géométrie](modele/ajustement.json)

La plateforme est représentée par une bande de **0,87 m** de large entre le nu extérieur et le trait fin du plan A2. L’utilisateur situe le pied de la cote de 4,04 m et le seuil de B à un niveau sensiblement égal. Une légère baisse vers B est possible et reste à mesurer. La surface est horizontale dans la maquette. Le dessous suit les trois ressauts pointés sur l’A2, de **0,43 m**, **0,55 m** et **0,70 m**. La hauteur est interpolée entre les points et prolongée à hauteur constante aux bouts. Un seuil relie la plateforme à l’atelier au droit du passage B. L’ouverture débouche dans l’atelier du pignon bas, sous le raccord de toiture.

Sur la page 8, les trois baies du long pan de la halle suivent les interruptions du mur dessinées sur l’A2. La fenêtre cotée a une allège de **1,13 m** et une hauteur de **1,15 m**. Le modèle prend le sol local au niveau du seuil de la halle et reporte ces hauteurs sur les deux baies voisines à titre provisoire.

Sur la page 9, le cadre de la fenêtre droite a une largeur visible de **9 cm**. La mesure au-dessus de la baie est reportée sur les quatre côtés du cadre. La profondeur suit celle des montants du modèle.

La porte de la page 2 est représentée dans le long pan du corps haut amont. L’utilisateur reconnaît probablement l’ouverture qui s’aligne sous son point de porte. Les jambages dessinés sur l’A2 donnent **1,42 m** de large et **0,77 m** de profondeur. Le seuil rejoint maintenant le niveau intérieur déduit de la page 27. Le linteau est à **2,92 m** au-dessus du seuil et les nus de l’embrasure suivent les traits A2. [Détail de la porte](rendus/detail-porte-p2.png)

Les deux ateliers qui longent la plateforme atteignent le nu extérieur tracé à l’ordonnée 555,16 du plan A2. Pour l’atelier bas, la pente prolongée jusqu’au mur place l’égout à **+3,16 m**. Pour le grand atelier, deux variantes ont été projetées sur la photo 10. Conserver la hauteur d’égout lue sur la façade A2 ramène les écarts des deux extrémités de la rive basse à **2,7 et 5,8 px**, contre **13,3 et 19,2 px** en prolongeant le versant du grand atelier jusqu’au nouveau nu. La première variante donne aussi les plus petits écarts pour le poteau commun, tandis que le prolongement du versant approche davantage le raccord arrière de B. La maquette conserve la hauteur d’égout A2 et ajuste la pente du grand atelier.

## Ajustement et écarts résiduels

L’ajustement combine les six points du pignon proche et le sommet du grand atelier, dont l’A2 fournit une profondeur. Il minimise les résidus de reprojection avec une hypothèse souple de hauteur de prise de vue. Le second faîtage et les deux jambages de la porte restent des contrôles indépendants de la pose.

| Contrôle | Résultat actuel | Interprétation |
|---|---:|---|
| Six points du pignon, image native de 4032 px | RMS **12,05 px**, maximum **15,55 px** | Le calage antérieur limité à cette façade donnait 10,71 px RMS. Le nouveau compromis situe aussi un point en profondeur. |
| Grand faîtage, image de 1008 px | **2,80 px** | Point utilisé pour l’ajustement, observé à (338, 335). |
| Faîtage bas, même image | **9,82 px** | Prévu à (272,1 ; 357,5), observé à (277 ; 349). Il apparaît environ 4,9 px trop à gauche et 8,5 px trop bas. |
| Deux jambages de la porte | **20,1 cm et 8,1 cm** | Écarts entre les abscisses déduites de la photo et celles du plan. La largeur cotée de 2,67 m est utilisée pour la construction. |
| Allège de la fenêtre droite | **12,2 cm** | Le calage photo seul donnait 1,32 m. L’ouverture suit la cote de **1,20 m** depuis le sol indiqué plat à droite du seuil. |
| Poteau de l’auvent, image de 1008 px | **2,0 et 3,2 px** en tête et en pied | Appui commun aux pages 9 et 10. Sa hauteur visible ajustée est de 3,10 m et son pied à +0,98 m. |

Dans la version antérieure, les deux sommets photographiés dépassaient la silhouette rendue de 38 et 41 px. Ce contrôle mesurait la distance au pixel opaque le plus proche. La version actuelle permet de comparer directement les positions des faîtages homologues. La focale ajustée vaut 1879 px, la hauteur calculée de l’appareil 2,02 m. Faire varier la hauteur supposée de 1,20 à 2,00 m donne des focales de 1922 à 1844 px. Une façade plane, un point principal centré et une distorsion négligeable sont supposés. [Ajustement et sensibilité](modele/ajustement.json)

Le transfert du calage aux huit autres photographies a été testé par appariement SIFT réciproque à partir du pignon. Il reste entre zéro et deux correspondances par image après filtrage, en dessous des quatre points requis pour une homographie. Les autres vues servent donc à interpréter les formes et leurs cotes locales. Une précision 3D globale reste indéterminée. [Résultats par photographie](modele/recouvrement.json)

### Contrôle latéral sur la page 10

La caméra latérale est ajustée avec quatre repères de toiture, l’extrémité aval de la plateforme, le sommet et le pied de B, six directions de lignes et les deux extrémités du poteau commun. La pose de la photo 9 est fixée par son pignon de halle. Le RMS sur les sept repères historiques de la page 10 passe de **5,7 à 8,3 px** sur 1008 px de large. Il est de **8,5 px** sur les neuf points du nouveau calage. La focale estimée vaut 563 px, contre 630 px avec les toits seuls. La pose reste sensible aux repères retenus et au niveau de la plateforme.

| Point réservé au contrôle | Maquette précédente | Maquette révisée |
|---|---:|---:|
| Rive basse amont | 1,6 px | 2,7 px |
| Rive basse aval | 9,0 px | 5,8 px |
| Raccord arrière de B | 20,6 px | 11,3 px |

Le tableau compare chaque maquette avec sa caméra ajustée. Sur la superposition, les cercles blancs repèrent les deux extrémités de la rive basse sur la photo. Les croix orange et cyan comparent, avec la caméra actuelle, le tracé lu en façade et la rive prolongée au mur. Sur le poteau commun, les écarts de la page 10 passent de **32,9 à 12,5 px en tête** et de **20,5 à 3,7 px au pied**. [Superposition sur la page 10](rendus/superposition-p10.jpg) · [Points et écarts](modele/ajustement.json)

La projection des flèches sur le bord supérieur confirme leur ordre et situe la flèche centrale vers 60 % de la longueur. La géométrie du dessous utilise les trois abscisses pointées par l’utilisateur. À l’emplacement qu’il a indiqué pour le ressaut intermédiaire, l’ancienne interpolation aurait donné environ 0,58 m. [Contrôle des ressauts](modele/ajustement.json)

### Forme et implantation de l’auvent

L’élévation Est montre une face trapézoïdale avec une arête haute horizontale. La page 7 montre le pan latéral triangulaire. Le toit comprend un pan frontal et deux pans latéraux raccordés au pignon bas. Les mesures graphiques de la façade donnent **8,98 m** à l’égout, **3,85 m** au raccord haut et une montée de **1,22 m**, proche des **1,25 m** lus sur le profil. Le raccord dans le modèle est placé au nu de l’atelier, à environ **4,43 m** de l’égout frontal. La cote de 0,60 m entre les couvertures contribue au calage. Le modèle donne **0,78 m** au point indiqué, soit un écart résiduel de **18 cm**. [Calage de l’auvent](modele/ajustement.json)

Les repères transversaux de l’A2 sont translatés sur l’axe du poteau partagé par les photos 9 et 10. Les **3,50 m** de la page 7 servent de rappel et l’identité du poteau de cette troisième photo reste à vérifier. La hauteur visible ajustée de **3,10 m** est une estimation. Le muret coté sous le vide de **1,50 m** suit la rive latérale sud. La face orientée vers la halle est ouverte. Les trois socles et le fond maçonné visible dans cette direction appartiennent à deux plans distincts.

L’ajustement déplace l’axe du pied de **15 cm en X** et **5 cm en Y**, et le relève de **13 cm** par rapport au calage de la photo 9 seule. L’appui reste sous la couverture délimitée sur l’A2. Les superpositions permettent de lire les écarts d’implantation restants. [Photo 9 et maquette](rendus/superposition-p9.jpg) · [Photo 10 et maquette](rendus/superposition-p10.jpg)

### Mur à piliers du belvédère

Le mur de la page 5 est visible en arrière-plan sur la page 6 et au bord gauche de la page 10. L’appariement réciproque dans ces zones retient **31 correspondances entre les pages 5 et 6** et **19 entre les pages 5 et 10**, pour 28 et 17 positions sources distinctes. Les écarts RMS sur les portions appariées sont de 0,37 et 0,65 px sur les images cibles de 1400 px de large.

La façade Est de l’A2 présente la même composition que la page 5. Les quatre travées basses en moellons sont séparées par cinq montants. Le bandeau horizontal porte trois piliers et deux panneaux de brique. Ces éléments, dont les largeurs sont lues dans les traits vectoriels de l’A2, sont reproduits dans la maquette. Pour le GLB texturé, les panneaux de brique reprennent la photo 5 redressée. Les moellons emploient un échantillon répété de cette photo. Les faibles renfoncements et les percements au pied restent à préciser.

| Portée verticale | Lecture graphique de l’A2 | Cote manuscrite de la page 5 |
|---|---:|---:|
| Du sol au bandeau | 5,00 m | 6,00 m |
| Du bandeau au sommet des piliers | 3,02 m | 3,92 m |
| Du sol au sommet des piliers | 8,02 m | 9,92 m |

Le départ de la cote correspond au sol nu selon l’utilisateur. La restitution fixe depuis ce sol le haut du bandeau à **6,00 m** et le sommet des piliers à **9,92 m**. L’altitude du sol reste celle du pied figuré sur l’A2. Le sommet de la brique est interpolé entre le bandeau et les piliers en gardant la proportion lue sur l’A2.

L’utilisateur confirme que le mur de la photo 5 se situe côté aval et qu’un mur similaire se trouve côté amont, masqué sur cette photo. La maquette place la seconde paroi à **4,93 m** de la première en X, sur le trait amont de l’A2. Sa composition, ses altitudes et ses reliefs reprennent ceux de la paroi aval par symétrie à titre indicatif. La texture rectifiée de la photo 5 est réservée au mur aval.

La projection en page 10 de la zone de brique photographiée donne un RMS de **20 à 66 px** au bord aval avec les hauteurs de la page 5 rapportées au sol A2, contre **168 à 259 px** si les mêmes points sont placés au bord amont. Ces plages couvrent les deux poses de contrôle sur une image de 1008 px de large. Le repère de sol du mur aval et les dimensions du mur amont restent à mesurer. [Correspondances et variantes](modele/recouvrement-mur-p5.json)

### Repères à vérifier

- **Page 1.** La jonction est localisée. Les 8,27 m en pente à 16° donnent 2,28 m de dénivelé, cohérent avec le croquis. Les deux extrémités du segment de toiture restent à identifier.
- **Page 2.** Le rattachement de la porte reste probable. Les cotes de **4,03 m** et **6,56 m** restent à relier aux deux lignes hautes visibles sur la photo avant de modifier le volume des toitures.
- **Pages 3 et 4.** La jonction approximative coïncide avec la séparation entre les ateliers amont et médian. L’écart de toiture à cette abscisse vaut environ 1 m dans le modèle, contre 1,80 m sur la page 3 si la flèche porte sur les mêmes rives. Les fenêtres et le sol à la base des flèches restent à rattacher.
- **Page 6.** Le point du ressaut de 0,25 m se situe à proximité de l’angle aval du pignon bas. Le volume maçonné et les deux surfaces entre lesquelles l’écart est mesuré restent à identifier.

[Points transmis sur l’A2](modele/laverie.json)

## Vérification et reproduction

La scène Blender est en mètres. La maquette géométrique comprend **577 maillages fermés et de volume positif**. Sculta vérifie les pièces avant intégration et mesure la même emprise globale du GLB que pour la version précédente. Les pièces sont contrôlées individuellement. La fusion globale de leurs arêtes dans Sculta signale des arêtes non-manifold aux contacts et une face dégénérée, déjà signalée avant cette révision. Les contrôles dans Blender vérifient les largeurs et hauteurs des volées cotées, les percements des pages 21 et 24, le débouché au repère B, les jambages de la fosse et les quatre baies du grand pignon. Les pièces du plafond du broyeur et des cuves ont été contrôlées sous les versants. Des rayons confirment l’ouverture Est de l’auvent, le dégagement de la baie arrière et les deux niveaux ouverts du long pan nord. L’aperçu texturé et les superpositions photographiques documentent la version antérieure.

Depuis la racine du dépôt, avec Blender 4.3.2 et Python 3.12, exécuter les commandes suivantes. Versions Python utilisées pour le calcul et la comparaison des images : NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0 et PyMuPDF 1.26.6.

```sh
python scripts/ajuster.py
blender -b --python-exit-code 1 -P scripts/construire.py
blender -b modele/Bocard.blend --python-exit-code 1 -P scripts/verifier_sud.py
python scripts/interieur.py --rendu rendus/escaliers-interieurs.png
python scripts/verifier.py
```

Le premier script extrait les contours et ajuste les paramètres. Le second régénère la scène, le GLB et les rendus, dont la vue intérieure du grand pignon. Le contrôle sud vérifie la position des rives, les appuis, le contact du terrain avec chaque planche et la continuité de la volée jusqu’au repère B. Le script intérieur génère le GLB des deux escaliers et son rendu. Les deux scripts de géométrie utilisent la commande `sculta`. Le dernier produit les superpositions des pages 9 et 10, du plan A2 et de la façade Est, ainsi que les appariements du mur. La commande `python scripts/apercu.py` régénère le GLB texturé et l’aperçu.
