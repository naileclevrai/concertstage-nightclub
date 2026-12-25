"""modeles_accueil.py : file, porche, controle, vestiaire. Pixels, 16 = 1 bloc ; left=true quand le rang continue du cote horaire de `facing`."""
from outils_club import *
import matieres_club as M
# ---------------------------------------------------------------- file
Y0, Y1 = 12.6, 14.8                                        # la sangle, a hauteur de main
def ruban(f, a, b): dx, dz = b[0] - a[0], b[1] - a[1]; q = [(a[0], Y0, a[1]), (b[0], Y0, b[1]), (b[0], Y1, b[1]), (a[0], Y1, a[1])]; qo(f, 'club_velours_clair', q, (dz, 0, -dx)); qo(f, 'club_velours_clair', q, (-dz, 0, dx))
def poteau(f, l, r):
    f.tour(8, 8, [(4.2, 0), (4.1, .6), (1.2, 1.2), (.75, 1.8), (.75, 12)], 'club_noir', 10, haut=False); f.tour(8, 8, [(1.15, 12), (1.15, 15.4), (.5, 16.2)], 'club_laiton', 10, bas=True)
    if l: ruban(f, (9.1, 8), (16, 8))
    if r: ruban(f, (0, 8), (6.9, 8))
bloc('poteau_file', poteau, [(0, 0, 6.5, 16, 24, 9.5)], 'Poteau de file', 'Queue post', son='metal', cotes=True)
def sangle(f, k): ruban(f, (0, 8), (16, 8)) if k == 0 else (ruban(f, (8, 8), (16, 8)), ruban(f, (8, 8), (8, 16)))
bloc('sangle_file', [F(sangle, 0)], [(0, 0, 6.5, 16, 24, 9.5)], 'Sangle de file', 'Queue belt', son='wool')
# ---------------------------------------------------------------- plafonnier
def plafonnier(f):
    """petit anneau de la maison, au plafond : laiton chaud, lumiere douce"""
    f.tour(8, 8, [(2.4, 14.6), (2.4, 16)], 'club_noir', 12, bas=True, haut=False); C = cercle(8, 8, 4.4, 20); o = Forme(); balaie(o, C, [(0, 0, 'club_laiton_sombre'), (0, -2, 'lueur_club_chaude'), (.5, -2.5, 'lueur_club_chaude'), (1.6, -2.5, 'lueur_club_chaude'), (2.1, -2, 'club_laiton_vif'), (2.9, -2, 'club_laiton'), (2.9, 0, None)], True)
    for m, p, uv in o.f: qo(f, m, [(x, 16 + z, y) for x, y, z in p], (lambda n: (n[0], n[2], n[1]))(normale(np.array(p))))
bloc('plafonnier_perigee', [F(plafonnier)], [(.5, 13, .5, 15.5, 16, 15.5)], 'Plafonnier PÉRIGÉE', 'PÉRIGÉE ceiling light', lum=11, son='metal')
# ---------------------------------------------------------------- vestiaire
def manteau(f, x, k, g, bas):
    """un vetement sur cintre, vu de cote depuis le comptoir : large en profondeur, mince le long de la tringle"""
    m = ('club_noir_creux', 'club_nuit', 'club_velours', 'club_bois', 'club_cuir', 'club_papier')[k]; e = 1.35; w = lambda y: e * (.25 if y > 23 else 1); P = [(8 - 5.4, bas), (8 - 5.8, 20.4), (8 - 4.8, 22.6), (8 - 1.2, 24), (8 + 1.2, 24), (8 + 4.8, 22.6), (8 + 5.8, 20.4), (8 + 5.4, bas)]
    for s in (-1, 1): t = [(x + s * w(y), y, z) for z, y in P]; qo(f, m, [t[0], t[1], t[6], t[7]], (s, 0, 0)); qo(f, m, [t[1], t[2], t[5], t[6]], (s, .2, 0)); qo(f, m, [t[2], t[3], t[4], t[5]], (s, 1, 0))
    for (za, ya), (zb, yb) in zip(P, P[1:]):
        if ya != yb: qo(f, m, [(x - w(ya), ya, za), (x + w(ya), ya, za), (x + w(yb), yb, zb), (x - w(yb), yb, zb)], (0, max(yb, ya) - 20, (za + zb) / 2 - 8))
    f.tube([(x, 23.8, 8), (x, 26.4, 8)], .16, 'club_inox', 3, bouts=False)
def penderie(f, k, l, r):
    """portant de 2 blocs de haut : pietement noir, tringle de laiton, manteaux ; 2 = cintres vides"""
    for ok, x in ((l, 15.2), (r, .8)):
        if not ok: f.boite(x - .8, 0, 1.6, x + .8, 1.4, 14.4, 'club_noir'); f.boite(x - .6, 1.4, 7.4, x + .6, 27.4, 8.6, 'club_noir', 'h')
    f.boite(0, 26, 7.5, 16, 27, 8.5, 'club_laiton', ('e' if l else '') + ('o' if r else '')); g = np.random.default_rng(80 + k)
    for i in range(5):
        x = 1.6 + i * 3.2
        if k < 2: manteau(f, x, int(g.choice(6, p=[.34, .2, .14, .1, .14, .08])), g, float(g.uniform(4.5, 11)))
        else: f.tube([(x, 23.4, 3), (x, 25, 8), (x, 23.4, 13)], .3, 'club_bois_clair', 3); f.tube([(x, 25, 8), (x, 26.4, 8)], .16, 'club_inox', 3, bouts=False)
bloc('penderie', (3, penderie), [(0, 0, 2, 16, 16, 14)], 'Penderie', 'Coat rail', son='wool', cotes=True)
# ---------------------------------------------------------------- controle
def portique(f):
    """cadre de controle, decor : deux montants, un linteau, un trait d'ambre ; passage de 1,56 bloc"""
    for s in (-1, 1): x = 8 + s * 14.5; f.boite(x - 2, 0, 3, x + 2, 44, 13, 'club_noir', 'd'); f.boite(x - 2.6, 0, 2.4, x + 2.6, 1.6, 13.6, 'club_noir_arete', 'd'); f.boite(x - .4, 5, 2.7, x + .4, 38, 3, 'lueur_club_ambre', 's'); f.boite(x - .4, 5, 13, x + .4, 38, 13.3, 'lueur_club_ambre', 'n')
    f.boite(-4.5, 38, 3, 20.5, 44, 13, 'club_noir', 'eo'); f.boite(-4.5, 37.4, 2.8, 20.5, 38, 13.2, 'club_laiton', 'eoh')
ensemble('portique_controle', [F(portique)], [(-8.5, 0, 3, -4.5, 44, 13), (20.5, 0, 3, 24.5, 44, 13), (-4.5, 38, 3, 20.5, 44, 13)], 'Portique de contrôle', 'Entrance control frame', groupe=lambda x, y, z: '1', lum=5)
def table_fouille(f, l, r):
    f.boite(0, 13.4, 1.5, 16, 15, 14.5, 'club_noir', ('e' if l else '') + ('o' if r else '')); f.plat('club_caoutchouc', 0, 2.6, 16, 13.4, 15.05); f.boite(0, 13.6, 1.1, 16, 14.6, 1.5, 'club_laiton', 'eos')
    for ok, x in ((l, 14.6), (r, 1.4)):
        if not ok: [f.boite(x - .7, 0, z, x + .7, 13.4, z + 1.4, 'club_noir', 'h') for z in (2, 12.6)]; f.boite(x - .5, 2, 3.4, x + .5, 3, 12.6, 'club_noir', 'ns')
bloc('table_fouille', table_fouille, [(0, 0, 1, 16, 15, 15)], 'Table de fouille', 'Search table', son='metal', cotes=True)
def numeros(k):
    im = M.Image.new('RGB', (128, 256), (30, 31, 34)); d = M.ImageDraw.Draw(im)
    for i in range(4):
        for j in range(2):
            x, y = j * 64, i * 64; d.rectangle((x + 2, y + 2, x + 61, y + 61), fill=(38, 39, 43), outline=(16, 16, 18), width=2); d.text((x + 20, y + 20), str(101 + k * 8 + i * 2 + j), font=M.police(17), fill=(206, 158, 100), anchor='mm'); d.rounded_rectangle((x + 40, y + 30, x + 54, y + 52), 3, fill=(20, 20, 22), outline=(140, 100, 58), width=2)
            for a in range(3):
                for b in range(3): d.point((x + 44 + a * 3, y + 36 + b * 4), fill=(210, 200, 180))
    return im
for k in (0, 1): M.matiere(f'club_casier_{k}', numeros(k))
def casiers(f, k, l, r):
    """huit casiers a code, 2 blocs de haut dans une case"""
    f.boite(0, 0, 5, 16, 1.6, 16, 'club_noir_creux', 'eohd'); f.boite(0, 1.6, 4, 16, 32, 16, 'club_noir', 'sn' + ('e' if l else '') + ('o' if r else '')); f.image(f'club_casier_{k}', 0, 1.6, 16, 31.2, 4); f.boite(0, 31.2, 3.6, 16, 32, 4, 'club_laiton', 'eos')
bloc('casiers_club', (2, casiers), [(0, 0, 4, 16, 16, 16)], 'Casiers à code', 'Code lockers', son='metal', cotes=True)
# ---------------------------------------------------------------- sanitaires, infirmerie
M.matiere('club_miroir', (lambda y: np.broadcast_to(np.array([70, 78, 88.]) * (.75 + .6 * y) + np.array([24, 18, 12.]) * (1 - y), (64, 64, 3)))(np.linspace(1, 0, 64)[:, None, None])); M.matiere('club_blanc', M.metal((206, 206, 202), 36, 1.5, 2))
def vasque(f, l, r):
    """plan de marbre noir a auge continue, robinet de laiton, miroir borde de lumiere : 2 blocs de haut dans une case, dos au mur"""
    h = 14; f.boite(0, 9.6, 4, 16, h, 4.8, 'club_marbre', 'eohs'); f.boite(0, h - .9, 3.6, 16, h, 4, 'club_laiton', 'eos'); f.plat('club_marbre', 0, 4, 16, 6, h); f.plat('club_marbre', 0, 13, 16, 16, h); a, b = (0 if r else 1.6), (16 if l else 14.4)
    qo(f, 'club_noir', [(a, 11, 13), (b, 11, 13), (b, h, 13), (a, h, 13)], (0, 0, -1)); qo(f, 'club_noir', [(a, 11, 6), (b, 11, 6), (b, h, 6), (a, h, 6)], (0, 0, 1)); f.plat('club_noir_arete', a, 6, b, 13, 11)
    for ok, x0, x1, xi, v in ((l, 14.4, 16, 14.4, -1), (r, 0, 1.6, 1.6, 1)):
        if not ok: f.plat('club_marbre', x0, 6, x1, 13, h); qo(f, 'club_noir', [(xi, 11, 6), (xi, 11, 13), (xi, h, 13), (xi, h, 6)], (v, 0, 0)); xe = 16 if v < 0 else 0; qo(f, 'club_marbre', [(xe, 9.6, 4), (xe, 9.6, 16), (xe, h, 16), (xe, h, 4)], (-v, 0, 0)); qo(f, 'club_bois', [(xe, 0, 7), (xe, 0, 16), (xe, 9.6, 16), (xe, 9.6, 7)], (-v, 0, 0))
    qo(f, 'club_noir_creux', [(0, 9.6, 4), (16, 9.6, 4), (16, 9.6, 16), (0, 9.6, 16)], (0, -1, 0)); f.q('club_bois', [(16, 0, 7), (0, 0, 7), (0, 9.6, 7), (16, 9.6, 7)]); cotes(f, rang, lin(0, 1, 5), 7, 1, 9.6, .8, 'club_bois_clair', plein=.24)
    f.tube([(8, h, 14.4), (8, h + 4.6, 14.4), (8, h + 5.2, 13.2), (8, h + 4.6, 10.4)], .45, 'club_laiton_vif', 5); f.cyl(11, h, 14.4, .7, 1.2, 'club_laiton_vif', 6); s = 's' + ('e' if l else '') + ('o' if r else '')
    f.boite(0, 20.6, 15.2, 16, 33.4, 16, 'lueur_club_chaude', s); f.boite(0, 21.4, 14.6, 16, 32.6, 15.2, 'club_noir', 'n' + s); f.q('club_miroir', [(16, 21.4, 14.6), (0, 21.4, 14.6), (0, 32.6, 14.6), (16, 32.6, 14.6)], [(0, 0), (1, 0), (1, 1), (0, 1)])
bloc('vasque_perigee', vasque, [(0, 0, 4, 16, 14, 16)], 'Vasque PÉRIGÉE et miroir éclairé', 'PÉRIGÉE basin and lit mirror', lum=9, son='stone', cotes=True)
def lit(f):
    """lit d'examen, 2 blocs : tete vers x positif quand il regarde au nord (cote horaire)"""
    f.boite(1, 7.4, 2.4, 31, 8.4, 13.6, 'club_noir'); f.boite(0.6, 8.4, 2, 20, 11, 14, 'club_cuir', 'd'); qo(f, 'club_cuir', [(20, 11, 2), (20, 11, 14), (31.4, 14.4, 14), (31.4, 14.4, 2)], (-.3, 1, 0)); qo(f, 'club_noir', [(20, 8.4, 2), (20, 8.4, 14), (31.4, 11.8, 14), (31.4, 11.8, 2)], (.3, -1, 0)); qo(f, 'club_cuir', [(31.4, 11.8, 2), (31.4, 11.8, 14), (31.4, 14.4, 14), (31.4, 14.4, 2)], (1, 0, 0))
    for z, v in ((2, -1), (14, 1)): qo(f, 'club_cuir', [(20, 8.4, z), (31.4, 11.8, z), (31.4, 14.4, z), (20, 11, z)], (0, 0, v))
    f.plat('club_blanc', 0.6, 3.4, 20, 12.6, 11.1); [f.boite(x - .7, 0, z, x + .7, 7.4, z + 1.4, 'club_noir', 'h') for x in (3, 28) for z in (3, 11.6)]; f.boite(3.7, 2, 7.4, 27.3, 3, 8.6, 'club_noir', 'eo')
ensemble('lit_examen', [F(lit)], [(0, 0, 2, 32, 11, 14)], "Lit d'examen", 'Examination couch', groupe=lambda x, y, z: '1')
def pharmacie(f):
    """armoire blanche a croix verte, 2 blocs de haut dans une case"""
    f.boite(1, 0, 6, 15, 1.4, 16, 'club_noir', 'd'); f.boite(1, 1.4, 5.4, 15, 31, 16, 'club_blanc', 'd'); f.boite(7.85, 1.8, 5.2, 8.15, 30.6, 5.4, 'club_noir_arete', 's')
    for x in (6.6, 9): f.boite(x, 13, 4.6, x + .4, 17, 5.4, 'club_inox', 's')
    for a in ((4, 22, 5.2, 27), (2.1, 23.9, 7.1, 25.1)): f.boite(a[0], a[1], 5.1 if a[0] > 3 else 5.15, a[2], a[3], 5.4, 'club_vert', 's')
M.matiere('club_vert', M.metal((44, 122, 74), 37, 1.5, 2)); bloc('armoire_pharmacie', [F(pharmacie)], [(1, 0, 5, 15, 16, 16)], 'Armoire à pharmacie', 'Medicine cabinet', son='metal')
M.matiere('club_plaque_eau', M.plaque('EAU', 'GRATUITE'))
def eau(f):
    """fontaine a eau contre le mur : niche, bec de laiton, plaque"""
    f.boite(2, 0, 7, 14, 12, 16, 'club_noir'); f.boite(1.6, 12, 6.4, 14.4, 13, 16, 'club_marbre'); f.boite(3.4, 13, 8, 12.6, 13.3, 13.4, 'club_inox', 'd'); f.boite(2, 13, 14.4, 14, 27, 16, 'club_bois', 'd'); f.tube([(8, 18.4, 14.4), (8, 19, 12), (8, 17.6, 11)], .5, 'club_laiton_vif', 5); f.image('club_plaque_eau', 3.4, 21.6, 12.6, 25.05, 14.3); f.boite(11, 13.3, 9, 12.4, 16, 10.4, 'club_verre_clair', 'd')
bloc('point_eau', [F(eau)], [(2, 0, 6.5, 14, 16, 16)], 'Point eau gratuite', 'Free water point', son='metal')
def cendrier(f): f.tour(8, 8, [(3.6, 0), (3.4, .7), (2.3, .7), (2.3, 11.6), (3, 12.4)], 'club_noir', 12, haut=False); f.tour(8, 8, [(3, 12.4), (3, 13.4), (2.5, 13.4)], 'club_laiton', 12, haut=False); f.tour(8, 8, [(2.5, 13.4), (2.4, 12.9)], 'club_laiton_sombre', 12, haut=False); f.cyl(8, 12.6, 8, 2.45, .3, 'club_terre', 10)
bloc('cendrier_pied', [F(cendrier)], [(4.5, 0, 4.5, 11.5, 13, 11.5)], 'Cendrier sur pied', 'Standing ashtray', son='metal')
def banc(f, l, r):
    s = ('e' if l else '') + ('o' if r else '')
    for z in (3, 6.2, 9.4): f.boite(0, 7.6, z, 16, 8.8, z + 2.6, 'club_bois_clair', s)
    f.boite(0, 6.6, 4, 16, 7.6, 5, 'club_noir', 'h' + s); f.boite(0, 6.6, 10, 16, 7.6, 11, 'club_noir', 'h' + s)
    for ok, x in ((l, 14), (r, 2)):
        if not ok: f.boite(x - .6, 0, 3.4, x + .6, .8, 11.6, 'club_noir', 'd'); [f.boite(x - .6, .8, z, x + .6, 6.6, z + 1.2, 'club_noir', 'hd') for z in (3.8, 10)]
bloc('banc_patio', banc, [(0, 0, 3, 16, 9, 12)], 'Banc de patio', 'Patio bench', cotes=True)
