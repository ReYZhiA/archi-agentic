# archi-agentic

## Sources de la reconstruction 3D

[Document de référence du bâtiment sur Google Drive](https://drive.google.com/file/d/1xb47hoHG-kNzWxseA854NPNzR44DSY8Q/view?usp=drivesdk)

[Copie originale du PDF dans le dépôt](sources/Bocard.pdf) · 10 pages. La première contient le plan annoté du bâtiment 6 au 1/300. Les neuf suivantes contiennent les photographies annotées.

[Planche A2 de la Laverie](<sources/A2 Laverie.pdf>) · Plan d’ensemble au 1/200, profil longitudinal et façade Est au 1/100. Les [paramètres tirés de la planche](modele/laverie.json) documentent la révision des toitures et des niveaux.

## Aperçu du bâtiment

[Comparaison photo et maquette (JPEG)](rendus/Bocard-preview.jpg) · [Version 3D texturée (GLB)](modele/Bocard-textured.glb)

La photographie de la page 9 est rectifiée et projetée sur le pignon Est. Les pages 8 et 10 fournissent deux échantillons de couverture. Leur répartition et leur échelle de répétition sont indicatives. Les autres façades conservent des matériaux simplifiés. Pour régénérer cette présentation après la construction de la scène, exécuter `python scripts/apercu.py` depuis la racine du dépôt, avec Pillow et les dépendances du rapport.

## Maquette métrique

[Scène Blender modifiable](modele/Bocard.blend) · [Export GLB](modele/Bocard.glb) · [Paramètres JSON](modele/releve.json)

Le [rapport de reconstruction](RAPPORT.md) contient les contrôles sur images, les incertitudes de chaque volume et les commandes de reproduction.
