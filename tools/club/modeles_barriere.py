"""modeles_barriere.py : la barriere de fosse, devant la cabine. Un module = 1 bloc de large et 1 de profondeur, posee sur le plancher de la piste.
facing = cote public. Tout est ouvert au-dessus du bandeau de pied, pour voir les f221. left / right=false : le module fait lui-meme le bout.
Collision de 24 px (1,5 bloc) comme une cloture : on ne la saute pas. noOcclusion : ni pleine ni opaque pour le moteur son."""
from outils_club import *
H, PIED, NB, BARREAU, MONTANT = 20, 1.6, 3, .6, .75        # hauteur vue, bandeau de pied, barreaux par bloc, leur largeur, demi-montant de chaque bord
COLL = [(0, 0, .5, 16, 24, 3.5), (0, 0, 8.6, 16, 5.4, 15.6)]
def main_courante(f, x0, x1, l, r):
    T = [(1, H - 1.9), (.4, H - 1.6), (.4, H - .6), (1, H), (3, H), (3.6, H - .6), (3.6, H - 1.6), (3, H - 1.9)]
    for i, ((za, ya), (zb, yb)) in enumerate(zip(T, T[1:] + T[:1])): qo(f, 'club_noir_arete' if i in (2, 4) else 'club_noir', [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], (0, (ya + yb) / 2 - H + .95, (za + zb) / 2 - 2))
    for ok, x, v in ((l, x1, 1), (r, x0, -1)):
        if not ok: qo(f, 'club_caoutchouc', [(x, y, z) for z, y in T], (v, 0, 0))
def montant(f, a, b, sauf): f.boite(a, PIED, 1.2, b, H - 1.9, 2.8, 'club_noir', 'hd' + sauf)
def arriere(f, x):
    """jambe de force : longeron au sol, diagonale, gousset ; dans l'axe d'un barreau, elle ne cache rien de plus"""
    f.boite(x - .8, 0, 3, x + .8, 1.4, 15.8, 'club_noir', 'n'); f.tube([(x, 1.2, 14.8), (x, H - 2.4, 3)], .55, 'club_noir', 4, bouts=False)
    for s in (-1, 1): qo(f, 'club_noir_arete', [(x + s * .3, 1.4, 11.4), (x + s * .3, 1.4, 14.6), (x + s * .3, 4.6, 11.9)], (s, 0, 0))
def marche(f, l, r):
    """marchepied cote fosse : tole a bord tombe, deux nez de caoutchouc"""
    f.boite(0, 4.6, 9, 16, 5.2, 15.4, 'club_noir', ('e' if l else '') + ('o' if r else '')); f.boite(0, 5.2, 14.2, 16, 5.4, 15, 'club_caoutchouc', 'eod'); f.boite(0, 5.2, 10, 16, 5.4, 10.8, 'club_caoutchouc', 'eod')
def module(f, l, r):
    f.boite(0, 0, 1, 16, PIED, 3, 'club_noir', ('e' if l else '') + ('o' if r else '')); main_courante(f, 0, 16, l, r); montant(f, 0, MONTANT * (1 if r else 2.4), 'o' if r else ''); montant(f, 16 - MONTANT * (1 if l else 2.4), 16, 'e' if l else '')
    for i in range(NB): x = 16 * (i + 1) / (NB + 1); f.boite(x - BARREAU / 2, PIED, 1.65, x + BARREAU / 2, H - 1.9, 2.35, 'club_noir_arete', 'hd')
    arriere(f, 8); marche(f, l, r)
bloc('barriere_fosse', module, COLL, 'Barrière de fosse', 'Pit barrier', son='metal', cotes=True)
def vantail(f, P):
    """cadre du portillon, deux pentures et un verrou ; P place chaque pave"""
    b = lambda x0, y0, x1, y1, m='club_noir', z0=1.3, z1=2.7: P(x0, y0, z0, x1, y1, z1, m)
    b(1.6, 1, 14.4, 2.6); b(1.6, H - 3.4, 14.4, H - 1.9); b(1.6, 2.6, 2.6, H - 3.4); b(13.4, 2.6, 14.4, H - 3.4)
    for x in (5.3, 8, 10.7): b(x - .35, 2.6, x + .35, H - 3.4, 'club_noir_arete', 1.65, 2.35)
    for y in (4, H - 6): b(1, y, 3.6, y + 1.2, 'club_noir_arete', 1, 3)
    b(11.6, 10, 15, 11.2, 'club_laiton_sombre', 2.7, 3.5)
def portillon(f, ouvert):
    for a, b in ((0, 1.2), (14.8, 16)): f.boite(a, 0, .8, b, H, 3.2, 'club_noir'); f.boite(a, 0, 3.2, b, 1.4, 15.8, 'club_noir', 'n'); x = (a + b) / 2; f.tube([(x, 1.2, 14.8), (x, H - 2.4, 3)], .5, 'club_noir', 4, bouts=False)
    if not ouvert: vantail(f, lambda x0, y0, z0, x1, y1, z1, m: f.boite(x0, y0, z0, x1, y1, z1, m))
    else: vantail(f, lambda x0, y0, z0, x1, y1, z1, m: f.boite(z0 + .2, y0, x0 + 1.6, z1 + .2, y1, min(x1 + 1.6, 16), m))        # range contre la jambe, cote fosse
bloc('barriere_fosse_portillon', [F(portillon, 0)], [(0, 0, .5, 16, 24, 3.5), (0, 0, 3.5, 1.2, 1.5, 15.8), (14.8, 0, 3.5, 16, 1.5, 15.8)], 'Portillon de fosse', 'Pit barrier gate', son='metal')
bloc('barriere_fosse_portillon_ouvert', [F(portillon, 1)], [(0, 0, .5, 3.2, 24, 16), (14.8, 0, .5, 16, 24, 3.5)], 'Portillon de fosse, ouvert', 'Pit barrier gate, open', son='metal')
