# Modèles de cscnightclub

Tout ce qui se trouve dans `src/main/resources/assets`, `data` et les deux fichiers `cscnightclub_*.json` est **écrit par script**. Ne rien retoucher à la main : modifier la famille, puis relancer `genere.py`.

Il faut Python 3 avec `numpy`, `Pillow` et `mapbox_earcut`.

```
cd tools
python -X utf8 genere.py                         # écrit tout, vérifie, donne les triangles
```

## Les fichiers

| Fichier | Rôle |
| --- | --- |
| `modeles_<famille>.py` | une famille de modèles. `genere.py` prend tous ceux qu'il trouve |
| `registre.py` | les trois déclarations : `matiere`, `bloc`, `ensemble` |
| `atelier.py` | la classe `Forme` : pavés, faces, tubes, avec leurs textures |
| `textures.py` | aides pour dessiner les textures |
| `textes.json` | textes FR et EN qui ne viennent pas d'un modèle |
| `decoupe.py` | coupe un grand dessin en morceaux d'un bloc, sans trou ni face en double |
| `genere.py` | assemble les familles et écrit modèles, états, textes, recettes, butins, listes de blocs |
| `rig_blocs.json` | **sortie** : blocs à écrire dans le monde, par modèle et par orientation |
| `triangles.json` | **sortie** : triangles de chaque état de bloc |

## Ajouter une famille

Créer `modeles_bar.py`, par exemple, et y déclarer ses objets. Rien d'autre à modifier.

```python
from atelier import Forme
from registre import matiere, bloc, ensemble

matiere('bar_dessus', mon_image)          # numpy ou PIL, côté puissance de 2
ensemble('comptoir', [forme], boites, 'Comptoir', 'Bar counter', groupe=lambda x, y, z: 'bas' if y == 0 else 'haut')
```

- **Unités** : 16 pixels = 1 bloc. L'avant regarde le nord (z négatif). Le bloc central va de 0 à 16.
- **`bloc`** : un objet qui tient dans un bloc.
- **`ensemble`** : un objet de plusieurs blocs, posé et repris d'un seul geste. Dessiner d'une seule pièce, le script découpe.
- `boites` : la collision. **Elle dit aussi quelles cases l'objet occupe** : une case sans boîte n'existe pas, et le dessin qui y passe est rattaché à une voisine.
- `groupe` : répartit les cases entre plusieurs blocs Minecraft ; 32 cases au plus par groupe, soit 128 états.
- `libres` : cases sans collision. Elles portent toujours une enceinte, mais ni un joueur ni le rayon du moteur son ne s'y arrêtent.
- `pose` : `sol`, `angle` (cherche deux murs) ou `etage` (se met au-dessus de `suite`, puis de lui-même).
- `diagonale=True` : `facing=north` veut dire nord-est, et ainsi de suite.
- Les noms de matières, de blocs et d'ensembles sont communs à toutes les familles : un doublon arrête le script.

## Règles

- Pas de bloc à données, 128 états par bloc au plus.
- Un dessin peut dépasser de sa case de 9 pixels au plus. Au-delà, le script s'arrête : ajouter une case, sinon le morceau disparaîtrait à l'écran.
- Une surface qui porte doit être un bloc plein, dessus exactement à 16.
- Aucun nom de marque ni logo, dans les textures comme dans les textes.
- Après un changement : `genere.py`, le contrôle, une image regardée, puis les tests du serveur.

## Tests du serveur

```
./gradlew runGameTestServer
```

L'essai avec les vraies enceintes demande une copie des deux jars installés : `libs/pacraft-installe.jar` et `libs/rackworks-installe.jar`. Elles ne se livrent pas et n'entrent pas dans git. Sans elles, l'essai écrit « NON FAIT » dans le journal et passe : lire les lignes `[F1]`.

`BUILD SUCCESSFUL` ne prouve rien : un serveur qui ne démarre pas le donne aussi. Chercher `All N required tests passed` dans le journal.
