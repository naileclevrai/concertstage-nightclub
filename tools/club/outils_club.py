"""outils_club.py : ce que les familles du decor partagent. Pixels, 16 = 1 bloc ; l'avant regarde le nord (z negatif) ; vu de face, la droite du lecteur est vers x negatif."""
import math, os, sys, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.dont_write_bytecode = True
for p in (ICI, os.path.dirname(ICI)): p in sys.path or sys.path.insert(0, p)
import registre as REG
from atelier import Forme
from decoupe import decoupe
PI = math.pi; G = 16.0
def F(fn, *a, **k): f = Forme(); fn(f, *a, **k); return f
def bloc(id, *a, **k): REG.bloc(id, *a, **k)
def ensemble(id, *a, lum=0, **k):
    """comme registre.ensemble, avec une lumiere fixe : voir INTEGRATION.md, une ligne a ajouter dans genere.py"""
    REG.ensemble(id, *a, **k); REG.ENSEMBLES[id]['lum'] = lum
def normale(p):
    n = np.zeros(3)
    for i in range(len(p)): n += np.cross(p[i], p[(i + 1) % len(p)])
    return n
def qo(f, m, p, vers, uv=None):
    """une face, retournee s'il le faut pour regarder `vers`"""
    p = [tuple(map(float, a)) for a in p]
    if normale(np.array(p)) @ np.array(vers, float) < 0: p = p[::-1]; uv = uv and uv[::-1]
    f.q(m, p, uv)
def decale(P, d, ferme=True):
    """contour deplace de d vers sa gauche, a onglet"""
    P = np.array(P, float); n = len(P); R = []
    for i in range(n):
        a = P[i] - P[i - 1] if ferme or i else P[1] - P[0]; b = P[(i + 1) % n] - P[i] if ferme or i < n - 1 else P[-1] - P[-2]; a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); u = np.array([-a[1], a[0]]); v = np.array([-b[1], b[0]]); R.append(P[i] + d * (u + v) / (1 + u @ v))
    return np.array(R)
def balaie(f, chemin, profil, ferme=False):
    """tire un profil [(d, z, matiere)] le long d'un chemin (x,y) ; d compte vers la droite du chemin ; matiere : celle du trait qui part de ce point.
    Le profil se parcourt du dos a l'avant du cote du chemin, puis vers l'exterieur : la face regarde alors dehors"""
    L = [(decale(chemin, -d, ferme), z) for d, z, _ in profil]; n = len(chemin)
    for i in range(n if ferme else n - 1):
        j = (i + 1) % n; t = np.array(chemin[j], float) - chemin[i]; t /= np.linalg.norm(t); no = np.array([t[1], -t[0]])
        for k in range(len(profil) - 1):
            m = profil[k][2]
            if not m: continue
            (A, za), (B, zb) = L[k], L[k + 1]; dd, dz = profil[k + 1][0] - profil[k][0], zb - za; p = [(*A[i], za), (*A[j], za), (*B[j], zb), (*B[i], zb)]; qo(f, m, p, (no[0] * dz, no[1] * dz, -dd))
def cercle(cx, cy, r, n, a0=0., a1=2 * PI):
    """points d'un cercle dans le sens direct ; d positif = vers l'exterieur pour balaie"""
    e = a1 - a0; k = n if abs(e - 2 * PI) < 1e-9 else n + 1; return [(cx + r * math.cos(a0 + e * i / n), cy + r * math.sin(a0 + e * i / n)) for i in range(k)]
def aplat(f, m, contours, z, vers=(0, 0, -1), uv=None):
    """une plaque plane, trous compris. uv(x,y) facultatif"""
    import mapbox_earcut as E
    P = np.concatenate([np.array(c, float) for c in contours])
    for a in E.triangulate_float64(P, np.cumsum([len(c) for c in contours])).reshape(-1, 3): qo(f, m, [(*P[i], z) for i in a], vers, uv and [uv(*P[i]) for i in a])
def occupees(forme, cand):
    """cases ou le dessin passe vraiment"""
    R, _ = decoupe(forme, cand); return [c for c in cand if R[c]]
def boites_de(forme, cand, mini=2.):
    """collision : dans chaque case occupee, l'encombrement du dessin"""
    R, _ = decoupe(forme, occupees(forme, cand)); B = []
    for c, L in R.items():
        if not L: continue
        A = np.concatenate([np.array(p) for _, p, _ in L]); lo, hi = np.clip(A.min(0), 0, 16), np.clip(A.max(0), 0, 16)
        for k in range(3):
            if hi[k] - lo[k] < mini: lo[k] = min(max((lo[k] + hi[k]) / 2 - mini / 2, 0), 16 - mini); hi[k] = lo[k] + mini
        lo, hi = np.floor(lo * 2) / 2, np.ceil(hi * 2) / 2; B.append(tuple(float(c[k] * 16 + lo[k]) for k in range(3)) + tuple(float(c[k] * 16 + hi[k]) for k in range(3)))
    return B
def parts(cand, n):
    """range les cases en paquets de n au plus ; rend la fonction groupe"""
    D = {c: f'{i // n + 1}' for i, c in enumerate(cand)}; return lambda x, y, z: D[x, y, z]
# ---------------------------------------------------------------- pieces tirees en rang, en angle ou en bout
def rang(s, z): return (16 * s, z)
def rentrant(s, z): t = s * PI / 2; return (z * math.sin(t), z * math.cos(t))              # murs au sud et a l'est : le rang continue a l'ouest (avant au nord) et au nord (avant a l'ouest)
def sortant(s, z): t = s * PI / 2; return (16 - (16 - z) * math.cos(t), 16 - (16 - z) * math.sin(t))      # le rang continue au sud (avant a l'ouest) et a l'est (avant au nord)
def nappe(f, P, S, trait):
    """tire un trait [(z, y, matiere)] parcouru du pied avant vers le haut, puis vers l'arriere ; P(s,z) -> (x,z) place le trait"""
    for a, b in zip(S, S[1:]):
        c = (a + b) / 2
        for (z0, y0, m), (z1, y1, _) in zip(trait, trait[1:]):
            if not m: continue
            u = np.subtract(P(c, z0 + 1e-3), P(c, z0 - 1e-3)); u = u / (np.linalg.norm(u) + 1e-12); p = [(P(a, z0)[0], y0, P(a, z0)[1]), (P(b, z0)[0], y0, P(b, z0)[1]), (P(b, z1)[0], y1, P(b, z1)[1]), (P(a, z1)[0], y1, P(a, z1)[1])]; qo(f, m, p, (-(y1 - y0) * u[0], z1 - z0, -(y1 - y0) * u[1]))
def cotes(f, P, S, z, y0, y1, h, m, n=1, plein=.2, dessus=None):
    """boudins verticaux : entre deux valeurs de S, une bosse de h vers l'avant ; dessus : matiere de la fermeture haute"""
    for a, b in zip(S, S[1:]):
        L = [(a, 0), (a + (b - a) * plein, h), (b - (b - a) * plein, h), (b, 0)]; Q = [P(s, z - k) for s, k in L]
        for i in range(3): p, q = Q[i], Q[i + 1]; u = np.subtract(P(a, z - 1), P(a, z)) + np.subtract(P(b, z - 1), P(b, z)); d = np.subtract(q, p); no = np.array([d[1], -d[0]]); no = no if no @ u > 0 else -no; qo(f, m, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], (no[0], 0, no[1]))
        dessus and qo(f, dessus, [(x, y1, w) for x, w in Q], (0, 1, 0))
def lin(a, b, n): return [a + (b - a) * i / n for i in range(n + 1)]
def flanc(f, m, trait, x, vers):
    """ferme le bout d'un rang : le contour du trait, a x"""
    import mapbox_earcut as E
    P = np.array([(z, y) for z, y, *_ in trait], float)
    for a in E.triangulate_float64(P, np.array([len(P)])).reshape(-1, 3): qo(f, m, [(x, P[i][1], P[i][0]) for i in a], (vers, 0, 0))
def boule(f, cx, cy, cz, r, m, n=10, k=5, t0=0., t1=PI):
    """bande de sphere entre deux angles comptes depuis le haut"""
    for i in range(k):
        a, b = t0 + (t1 - t0) * i / k, t0 + (t1 - t0) * (i + 1) / k
        for j in range(n):
            u, v = 2 * PI * j / n, 2 * PI * (j + 1) / n; q = lambda t, w: (cx + r * math.sin(t) * math.cos(w), cy + r * math.cos(t), cz + r * math.sin(t) * math.sin(w)); p = [q(a, u), q(a, v), q(b, v), q(b, u)]; p = [c for i_, c in enumerate(p) if math.dist(c, p[i_ - 1]) > 1e-5]; c = np.mean(p, 0) - (cx, cy, cz); len(p) > 2 and qo(f, m, p, c)
