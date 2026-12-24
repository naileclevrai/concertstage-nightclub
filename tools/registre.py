"""registre.py : ce que chaque famille declare et que genere.py assemble. Unites : pixels (16 = 1 bloc) ; l'avant regarde le nord (z negatif).

matiere(nom, image)  une texture ; seules celles qui servent sont ecrites
bloc(...)            un bloc seul, decrit comme dans ville/mod
ensemble(...)        un objet de plusieurs blocs, pose et repris d'un seul geste, decoupe par decoupe.py"""
MATIERES, BLOCS, ENSEMBLES = {}, {}, {}
def matiere(nom, image):
    assert nom not in MATIERES, 'texture deja prise : ' + nom
    MATIERES[nom] = image
def bloc(id, formes, boites, fr, en, lum=0, son='wood', rendu='cutout', cotes=False, sol=False, recette=None):
    """formes : une par variante, ou fonction(left,right) si cotes ; boites : collision ; sol : pas de collision ; recette : (motif, cles)"""
    assert id not in BLOCS and id not in ENSEMBLES, 'nom deja pris : ' + id
    BLOCS[id] = dict(formes=formes, boites=boites, fr=fr, en=en, lum=lum, son=son, rendu=rendu, cotes=cotes, sol=sol, recette=recette)
def ensemble(id, formes, boites, fr, en, groupe, pose='sol', diagonale=False, murs=(), suite=None, variantes_sur=None, noms=None, aide=None, recette=None, son='metal', rendu='solid', libres=lambda x, y, z: False):
    """formes : une Forme par variante (kind), dans le repere du bloc central 0..16
    boites : collision, dans le meme repere ; elles disent aussi quelles cases le modele occupe
    groupe : fonction (x,y,z) -> suffixe du bloc qui porte la case ; 32 cases au plus par suffixe
    pose : sol (pose sur le bloc vise), angle (cherche deux murs), etage (se met sur `suite`, puis sur lui-meme)
    diagonale : l'avant regarde entre deux points cardinaux ; facing=north veut alors dire nord-est
    murs : (x,y,z,cote) des cases dont la face doit etre pleine
    variantes_sur : cases dont le dessin change avec kind ; les autres n'ont pas la propriete. None : toutes, s'il y a plusieurs formes
    libres : cases sans collision (un joueur et le rayon du son les traversent) ; elles gardent leur contour et leur dessus porteur
    noms : un nom par variante, pour rig_blocs.json"""
    assert id not in BLOCS and id not in ENSEMBLES, 'nom deja pris : ' + id
    ENSEMBLES[id] = dict(formes=formes, boites=boites, fr=fr, en=en, groupe=groupe, pose=pose, diagonale=diagonale, murs=list(murs), suite=suite, sur=variantes_sur, noms=noms, aide=aide, recette=recette, son=son, rendu=rendu, libres=libres)
