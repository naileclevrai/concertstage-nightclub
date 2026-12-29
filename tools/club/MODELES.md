# Fiche de pose des modèles du décor

Écrite par `fiche_md.py`. Tous dans `cscnightclub:`. `facing` = devant du meuble, donc dos au mur opposé. `left=true` quand le même rang continue du côté horaire de `facing` (à l'est si `facing=north`), `right` de l'autre côté ; false = le modèle dessine son bout.

## Un bloc

| Bloc | Propriétés | Lumière | Triangles | Hauteur | Pose, variantes |
|---|---|---|---|---|---|
| `poteau_file` | facing, left, right | 0 | 136 à 144 | 1 | un poteau, deux sangle_file, un poteau ; collision de 1,5 |
| `sangle_file` | facing | 0 | 4 | 1 |  |
| `plafonnier_perigee` | facing | 11 | 274 | 1 | sous le plafond, case d'air |
| `penderie` | facing, left, right, kind 0-2 | 0 | 108 à 206 | 2 blocs, laisser l’air au-dessus | tringle le long du rang ; 0 et 1 manteaux, 2 cintres vides |
| `table_fouille` | facing, left, right | 0 | 16 à 76 | 1 |  |
| `casiers_club` | facing, left, right, kind 0-1 | 0 | 16 à 20 | 2 blocs, laisser l’air au-dessus | 0 (101 à 108), 1 (109 à 116) |
| `vasque_perigee` | facing, left, right | 9 | 118 à 142 | 2 blocs, laisser l’air au-dessus | miroir éclairé compris : pas de bloc miroir à part |
| `armoire_pharmacie` | facing | 0 | 70 | 2 blocs, laisser l’air au-dessus |  |
| `point_eau` | facing | 0 | 82 | 2 blocs, laisser l’air au-dessus |  |
| `cendrier_pied` | facing | 0 | 196 | 1 |  |
| `banc_patio` | facing, left, right | 0 | 36 à 108 | 1 |  |
| `comptoir` | facing, left, right, kind 0-2 | 4 | 78 à 114 | 1 | 0 bar, 1 guichet bas accessible, 2 vestiaire à jetons |
| `comptoir_angle` | facing | 4 | 284 | 1 | angle sortant : facing=north relie un rang facing=north à l'est et un rang facing=west au sud |
| `comptoir_bout` | facing, kind 0-1 | 4 | 284 | 1 | même facing que le rang ; 0 le rang continue du côté horaire (left), 1 de l'autre côté (right) |
| `arriere_bar_etagere` | facing, left, right, kind 0-3 | 6 | 322 à 372 | 1 | 0 à 3, quatre assortiments ; à alterner |
| `arriere_bar_meuble` | facing, left, right, kind 0-1 | 3 | 64 à 352 | 1 | 0 porte de bois, 1 vitrine froide |
| `tabouret_perigee` | facing, kind 0-2 | 0 | 332 | 1 | facing = devant du siège ; au comptoir, le tabouret regarde le comptoir ; 0 cuir noir, 1 velours bordeaux, 2 bleu nuit |
| `banquette_perigee` | facing, left, right, kind 0-2 | 0 | 56 à 74 | 1 | 0 cuir noir, 1 bordeaux, 2 bleu nuit |
| `banquette_perigee_rentrant` | facing, kind 0-2 | 0 | 192 | 1 | facing=north : murs au sud et à l'est ; rang facing=north à l'ouest, rang facing=west au nord ; comme la banquette |
| `banquette_perigee_sortant` | facing, kind 0-2 | 0 | 168 | 1 | comme comptoir_angle ; comme la banquette |
| `table_vip` | facing, kind 0-2 | 3 | 286 à 658 | 1 | 0 nue, 1 seau et coupes, 2 bougie et verres |
| `mange_debout` | facing, kind 0-1 | 2 | 266 à 392 | 1 | 0 nu, 1 bougie et verres |
| `suspension_perigee` | facing | 11 | 268 | 1 | la rosace touche le plafond juste au-dessus |
| `barriere_fosse` | facing, left, right | 0 | 100 à 124 | 1 | facing = public ; collision de 1,5 |
| `barriere_fosse_portillon` | facing | 0 | 180 | 1 | fermé ; deux blocs distincts, on ne l'ouvre pas d'un clic |
| `barriere_fosse_portillon_ouvert` | facing | 0 | 180 | 1 |  |
| `table_cabine` | facing, left, right | 0 | 14 à 86 | 1 | dessus à 16 px : le matériel dans la case du dessus ; pied aux deux bouts du rang |
| `bandeau_cabine` | facing, left, right, kind 0-1 | 0 | 56 à 138 | 1 | 0 rainure LED vide (5 px sur 2), 1 lames pleines |
| `grille_fosse` | facing, left, right, kind 0-3 | 0 | 2 à 42 | 1 | maille plaquée au dos de la case ; facing = côté vu ; 0 rang du bas, 1 rang du haut, 2 rang seul, 3 rang du milieu |
| `rampe_douce_0` | facing | 0 | 12 | 1 | facing = sens de la montée ; 0 en bas, 7 en haut |
| `rampe_douce_1` | facing | 0 | 16 | 1 |  |
| `rampe_douce_2` | facing | 0 | 16 | 1 |  |
| `rampe_douce_3` | facing | 0 | 16 | 1 |  |
| `rampe_douce_4` | facing | 0 | 16 | 1 |  |
| `rampe_douce_5` | facing | 0 | 16 | 1 |  |
| `rampe_douce_6` | facing | 0 | 16 | 1 |  |
| `rampe_douce_7` | facing | 0 | 16 | 1 |  |
| `filet_sol` | facing, kind 0-4 | 0 | 10 à 30 | 1 | dans la case d'air, sans collision ; 0 droit (est-ouest quand facing=north ou south), 1 angle, 2 bout, 3 té, 4 croix |
| `dalle_filet` | facing, kind 0-4 | 0 | 16 à 28 | 1 | remplace le bloc du sol ; comme filet_sol |
| `etiquette_club` | facing, kind 0-9 | 0 | 12 | 1 | 0 MUR LED, 1 COURANT LED, 2 RÉSEAU LED, 3 CONSOLE LUMIÈRE, 4 ÉCRANS, 5 RACK LIBRE, 6 BANDEAU LED, 7 RÉGIE, 8 CABINE DJ, 9 ACCÈS ÉQUIPE |
| `tablette_murale` | facing, left, right | 0 | 18 à 26 | 1 | dessus à 17 px |
| `enseigne_bar` | facing | 6 | 36 | 1 |  |
| `panneau_acoustique` | facing | 0 | 60 | 1 |  |
| `extincteur_mural` | facing | 0 | 188 | 1 |  |
| `table_vip_lampe` | facing | 9 | 520 | 1 | même table que table_vip, plus lumineuse |
| `lampe_perigee` | facing | 9 | 178 | 1 |  |
| `applique_lune` | facing | 7 | 170 | 1 |  |
| `applique_eclipse` | facing | 7 | 296 | 1 |  |
| `gorge_lumiere` | facing, left, right | 7 | 28 à 44 | 1 | dos au mur, éclaire vers le haut ; segments courts |
| `applique_rasante` | facing | 8 | 68 | 1 |  |
| `balise_sol` | facing, kind 0-1 | 2 | 12 | 1 |  |

## Plusieurs blocs (`rig_blocs.json`)

Étendue en cases autour de la case centrale, avec `facing=north`.

| Ensemble | x | y | z | Lumière | Triangles | Noms |
|---|---|---|---|---|---|---|
| `portique_controle` | -1 à 1 | 0 à 2 | 0 | 5 | 174 | portique_controle ; 3 x 3, passage de 1,56 ; case centrale au sol |
| `lit_examen` | 0 à 1 | 0 à 0 | 0 | 0 | 98 | lit_examen ; 2 cases : centre et la suivante côté horaire de facing |
| `eclipse_c2` | -2 à 2 | -2 à 2 | 0 | 4 | 1682 | eclipse_c2 ; centre de 5 x 5, dos au mur, un quart de bloc |
| `enseigne_perigee` | -7 à 7 | -1 à 2 | 0 | 13 | 2584 | enseigne_perigee |
| `anneau_perigee` | -10 à 10 | -10 à 10 | 0 | 13 | 2576 à 2932 | anneau_perigee, anneau_perigee_lune |
| `arche_6` | -3 à 2 | 0 à 8 | 0 | 6 | 852 | arche_6 |
| `arche_7` | -3 à 3 | 0 à 8 | 0 | 6 | 879 | arche_7 |
| `arche_8` | -4 à 3 | 0 à 8 | 0 | 6 | 854 | arche_8 |
| `arche_9` | -4 à 4 | 0 à 8 | 0 | 6 | 889 | arche_9 |
| `arche_porche` | -6 à 5 | 0 à 8 | 0 | 11 | 1190 | arche_porche |
| `arche_salle` | -2 à 2 | 0 à 4 | 0 | 6 | 710 | arche_salle |
| `phase_lune` | -1 à 1 | -1 à 1 | 0 | 6 | 322 à 362 | phase_lune_0, phase_lune_1, phase_lune_2, phase_lune_3, phase_lune_4, phase_lune_5, phase_lune_6 ; centre de 3 x 3 |
| `phase_lune_paire` | -2 à 1 | -1 à 1 | 0 | 6 | 296 à 324 | phase_lune_paire_0, phase_lune_paire_1, phase_lune_paire_2, phase_lune_paire_3, phase_lune_paire_4, phase_lune_paire_5, phase_lune_paire_6 |
| `phase_lune_galerie` | -1 à 1 | -1 à 1 | 0 | 4 | 322 à 362 | phase_lune_galerie_0, phase_lune_galerie_1, phase_lune_galerie_2, phase_lune_galerie_3, phase_lune_galerie_4, phase_lune_galerie_5, phase_lune_galerie_6 ; lumière 4, sinon identique à phase_lune |
| `vitrine_5` | -2 à 2 | 0 à 3 | 0 | 8 | 436 | vitrine_5_dub, vitrine_5_uptempo |
| `vitrine_7` | -3 à 3 | 0 à 3 | 0 | 8 | 848 | vitrine_7_dub, vitrine_7_uptempo |

## Vrais cubes opaques

- `laiton_brosse`, `laiton_sombre`, et leurs dalles `laiton_brosse_dalle`, `laiton_sombre_dalle` (type=bottom, top, double).
- `sol_piste_<bloc>` : jumeaux de sol où aucun monstre n'apparaît, même modèle que le bloc minecraft du même nom : `polished_blackstone`, `black_concrete`, `dark_oak_planks`, `gray_concrete`, `polished_deepslate`. Aucune propriété.

## Lumière de service (`service.py`)

- `service_plafonnier` : axis x ou z, lit. Case d'air sous le plafond, se suit en rang. Lumière 15 allumé, 18 triangles.
- `service_interrupteur` : facing, lit. Case d'air devant le mur. Voyant braise éteint, vert allumé. 42 triangles.
- `service_halo` : lit. Invisible, lumière 15 allumé.
- `balise_sol` : kind 0 au ras du sol, moitié arrière de la case ; kind 1 en contremarche, à 3 px du sol. facing = vers celui qui la voit ; sur un escalier, le sens de la descente.

## Pas modélisé, à dessein

- `mur_bar` : les meubles sont déclarés non occultants, un cube ne serait donc pas un mur pour le moteur du son. Prendre de vrais blocs : `dark_oak_planks`, `polished_blackstone`, `cscnightclub:laiton_brosse` (cube plein, opaque).
- `miroir_perigee` : compris dans `vasque_perigee`.
- Caisse : `cscquartier:caisse_tactile`, sur un comptoir de 17 px.
