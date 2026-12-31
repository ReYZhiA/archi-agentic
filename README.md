# archi-agentic

[20 photographies originales du Bocard](sources/photos/) · [Plan interactif des 20 photos](output/pdf/Bocard-plan-20-photos.pdf) · [Plan des 9 stations de relevé](rendus/plan-prises-de-vue.png) · [Inventaire et correspondances Blender](sources/photos/inventaire.csv)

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
