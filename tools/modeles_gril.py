"""modeles_gril.py : le sol des passerelles du gril. Caillebotis d'acier noir mat, de vrais trous : vu de la piste, il se perd dans le noir du plafond."""
from registre import matiere, bloc
from atelier import Forme
import textures as T
import numpy as np
from PIL import Image
def trame():
    """barreaux porteurs serres dans un sens, entretoises dans l'autre"""
    a = np.zeros((32, 32, 4), np.uint8); g = np.random.default_rng(7).integers(-2, 3, (32, 32)); c = np.zeros((32, 32), int)
    c[:, ::4] = 34; c[:, 1::4] = 24; c[2::16] = 30; c[3::16] = 22; c[[0, 1, 30, 31]] = 27; c[:, [0, 1, 30, 31]] = 27
    a[..., :3] = np.clip(c + g, 0, 255)[..., None]; a[..., 3] = np.where(c > 0, 255, 0); return Image.fromarray(a, 'RGBA')
matiere('caillebotis_ajouree', trame())
def panneau():
    f = Forme(); A = [(0, 1), (1, 1), (1, 0), (0, 0)]
    f.q('caillebotis_ajouree', [(0, 16, 16), (16, 16, 16), (16, 16, 0), (0, 16, 0)], A)
    f.q('caillebotis_ajouree', [(0, 14, 0), (16, 14, 0), (16, 14, 16), (0, 14, 16)], A)
    return f
bloc('caillebotis', [panneau()], [(0, 14, 0, 16, 16, 16)], 'Caillebotis de gril noir', 'Black grid grating', son='metal', recette=(['BBB'], {'B': 'minecraft:iron_bars'}, 6))
def platine():
    """point d'accroche en reserve : platine noire vissee au plafond, un anneau court dessous"""
    f = Forme(); f.boite(4, 15.2, 4, 12, 16, 12, 'accroche_noire', 'h')
    for x, z in ((5, 5), (11, 5), (5, 11), (11, 11)): f.boite(x - .5, 14.9, z - .5, x + .5, 15.2, z + .5, 'accroche_noire', 'h')
    f.boite(7.4, 14.1, 7.4, 8.6, 15.2, 8.6, 'accroche_noire', 'h')
    for a, b, c, d in ((6.2, 13.6, 7, 14.2), (9, 13.6, 9.8, 14.2)): f.boite(a, 12.2, 7.7, c, d, 8.3, 'accroche_noire')
    f.boite(7, 13.6, 7.7, 9, 14.2, 8.3, 'accroche_noire', 'eo'); f.boite(7, 11.6, 7.7, 9, 12.2, 8.3, 'accroche_noire'); return f
matiere('accroche_noire', T.image(T.uni((24, 24, 26), 2, 16)))
bloc('platine_accroche', [platine()], [(4, 12, 4, 12, 16, 12)], 'Platine d\'accroche noire', 'Black rigging plate', son='metal', sol=True, recette=(['B', 'C'], {'B': 'minecraft:black_concrete', 'C': 'minecraft:chain'}, 2))
