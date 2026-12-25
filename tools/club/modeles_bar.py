"""modeles_bar.py : le comptoir de la maison, l'arriere-bar, les sieges et les tables. Cotes en pixels, 16 = 1 bloc.
Regle de rang de cscquartier : left=true quand le meme rang continue du cote horaire de `facing` (x positif, avant au nord)."""
from outils_club import *
import matieres_club as M
H_BAR, H_BAS, H_BANQ = 17, 12.6, 19          # dessus du comptoir (17 : les garnitures cscquartier s'y posent), comptoir accessible, dossier
# ---------------------------------------------------------------- comptoir
def coupe(h): return [(4, 0, 'club_noir_creux'), (4, 2, 'club_noir_creux'), (3.2, 2, 'club_bois'), (3.2, h - 3.7, 'club_laiton'), (2.4, h - 3.7, 'club_laiton'), (2.4, h - 2.9, 'lueur_club_braise'), (1.2, h - 2.4, 'club_marbre'), (.3, h - 2.4, 'club_marbre'), (.3, h - .7, 'club_laiton_vif'), (.8, h, 'club_marbre'), (15.6, h, 'club_marbre'), (15.6, h - 2.4, 'club_noir_creux'), (15, h - 2.4, 'club_noir'), (15, 0, None)]
def comptoir(f, P, S, SC, h, l=True, r=True, k=0):
    t = coupe(h); nappe(f, P, S, t); nappe(f, P, S, [(15.8, h * .5 + .7, "club_inox"), (15.8, h * .5, None)]); nappe(f, P, S, [(15, h * .5 + .7, "club_inox"), (15.8, h * .5 + .7, None)])
    if k == 0: cotes(f, P, SC, 3.2, 2, h - 3.7, 1, 'club_bois_clair', plein=.24)
    pied = [P(s, .9) for s in S]; f.tube([(x, 3.4, z) for x, z in pied], .45, 'club_laiton', 5, bouts=not (l and r))
    a, b = P(.5, .9), P(.5, 3.2); f.tube([(a[0], 3.4, a[1]), (b[0], 3.4, b[1])], .3, 'club_laiton_sombre', 4, bouts=False)
    for ok, x, v in ((l, 16, 1), (r, 0, -1)): ok or flanc(f, 'club_bois', [(4, 0), (4, 2), (3.2, 2), (3.2, h - 2.4), (15, h - 2.4), (15, 0)], x, v); ok or flanc(f, 'club_marbre', [(1.2, h - 2.4), (.3, h - 2.4), (.3, h - .7), (.8, h), (15.6, h), (15.6, h - 2.4)], x, v)
def droit(f, k, l, r):
    comptoir(f, rang, [0, 1], lin(0, 1, 5), (H_BAR, H_BAS, H_BAR)[k], l, r, (0, 0, 1)[k])
    if k == 2:                                # vestiaire : deux panneaux et deux jetons numerotes
        for i in (0, 1):
            x = i * 8; f.boite(x + 1, 3.4, 2.6, x + 7, 11.6, 3.2, 'club_bois_clair', 's'); f.boite(x + 2.7, 6.2, 2.2, x + 5.3, 8.8, 2.6, 'club_laiton_vif', 's'); f.image('club_jetons', x + 2.95, 6.45, x + 5.05, 8.55, 2.1, uv=(i * .5, 0, i * .5 + .5, 1))
def jetons():
    im = M.Image.new('RGB', (128, 64), (19, 19, 21)); d = M.ImageDraw.Draw(im)
    for i, t in enumerate(('27', '28')): d.ellipse((i * 64 + 3, 3, i * 64 + 60, 60), outline=(196, 156, 104), width=3); d.text((i * 64 + 32, 33), t, font=M.police(32), fill=(238, 230, 214), anchor='mm')
    return im
M.matiere('club_jetons', jetons())
bloc('comptoir', (3, droit), [(0, 0, 1, 16, 16, 15.6)], 'Comptoir', 'Bar counter', lum=4, cotes=True)
bloc('comptoir_angle', [F(comptoir, sortant, lin(0, 1, 6), lin(0, 1, 6), H_BAR)], [(3, 0, 6, 16, 16, 16), (6, 0, 3, 16, 16, 6)], 'Angle de comptoir', 'Bar counter corner', lum=4)
def bout(f):
    """fin de comptoir arrondie : le rang continue a l'est"""
    R = 8.; A = [('d', i) for i in range(2)]; pts = [((.3, 15.6), (1, 0)), ((.3, .3 + R), (1, 0))] + [((.3 + R - R * math.cos(t), .3 + R - R * math.sin(t)), (math.cos(t), math.sin(t))) for t in lin(0, PI / 2, 6)[1:]] + [((16, .3), (0, 1))]; n = len(pts) - 1
    def P(s, z):
        i = min(int(s * n + 1e-9), n - 1); u = s * n - i; (a, b), (c, d) = pts[i], pts[i + 1]; q = lambda p, v: np.array(p) + np.array(v) * (z - .3); return tuple(q(a, b) * (1 - u) + q(c, d) * u)
    S = lin(0, 1, n); t = coupe(H_BAR); nappe(f, P, S, t[:10]); T = [P(s, .8) for s in S]
    import mapbox_earcut as E
    C = T + [(16, 15.6)]
    for a in E.triangulate_float64(np.array(C, float), np.array([len(C)])).reshape(-1, 3): qo(f, 'club_marbre', [(C[i][0], H_BAR, C[i][1]) for i in a], (0, 1, 0))
    for m, z, y0, y1, x in (('club_marbre', 15.6, H_BAR - 2.4, H_BAR, .8), ('club_noir', 15, 0, H_BAR - 2.4, 4)): f.q(m, [(x, y0, z), (16, y0, z), (16, y1, z), (x, y1, z)])
    L = [0]
    for i in range(n): L.append(L[-1] + math.dist(P(i / n, 3.2), P((i + 1) / n, 3.2)))
    k = 7; SC = [float(np.interp(L[-1] * i / k, L, S)) for i in range(k + 1)]; cotes(f, P, SC, 3.2, 2, H_BAR - 3.7, 1, 'club_bois_clair', plein=.24); f.tube([(P(s, .9)[0], 3.4, P(s, .9)[1]) for s in S], .45, 'club_laiton', 5)
def miroir(f): o = Forme(); o.f = [(m, [(16 - x, y, z) for x, y, z in p][::-1], uv and uv[::-1]) for m, p, uv in f.f]; return o
bloc('comptoir_bout', [F(bout), miroir(F(bout))], [(.5, 0, 1, 15.5, 16, 15.6)], 'Bout de comptoir', 'Bar counter end', lum=4)
# ---------------------------------------------------------------- arriere-bar
def bouteille(f, x, y, z, h, r, m, e, forme=0, n=6):
    """bouteille sans marque ; seules les faces tournees vers la salle existent, le dos est contre le fond"""
    if forme == 3: f.boite(x - r, y, z - r * .7, x + r, y + h * .62, z + r * .7, m, 'ds'); f.boite(x - r * .35, y + h * .62, z - r * .35, x + r * .35, y + h * .86, z + r * .35, 'club_laiton', 'ds'); f.image(e, x - r * .7, y + h * .14, x + r * .7, y + h * .44, z - r * .7 - .06); return
    p = [[(r, 0), (r, .56), (.32 * r, .76), (.3 * r, 1)], [(r, 0), (r, .42), (.3 * r, .66), (.3 * r, 1)], [(.8 * r, 0), (r, .5), (.34 * r, .62), (.34 * r, 1)]][forme]; A = [PI + PI * (i - .5) / 3 for i in range(5)]
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(p, p[1:])):
        for a, b in zip(A, A[1:]): c = (a + b) / 2; qo(f, m if j < 2 or forme == 2 else ('club_laiton', 'club_noir_creux')[forme], [(x + r0 * math.cos(a), y + h * h0, z + r0 * math.sin(a)), (x + r0 * math.cos(b), y + h * h0, z + r0 * math.sin(b)), (x + r1 * math.cos(b), y + h * h1, z + r1 * math.sin(b)), (x + r1 * math.cos(a), y + h * h1, z + r1 * math.sin(a))], (math.cos(c), 0, math.sin(c)))
    for a, b in ((A[1], A[2]), (A[2], A[3])): q = r * 1.05; c = (a + b) / 2; qo(f, e, [(x + q * math.cos(a), y + h * .12, z + q * math.sin(a)), (x + q * math.cos(b), y + h * .12, z + q * math.sin(b)), (x + q * math.cos(b), y + h * .38, z + q * math.sin(b)), (x + q * math.cos(a), y + h * .38, z + q * math.sin(a))], (math.cos(c), 0, math.sin(c)))
V = ['club_verre_' + n for n in ('ambre', 'vert', 'clair', 'noir', 'rouge', 'bleu')]; ET = ['club_papier', 'club_noir_creux', 'club_laiton_vif']
def fond():
    """panneau d'onyx eclaire par le bas : clair pres de la tablette, sombre en haut, deux fois par bloc"""
    y = np.arange(64)[::-1] % 32 / 32; a = np.array([196, 104, 42.]) * (1 - y[:, None, None]) ** 1.5 + np.array([34, 20, 14.]); return a * (1 + M.nuage(M.alea(60), 64, 7, .1))
M.matiere('lueur_club_onyx', fond())
def etagere(f, k, l, r):
    g = np.random.default_rng(100 + k); f.boite(0, 0, 15, 16, 16, 16, 'club_noir', 'neohd'); f.q('lueur_club_onyx', [(16, 0, 15), (0, 0, 15), (0, 16, 15), (16, 16, 15)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for j in (0, 8):
        f.boite(0, j, 9.4, 16, j + .7, 15, 'club_noir', 'eos'); f.boite(0, j + .05, 9, 16, j + .65, 9.4, 'club_laiton', 'eos'); f.boite(0, j + .7, 14.4, 16, j + 1.1, 15, 'lueur_club_ambre', 'eosd'); x = 1.5; i = 0
        while x < 15.2:
            fo = int(g.integers(0, 4)); q = float(g.uniform(.82, 1.12)) if fo < 3 else 1.1; bouteille(f, x + (q - 1) * .5, j + .7, 12 + .5 * (i % 2), float(g.uniform(5.2, 6.7)), q, V[int(g.choice(6, p=[.3, .16, .2, .14, .1, .1]))], ET[int(g.integers(0, 3))], fo); x += 2.62; i += 1
    for ok, x0, x1 in ((l, 15.4, 16), (r, 0, .6)): ok or f.boite(x0, 0, 8.8, x1, 16, 15, 'club_noir', 's')
bloc('arriere_bar_etagere', (4, etagere), [(0, 0, 9, 16, 16, 16)], 'Étagère à bouteilles, onyx éclairé', 'Back bar shelf, lit onyx', lum=6, cotes=True)
def meuble(f, k, l, r):
    f.boite(0, 0, 4, 16, 1.6, 16, 'club_noir_creux', 'eohd'); f.boite(0, 14.4, 2, 16, 16, 16, 'club_marbre', 'eo'); f.boite(0, 13.6, 2.6, 16, 14.4, 3.4, 'club_laiton', 'eohs')
    if k == 0:                                # porte pleine cannelee
        f.q('club_bois', [(16, 1.6, 3.4), (0, 1.6, 3.4), (0, 14.4, 3.4), (16, 14.4, 3.4)]); cotes(f, rang, lin(0, 1, 6), 3.4, 2.4, 12.8, .8, 'club_bois_clair', plein=.24); f.boite(7.6, 6, 2, 8.4, 10, 2.6, 'club_laiton_vif', 's')
    else:                                     # vitrine froide : cadre noir, fond eclaire, bouteilles
        f.boite(0, 1.6, 3, 1.2, 14.4, 9, 'club_noir', 'dhs'); f.boite(14.8, 1.6, 3, 16, 14.4, 9, 'club_noir', 'dhs'); f.boite(1.2, 1.6, 3, 14.8, 2.6, 9, 'club_noir', 'deos'); f.boite(1.2, 12.8, 3, 14.8, 13.6, 9, 'club_noir', 'heos'); f.q('club_noir_creux', [(14.8, 2.6, 9), (1.2, 2.6, 9), (1.2, 12.8, 9), (14.8, 12.8, 9)]); f.boite(1.6, 12.3, 4, 14.4, 12.8, 4.6, 'lueur_club_opale', 'h'); g = np.random.default_rng(7)
        f.boite(1.2, 7.4, 4, 14.8, 7.8, 9, 'club_inox', 'eos')
        for y in (2.6, 7.8):
            for i in range(5): bouteille(f, 2.7 + i * 2.65, y, 6.6, 4.4, .95, V[(i + int(y)) % 6], ET[i % 3], i % 2)
        f.boite(.3, 6, 2.2, .9, 10.4, 3, 'club_laiton_vif', 's')
    for ok, x, v in ((l, 16, 1), (r, 0, -1)): ok or flanc(f, 'club_bois', [(4, 0), (4, 1.6), (3, 1.6), (3, 14.4), (16, 14.4), (16, 0)], x, v)
bloc('arriere_bar_meuble', (2, meuble), [(0, 0, 2, 16, 16, 16)], 'Meuble de bar', 'Back bar cabinet', lum=3, cotes=True)
# ---------------------------------------------------------------- sieges
MAT = [('club_cuir', 'club_cuir_clair'), ('club_velours', 'club_velours_clair'), ('club_nuit', 'club_nuit_clair')]
def tabouret(f, k):
    a, b = MAT[k]; f.tour(8, 8, [(4.2, 0), (4.1, .5), (1, 1), (.65, 1.6), (.65, 11.6)], 'club_noir', 10, haut=False); f.tour(8, 8, [(1.6, 11.4), (3.6, 12.2)], 'club_laiton_sombre', 10, haut=False); f.tube([(8 + 3.1 * math.cos(t), 4.6, 8 + 3.1 * math.sin(t)) for t in lin(0, 2 * PI, 10)[:-1]], .32, 'club_laiton', 4, ferme=True)
    for t in (PI / 2, PI * 7 / 6, PI * 11 / 6): f.tube([(8, 4.6, 8), (8 + 3.1 * math.cos(t), 4.6, 8 + 3.1 * math.sin(t))], .24, 'club_laiton', 3, bouts=False)
    f.tour(8, 8, [(3.6, 12.2), (4.5, 12.8), (4.5, 14), (3.9, 14.7)], a, 12); T = lin(PI * .12, PI * .88, 6); ro, ri = 5, 4.2      # petit dossier enveloppant
    for u, v in zip(T, T[1:]):
        c = (u + v) / 2; q = lambda r, t, y: (8 + r * math.cos(t), y, 8 + r * math.sin(t)); qo(f, a, [q(ro, u, 14), q(ro, v, 14), q(ro, v, 18.4), q(ro, u, 18.4)], (math.cos(c), 0, math.sin(c))); qo(f, b, [q(ri, u, 14.4), q(ri, v, 14.4), q(ri, v, 18.4), q(ri, u, 18.4)], (-math.cos(c), 0, -math.sin(c))); qo(f, 'club_laiton', [q(ro, u, 18.4), q(ro, v, 18.4), q(ri, v, 18.4), q(ri, u, 18.4)], (0, 1, 0)); qo(f, a, [q(ro, u, 14), q(ro, v, 14), q(ri, v, 14.4), q(ri, u, 14.4)], (0, -1, 0))
    for t, s in ((T[0], -1), (T[-1], 1)): q = lambda r, y: (8 + r * math.cos(t), y, 8 + r * math.sin(t)); qo(f, a, [q(ro, 14), q(ri, 14.4), q(ri, 18.4), q(ro, 18.4)], (-s * math.sin(t), 0, s * math.cos(t)))
bloc('tabouret_perigee', [F(tabouret, k) for k in range(3)], [(3.5, 0, 3.5, 12.5, 14.5, 12.5)], 'Tabouret de bar PÉRIGÉE', 'PÉRIGÉE bar stool', son='metal')
def banquette(f, P, S, SC, k, l=True, r=True):
    a, b = MAT[k]; h = H_BANQ; D = [(2.6, 0, 'club_noir_creux'), (2.6, 2, 'club_laiton'), (1.6, 2, 'club_laiton'), (1.6, 2.6, a), (1, 3.6, a), (1, 7.2, b), (1.8, 8.6, b), (11.6, 9, None)]
    nappe(f, P, S, D); nappe(f, P, S, [(11.9, h - 1, b), (12.6, h, 'club_laiton'), (12.9, h, 'club_noir'), (15.6, h, 'club_noir'), (15.6, 0, None)]); nappe(f, P, S, [(11.9, 8.9, a), (11.9, h - 1, None)]); cotes(f, P, SC, 11.9, 8.9, h - 1.4, 1.3, b, plein=.26, dessus=b)
    C = [(2.6, 0), (2.6, 2), (1.6, 2), (1, 3.6), (1, 7.2), (1.8, 8.6), (11.6, 9), (11.9, h - 1), (12.6, h), (15.6, h), (15.6, 0)]
    for ok, x, v in ((l, 16, 1), (r, 0, -1)): ok or flanc(f, a, C, x, v)
bloc('banquette_perigee', (3, lambda f, k, l, r: banquette(f, rang, [0, 1], lin(0, 1, 4), k, l, r)), [(0, 0, 1, 16, 9, 16), (0, 9, 11, 16, 19, 16)], 'Banquette PÉRIGÉE', 'PÉRIGÉE banquette', cotes=True)
bloc('banquette_perigee_rentrant', [F(banquette, rentrant, lin(0, 1, 6), lin(0, 1, 6), k) for k in range(3)], [(0, 0, 0, 16, 9, 16), (0, 9, 11, 16, 19, 16), (11, 9, 0, 16, 19, 11)], 'Banquette PÉRIGÉE, angle rentrant', 'PÉRIGÉE banquette, inner corner')
bloc('banquette_perigee_sortant', [F(banquette, sortant, lin(0, 1, 6), lin(0, 1, 3), k) for k in range(3)], [(3, 0, 3, 16, 9, 16), (11, 9, 11, 16, 19, 16)], 'Banquette PÉRIGÉE, angle sortant', 'PÉRIGÉE banquette, outer corner')
# ---------------------------------------------------------------- tables
def verre(f, x, z, y, m='club_verre_ambre'): f.tour(x, z, [(.62, y), (.8, y + 1.8)], m, 6, haut=False); f.cyl(x, y + 1.1, z, .7, .1, 'club_verre_rouge' if m.endswith('clair') else 'club_glace', 6)
def coupe_(f, x, z, y): f.tour(x, z, [(.7, y), (.12, y + .15), (.12, y + 1.6), (.62, y + 2.4), (.5, y + 3.6)], 'club_verre_clair', 6, haut=False)
def veilleuse(f, x, z, y): f.tour(x, z, [(1.1, y), (1.1, y + .4), (.8, y + .4)], 'club_laiton', 8, haut=False); f.tour(x, z, [(.8, y + .4), (.95, y + 1.4), (.6, y + 2.2)], 'lueur_club_ambre', 8)
def seau(f, x, z, y):
    f.tour(x, z, [(1.7, y), (2.3, y + 3.6), (2.5, y + 3.8)], 'club_laiton', 10, haut=False); f.tour(x, z, [(2.5, y + 3.8), (2.1, y + 3.8), (2, y + 3)], 'club_laiton_sombre', 10, haut=False); f.cyl(x, y + 2.9, z, 2.05, .1, 'club_glace', 8)
    o = Forme(); o.tour(8, 8, [(.85, 0), (.85, 2.6), (.3, 3.8), (.3, 5.2)], 'club_verre_vert', 6); o.cyl(8, 3.9, 8, .36, 1.4, 'club_laiton_vif', 6); t = math.radians(24)
    for m, p, uv in o.f: f.f.append((m, [(x + (a - 8) * math.cos(t) + b * math.sin(t) - .6, y + 1.8 + b * math.cos(t) - (a - 8) * math.sin(t), z + c - 8) for a, b, c in p], uv))
def table_basse(f, k):
    f.tour(8, 8, [(4.6, 0), (4.6, .6), (3.4, .6)], 'club_laiton', 12, haut=False); f.tour(8, 8, [(3.4, .6), (3.4, 7)], 'club_noir', 12, haut=False); y = 8.2
    for i in range(12): t = PI * (i + .5) / 6; x, z = 8 + 3.45 * math.cos(t), 8 + 3.45 * math.sin(t); f.tube([(x, .6, z), (x, 7, z)], .25, 'club_laiton_sombre', 3, bouts=False)
    f.tour(8, 8, [(3.4, 7), (7.2, 7), (7.4, 7.3), (7.4, 7.8)], 'club_laiton', 16, haut=False); f.tour(8, 8, [(7.4, 7.8), (7.1, 8.2)], 'club_marbre', 16)
    if k == 1: seau(f, 9.6, 9.6, y); coupe_(f, 5, 6, y); coupe_(f, 7.4, 4, y); coupe_(f, 4.4, 9.6, y); veilleuse(f, 11.4, 5, y)
    if k == 2: veilleuse(f, 8.6, 8.2, y); verre(f, 4.6, 6.6, y); verre(f, 11.6, 10.4, y, 'club_verre_clair')
bloc('table_vip', [F(table_basse, k) for k in range(3)], [(1, 0, 1, 15, 8.2, 15)], 'Table basse PÉRIGÉE', 'PÉRIGÉE low table', son='stone', lum=3)
def mange_debout(f, k):
    f.tour(8, 8, [(5, 0), (5, .5), (1.2, 1.2), (.75, 2), (.75, 15)], 'club_noir', 12, haut=False); f.tour(8, 8, [(1.3, 5.6), (1.3, 6.2)], 'club_laiton', 8, bas=True); f.tour(8, 8, [(.75, 15), (6.4, 15.4), (6.6, 15.8), (6.6, 16.4)], 'club_laiton', 16, haut=False); f.tour(8, 8, [(6.6, 16.4), (6.3, 17)], 'club_marbre', 16)
    if k == 1: veilleuse(f, 8, 8, 17); verre(f, 4.6, 6.4, 17); verre(f, 11, 10.6, 17, 'club_verre_clair')
bloc('mange_debout', [F(mange_debout, k) for k in range(2)], [(5, 0, 5, 11, 15, 11), (1.5, 15, 1.5, 14.5, 17, 14.5)], 'Mange-debout', 'Standing table', son='stone', lum=2)
def suspension(f):
    """globe d'opale a demi couvert d'une coque noire : un quartier de lune au-dessus du comptoir"""
    f.tour(8, 8, [(1.8, 15.2), (2.2, 16)], 'club_noir', 8, bas=True, haut=False); f.tube([(8, 10, 8), (8, 15.3, 8)], .22, 'club_laiton', 4, bouts=False); f.tour(8, 8, [(1, 9.7), (.6, 10.7)], 'club_laiton', 8)
    boule(f, 8, 5.6, 8, 4.5, 'club_noir', 12, 3, 0, PI * .5); boule(f, 8, 5.6, 8, 4, 'lueur_club_opale', 12, 4, PI * .5, PI); f.tour(8, 8, [(4.5, 5.1), (4.7, 5.35), (4.5, 5.6)], 'club_laiton_vif', 12, haut=False); f.tour(8, 8, [(4, 5.1), (4.5, 5.1)][::-1], 'club_laiton', 12, haut=False)
bloc('suspension_perigee', [F(suspension)], [(3.5, 1, 3.5, 12.5, 16, 12.5)], 'Suspension demi-lune', 'Half-moon pendant', lum=11, son='metal')
