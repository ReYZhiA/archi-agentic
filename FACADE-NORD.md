# Façade nord — terrain et végétation

[Comparaison depuis le broyeur et coupes](rendus/controle-mur-nord.png) · [Planches A3](output/pdf/Bocard-elevations.pdf)

## Intervention sur la scène de travail

La copie du commit `308f173` conserve les trois scènes de contrôle et les objets communs. Le terrain bas remonte localement de 0 à 11,5 cm au pied du mur. Ces valeurs modélisent des accumulations possibles, sans nouvelle mesure. Le passage du broyeur reste plan au-delà des touffes. Le terrain haut monte de 1,8 % le long du mur vers le nord. Vers l’ouest, une transition de 2 m après le palier amène la pente à 10 %. Ces deux pentes sont des hypothèses de restitution.

La [vue du haut](rendus/mur-nord-haut.png) montre deux rangs de pierres sous le couronnement. La [contre-plongée](rendus/mur-nord-photo.png) reprend approximativement le point de vue de la photo transmise. Les deux caméras supplémentaires sont disponibles dans la scène 03.

La hauteur donnée de **50 cm** est mesurée verticalement entre le terrain haut au bord du mur et le dessus des pierres. Le sommet passe ainsi de +14,48 m près de la façade à +14,66 m à l’extrémité nord. Les 5,91 m entre les niveaux de référence restent inchangés. Le script de contrôle mesure la hauteur au milieu de chacune des 22 pierres, avec une tolérance de 1 mm sur la géométrie numérique.

La collection **05 • Végétation nord** se masque dans la vue et au rendu. Chaque palier porte le groupe de sommets `Densité • herbacées`. Les touffes sont des maillages générés à partir de la même fonction de densité. Pour changer leur implantation, modifier `mask` dans le script de terrain puis régénérer. Les plantes de joints et les mousses sont séparées.

La porte garde ses jambages et son linteau, à 2,92 m au-dessus du seuil. Les deux supports sont positionnés à titre indicatif à gauche de la porte vue du nord, d’après la photo de la page 2. Le couronnement et la saillie des moellons varient localement. Le noyau reste indépendant. Un remplissage de mortier ferme les joints sous la ligne du terrain. Les joints en retrait, les baies hautes et le raccord pierre-bois restent schématiques.

## Vérifications et reproduction

Les contrôles Blender donnent +13,983 m au seuil et +8,077 m au plancher. Sculta trouve un volume fermé pour chaque palier, 741 pierres côté bas, 40 côté haut, 22 au sommet et trois pièces pour le modèle de support. Sur chaque face, 955 sondages horizontaux à 1 mm sous le sol contrôlent le contact jusqu’au départ de la tête nord, avec une tolérance de 1 mm. Les coupes montrent l’enveloppe du mur, sans le détail des joints. Les deux rendus de contrôle du sud ont la même silhouette. La reprise ultérieure du belvédère modifie uniquement le côté sud et sa planche.

Depuis la racine, avec Blender 4.3.2, Sculta et Python avec PyMuPDF, utiliser la scène initiale pour éviter de dupliquer la végétation. Les fichiers de travail passent par `/tmp`. Les commandes remplacent les sorties de cette étude.

```sh
git show 308f173:modele/Bocard-elevations.blend > /tmp/src.blend
python scripts/terrain_mur_nord.py
blender -b /tmp/src.blend -P scripts/mur_nord.py -- test
blender -b /tmp/src.blend -P scripts/mur_nord.py -- bare
blender -b /tmp/src.blend --python-exit-code 1 -P scripts/mur_nord.py
blender -b modele/Bocard-elevations.blend --python-exit-code 1 -P scripts/contacts_mur_nord.py
for piece in bas haut noyau tete moellons arase mortier rive-haute talus raccord supports
do
    sculta inspect --unit m --json "/tmp/$piece.obj"
done
python scripts/controle_mur_nord.py
python scripts/planche_mur_nord.py
blender -b modele/Bocard-elevations.blend --python-exit-code 1 -P scripts/belvedere_elevations.py
python scripts/planche_belvedere.py
python scripts/elevations_epurees.py
```

## Consignes de départ (avant la précision de 50 cm)

**Première intervention à faire** — Reprendre le contact entre le sol bas et le pied du mur, depuis l’angle du bâtiment jusqu’à l’extrémité nord. Aujourd’hui, la ligne est droite et la pierre est dégagée sur toute la longueur. La photo prise du bas montre un pied irrégulier, en partie caché par les herbes. Faire une première comparaison depuis cette vue avant de retoucher le reste de la façade.

[Vue initiale du mur](https://github.com/ReYZhiA/archi-agentic/blob/308f173/rendus/mur-nord-bas.png)

## Fichier de travail et références

Ouvrir [Bocard-elevations.blend](modele/Bocard-elevations.blend) dans Blender 4.3.2. Les trois scènes partagent les mêmes objets. Travailler dans ce fichier et conserver la maquette de base. Le script de reconstruction de la maquette de base ne contient pas les retouches de cette copie.

| Vue dans Blender | Ce qu’il faut vérifier |
|---|---|
| 03 • Mur nord depuis le bas | Comparer avec la photo 2. Observer la ligne de sol, les touffes devant la pierre et la silhouette du couronnement. |
| 02 • Mur nord en vue oblique | Comparer avec la photo 1. Vérifier le palier haut, la porte et le retour du mur contre la façade. |
| 01 • Élévations nord et sud | À l’image 1, contrôler le dénivelé et la tranche du mur. À l’image 2, vérifier que le sud est resté intact. |

Les [deux photos du mur figurent en page 3](output/pdf/Bocard-elevations.pdf#page=3). La [planche A2](<sources/A2 Laverie.pdf>) donne le tracé en plan. La [photo de la porte, page 2 du Bocard](sources/Bocard.pdf#page=2) montre les rapports entre le seuil, les moellons et l’ossature bois.

## Repères à conserver

Les altitudes sont en mètres, avec le seuil est de la halle à ±0,00. Le mur s’avance vers le nord, perpendiculairement à la façade. En regardant le bâtiment depuis le nord, le palier haut est à droite et le broyeur à gauche.

| Repère | Valeur de travail | Origine et limite |
|---|---:|---|
| Seuil nord | +13,98 m | Niveau du corps haut, contrôlé avec les cotes de la porte et du faîtage. |
| Plancher du broyeur | +8,08 m | Niveau intérieur repris pour situer le palier bas extérieur. |
| Dénivelé près de la façade | ≈ 5,9 m | Différence des deux niveaux prolongés jusqu’au mur. Le pied et le couronnement restent à relever. |
| Longueur et épaisseur du mur | ≈ 9,9 m et 0,51 m | Double trait de l’A2, entre les abscisses 392,21 et 399,95 sur la planche ramenée à 1 300 pixels de large. |

## Ordre des retouches

1. **Modeler le terrain nu.** Dans la collection `01  •  Terrain nord estimé`, partir de `Nord • Fosse et broyeur` en bas et de `Nord • Porte haute` en haut. Ajouter des points de contrôle localement sur la surface et son bord. Adoucir les changements de pente de chaque côté du mur avec des courbes de Bézier à poignées alignées ou un lissage local des sommets. Garder les arêtes de coupe verticales et le seuil fixes. Le lissage des normales seul laisserait une silhouette anguleuse.
2. **Reprendre le pied du mur.** Travailler d’abord sans végétation. Faire varier doucement le contact avec les premières assises là où la photo 2 suggère une accumulation de terre. Conserver un passage dégagé côté broyeur. Là où le pied est invisible, garder le niveau de référence et utiliser la végétation pour l’occultation. Éviter de déduire une pente précise de la hauteur des herbes.
3. **Végétaliser par plages.** Créer une collection masquable pour les herbes, les mousses et les plantes de joints. Peindre un masque de densité au sol, plus fourni dans l’angle et irrégulier le long du mur. Varier hauteur, inclinaison et teinte des touffes. D’après la photo 1, réserver quelques plaques de mousse et de petites plantes aux joints et aux pierres du dessus. Laisser des parties de maçonnerie dégagées et maintenir la porte libre.
4. **Affiner le bâti.** Comparer le couronnement et les assises à la photo 2, puis le passage de la pierre au bardage à la photo 1. Varier les joints et les arêtes localement. Garder le noyau du soutènement indépendant du parement et du terrain. Recaler les ouvertures et les supports d’isolateurs visibles sur les photos avant de les détailler.

## Contrôle avant publication

- [x] Masquer la végétation. Vérifier en coupe et en vue oblique que le terrain rejoint les deux faces du mur, sans vide, traversée ni pente continue entre les paliers.
- [x] Vérifier le seuil nord et le plancher du broyeur dans Blender. Pour les solides modifiés, contrôler l’export en mètres avec `sculta inspect --unit m --json` suivi du chemin du fichier. Examiner séparément les pièces et leurs contacts.
- [x] Réactiver les herbes. Comparer les vues [depuis le bas](rendus/mur-nord-bas.png) et [en oblique](rendus/mur-nord-oblique.png) avec les photos. Le pied doit disparaître par endroits, tout en laissant lire le mur et son raccord au bâtiment.
- [x] Comparer les [élévations nord](rendus/nord.png) et [sud](rendus/sud.png) au même cadrage. Conserver 30 pixels par mètre pour les PNG, soit 2 160 × 720 pixels. Sur le profil coté, tracer le sol sous les herbes.
- [x] Mettre à jour la scène, les vues et les pages 1 et 3 du [PDF A3](output/pdf/Bocard-elevations.pdf). Distinguer les raccords estimés des nouvelles mesures éventuelles.
