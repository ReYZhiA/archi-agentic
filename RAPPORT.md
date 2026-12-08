# Reconstruction du Bocard, bâtiment 6

La nouvelle planche situe les ateliers en gradins au-dessus de la halle. Les deux faîtages visibles à l’arrière de la photo 9 apparaissent dans le modèle révisé. Le sommet du pignon bas, réservé au contrôle, se projette à 9,8 px du sommet photographié sur une image de 1008 px de large. [Superposition sur la photographie](rendus/superposition-p9.jpg)

## Sources

La planche A2 « La Laverie – État des lieux » contient trois vues vectorielles sur une page. Les intitulés donnent le plan au 1/200 et la façade Est au 1/100. Le profil intermédiaire se lit en correspondance avec ces vues. L’empreinte SHA-256 du PDF de 2 079 313 octets est `cc17c58dbd980be6219879904716026cd04bfd81a5103e2043b0d2f634767642`. [Planche A2](<sources/A2 Laverie.pdf>)

Le PDF 1.7 occupe 32 615 125 octets. Son empreinte SHA-256 est `086649ba442988f053b7ea42862e762d0b75338b01be9d7b9cd4382e6fc784f6`. Les neuf photographies sont incorporées en pleine résolution, grand côté de 4032 px. Leurs annotations forment des tracés distincts. Aucune focale exploitable n’a été trouvée dans les EXIF des images extraites. [Document source](sources/Bocard.pdf)

| Page | Observation | Usage dans le modèle |
|---|---|---|
| 1 | Plan Archicad au 1/300, cotes manuscrites, mention « laboratoire effondré », rails, cheminée et belvédère | Extraction des deux anneaux fermés du trait de contour. Les cotes annotées guident le passage au mètre. |
| 2 | Soubassement maçonné percé, étage ouvert et couvert | Indice pour le volume à deux niveaux. Implantation incertaine. |
| 3 et 4 | Corps haut enduit et aile basse en pente, végétation au premier plan | Identification de la différence de niveaux. |
| 5 | Mur de pierre et de brique, poteaux saillants, annotation de 9,92 m | Hauteur locale archivée. Son rattachement à un segment du plan reste indéterminé. |
| 6 et 7 | Auvent, poteaux, muret et dénivelé. Annotations de 3,50 m et 1,50 m | Hauteur de rive et ouverture de l’auvent. |
| 8 | Long pan en maçonnerie, baies successives sous tôle | Indice sur la répétition des baies. Espacements et position sur le plan indéterminés. |
| 9 | Pignon, porte, deux fenêtres, petite ouverture et claire-voie supérieure | Ajustement de la caméra et restitution des cinq percements. |
| 10 | Échelonnement des toitures, plateforme et petit ouvrage à deux pans | Gabarit provisoire de l’atelier. L’ouvrage ponctuel reste à localiser. |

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

Les abscisses des changements de toiture viennent du plan et du profil médian. Les rives, les sommets et les baies sont pointés sur la façade Est. Six volumes restituent le corps haut, trois appentis successifs et deux ateliers à pignon. Le faîtage du corps amont atteint environ **+20,5 m** par rapport au seuil aval. Les faîtages intermédiaires se trouvent à **+10,1 m** et **+6,8 m**. La maquette comprend aussi quatre baies en retrait dans le grand pignon, un bandeau de baies à l’amont et un mur à piliers à l’aplomb probable du belvédère. Les profondeurs de ces baies et des piliers sont conventionnelles. [Vue axonométrique](rendus/axonometrie.png) · [Élévation Est](rendus/est.png)

Le profil médian ne porte pas d’échelle propre. Le rapport vertical retenu est de deux pixels en élévation pour un pixel sur le profil. Le décalage d’origine est ajusté aux deux lignes de toiture des ateliers. Les désaccords aux deux raccords valent −1 et +1 px sur la feuille de travail de 1300 px de large. Le pied apparent est interpolé aux ruptures de pente puis prolongé transversalement sous chaque atelier. Les différences de sol dans la profondeur des bâtiments, la charpente et les raccords cachés restent inconnus.

Les contours verts des contrôles sont extraits des rendus Blender. En plan, ils mettent en évidence l’approximation rectangulaire des ateliers, surtout aux retraits à l’amont et au bord du laboratoire. Sur la façade Est, le petit pignon devant les ateliers reste visible sur le dessin derrière l’auvent restitué d’après les photos 7 et 9. Sa profondeur d’implantation est indéterminée. Le face-à-face du mur à piliers avec la cote locale de 9,92 m page 5 demeure hypothétique. Le laboratoire reste un témoin de mur de hauteur conventionnelle. [Contrôle en plan](rendus/controle-plan-a2.png) · [Contrôle en élévation](rendus/controle-est-a2.png)

## Ajustement et écarts résiduels

L’ajustement combine les six points du pignon proche et le sommet du grand atelier, dont l’A2 fournit une profondeur. Il minimise les résidus de reprojection avec une hypothèse souple de hauteur de prise de vue. Le second faîtage et les deux jambages de la porte restent des contrôles indépendants de la pose.

| Contrôle | Résultat actuel | Interprétation |
|---|---:|---|
| Six points du pignon, image native de 4032 px | RMS **12,05 px**, maximum **15,55 px** | Le calage antérieur limité à cette façade donnait 10,71 px RMS. Le nouveau compromis situe aussi un point en profondeur. |
| Grand faîtage, image de 1008 px | **2,80 px** | Point utilisé pour l’ajustement, observé à (338, 335). |
| Faîtage bas, même image | **9,82 px** | Prévu à (272,1 ; 357,5), observé à (277 ; 349). Il apparaît environ 4,9 px trop à gauche et 8,5 px trop bas. |
| Deux jambages de la porte | **20,1 cm et 8,1 cm** | Écarts entre les abscisses déduites de la photo et celles du plan. La largeur cotée de 2,67 m est utilisée pour la construction. |
| Poteau de l’auvent, image de 1008 px | **4,8 et 4,5 px** en tête et en pied | Ajustement conditionnel à la hauteur de 3,50 m de la page 7 et à l’abscisse supposée du poteau. Le pied se trouve à +0,84 m. |

Dans la version antérieure, les deux sommets photographiés dépassaient la silhouette rendue de 38 et 41 px. Ce contrôle mesurait la distance au pixel opaque le plus proche. La version actuelle permet de comparer directement les positions des faîtages homologues. La focale ajustée vaut 1879 px, la hauteur calculée de l’appareil 2,02 m. Faire varier la hauteur supposée de 1,20 à 2,00 m donne des focales de 1922 à 1844 px. Une façade plane, un point principal centré et une distorsion négligeable sont supposés. [Ajustement et sensibilité](modele/ajustement.json)

Le transfert du calage aux huit autres photographies a été testé par appariement SIFT réciproque à partir du pignon. Il reste entre zéro et deux correspondances par image après filtrage, en dessous des quatre points requis pour une homographie. Les autres vues servent donc à interpréter les formes et leurs cotes locales. Une précision 3D globale reste indéterminée. [Résultats par photographie](modele/recouvrement.json)

## Vérification et reproduction

La scène Blender est en mètres. Les 59 maillages ont des arêtes à deux faces et des volumes signés positifs lors de la génération. Le contrôle porte sur chaque solide. Les jonctions entre solides séparés et la structure intérieure n’ont pas fait l’objet d’une vérification constructive. Le GLB contient 59 maillages. Le fichier Blender comprend également quatre caméras et les trois objets de tracé vectoriel.

Depuis la racine du dépôt, avec Blender 4.3.2 et Python 3.12, exécuter les commandes suivantes. Versions Python utilisées pour le calcul et la comparaison des images : NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0 et PyMuPDF 1.26.6.

```sh
python scripts/ajuster.py
blender -b --python-exit-code 1 -P scripts/construire.py
python scripts/verifier.py
```

Le premier script extrait les contours et ajuste les paramètres. Le second régénère les solides, les caméras, le GLB et les quatre rendus. Le dernier produit les superpositions de la page 9, du plan A2 et de la façade Est.
