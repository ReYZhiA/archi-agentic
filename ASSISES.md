# Le Bocard · Raccord du bâti au terrain

[Scène Blender corrigée](modele/Bocard-assises.blend) · [État de départ](modele/Bocard-assemblages.blend) · [Plan des prises de vue](output/pdf/Bocard-plan-20-photos.pdf)

La scène **01 • Topographie générale** conserve les emprises du bâtiment et le zéro de la halle. Les volumes du terrain ont été découpés au droit des dalles et maçonneries. Les courbes de niveau ont été recalculées sur les surfaces extérieures. Les couleurs et les hauteurs des vestiges restent conventionnelles.

| Secteur | Avant | Après |
|---|---|---|
| Muret nord | ![Muret initial](rendus/assises-muret-avant.png) | ![Muret remonté](rendus/assises-muret-apres.png) |
| Vestiges | ![Partie haute enterrée](rendus/assises-vestiges-avant.png) | ![Vestiges en redans](rendus/assises-vestiges-apres.png) |

## Lecture des photographies

Les photographies orientent les choix de restitution. Les altitudes proviennent de la maquette et des relevés existants. Les parties enterrées ne sont pas visibles sur les photographies.

| Photos originales | Observation et traduction dans la scène |
|---|---|
| [01](sources/photos/01-halle-pignon-aval.jpg) · [03](sources/photos/03-halle-angle-aval.jpg) · [04](sources/photos/04-halle-long-pan-amont.jpg) · [05](sources/photos/05-halle-vue-haute.jpg) | La pente du parvis rejoint le seuil et le chemin longe les baies. Maintien du zéro de la halle et du niveau +0,57 m côté auvent. Le terrain s’arrête contre les 49 pierres du mur L qui retient le chemin. |
| [02](sources/photos/02-auvent-entree.jpg) · [07](sources/photos/07-plateforme-sud-auvent.jpg) | La dalle et les murets restent visibles devant les socles de l’auvent. Le lit de la dalle découverte est ramené à sa sous-face, à +0,835 m pour une surface à +0,975 m. |
| [06](sources/photos/06-plateforme-sud.jpg) | Le bord de la plateforme reste lisible entre les pignons. La terre épouse la sous-face de la plateforme A et les retours des pignons. |
| [08](sources/photos/08-belvedere-cour.jpg) · [09](sources/photos/09-belvedere-versant.jpg) · [10](sources/photos/10-belvedere-face-aval.jpg) | La pente latérale rejoint le palier arrière. Conservation du pied aval à +2,138 m et de la jonction pierre-brique à +8,138 m. Les deux soubassements occupent leurs réservations dans le sol. Le second mur amont reste une hypothèse. |
| [11](sources/photos/11-bois-acces.jpg) · [12](sources/photos/12-bois-vers-amont.jpg) · [13](sources/photos/13-bois-vers-aval.jpg) | Les trois vues permettent de repérer le raccord du sentier au bois et la trémie ouverte. La rive du terrain a été ajustée à l’accès amont, sans déplacer le platelage ni combler la trémie. |
| [14](sources/photos/14-seuil-haut.jpg) · [15](sources/photos/15-muret-vers-aval.jpg) · [16](sources/photos/16-muret-contreplongee.jpg) · [17](sources/photos/17-muret-vue-large.jpg) | Le seuil reste dégagé à +13,983 m. Les 78 pierres du mur I suivent le palier haut avec une émergence de 0,50 m, selon [l’étude du soutènement](FACADE-NORD.md). La pente de 1,8 % est estimée. La position et la longueur de 6,50 m sont celles de la scène des quatre façades. L’étude locale des élévations utilise une autre implantation. |
| [18](sources/photos/18-corps-haut-gradins.jpg) · [19](sources/photos/19-vestiges-nord.jpg) · [20](sources/photos/20-ensemble-versant.jpg) | Les vues montrent les gradins, les vestiges sur la pente et le versant d’ensemble. Les trois tronçons du plan A2 reposent désormais sur la pente. La restitution en redans et l’émergence voisine de 1 m sont indicatives. La végétation masque les pieds des murs. |

## Contrôles sur la copie réouverte

- **160 paires terrain–bâti au-dessus de 1 cm³ avant, aucune après.** La somme des volumes communs des 160 paires passe de 35,449 m³ à environ 0,515 cm³. Le plus grand résidu individuel est de 0,271 cm³. Aucun nouveau conflit supérieur au seuil parmi les autres paires du bâti.
- **153 contacts directs avec le terrain** et sept pierres de couronnement en contact avec le rang inférieur. Le [journal par pièce](modele/audit-assises.json) fournit le jeu minimal et les volumes en mètres et mètres cubes. Ce contrôle géométrique ne dimensionne pas les fondations.
- **29 851 sondages de façade** et **3 196 contrôles de niveau**. Pour 165 sondages au belvédère, le sol porteur comprend la maçonnerie. Le test vérifie chaque contact vertical à 1 mm près avant de compter le soubassement ou le bandeau. Les [résultats](modele/controle-assises.json) conservent aussi les écarts mesurés sur la terre seule.
- **1 094 maillages** vérifiés avec et sans modificateurs. Sculta confirme que le terrain est fermé, sans arête libre ni non-manifold. Le terrain est d’un seul tenant. Les tolérances indiquent la cohérence numérique de la scène, pas la précision du relevé sur site.

## Reproduction

Utiliser l’environnement Blender, Sculta et Manifold décrit dans le [README](README.md#assemblages-et-halle-aval). La première commande régénère la copie et son audit. La deuxième rouvre le fichier pour contrôler les géométries enregistrées. Les deux dernières produisent les vues comparatives.

```sh
BOCARD_LIBS=/tmp/boc311 blender -b modele/Bocard-assemblages.blend --python-exit-code 1 -P scripts/assises_site.py
BOCARD_LIBS=/tmp/boc311 blender -b modele/Bocard-assises.blend --python-exit-code 1 -P scripts/assises_site.py -P scripts/verifier_facades.py -- --verifier
blender -b modele/Bocard-assemblages.blend --python-exit-code 1 -P scripts/vues_assises.py
blender -b modele/Bocard-assises.blend --python-exit-code 1 -P scripts/vues_assises.py
```
