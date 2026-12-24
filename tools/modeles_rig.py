"""modeles_rig.py : le rig qui recoit les enceintes, vide. Portique de coin en diagonale, suspentes, support de cabine, plateau d'angle, niche.
Pixels, 16 = 1 bloc. Le bloc central va de 0 a 16. Le portique et le plateau sont dessines dans un repere local (gauche-droite, haut, arriere) tourne de 45 degres."""
import math, numpy as np
from PIL import Image, ImageDraw
from atelier import Forme
from registre import matiere, ensemble
import textures as T
PI = math.pi; S = math.sqrt(.5); G = 16.0
# ------------------------------------------------ matieres, 64 px par bloc
def acier(c, br, use, seed, clair=14):
    """acier thermolaque : grain fin, nuages, quelques frottements clairs"""
    T.R = np.random.default_rng(seed); a = np.full((64, 64, 3), c, float) + T.nuage(64, 7, br * .55) + T.R.normal(0, 1.6, (64, 64, 1)); im = T.image(a); d = ImageDraw.Draw(im)
    for _ in range(use):
        x, y = T.R.integers(4, 58, 2); l = T.R.integers(2, 9); k = T.R.integers(clair // 2, clair + 1); d.line((x, y, x + l, y + T.R.integers(-2, 3)), fill=tuple(int(v + k) for v in c))
    return im
matiere('acier_noir', acier((40, 41, 45), 2.4, 2, 1, 6)); matiere('acier_tube', acier((48, 50, 54), 2.2, 3, 2, 7)); matiere('acier_arete', acier((74, 76, 81), 6, 16, 3)); matiere('platine', acier((60, 62, 67), 4, 10, 4))
matiere('acier_creux', acier((25, 26, 29), 1.6, 0, 5))
def perfore():
    """tole perforee en quinconce, bordee de plein tous les blocs"""
    a = np.array(acier((38, 39, 43), 2, 2, 9)).astype(float); yy, xx = np.mgrid[0:64, 0:64]
    for i in range(16):
        for j in range(8):
            cx, cy = i * 4 + 2, j * 8 + 2 + (i % 2) * 4; d = np.hypot((xx - cx + 32) % 64 - 32, (yy - cy + 32) % 64 - 32); a[d < 1.3] = (13, 13, 15); a[(d >= 1.3) & (d < 2.1) & (yy > cy)] += 9
    return a
matiere('acier_perfore', perfore())
def larmee():
    a = np.array(acier((41, 42, 46), 2.6, 7, 6)).astype(float)
    yy, xx = np.mgrid[0:64, 0:64]
    for i in range(8):
        for j in range(8):
            cx, cy = i * 8 + 4, j * 8 + 4; s = 1 if (i + j) % 2 else -1
            dx = (xx - cx + 32) % 64 - 32; dy = (yy - cy + 32) % 64 - 32; u = (dx + s * dy) * S; v = (-s * dx + dy) * S; r = (u / 3.6) ** 2 + (v / 1.15) ** 2
            a += np.where(r < 1, 17 + 15 * np.clip(-v, -1, 1) * 1, 0)[..., None]; a -= np.where((r >= 1) & (r < 1.9) & (v > 0), 9, 0)[..., None]
    return a
matiere('tole_larmee', larmee())
def strie(): a = T.uni((25, 25, 26), 1.5, 64); a[::4] += 9; a[1::4] += 4; a[3::4] -= 6; return a
matiere('caoutchouc', strie())
def mat(c=(19, 19, 21), t=64): return T.uni(c, .8, t)
matiere('noir_mat', mat())
def maille():
    """grille fine noir mat sur fond noir : on ne voit pas au travers, et rien ne scintille de loin"""
    a = mat((24, 24, 26), 128); yy, xx = np.mgrid[0:128, 0:128]; a[(xx % 4 < 2) & ((yy + (xx // 4 % 2) * 2) % 4 < 2)] = (9, 9, 10); return a
matiere('grille_fine', maille())
def quart():
    im = Image.new('RGB', (16, 16), (19, 19, 21)); d = ImageDraw.Draw(im); d.ellipse((1, 1, 14, 14), fill=(44, 45, 48), outline=(10, 10, 11)); d.line((4, 11, 11, 4), fill=(12, 12, 13), width=2); return im
matiere('quart_tour', quart())
def sangle():
    a = T.uni((30, 30, 33), 2, 32); a[::2] += 5; a[5:8] = (150, 118, 66); a[24:27] = (150, 118, 66); a[:, ::4] -= 5; return a
matiere('sangle', sangle())
def cordon():
    a = T.uni((60, 58, 58), 3, 64); y, x = np.mgrid[0:64, 0:64]; a += (np.sin((x / 64 * 24 + np.abs((y % 8) - 4) * .07) * 2 * PI) * 9)[..., None]; return a
matiere('soudure', cordon()); matiere('boulon', acier((104, 107, 112), 5, 6, 8))
def brosses():
    im = Image.new('RGB', (32, 32), (30, 30, 32)); d = ImageDraw.Draw(im); d.rounded_rectangle((1, 5, 30, 26), 9, fill=(12, 12, 13), outline=(62, 63, 66)); 
    for x in range(5, 28, 2): d.line((x, 8, x, 23), fill=(28, 28, 30) if x % 4 else (19, 19, 20))
    d.line((4, 15, 27, 15), fill=(5, 5, 6)); return im
matiere('passe_cable', brosses())
def goulotte():
    """couvercle de gaine : joint sur chaque bord, vis quart de tour, joint d'aboutage tous les blocs"""
    im = acier((44, 45, 50), 2, 1, 12).resize((32, 64)); d = ImageDraw.Draw(im); d.line((4, 0, 4, 63), fill=(20, 20, 22)); d.line((27, 0, 27, 63), fill=(20, 20, 22)); d.line((5, 0, 5, 63), fill=(66, 68, 73)); d.line((28, 0, 28, 63), fill=(66, 68, 73)); d.line((4, 0, 27, 0), fill=(18, 18, 20)); d.line((4, 1, 27, 1), fill=(68, 70, 75))
    for y in (10, 52): d.ellipse((14, y - 2, 18, y + 2), fill=(108, 110, 115), outline=(24, 24, 26)); d.line((15, y, 17, y), fill=(30, 30, 32))
    return im
matiere('goulotte', goulotte())
def etiquette(gros, petit):
    im = Image.new('RGB', (384, 144), (19, 19, 21)); d = ImageDraw.Draw(im); d.rounded_rectangle((9, 9, 374, 134), 12, outline=(168, 134, 80), width=4)
    d.text((192, 60), gros, font=T.police(88, graisse=600), fill=(238, 234, 224), anchor='mm'); d.text((192, 114), ' '.join(petit), font=T.police(22, graisse=400), fill=(196, 164, 108), anchor='mm')
    for x in (24, 359): d.ellipse((x - 5, 67, x + 5, 77), fill=(120, 122, 126))
    return im.resize((128, 48), Image.LANCZOS)
for l in 'ABCD': matiere('etiquette_f1_' + l.lower(), etiquette('F1-' + l, 'PISTE'))
matiere('etiquette_f1_dj', etiquette('F1-DJ', 'CABINE')); matiere('etiquette_f1_club2', etiquette('F1-C2', 'CLUB 2'))
# ------------------------------------------------ outils
class Rep:
    """un repere local : centre du bloc central, x a droite de l'avant... z vers l'arriere, tourne de `a` degres dans le sens horaire"""
    def __init__(s, a): s.c, s.s = math.cos(math.radians(a)), math.sin(math.radians(a))
    def __call__(s, x, y, z): return (8 + x * s.c - z * s.s, y, 8 + x * s.s + z * s.c)
def bloc(f, W, x0, y0, z0, x1, y1, z1, m, sauf='', b=0, mb='acier_arete'):
    """boite dans le repere W ; h d n s e o comme dans atelier ; b : chanfrein du dessus"""
    o = Forme(); o.boite(x0, y0, z0, x1, y1 - b, z1, m, sauf + ('h' if b else ''))
    if b:
        L = [(x1, z0), (x0, z0), (x0, z1), (x1, z1)]; I = [(x1 - b, z0 + b), (x0 + b, z0 + b), (x0 + b, z1 - b), (x1 - b, z1 - b)]
        for i, c in enumerate('nose'):
            j = (i + 1) % 4
            if c not in sauf: o.q(mb, [(L[i][0], y1 - b, L[i][1]), (L[j][0], y1 - b, L[j][1]), (I[j][0], y1, I[j][1]), (I[i][0], y1, I[i][1])])
        o.q(m, [(I[2][0], y1, I[2][1]), (I[3][0], y1, I[3][1]), (I[0][0], y1, I[0][1]), (I[1][0], y1, I[1][1])])
    for mm, p, uv in o.f: f.q(mm, [W(*a) for a in p], uv)
def _vec(a): return np.array(a, float)
def coupures(p, q, mini=4, axes=(0, 1, 2)):
    """points du segment p-q ou il change de case, sans morceau minuscule"""
    p, q = _vec(p), _vec(q); L = np.linalg.norm(q - p); T_ = []
    for k in axes:
        if abs(q[k] - p[k]) > 1e-6:
            lo, hi = sorted((p[k], q[k]))
            for i in range(math.ceil(lo / G - 1e-6), math.floor(hi / G + 1e-6) + 1): T_.append((i * G - p[k]) / (q[k] - p[k]))
    R = [0.]
    for t in sorted(T_):
        if (t - R[-1]) * L > mini and (1 - t) * L > mini: R.append(t)
    return [p + (q - p) * t for t in R + [1.]]
def tige(f, p, q, r, m='acier_tube', n=6, bouts='', coupe=True, mini=4):
    """barre ronde entre deux points du monde, coupee case par case"""
    p, q = _vec(p), _vec(q); d = (q - p) / np.linalg.norm(q - p); u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [S, 0, S]); u /= np.linalg.norm(u); v = np.cross(d, u)
    A = [[c + r * (math.cos(2 * PI * (j + .5) / n) * u + math.sin(2 * PI * (j + .5) / n) * v) for j in range(n)] for c in (coupures(p, q, mini) if coupe is True else [p, (p + q) / 2, q] if coupe == 'milieu' else [p, q])]
    for a, b in zip(A, A[1:]):
        for j in range(n): f.q(m, [a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]])
    for k, a in (('p', A[0][::-1]), ('q', A[-1])):
        if k in bouts:
            for i in range(1, n - 1, 2): f.q(m, [a[0]] + a[i:i + 3])
def poutre(f, p, q, w, h, m='acier_tube', sauf=''):
    """tube carre horizontal ; p, q : axe du dessous ; w large, h haut"""
    P = coupures(p, q); d = P[-1] - P[0]; d /= np.linalg.norm(d); c = np.cross([0, 1, 0], d) * w / 2; H = np.array([0, h, 0.])
    for a, b in zip(P, P[1:]):
        for k, z in (('h', [a - c + H, a + c + H, b + c + H, b - c + H]), ('d', [a + c, a - c, b - c, b + c]), ('g', [a + c, b + c, b + c + H, a + c + H]), ('r', [b - c, a - c, a - c + H, b - c + H])):
            if k not in sauf: f.q(m, z[::-1])
def cone(f, c, r0, y0, r1, y1, m='soudure', n=8, dessus=False):
    A = [[(c[0] + r * math.cos(2 * PI * (j + .5) / n), y, c[2] + r * math.sin(2 * PI * (j + .5) / n)) for j in range(n)] for r, y in ((r0, y0), (r1, y1))]
    for j in range(n): f.q(m, [A[0][(j + 1) % n], A[0][j], A[1][j], A[1][(j + 1) % n]])
    if dessus:
        t = A[1][::-1] if y1 > y0 else A[1]
        for i in range(1, n - 1, 2): f.q(m, [t[0]] + t[i:i + 3])
def vis(f, c, axe, r=.55, h=.5, n=6):
    """tete de boulon posee en c, qui sort selon axe"""
    tige(f, c, _vec(c) + _vec(axe) * h, r, 'boulon', n, 'q', False)
def plaque(f, W, pts, y0, y1, m, dessous=False, bord='acier_arete'):
    """tole d'epaisseur y1-y0, contour local (x,z) convexe, dans le sens direct vu de dessus"""
    A = [W(x, y1, z) for x, z in pts]; B = [W(x, y0, z) for x, z in pts]; n = len(pts)
    for i in range(1, n - 1, 2): f.q(m, [A[0]] + A[i:i + 3])
    for i in range(n): k = (i + 1) % n; f.q(bord, [B[i], B[k], A[k], A[i]])
    if dessous:
        for i in range(1, n - 1, 2): f.q(m, ([B[0]] + B[i:i + 3])[::-1])
def gousset(f, W, pts, x, e, m='platine', axe='x'):
    """tole verticale mince ; pts (z,y) ou (x,y) ; deux faces et la tranche"""
    P = lambda a, y, d: W(x + d, y, a) if axe == 'x' else W(a, y, x + d); n = len(pts); s = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if (s > 0) == (axe == 'z') else pts[::-1]
    a = [P(*p, e / 2) for p in pts]; b = [P(*p, -e / 2) for p in pts]
    for i in range(1, n - 1, 2): f.q(m, [a[0]] + a[i:i + 3]); f.q(m, ([b[0]] + b[i:i + 3])[::-1])
    for i in range(n): k = (i + 1) % n; f.q('acier_arete', [b[i], b[k], a[k], a[i]])
def rentre(poly, d):
    """contour convexe (x,z), sens horaire vu de dessus (x droite, z bas), rentre de d"""
    n = len(poly); L = []
    for i in range(n):
        a, b = _vec(poly[i]), _vec(poly[(i + 1) % n]); t = (b - a) / np.linalg.norm(b - a); no = np.array([-t[1], t[0]]); L.append((a + no * d, t))
    R = []
    for i in range(n):
        (p, t), (q, u) = L[i - 1], L[i]; k = np.linalg.solve(np.array([t, -u]).T, q - p); R.append(tuple(p + t * k[0]))
    return R
def etiq(f, W, m, x, y, z, l, h, e=.35):
    """plaque gravee qui regarde l'avant local"""
    bloc(f, W, x - l / 2, y - h / 2, z - e, x + l / 2, y + h / 2, z, 'boulon', 'ns'); f.q(m, [W(x + l / 2, y - h / 2, z - e), W(x - l / 2, y - h / 2, z - e), W(x - l / 2, y + h / 2, z - e), W(x + l / 2, y + h / 2, z - e)], [(0, 0), (1, 0), (1, 1), (0, 1)])
# ------------------------------------------------ portique de coin
D = Rep(45); O = Rep(0)
CONTOUR = [(x * 16, z * 16) for x, z in ((-.5, -2.5), (2.5, .5), (2.5, 1.5), (1.5, 2.5), (-1.5, 2.5), (-2.5, 1.5), (-2.5, -1.5), (-1.5, -2.5))]      # monde, centre du bloc central = 0, sens horaire
PT = 16 * math.sqrt(.5)                        # les montants tombent au milieu de leur bloc : (2,1) (1,2) (-1,2) et leurs symetriques
MA, MB, MC = (3 * PT, -PT), (3 * PT, PT), (PT, 3 * PT)
MONTANTS = [(s * x, z) for x, z in (MA, MB, MC) for s in (1, -1)]
def segments():
    """les cotes du contour, coupes aux memes endroits pour chaque retrait : (i, t0, t1)"""
    R = []
    for i in range(8):
        a, b = _vec(CONTOUR[i]), _vec(CONTOUR[(i + 1) % 8]); d = b - a; ts = {0., 1.}
        for k in range(2):
            if abs(d[k]) > 1e-6:
                for g in range(-3, 4):
                    t = (g * 16 + 8 - a[k]) / d[k]
                    if .01 < t < .99: ts.add(round(float(t), 6))
        ts = sorted(ts); R += [(i, u, v) for u, v in zip(ts, ts[1:])]
    return R
SEG = segments()
def ceinture(f, profil):
    """profil : (retrait, y, matiere de la bande qui arrive ici)"""
    P = [(rentre(CONTOUR, r) if r else [tuple(map(float, c)) for c in CONTOUR], y, m) for r, y, m in profil]
    for (A, ya, _), (B, yb, m) in zip(P, P[1:]):
        if m is None: continue
        for i, u, v in SEG:
            j = (i + 1) % 8; q = lambda C, t: tuple(_vec(C[i]) + (_vec(C[j]) - _vec(C[i])) * t)
            # sur les cotes droits, la coupure suit la grille quel que soit le retrait
            def pt(C, t, y):
                x, z = q(C, t); w = _vec(CONTOUR[i]) + (_vec(CONTOUR[j]) - _vec(CONTOUR[i])) * t
                if 0 < t < 1:
                    if abs(CONTOUR[i][1] - CONTOUR[j][1]) < 1e-6: x = w[0]
                    elif abs(CONTOUR[i][0] - CONTOUR[j][0]) < 1e-6: z = w[1]
                return (8 + x, y, 8 + z)
            f.q(m, [pt(A, v, ya), pt(A, u, ya), pt(B, u, yb), pt(B, v, yb)])
def couvre(f, retrait, y, m, dessus=True):
    """le contour entier, une face par case"""
    C = [_vec(c) for c in rentre(CONTOUR, retrait)]
    for i in range(-2, 3):
        for k in range(-2, 3):
            p = [_vec(a) for a in ((i * 16 - 8, k * 16 - 8), (i * 16 + 8, k * 16 - 8), (i * 16 + 8, k * 16 + 8), (i * 16 - 8, k * 16 + 8))]
            for a in range(8):
                u, v = C[a], C[(a + 1) % 8]; n = np.array([-(v - u)[1], (v - u)[0]]); r = []
                for e in range(len(p)):
                    g, h = p[e], p[(e + 1) % len(p)]; dg, dh = (g - u) @ n, (h - u) @ n
                    if dg >= -1e-9: r.append(g)
                    if dg * dh < -1e-12: r.append(g + (h - g) * dg / (dg - dh))
                p = r
                if len(p) < 3: break
            if len(p) < 3 or abs(sum(p[e][0] * p[(e + 1) % len(p)][1] - p[(e + 1) % len(p)][0] * p[e][1] for e in range(len(p)))) < 1: continue
            q = [(8 + a[0], y, 8 + a[1]) for a in p]; q = q[::-1] if dessus else q
            for e in range(1, len(q) - 1, 2): f.q(m, [q[0]] + q[e:e + 3])
def raidisseurs(f, y0, y1, r):
    """nervures verticales du creux, a chaque coupure et a chaque angle"""
    for i, u, v in SEG:
        a, b = _vec(CONTOUR[i]), _vec(CONTOUR[(i + 1) % 8]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]])
        if u == 0: continue
        p = a + (b - a) * u; e = .4; X = lambda k, d, y: (8 + p[0] + t[0] * k + n[0] * d, y, 8 + p[1] + t[1] * k + n[1] * d)
        f.q('acier_arete', [X(e, .15, y0), X(-e, .15, y0), X(-e, .15, y1), X(e, .15, y1)]); f.q('acier_noir', [X(-e, .15, y0), X(-e, r, y0), X(-e, r, y1), X(-e, .15, y1)]); f.q('acier_noir', [X(e, r, y0), X(e, .15, y0), X(e, .15, y1), X(e, r, y1)])
def pied(f, x, z, y, n=6, nc=8):
    """platine boulonnee et cordon de soudure au pied d'un montant"""
    k = 2.5; bloc(f, D, x - k, y, z - k, x + k, y + .8, z + k, 'platine', 'd'); c = D(x, 0, z)
    for a in (-1, 1):
        for b in (-1, 1): vis(f, D(x + a * 1.75, y + .8, z + b * 1.75), (0, 1, 0), .5, .45, n)
    cone(f, c, 1.85, y + .8, 1.2, y + 1.45, n=nc)
def travee(f, y0, y1):
    """les trois faces fermees entre deux planchers : montants, treillis des cotes, colonne de cables a l'arriere"""
    for x, z in MONTANTS:
        a, b = D(x, y0 + .8, z), D(x, y1, z); tige(f, a, b, 1.2, n=8 if (abs(x), z) == MA else 6, mini=8.5)
    h = y1 - y0; N = [y0 + 3.2 + (h - 6.4) * t for t in (0, 1 / 3, 2 / 3, 1)]
    for s in (1, -1):
        for i in range(3):
            p, q = (D(s * MA[0], N[i], MA[1]), D(s * MB[0], N[i + 1], MB[1])) if i % 2 == 0 else (D(s * MB[0], N[i], MB[1]), D(s * MA[0], N[i + 1], MA[1]))
            tige(f, p, q, .55, n=4, coupe='milieu')
        for y in (N[1], N[2]): tige(f, D(s * MA[0], y, MA[1]), D(s * MB[0], y, MB[1]), .55, n=4, coupe='milieu')
def colonne(f, y0, y1, sorties):
    """gaine fermee entre les deux montants arriere, pattes boulonnees, passe-cables face aux prises des enceintes"""
    Z0, Z1 = 32.3, 36.3; ys = [y0] + [y for y in range(0, 400, 16) if y0 + 3 < y < y1 - 3] + [y1]
    C = [(-2.6, Z0), (-2.6, Z1), (2.6, Z1), (2.6, Z0)]
    for a, b in zip(ys, ys[1:]):
        for i in range(4): (x0, z0), (x1, z1) = C[i], C[(i + 1) % 4]; f.q('goulotte', [D(x0, a, z0), D(x1, a, z1), D(x1, b, z1), D(x0, b, z0)], [(0, 0), (1, 0), (1, (b - a) / 16), (0, (b - a) / 16)])
    for y in ys[1:-1] if len(ys) > 3 else []:
        for s in (1, -1): x0, x1 = sorted((s * 2.6, s * (MC[0] - 1))); bloc(f, D, x0, y - 5, 33.7, x1, y - 3.4, 34.3, 'platine', 'eo')
    for y in sorties: bloc(f, D, -2.2, y - 1.7, Z0 - .5, 2.2, y + 1.7, Z0, 'boulon', 'ns'); f.q('passe_cable', [D(2.2, y - 1.7, Z0 - .5), D(-2.2, y - 1.7, Z0 - .5), D(-2.2, y + 1.7, Z0 - .5), D(2.2, y + 1.7, Z0 - .5)], [(0, 0), (1, 0), (1, 1), (0, 1)])
def entree_haute(f, y):
    """passe-cable au dos de la gaine : les cables qui arrivent d'un boitier mural au-dessus du passage"""
    Z = 36.3; bloc(f, D, -2.2, y - 1.9, Z, 2.2, y + 1.9, Z + .5, 'boulon', 'ns'); f.q('passe_cable', [D(-2.2, y - 1.9, Z + .5), D(2.2, y - 1.9, Z + .5), D(2.2, y + 1.9, Z + .5), D(-2.2, y + 1.9, Z + .5)], [(0, 0), (1, 0), (1, 1), (0, 1)])
def patins(f, y, L):
    for x, z, w, p in L:
        for s in (1, -1): bloc(f, D, s * x - w / 2, y, z - p / 2, s * x + w / 2, y + .25, z + p / 2, 'caoutchouc', 'd')
H = 64.0      # dessus du plateau ; les f221 posent sur le sol de la salle, y 0
PRISES_BAS, PRISES_HAUT = (5.8, 24.5), (H + 8, H + 20.1)       # hauteur des prises arriere : f221, f221 / ds15, ds210
GY = (38.5, 57.8)      # la grille : le haut des f221 est a 37,5, le dessous du plateau a 58
def grille(f):
    """panneau amovible derriere les montants avant : 4,6 px derriere la face des f221, 1 px au-dessus d'elles. Cadre, maille fine sur fond noir, vis quart de tour, poignees"""
    y0, y1 = GY; L = 32.0; z = -8.8; a, b = z - .55, z + .55; w = 1.2; n = 'noir_mat'
    for u, v in ((y0, y0 + w), (y1 - w, y1)): bloc(f, D, -L, u, a, L, v, b, n)
    for x0, x1 in ((-L, -L + w), (L - w, L)): bloc(f, D, x0, y0 + w, a, x1, y1 - w, b, n, 'hd')
    q = [(L - w, y0 + w), (w - L, y0 + w), (w - L, y1 - w), (L - w, y1 - w)]; f.q('grille_fine', [D(x, y, z - .1) for x, y in q]); f.q(n, [D(x, y, z + .1) for x, y in q[::-1]])
    for s in (1, -1):
        u, v = sorted((s * (L - .2), s * (MA[0] - .4)))
        for y in (y0 + 3.2, y1 - 3.2): bloc(f, D, u, y - 1, a - 1.4, v, y + 1, a - .1, n)      # pattes sur les montants
        for y in (y0 + w / 2, y1 - w / 2):
            for x in (s * (L - .8), s * 10.6): f.q('quart_tour', [D(x + .55, y - .55, a - .04), D(x - .55, y - .55, a - .04), D(x - .55, y + .55, a - .04), D(x + .55, y + .55, a - .04)], [(0, 0), (1, 0), (1, 1), (0, 1)])
        x = s * 20; bloc(f, D, x - 3, y0 + .3, a - 1.1, x + 3, y0 + .9, a - .5, n)
        for d in (-2.7, 2.7): bloc(f, D, x + d - .3, y0 + .3, a - .5, x + d + .3, y0 + .9, a, n, 'ns')
def barre(f):
    """barre de protection basse devant les f221 : un tube, trois pieds enfiches dans des platines vissees, une goupille par pied"""
    z = -18.0; y = 4.6
    tige(f, D(-27.5, y, z), D(27.5, y, z), .95, 'acier_tube', 8, 'pq', mini=6)
    for x in (-24, 0, 24):
        bloc(f, D, x - 2.4, 0, z - 2, x + 2.4, .6, z + 2, 'platine', 'd'); c = D(x, 0, z); cone(f, c, 1.15, .6, 1.15, 2.3, 'acier_noir', 6, True); tige(f, D(x, 2.3, z), D(x, y - .7, z), .75, 'acier_tube', 6)
        for s in (-1.7, 1.7): vis(f, D(x + s, .6, z), (0, 1, 0), .5, .35, 4)
        tige(f, D(x - 1.7, 1.5, z), D(x + 1.7, 1.5, z), .28, 'boulon', 4, 'pq', False)      # goupille
def portique(lettre):
    f = Forme()
    # au sol : seulement un bord d'acier de 1 px, biseaute dehors, autour de l'empreinte
    ceinture(f, [(0, 0, 0), (1.2, 1, 'acier_arete'), (2.4, 1, 'acier_tube'), (2.4, 0, 'acier_tube')])
    # etage du bas
    travee(f, 0, H - 8); colonne(f, 0, H - 6, PRISES_BAS); grille(f); barre(f)
    for x, z in MONTANTS: av = (abs(x), z) == MA; pied(f, x, z, 0, n=6 if av else 4, nc=8 if av else 6)
    # plateau : cadre en U, sous-face, deux poutres d'un montant a l'autre, plaque sur le bandeau
    ceinture(f, [(0, H - 6, 0), (0, H - 4.7, 'acier_tube'), (1.2, H - 4.4, 'acier_arete'), (1.2, H - 2, 'acier_noir'), (0, H - 2, 'acier_creux'), (0, H - .5, 'acier_tube'), (.5, H, 'acier_arete')])
    couvre(f, 0, H - 6, 'acier_noir', False); couvre(f, .5, H, 'tole_larmee'); patins(f, H, [(11.5, -6, 7, 5), (11.5, 14, 7, 5)])
    etiq(f, D, 'etiquette_f1_' + lettre, 0, H - 3.05, -16 * math.sqrt(2) + .1, 15.6, 5.85, .5)
    for x, z in (MA, MB, MC): poutre(f, D(-x, H - 8, z), D(x, H - 8, z), 2.6, 2, sauf='h')
    # etage du haut
    travee(f, H, H + 48); colonne(f, H, H + 48, PRISES_HAUT); entree_haute(f, H + 41)
    for x, z in MONTANTS: pied(f, x, z, H, n=4, nc=8 if (abs(x), z) == MA else 6)
    # couronne : ceinture de tubes, croix de contreventement, noeuds et ridoirs
    T_ = [MA, MB, MC, (-MC[0], MC[1]), (-MB[0], MB[1]), (-MA[0], MA[1])]; K = H + 48
    for a, b in zip(T_, T_[1:] + T_[:1]): poutre(f, D(a[0], K, a[1]), D(b[0], K, b[1]), 2.6, 3)
    for s in (1, -1): tige(f, D(s * MA[0], K + 1.5, MA[1]), D(-s * MC[0], K + 1.5, MC[1]), .6, n=4)
    bloc(f, D, -2.4, K + .9, 2 * PT - 2.4, 2.4, K + 2.1, 2 * PT + 2.4, 'platine')
    for x, z in MONTANTS: plaque(f, D, [(x + 2.8 * math.cos(-t), z + 2.8 * math.sin(-t)) for t in [i * PI / 3 for i in range(6)]], K + 3, K + 3.7, 'platine')
    for x, z in (MA, MC):
        for s in (1, -1): ridoir(f, D(s * x, K + 3.7, z), K + 16)
    return f
def ridoir(f, c, y1):
    """patte soudee, manille, lanterne de reglage, tige jusqu'a l'etage suivant"""
    x, y, z = c; o = Rep(45); o0 = lambda a, b, d: (x + a * S - d * S, b, z + a * S + d * S)
    bloc(f, o0, -1.3, y, -.4, 1.3, y + 2.6, .4, 'platine', 'd'); tige(f, (x, y + 1.6, z), (x, y + 4.4, z), .45, 'boulon', 4)
    cone(f, c, .5, y + 4.4, 1, y + 5, 'boulon', 6); cone(f, c, 1, y + 5, 1, y + 8.6, 'boulon', 6); cone(f, c, 1, y + 8.6, .5, y + 9.2, 'boulon', 6); tige(f, (x, y + 9, z), (x, y1, z), .5, n=4)
def marge(poly, d): return rentre(poly, d)
def tranches(poly, y0, y1, pas=4):
    """collision d'un contour (monde, centre 0) : les cases entieres d'un bloc, les autres en marches de `pas` pixels"""
    n = len(poly); ed = [(_vec(poly[i]), _vec(poly[(i + 1) % n])) for i in range(n)]
    dedans = lambda x, z: all((b - a)[0] * (z - a[1]) - (b - a)[1] * (x - a[0]) > -1e-6 for a, b in ed); R = []
    for i in range(-3, 4):
        for k in range(-3, 4):
            X, Z = i * 16 - 8, k * 16 - 8; L = []
            for a in range(0, 16, pas):
                w = [b for b in range(0, 16, pas) if dedans(X + b + pas / 2, Z + a + pas / 2)]
                if w: L.append((w[0], w[-1] + pas, a, a + pas))
            G_ = []
            for w0, w1, a0, a1 in L:
                if G_ and G_[-1][:2] == [w0, w1]: G_[-1][3] = a1
                else: G_.append([w0, w1, a0, a1])
            R += [(X + 8 + w0, y0, Z + 8 + a0, X + 8 + w1, y1, Z + 8 + a1) for w0, w1, a0, a1 in G_]
    return R
def boite_axe(c, r, y0, y1): return (c[0] - r, y0, c[2] - r, c[0] + r, y1, c[2] + r)
def boites_barre(p, q, r, y0, y1):
    """collision d'une barre horizontale : une boite par morceau de case"""
    R = []
    for a, b in zip(coupures(p, q, 1), coupures(p, q, 1)[1:]):
        n = 1 if min(abs(a[0] - b[0]), abs(a[2] - b[2])) < 1 else 2
        for i in range(n): u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; R.append((min(u[0], v[0]) - r * .7, y0, min(u[2], v[2]) - r * .7, max(u[0], v[0]) + r * .7, y1, max(u[2], v[2]) + r * .7))
    return R
def borne(L):
    """garde chaque boite dans la case de son centre : pas de case occupee pour un debord d'un pixel"""
    R = []
    for b in L: c = [math.floor((b[k] + b[k + 3]) / 32) * 16 for k in (0, 2)]; R.append((max(b[0], c[0]), b[1], max(b[2], c[1]), min(b[3], c[0] + 16), b[4], min(b[5], c[1] + 16)))
    return R
PIEDS = {tuple(math.floor(v / 16) for v in D(x, 0, z)[::2]) for x, z in MONTANTS} | {(-2, 2)}      # cases des montants et de la gaine
P_COL = [b for b in tranches(CONTOUR, 0, 1) if max(abs(round(b[0] // 16)), abs(round(b[2] // 16))) == 2] + [(16 + i, 0, i - 16, 20 + i, 1, i - 12) for i in (0, 12)] + tranches(CONTOUR, H - 6, H)
P_COL += [boite_axe(D(x, 0, z), 1.5, a, b) for x, z in MONTANTS for a, b in ((0, H - 6), (H, H + 52))]
P_COL += [(-18.6, a, 32, -16, b, 34.6) for a, b in ((0, H - 6), (H, H + 48))]      # la colonne de cables, hors des 3 x 3 cases ou PAcraft donne une collision a l'enceinte
_T = [MA, MB, MC, (-MC[0], MC[1]), (-MB[0], MB[1]), (-MA[0], MA[1])]
P_COL += borne([b for a, c in zip(_T, _T[1:] + _T[:1]) for b in boites_barre(D(a[0], 0, a[1]), D(c[0], 0, c[1]), 1.6, H + 48, H + 51)] + [b for s in (1, -1) for b in boites_barre(D(s * MA[0], 0, MA[1]), D(-s * MC[0], 0, MC[1]), 1, H + 48.8, H + 50.2)])
P_COL += borne(boites_barre(D(-31, 0, -PT), D(31, 0, -PT), .6, GY[0], 48))
def groupe_p(x, y, z):
    if (x, y, z) == (1, 3, -1): return 'face'
    return 'bord' if y == 0 else 'montant_bas' if y < 3 else 'plateau' if y == 3 else 'montant_haut' if y < 7 else 'couronne'
FER, BLOC_FER, NOIR = 'minecraft:iron_ingot', 'minecraft:iron_block', 'minecraft:black_dye'
ensemble('portique_f1', [portique(l) for l in 'abcd'], P_COL, "Portique F1", 'F1 gantry', groupe_p, diagonale=True, libres=lambda x, y, z: y > 1 or y == 0 and (x, z) not in PIEDS, variantes_sur=[(1, 3, -1)], noms=[f'portique_f1_{l}' for l in 'ABCD'],
         aide=("Se pose d'un geste, l'avant vers vous. Accroupi, main vide, en créatif : change la lettre", 'Placed in one go, front towards you. Sneak with an empty hand in creative: changes the letter'), recette=(['BIB', 'I I', 'BNB'], {'B': BLOC_FER, 'I': FER, 'N': NOIR}))
# ------------------------------------------------ suspentes : un etage par bloc
def suspente(k):
    """k & 1 : sens du treillis ; k & 2 : platine sous la charpente"""
    f = Forme(); haut = k & 2; y1 = 15.2 if haut else 16
    for x, z in (MA, MC):
        for s in (1, -1):
            c = D(s * x, 0, z); tige(f, c, (c[0], y1, c[2]), .5, n=4)
            if haut:
                bloc(f, D, s * x - 3, 15.2, z - 3, s * x + 3, 16, z + 3, 'platine', 'h'); cone(f, c, .6, 12.4, 1.6, 15.2, 'boulon', 6); [vis(f, D(s * x + a * 2.1, 15.2, z + a * 2.1), (0, -1, 0), .5, .45, 4) for a in (-1, 1)]
            elif k == 1 and z < 0: cone(f, c, .95, 6.6, .95, 9.4, 'boulon', 4)
    s = 1 if k & 1 else -1; tige(f, D(-s * MC[0], .3, MC[1]), D(s * MC[0], 15 if haut else 15.7, MC[1]), .4, n=4)
    return f
ensemble('suspente_f1', [suspente(k) for k in range(4)], [boite_axe(D(s * x, 0, z), 1, 0, 16) for x, z in (MA, MC) for s in (1, -1)], 'Suspentes de portique F1', 'F1 gantry hangers', lambda x, y, z: '', pose='etage', libres=lambda x, y, z: True, diagonale=True, suite='portique_f1',
         noms=['suspente_f1_paire', 'suspente_f1_impaire', 'suspente_f1_haut_paire', 'suspente_f1_haut_impaire'], aide=("Quatre tiges, un étage par bloc. Cliquez le portique ou le dernier étage pour monter", 'Four rods, one level per block. Click the gantry or the last level to go up'), recette=(['I I', 'INI', 'I I'], {'I': FER, 'N': NOIR}, 8))
# ------------------------------------------------ support de cabine F1-DJ
def support():
    """socle bas, aussi large que le res2, dessus au niveau du plancher du DJ. L'enceinte devant, la boite a cables derriere"""
    f = Forme(); W = lambda x, y, z: (x, y, z); X, Z = 16, 32
    P = lambda r: [(X - r, r), (r, r), (r, Z - r), (X - r, Z - r)]
    def bande(r0, y0, r1, y1, m):
        a, b = P(r0), P(r1)
        for i in range(4): k = (i + 1) % 4; f.q(m, [(a[i][0], y0, a[i][1]), (a[k][0], y0, a[k][1]), (b[k][0], y1, b[k][1]), (b[i][0], y1, b[i][1])])
    for x in (3, 13):
        for z in (3, 29): cone(f, (x, 0, z), 1.5, 0, 1.5, .8, 'caoutchouc', 8)
    f.q('acier_noir', [(0, .8, 0), (X, .8, 0), (X, .8, Z), (0, .8, Z)])
    for r0, y0, r1, y1, m in ((0, .8, 0, 2.4, 'acier_tube'), (0, 2.4, 1.4, 2.8, 'acier_arete'), (1.4, 2.8, 1.4, 13, 'acier_perfore'), (1.4, 13, 0, 13, 'acier_creux'), (0, 13, 0, 15.5, 'acier_tube'), (0, 15.5, .5, 16, 'acier_arete')): bande(r0, y0, r1, y1, m)
    f.q('tole_larmee', [(.5, 16, Z - .5), (X - .5, 16, Z - .5), (X - .5, 16, .5), (.5, 16, .5)])
    for c, (x0, x1) in (('e', (.1, 1.6)), ('o', (14.4, 15.9))):      # raidisseurs des flancs
        for z in (1.4, 16, Z - 1.4): bloc(f, W, x0, 2.6, z - .6, x1, 13, z + .6, 'acier_arete', 'hd' + c)
    etiq(f, W, 'etiquette_f1_dj', 8, 7.9, 1.4, 12, 4.5, .5)
    for x in (3, 13): bloc(f, W, x - 1.6, 16, 1.6, x + 1.6, 16.25, 14.6, 'caoutchouc', 'd')
    # derriere l'enceinte : butee et boite a cables a passe-cable
    bloc(f, W, 2, 16, 17.2, 14, 16.9, 17.9, 'acier_arete', 'd')      # le res2 peut tourner de 10 degres de chaque cote
    bloc(f, W, 2.2, 16, 19, 13.8, 16.3, 27, 'platine', 'd'); bloc(f, W, 4, 16.3, 20.6, 12, 16.6, 25.4, 'boulon', 'dh'); f.q('passe_cable', [(4, 16.6, 25.4), (12, 16.6, 25.4), (12, 16.6, 20.6), (4, 16.6, 20.6)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for x in (3.1, 12.9):
        for z in (20, 26): vis(f, (x, 16.3, z), (0, 1, 0), .5, .3)
    # sortie arriere, si le dos du socle est libre
    bloc(f, W, 3, 5, Z - 1.4, 13, 11, Z - .7, 'platine', 'n')
    for x in (5.6, 10.4): tige(f, (x, 8, Z - .7), (x, 8, Z - .05), 1.2, 'boulon', 6, 'q'); A = [(x + .8 * math.cos((i + .5) * PI / 3), 8 + .8 * math.sin((i + .5) * PI / 3), Z - .02) for i in range(6)]; f.q('acier_creux', A[:4]); f.q('acier_creux', [A[0]] + A[3:])
    return f
ensemble('support_f1_dj', [support()], [(0, 0, 0, 16, 16, 32)], 'Support de retour F1-DJ', 'F1-DJ monitor stand', lambda x, y, z: '',
         aide=("Porte un res2. Le dessus se met au niveau du plancher du DJ", 'Holds one res2. Its top goes level with the DJ floor'), recette=(['BBB', ' I ', 'INI'], {'B': BLOC_FER, 'I': FER, 'N': NOIR}))
# ------------------------------------------------ plateau d'angle F1-C2, club 2 : murs a gauche et derriere (ouest et sud pour facing=north)
XA, XM = 12.4, 24.0
PAN = 8.8      # le pan coupe avant passe par le coin du bloc central
ANGLE = [(-XM, -XA), (XA - PAN, -XA), (XA, PAN - XA), (XA, XM), (-XM, XM)]
def ruban(f, W, pts, y0, y1, e=.22):
    """sangle plate : bande verticale le long de pts (x,z), avec son epaisseur"""
    P = [np.array(p, float) for p in pts]; N = []
    for i in range(len(P)): t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); N.append(np.array([t[1], -t[0]]) * e)
    l = 0
    for i in range(len(P) - 1):
        a, b, m, n = P[i], P[i + 1], N[i], N[i + 1]; k = l + np.linalg.norm(b - a) / 4; A, B, A2, B2 = a + m, b + n, a - m, b - n; X = lambda p, y: W(p[0], y, p[1]); uv = [(l, 0), (k, 0), (k, 1), (l, 1)]
        for q, w in (([X(B, y0), X(A, y0), X(A, y1), X(B, y1)], [uv[1], uv[0], uv[3], uv[2]]), ([X(A2, y0), X(B2, y0), X(B2, y1), X(A2, y1)], uv)): f.q('sangle', q, [(u - math.floor(l), v) for u, v in w])
        f.q('caoutchouc', [X(A2, y1), X(B2, y1), X(B, y1), X(A, y1)]); f.q('caoutchouc', [X(A, y0), X(B, y0), X(B2, y0), X(A2, y0)]); l = k
def angle(tendue):
    """tendue : la sangle entoure le res2 ; sinon elle est rangee sur son crochet, au mur"""
    f = Forme(); n = len(ANGLE); C = [ANGLE, rentre(ANGLE, 1.1), rentre(ANGLE, .5)]
    def bande(a, ya, b, yb, m, cotes=(0, 1, 2)):
        for i in cotes: k = (i + 1) % n; f.q(m, [(8 + b[k][0], yb, 8 + b[k][1]), (8 + a[k][0], ya, 8 + a[k][1]), (8 + a[i][0], ya, 8 + a[i][1]), (8 + b[i][0], yb, 8 + b[i][1])])
    bande(C[0], 10.6, C[0], 11.8, 'acier_tube'); bande(C[0], 11.8, C[1], 12, 'acier_arete'); bande(C[1], 12, C[1], 14.2, 'acier_noir'); bande(C[1], 14.2, C[0], 14.2, 'acier_creux'); bande(C[0], 14.2, C[0], 15.5, 'acier_tube'); bande(C[0], 15.5, C[2], 16, 'acier_arete')
    for poly, y, m, sens in ((C[2], 16, 'tole_larmee', -1), (C[0], 10.6, 'acier_noir', 1)):
        p = [(8 + x, y, 8 + z) for x, z in poly][::sens]; f.q(m, p[:4]); f.q(m, [p[0], p[3], p[4]])
    for s in (1, -1): bloc(f, D, s * 6.2 - 2, 16, -7, s * 6.2 + 2, 16.25, 6.4, 'caoutchouc', 'd')
    L = 11.4; etiq(f, D, 'etiquette_f1_club2', 0, 13.05, -(2 * XA - PAN) * S + .1, 9.4, 3.5, .45)
    # deux consoles : platine au mur, jambe de force, goussets. La seconde est le miroir de la premiere par la diagonale
    for miroir in (0, 1):
        g = Forme(); W = lambda x, y, z: (8 + x, y, 8 + z)
        bloc(g, W, -24, -13, -4, -22.9, 10.6, 4, 'platine', 'oh'); a, b = W(-22.9, -8.5, 0), W(5.6, 10.6, 0); tige(g, a, b, 1.25, n=8)
        poutre(g, W(-22.9, 8.6, 0), W(9.5, 8.6, 0), 2.4, 2, sauf='h'); bloc(g, W, 9.5, 8.6, -1.2, 9.6, 10.6, 1.2, 'acier_arete', 'ohns')
        gousset(g, W, [(-22.9, 8.6), (-22.9, 2.6), (-16.9, 8.6)], 0, .8, axe='z')
        bloc(g, W, -22.9, -11, -1.9, -22.2, -6, 1.9, 'soudure', 'o')
        for y in (-11.4, -4, 3, 8.4)[:4]:
            for z in (-2.7, 2.7): vis(g, W(-22.9, y, z), (1, 0, 0), .7, .55)
        for m, p, uv in g.f: f.q(m, [(8 - (q[2] - 8), q[1], 8 - (q[0] - 8)) for q in p][::-1] if miroir else p, uv)
    # passe-cable dans le coin, et goulotte courte vers le mur du fond
    bloc(f, D, -2.6, 16, 19, 2.6, 16.3, 23, 'boulon', 'dh'); f.q('passe_cable', [D(-2.6, 16.3, 23), D(2.6, 16.3, 23), D(2.6, 16.3, 19), D(-2.6, 16.3, 19)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    bloc(f, D, -2, 5, 19.6, 2, 10.6, 24, 'acier_noir', 'h')
    # sangle a cliquet : un ancrage par mur, 14 px au-dessus du plateau, entre le logo et le pavillon du res2
    YS = (29.9, 31.2); YM = sum(YS) / 2; Mi = lambda p: (16 - p[1], 16 - p[0]); g = Forme(); W = lambda x, y, z: (x, y, z)
    bloc(g, W, -16, 28.3, 6.4, -15.3, 31.9, 11.6, 'platine', 'o')
    for z in (7.3, 10.7): vis(g, (-15.3, 30.1, z), (1, 0, 0), .5, .4)
    bloc(g, W, -15.3, YM - .9, 8.5, -13.6, YM + .9, 9.5, 'boulon', 'o')
    for m, p, uv in g.f: f.q(m, p, uv); f.q(m, [(16 - q[2], q[1], 16 - q[0]) for q in p][::-1], uv[::-1] if uv else None)
    for p in ((9.1, -3.6), Mi((9.1, -3.6))): vis(f, (p[0], 16, p[1]), (0, 1, 0), .55, .35)
    if tendue:
        c = lambda x, z: (lambda q: (q[0], q[2]))(D(x, 0, z)); g_ = [(-13.8, 9), c(-9.0, 7.7), c(-9.0, -7.1), c(-8.4, -7.7)]; ruban(f, W, g_ + [Mi(p) for p in g_[::-1]], *YS)
        for u, v in ((-9.6, -8.5), (8.5, 9.6)): bloc(f, D, u, YS[0] - .7, -8.3, v, YS[1] + .5, -5.6, 'caoutchouc')      # protege-angles
        u = np.array(g_[1]) - g_[0]; u /= np.linalg.norm(u); R_ = lambda x, y, z: (g_[0][0] + u[0] * x - u[1] * z, y, g_[0][1] + u[1] * x + u[0] * z)
        bloc(f, R_, 3, YS[0] - .4, -.6, 7.6, YS[1] + .4, .6, 'boulon'); bloc(f, R_, 3.6, YS[0] - .1, -1.3, 9, YS[1] + .1, -.6, 'platine')      # cliquet
    else:
        for r_, z0 in ((3.2, 9.0), (2.5, 9.2)):      # lovee et pendue au crochet
            f.tube([(-13.9 - .5 * (r_ < 3), YM - 2.9 + r_ * 1.15 * math.sin(t), z0 + r_ * .75 * math.cos(t)) for t in [2 * PI * i / 10 for i in range(10)]], .4, 'sangle', 4, True)
        bloc(f, W, -14.9, YM - 7.6, 7.4, -13.3, YM - 5.6, 10.8, 'boulon')
    return f
ensemble('plateau_f1_c', [angle(False), angle(True)], [(-16, 23, 6, -13, 32, 12), (4, 28, 29, 10, 32, 32), (8.5, 16, -4.3, 9.7, 16.4, -3.1), (19.1, 16, 6.3, 20.3, 16.4, 7.5), (0, 10.6, 0, 16, 16, 16), (-16, 10.6, 0, 0, 16, 16), (0, 10.6, 16, 16, 16, 32), (-16, 10.6, 16, 0, 16, 32), (-16, -13, 4, -14.9, 10.6, 12), (4, -13, 30.9, 12, 10.6, 32)], "Plateau d'angle F1-C2 (club 2)", 'F1-C2 corner shelf (club 2)', lambda x, y, z: '', pose='angle', diagonale=True, libres=lambda x, y, z: y > 0, noms=['plateau_f1_c_sangle_rangee', 'plateau_f1_c'],
         murs=[(-2, 0, 0, 'east'), (0, 0, 2, 'north'), (-2, 1, 0, 'east'), (0, 1, 2, 'north')], aide=("Se pose dans l'angle de deux murs, 3 blocs au-dessus du sol. Porte un res2. Accroupi, main vide, en créatif : tend ou range la sangle", 'Goes in a corner between two walls, 3 blocks above the floor. Holds one res2. Sneak with an empty hand in creative: fastens or stows the strap'), recette=(['BB ', 'II ', 'IN '], {'B': BLOC_FER, 'I': FER, 'N': NOIR}))
# ------------------------------------------------ niche au sol F1-C2, club 2
def niche():
    f = Forme(); W = lambda x, y, z: (x, y, z); X0, X1, AV, AR = -16, 32, -5.5, 32; V = [-16, 0, 16, 32]; Zs = [AV, 16, AR]
    pave = lambda x0, x1, z0, z1, y, m, dessus=True: [f.q(m, ([(a, y, d), (b, y, d), (b, y, c), (a, y, c)])[::1 if dessus else -1]) for a, b in zip(*[[max(x0, min(x1, v)) for v in V]] * 1, [max(x0, min(x1, v)) for v in V[1:]]) if b - a > .1 for c, d in ((max(z0, AV), min(z1, 16)), (max(z0, 16), min(z1, AR))) if d - c > .1]
    # socle : tole larmee affleurante, patins, facade basse a ouies
    pave(-14.5, 30.5, AV, 30.5, 16, 'tole_larmee')
    for x in (-8, 24):
        for z in (0, 14): bloc(f, W, x - 3.5, 16, z - 2, x + 3.5, 16.25, z + 5, 'caoutchouc', 'd')
    f.q('acier_creux', [(32, 1.5, -4), (-16, 1.5, -4), (-16, 14.5, -4), (32, 14.5, -4)])
    def ouies(y0, y1, n, trous):
        h = (y1 - y0) / n
        for x0, x1 in trous:
            for i in range(n): y = y0 + i * h; f.q('acier_tube', [(x1, y, AV + .3), (x0, y, AV + .3), (x0, y + h * .8, AV + 2.6), (x1, y + h * .8, AV + 2.6)]); f.q('acier_arete', [(x1, y - .35, AV + .3), (x0, y - .35, AV + .3), (x0, y, AV + .3), (x1, y, AV + .3)])
    ouies(2.6, 14, 5, ((-13.4, -1.6), (17.6, 29.4)))
    bloc(f, W, -1.6, 1.4, AV + .2, 17.6, 14.6, -4, 'acier_noir', 'hds'); etiq(f, W, 'etiquette_f1_club2', 8, 8.2, AV + .2, 16, 6, .35)
    # joues, fond a ouverture, plafond
    for x0, x1, i, e in ((-16, -14.5, 'e', 'o'), (30.5, 32, 'o', 'e')):
        for y0, y1 in ((16, 32), (32, 48)):
            for z0, z1 in ((AV, 16), (16, 32)):
                if y0 == 16 or 1: bloc(f, W, x0, y0, z0, x1, y1, z1, 'acier_noir', 'hdns')
        for z0, z1 in ((AV, 16), (16, 32)): x = X0 if e == 'o' else X1; q = [(x, 0, z0), (x, 0, z1), (x, 16, z1), (x, 16, z0)]; f.q('acier_noir', q if e == 'o' else q[::-1])
    cadre = lambda z, s, m: [f.q(m, ([(b, y0, z), (a, y0, z), (a, y1, z), (b, y1, z)])[::s]) for a, b, y0, y1 in ((-14.5, 0, 16, 36), (16, 30.5, 16, 36), (0, 16, 16, 17.5), (0, 16, 30.5, 36))]
    cadre(30.4, 1, 'acier_noir'); [f.q('acier_noir', [(a, y0, 32), (b, y0, 32), (b, y1, 32), (a, y1, 32)]) for a, b, y0, y1 in ((-16, 0, 0, 16), (0, 16, 0, 16), (16, 32, 0, 16), (-16, 0, 16, 32), (16, 32, 16, 32), (0, 16, 16, 17.5), (0, 16, 30.5, 32), (-16, 0, 32, 48), (0, 16, 32, 48), (16, 32, 32, 48))]
    for q in ([(0, 17.5, 32), (0, 17.5, 30.4), (0, 30.5, 30.4), (0, 30.5, 32)], [(16, 17.5, 30.4), (16, 17.5, 32), (16, 30.5, 32), (16, 30.5, 30.4)], [(0, 17.5, 32), (0, 17.5, 30.4), (16, 17.5, 30.4), (16, 17.5, 32)][::-1], [(0, 30.5, 30.4), (0, 30.5, 32), (16, 30.5, 32), (16, 30.5, 30.4)][::-1]): f.q('acier_arete', q)
    for a, b in ((-12.5, -2), (18, 28.5)):      # ouies du fond
        for y in range(19, 34, 3): bloc(f, W, a, y, 29.6, b, y + 1.6, 30.4, 'acier_tube', 's')
    pave(-14.5, 30.5, AV, 24, 36, 'acier_noir', False); pave(-14.5, 30.5, AV, 24, 36.6, 'acier_creux'); pave(X0, X1, AV, AR, 48, 'acier_noir')
    ouies(38, 46.6, 4, ((-13.4, 0), (0, 16), (16, 29.4)))
    # cadre en saillie : montants, traverses, goussets boulonnes
    Z0, Z1, e = -6.5, AV, 2.4
    for a, b in ((X0, X0 + e), (X1 - e, X1)):
        for y0, y1 in ((0, 16), (16, 32), (32, 48)): bloc(f, W, a, y0, Z0, b, y1, Z1 + 1, 'acier_tube', 'hds')
    for y0, y1 in ((0, 1.6), (14.4, 16), (35.6, 37.6), (46.2, 48)):
        for a, b in ((X0 + e, 0), (0, 16), (16, X1 - e)): bloc(f, W, a, y0, Z0, b, y1, Z1 + 1, 'acier_tube', 'seo')
    for s in (0, 1):
        for y, t, w in ((35.6, -1, 3), (46.2, -1, 4.4)):
            m = lambda x: 16 - x if s else x; p = [(m(X0 + e), y), (m(X0 + e + w), y), (m(X0 + e), y + t * w)]
            q = [(a, b, Z0 + .5) for a, b in p]; no = np.cross(_vec(q[1]) - _vec(q[0]), _vec(q[2]) - _vec(q[0]))[2]; f.q('platine', q if no < 0 else q[::-1])
        for y in (2.2, 8, 13.8, 18, 26, 34, 39, 45.6): vis(f, (X0 + 1.2 if not s else X1 - 1.2, y, Z0), (0, 0, -1), .5, .35, 6)
    return f
N_COL = [(-16, 0, 0, 32, 16, 32), (-16, 16, 0, -14.5, 36, 32), (30.5, 16, 0, 32, 36, 32), (-14.5, 16, 30.4, 0, 36, 32), (16, 16, 30.4, 30.5, 36, 32), (0, 16, 30.4, 16, 17.5, 32), (0, 30.5, 30.4, 16, 36, 32), (-16, 36, 0, 32, 48, 32)]
ensemble('niche_f1_c', [niche()], N_COL, 'Niche de sub F1-C2 (club 2)', 'F1-C2 sub niche (club 2)', lambda x, y, z: '', aide=("Porte un f218, posé dans l'ouverture. Aérée devant et derrière", 'Holds one f218, standing in the opening. Vented front and back'), recette=(['BBB', 'I I', 'BNB'], {'B': FER, 'I': FER, 'N': NOIR}))
