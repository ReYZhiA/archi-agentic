# Façade nord — terrain et végétation

**Première intervention à faire** — Reprendre le contact entre le sol bas et le pied du mur, depuis l’angle du bâtiment jusqu’à l’extrémité nord. Aujourd’hui, la ligne est droite et la pierre est dégagée sur toute la longueur. La photo prise du bas montre un pied irrégulier, en partie caché par les herbes. Faire une première comparaison depuis cette vue avant de retoucher le reste de la façade.

![Vue actuelle du mur depuis le palier bas](rendus/mur-nord-bas.png)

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

- [ ] Masquer la végétation. Vérifier en coupe et en vue oblique que le terrain rejoint les deux faces du mur, sans vide, traversée ni pente continue entre les paliers.
- [ ] Vérifier le seuil nord et le plancher du broyeur dans Blender. Pour les solides modifiés, contrôler l’export en mètres avec `sculta inspect --unit m --json` suivi du chemin du fichier. Examiner séparément les pièces et leurs contacts.
- [ ] Réactiver les herbes. Comparer les vues [depuis le bas](rendus/mur-nord-bas.png) et [en oblique](rendus/mur-nord-oblique.png) avec les photos. Le pied doit disparaître par endroits, tout en laissant lire le mur et son raccord au bâtiment.
- [ ] Comparer les [élévations nord](rendus/nord.png) et [sud](rendus/sud.png) au même cadrage. Conserver 30 pixels par mètre pour les PNG, soit 2 160 × 720 pixels. Sur le profil coté, tracer le sol sous les herbes.
- [ ] Mettre à jour la scène, les vues et les pages 1 et 3 du [PDF A3](output/pdf/Bocard-elevations.pdf). Distinguer les raccords estimés des nouvelles mesures éventuelles.
