# Reconstruction du Bocard, bâtiment 6

Le modèle est exploitable comme étude volumétrique en mètres. Le pignon de la halle concentre les contraintes les mieux établies. La superposition montre que les égouts, le faîtage et les baies suivent la photographie. Deux pignons à l’arrière de l’auvent dépassent encore de la silhouette calculée. [Superposition sur la page 9](rendus/superposition-p9.jpg)

## Inventaire de l’original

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

## Géométrie et hypothèses

Le SVG conserve les limites du trait gris de l’original dans le repère de la page. Les masses 3D suivent aussi les reprises manuscrites du plan. Elles s’écartent localement du tracé Archicad, notamment au laboratoire, au belvédère et à l’auvent. Les axes X et Y du modèle suivent respectivement la droite et le haut de la feuille. Le seuil central du pignon définit le zéro vertical. [Contours extraits](modele/contours.svg) · [Paramètres et provenance](modele/releve.json)

Les axes des travées en X sont ajustés aux cinq cotes avec un rappel faible à l’échelle imprimée. En Y, la longueur manuscrite de 13 m fixe la profondeur entre les deux bords de la halle. L’échelle locale correspondante est de 0,08125 m par pixel dans la vue de travail de 1450 px de large, contre 0,06145 m par pixel d’après le 1/300 imprimé. Le modèle donne priorité à la cote manuscrite sur cet intervalle. Ailleurs en Y, le coefficient de 0,063 est supposé. L’enveloppe vectorisée ainsi transformée s’étend sur environ 66,5 × 36,7 m. Ces dimensions hors tout sont des estimations.

La halle est associée au rectangle coté 19,7 × 13 m. La baie de 2,67 m, repérée à 3,90 m de l’extrémité du mur, permet de tester cette association. Les deux égouts sont supposés de niveau et le faîtage centré. La différence de hauteur entre les pieds gauche et droit vaut alors 0,57 m. Le sol est modélisé localement devant le pignon. Les épaisseurs de paroi et de toiture, les sections de montants et l’arrière de la halle sont des hypothèses modifiables.

La collection bleue regroupe les ailes dont l’implantation en hauteur est moins contrainte. Les faîtages, les jonctions et le niveau du terrain entre les ailes restent incertains. Le laboratoire est représenté par un témoin de mur de hauteur conventionnelle. Le belvédère figure dans le contour. Les intérieurs, le relief général, la cheminée en élévation et les détails invisibles restent indéterminés. [Vue axonométrique](rendus/axonometrie.png) · [Vue de dessus](rendus/dessus.png)

## Ajustement et écarts résiduels

| Contrôle | Résultat | Interprétation |
|---|---:|---|
| Six points du pignon, page 9 | RMS **10,71 px** à 4032 px de large, maximum **12,85 px** | Erreur d’ajustement des points utilisés pour la caméra, soit 2,68 px RMS dans la superposition réduite à 1008 px. |
| Deux jambages de la porte, exclus du calage de la caméra | Écarts horizontaux de **18,7 cm** et **6,3 cm** | La largeur inférée de la photo vaut environ 2,55 m. La maquette reprend la largeur cotée de 2,67 m. |
| Sommet et pied du poteau de l’auvent | **85,5 et 97,2 px** avant correction, puis **6,3 et 5,8 px** à 1008 px de large | Résultat conditionnel à l’association du poteau avec celui de 3,50 m page 7 et à son abscisse sur le plan. Le niveau du sol ajusté vaut +1,12 m. |
| Deux sommets de toiture à l’arrière-plan | **38 et 41 px** à 1008 px de large | Distance à la silhouette opaque la plus proche aux pixels (277, 349) et (338, 335). La position et la hauteur des volumes en retrait restent à déterminer. |
| Cinq longueurs horizontales imposées | Écart maximal inférieur à **2 mm** | Résidu numérique sur les contraintes de construction. La précision du relevé original est inconnue. |

La caméra utilise un modèle sténopé avec pixels carrés et point principal au centre. Un premier ajustement libre donnait 5,79 px RMS mais plaçait l’appareil sous le niveau du seuil, ce qui apparaissait dans le rendu. Une hauteur supposée de 1,60 m, avec un poids correspondant à 0,35 m, donne une hauteur ajustée de 1,43 m et une focale de 2045 px. Faire varier l’hypothèse entre 1,20 et 2,00 m donne des focales de 2186 à 1900 px et des RMS de 10,05 à 11,41 px. Ce test illustre l’ambiguïté d’une pose fondée sur une seule façade. [Résultats numériques](modele/ajustement.json)

Le transfert du calage aux huit autres photographies a été testé par appariement SIFT réciproque à partir du pignon. Il reste entre zéro et deux correspondances par image après filtrage, en dessous des quatre points requis pour une homographie. Les autres vues servent donc à interpréter les formes et leurs cotes locales. Une précision 3D globale reste indéterminée. [Résultats par photographie](modele/recouvrement.json)

## Vérification et reproduction

La scène Blender est en mètres. Les 58 maillages ont des arêtes à deux faces et des volumes signés positifs lors de la génération. Le contrôle porte sur chaque solide. Les jonctions entre solides séparés et la structure intérieure n’ont pas fait l’objet d’une vérification constructive. Les deux contours restent éditables comme courbes dans le fichier Blender.

Depuis la racine du dépôt, avec Blender 4.3.2 et Python 3.12, exécuter les commandes suivantes. Versions Python utilisées pour le calcul et la comparaison des images : NumPy 2.3.5, SciPy 1.17.0, OpenCV 5.1.0 et PyMuPDF 1.26.6.

```sh
python scripts/ajuster.py
blender -b --python-exit-code 1 -P scripts/construire.py
python scripts/verifier.py
```

Le premier script extrait les contours et ajuste les paramètres. Le second régénère les solides, les caméras, le GLB et les trois rendus. Le dernier compare le rendu perspectif à la photographie originale extraite du PDF.
