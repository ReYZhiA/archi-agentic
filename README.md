# archi-agentic

[20 photographies originales du Bocard](sources/photos/) · [Plan interactif des 20 photos](output/pdf/Bocard-plan-20-photos.pdf) · [Plan des 9 stations de relevé](rendus/plan-prises-de-vue.png) · [Inventaire et correspondances Blender](sources/photos/inventaire.csv)

## Calage des 20 vues du site

[Maquette avec les originaux intégrés](modele/Bocard-20-photos.blend) · [Comparer les 20 rendus aux photos](rendus/calage/index.html) · [Repères et paramètres](modele/calage-20-photos.json) · [Audit des solides et des appuis](modele/audit-20-photos.json) · [Sondages des façades](modele/controle-20-photos.json)

Dans Blender, sélectionner une scène **Photo 01** à **Photo 20**. Chaque scène possède sa caméra et conserve le format de la photo. Les collections du bâti et du terrain sont partagées. Pour vérifier le calage, entrer en vue caméra avec le zéro du pavé numérique puis activer **Images de fond** dans les propriétés de la caméra. Le cliché intégré apparaît au premier plan à 40 %. F12 rend uniquement la géométrie. Le comparateur local propose aussi un volet mobile et une superposition avec les repères.

La copie part de Bocard-assises. Les reprises concernent notamment la trémie et sa dépendance, les baies de la halle, le pignon de l’auvent, les ateliers, la lucarne, les tôles, le belvédère, le platelage et les maçonneries nord. Les parements, les ferrures et les prolongements de terrain sont des interprétations visuelles. Les ouvertures sont pratiquées dans les maillages. Les détails ajoutés sont regroupés dans la collection 05.

Les JPEG ne fournissent pas de focale exploitable. Le calage utilise une projection perspective sur un capteur virtuel de 36 mm, des correspondances manuelles avec la maquette en mètres et des estimations de station. Les vues 01, 03 et 05 sont ajustées ensemble sur la trémie, les vues 16 et 17 partagent une station et la vue 13 reprend un décentrement horizontal. La distorsion optique n’est pas modélisée.

Sur les 160 repères photographiques, l’écart médian est de 7,0 px pour un grand côté ramené à 480 px. La dernière correspondance de chaque vue est exclue du calcul numérique puis contrôlée avec les autres. Ces écarts servent au diagnostic visuel, car les photos ont aussi servi à modifier la géométrie. Les vues 14 et 19 restent les moins bien calées en médiane. Le comparateur décrit les limites par vue. Les arbres, le village et le paysage lointain sont hors maquette.

Reproduction avec Blender 4.3, Sculta et manifold3d 4.0 installé pour le Python de Blender dans le dossier indiqué par `BOCARD_LIBS`. La première commande régénère la copie photo à partir de la version Assises.

```sh
export BOCARD_LIBS=/tmp/boc311  # adapter au dossier contenant manifold3d
FINAL=1 SIZE=1280 blender -t 8 -b modele/Bocard-assises.blend --python-exit-code 1 -P scripts/photos_site.py
blender -t 8 -b modele/Bocard-20-photos.blend --python-exit-code 1 -P scripts/verifier_photos.py
python3 scripts/comparer_site.py
```

## Terrain et assises du bâti

[Maquette corrigée](modele/Bocard-assises.blend) · [Comparaisons et justification par les 20 photos](ASSISES.md) · [Les 160 contacts](modele/audit-assises.json) · [Sondages des façades](modele/controle-assises.json)

La scène 01 reprend la version Assemblages. Le terrain épouse les maçonneries et les dalles. Les 160 intersections de plus de 1 cm³ ont été résolues. Le couronnement nord suit le palier à 50 cm au-dessus du sol. Les trois vestiges suivent la pente sur leur emprise du plan A2, avec des hauteurs estimées.

## Assemblages et halle aval

[Ouvrir la maquette révisée](modele/Bocard-assemblages.blend) · [Vue initiale](rendus/halle-quatre-facades.png) · [Vue révisée](rendus/halle-assemblages.png) · [Audit par paire](modele/assemblages.json) · [Contrôle des façades](modele/controle-assemblages.json)

La scène **01 • Topographie générale** s’ouvre sur la halle. La caméra **SITE • ensemble** permet de retrouver la vue générale. La collection 04 regroupe les 339 solides ajoutés d’après les photos 01, 03 et 04. Les ouvertures suivent les paramètres de la maquette. La largeur des voliges, la répartition des tôles, leur ondulation et les sections des menuiseries sont interprétées. Ces détails ne donnent aucune garantie de précision supplémentaire sur les cotes du relevé.

| Contrôle en scène 01 | Quatre façades | Assemblages |
|---|---:|---:|
| Objets maillés, terrain compris | 755 | 1 094 |
| Paires du bâti se recoupant de plus de 1 cm³, sans modificateurs | 614 | 0 |
| Même test avec les modificateurs actifs | 615 | 0 |
| Paires impliquant le terrain au même seuil | 160 | 160 |
| Sondages valides en façade | 29 851 | 29 851 |

Les réservations, coupes et ajustements portent sur 293 pièces. Sept biseaux qui écrasaient des faces de garde-corps sont désactivés. Les contrôles portent sur les volumes communs, les arêtes, l’orientation et les faces de moins de 10⁻⁹ m². Le comptage inclut les encastrements d’origine et distingue les intersections avec le terrain, notamment les fondations. Il ne valide ni la structure ni la conformité de chaque détail au bâtiment réel. Les autres scènes partagent une partie des objets du bâti. Seule la scène 01 a été contrôlée.

Pour reconstruire la copie avec Blender 4.3.2, utiliser Sculta dans le PATH et le module Manifold compatible avec Python 3.11 de Blender. La commande de reconstruction remplace la copie et son audit.

```sh
python -m pip install --target /tmp/boc311 --python-version 3.11 --only-binary=:all: --no-deps manifold3d==4.0.0
BOCARD_LIBS=/tmp/boc311 blender -b modele/Bocard-quatre-facades.blend --python-exit-code 1 -P scripts/assemblages.py
blender -b modele/Bocard-assemblages.blend --python-exit-code 1 -P scripts/verifier_facades.py
```

## Élévations nord et sud

[Planche épurée A3 au 1/200](output/pdf/Bocard-elevations-epurees.pdf) · [Belvédère vu du bas](rendus/belvedere-aval.png) · [Maquette Blender](modele/Bocard-elevations.blend)

Le sol du belvédère atteint **+8,14 m** au départ des briques. La ligne pointillée de l’élévation sud indique le plateau derrière le talus. Le terrain devant le mur aval reste à +2,14 m. La pente à gauche sur la photo est estimée.

## Façade nord du Bocard

[Scène Blender avec soutènement](modele/Bocard-elevations.blend) · [Comparaison du pied du mur et coupes](rendus/controle-mur-nord.png) · [Planches A3 au 1/200](output/pdf/Bocard-elevations.pdf)

[Murette depuis le haut](rendus/mur-nord-haut.png) · [Contre-plongée](rendus/mur-nord-photo.png) · [Depuis le broyeur](rendus/mur-nord-bas.png) · [Vue oblique](rendus/mur-nord-oblique.png) · [Nord](rendus/nord.png) · [Sud](rendus/sud.png) · [Méthode et contrôles](FACADE-NORD.md)

La scène issue de `work` au commit `308f173` conserve les deux paliers. Le dessus de la murette suit le sol haut à 50 cm au-dessus de celui-ci. La pente du terrain a été adoucie d’après la photographie prise du bas. La collection 05 permet de masquer les herbes, les mousses et les plantes des joints. Le profil en page 1 suit le sol nu. La page 3 compare la restitution aux deux photographies. Cette étude du soutènement reste indépendante de la maquette des quatre façades ci-dessous.

## Relief extérieur et vues des quatre côtés

[Maquette Blender](modele/Bocard-quatre-facades.blend) · [Carnet A3](output/pdf/Bocard-topographie.pdf) · [Vues PNG](output/Bocard-vues.zip)

[Élévations nord et sud au 1:100 sur A1](output/pdf/Bocard-elevations-nord-sud.pdf) · [Avant et après](rendus/topographie/controle-facades.png) · [Profil des cuves](rendus/topographie/controle-cuves.png) · [Version précédente](modele/Bocard-topographie-nord.blend)

![Élévations nord et sud](rendus/Bocard-elevations-nord-sud.png)

La scène **01 • Topographie générale** présente le terrain avec des courbes de niveau tous les mètres. Les élévations sont orthographiques et à la même échelle. Les vues en transparence superposent une seconde passe sans terrain. Les pentes sont interprétées à partir des photos et des cotes disponibles.

## Reprendre le projet sur un autre PC

[Télécharger la branche work en ZIP](https://github.com/ReYZhiA/archi-agentic/archive/refs/heads/work.zip), puis extraire le dossier entier. Pour conserver l’historique et récupérer les prochaines mises à jour, utiliser Git à la place du ZIP.

```sh
git clone --branch work https://github.com/ReYZhiA/archi-agentic.git
cd archi-agentic
```

Ouvrir [Bocard-quatre-facades.blend](modele/Bocard-quatre-facades.blend) dans Blender (version testée 4.3.2) pour modifier la maquette. La version antérieure est consultable dans [Bocard.glb](modele/Bocard.glb). Le GLB texturé et la comparaison photo illustrent une version antérieure.

Le [rapport](RAPPORT.md) documente la maquette de base, ses contrôles et les outils nécessaires pour la reconstruire. Les trois PDF de référence sont regroupés dans [sources](sources/).

## Sources de la reconstruction 3D

[Document de référence du bâtiment sur Google Drive](https://drive.google.com/file/d/1xb47hoHG-kNzWxseA854NPNzR44DSY8Q/view?usp=drivesdk)

[Copie originale du PDF dans le dépôt](sources/Bocard.pdf) · 10 pages. La première contient le plan annoté du bâtiment 6 au 1/300. Les neuf suivantes contiennent les photographies annotées.

[Planche A2 de la Laverie](<sources/A2 Laverie.pdf>) · Plan d’ensemble au 1/200, profil longitudinal et façade Est au 1/100. Les [paramètres tirés de la planche](modele/laverie.json) documentent la révision des toitures et des niveaux.

[Relevé complémentaire, pages 15 à 29](sources/Bocard-pages-15-29.pdf) · Vues cotées des ateliers, de l’auvent, des escaliers et de la fosse. [Cotes transcrites](modele/releve-interieur.json) · [Outil de repérage sur le plan A2](rendus/reperage-interieurs.html) · [Les 15 pointages transmis](modele/pointages-interieurs.json)

## Aperçu du bâtiment

[Comparaison photo et maquette (JPEG)](rendus/Bocard-preview.jpg) · [Version 3D texturée (GLB)](modele/Bocard-textured.glb)

La photographie de la page 9 est rectifiée et projetée sur le pignon Est. Les pages 8 et 10 fournissent deux échantillons de couverture. Leur répartition et leur échelle de répétition sont indicatives. Les autres façades conservent des matériaux simplifiés. Pour régénérer cette présentation après la construction de la scène, exécuter `python scripts/apercu.py` depuis la racine du dépôt, avec Pillow et les dépendances du rapport.

## Maquette métrique

[Scène Blender modifiable](modele/Bocard.blend) · [Export GLB](modele/Bocard.glb) · [Paramètres JSON](modele/releve.json)

[Élévations et profils des sols au 1/200 sur A3](output/pdf/Bocard-elevations.pdf) · [Nord](rendus/nord.png) · [Sud](rendus/sud.png) · [Est](rendus/est.png)

Dans la [copie Blender avec terrain](modele/Bocard-elevations.blend), l’image 1 sélectionne la caméra nord et l’image 2 la caméra sud. Les deux collections de terrain représentent les abords des façades. Le profil de l’A2 et les photos cotées guident les raccords estimés entre les accès. Le zéro correspond au seuil de la halle. Les planches distinguent les sols intérieurs du terrain extérieur.

Les scènes 02 et 03 de cette copie montrent le soutènement nord [en oblique](rendus/mur-nord-oblique.png) et [depuis le bas](rendus/mur-nord-bas.png). La page 3 du PDF compare la maquette aux deux photos du mur. Le double trait transversal de l’A2 donne environ 9,9 m de longueur et 0,51 m d’épaisseur. Le dénivelé estimé de 5,9 m suppose que le palier haut prolonge le seuil nord et que le palier bas rejoint le sol du broyeur. La hauteur du couronnement et le détail des pierres restent à relever.

Cette copie conserve le vestige du laboratoire hors rendu, car son altitude est inconnue. Un retour de maçonnerie estimé ferme les 40 cm entre le soubassement du grand atelier et la halle. La scène d’origine reste inchangée.

[Grand pignon](rendus/interieur-grand-pignon.png) · [Ateliers des cuves et du broyeur](rendus/interieur-ateliers-amont.png) · [Fosse et passerelle sud](rendus/interieur-fosse.png) · [Détails métriques des escaliers](modele/Bocard-escaliers.glb)

[Vues de l’auvent, côté sud](rendus/auvent-cote-sud.png) · [Auvent, face Est](rendus/auvent-face-est.png) · [Corps haut, façade nord](rendus/corps-haut-nord.png) · [Corps haut, façade sud](rendus/corps-haut-sud.png) · [Plateforme et escalier sud](rendus/acces-sud.png) · [Coupe de l’entrée basse](rendus/seuil-sud.png) · [Comparaison avec la photo 26](output/pdf/Bocard-facade-sud.pdf)

Le [rapport de reconstruction](RAPPORT.md) contient les contrôles sur images, les incertitudes de chaque volume et les commandes de reproduction.
