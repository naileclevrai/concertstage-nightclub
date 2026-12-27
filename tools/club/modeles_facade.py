"""modeles_facade.py : l'enseigne, l'anneau, les arches, les phases de lune, la vitrine et les lumieres de la facade.
TOUTES LES COTES SONT ICI, en blocs. Changer un nombre suffit : cases, collisions et groupes se recalculent."""
import math, numpy as np
from outils_club import *
import matieres_club as M
# ---------------------------------------------------------------- cotes
ANNEAU = dict(rayon_ext=10.5, rayon_int=9.0, segments=96)              # centre au milieu du bloc central
LETTRES = dict(texte='PÉRIGÉE', hauteur=2.5, largeur=13.2, trait=.45)  # hauteur des capitales sans accent ; centree sur le bloc central
VIDE_MINI = 1.5                                                        # du point le plus proche des lettres au bord interieur de l'anneau
ARCHES = {6: 9, 7: 9, 8: 9, 9: 9}                                      # largeur de baie : hauteur de baie ; plein cintre
PORCHE = dict(largeur=12, hauteur=9, passage=5.94, fleche=3.0)         # anse aplatie
ARCHE_SALLE = dict(largeur=5, hauteur=5)                               # Galerie des Phases, vue des deux cotes
CADRE, JAMBE = 5.6, 6.4                                                # pixels : laiton du cadre, bord de baie a passage
LUNE = 1.35                                                            # rayon des phases de lune
PHASES = 7
VITRINES, VITRINE_H = (5, 7), 4                                        # largeurs et hauteur ; sous la phase de lune, dans les deux arches sans porte
LUM = dict(anneau=13, enseigne=13, porche=11, arche=6, phase=6, vitrine=8, gorge=7, applique=8)   # l'anneau et l'entree dominent
# ---------------------------------------------------------------- enseigne
def alphabet(H, w):
    """lettres de la maison, tracees a la main : traits droits et arcs de cercle, capitales larges"""
    def arc(cx, cy, r, a, b, n): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
    B = H * .42; ro = (H - B) / 2; ri = ro - w; cy = B + ro; cx = H * .31; e = H * .54; m = H / 2
    E = [(0, 0), (e, 0), (e, w), (w, w), (w, m - w / 2), (e * .86, m - w / 2), (e * .86, m + w / 2), (w, m + w / 2), (w, H - w), (e, H - w), (e, H), (0, H)]
    ac = [(e * .30, H + H * .075), (e * .56, H + H * .075), (e * .92, H + H * .27), (e * .56, H + H * .27)]
    trou = [(w, B + w), (w, H - w)] + arc(cx, cy, ri, 90, -90, 10)
    P = [(0, 0), (w, 0), (w, B)] + arc(cx, cy, ro, -90, 90, 14) + [(0, H)]
    R = [(0, 0), (w, 0), (w, B), (w + H * .055, B), (H * .43, 0), (H * .65, 0)] + arc(cx, cy, ro, -60, 90, 12) + [(0, H)]
    o = H / 2; i = o - w; yb = o - w * .72; a = math.degrees(math.asin((yb - o) / i))
    g = arc(o, o, o, 42, 360, 30) + [(H, o + w * .28), (o * 1.08, o + w * .28), (o * 1.08, yb)] + arc(o, o, i, 360 + a, 42, 24)
    return {'E': ([E], e), 'É': ([E, ac], e), 'P': ([P, trou], cx + ro), 'R': ([R, trou], H * .65), 'I': ([[(0, 0), (w, 0), (w, H), (0, H)]], w), 'G': ([g], H)}
def lettre(f, contours, x0, y0):
    """lettre creuse : joue de laiton, levre claire, fond lumineux en retrait, trait de lumiere vers le mur"""
    plan = lambda c: [(x0 - u, y0 + v) for u, v in c]                   # vu du nord, on lit vers x negatif
    aire = lambda c: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(c, c[1:] + c[:1])) / 2
    bords = []
    for c in contours:
        A, B_, C_ = (plan(k) for k in (c, decale(c, .55), decale(c, 1.45))); n = len(c)
        for i in range(n):
            j = (i + 1) % n; t = np.subtract(c[j], c[i]); no = np.array([t[1], -t[0]]) / np.linalg.norm(t); de = (-no[0], no[1], 0); inv = (no[0], -no[1], 0)
            q = lambda m, P, za, Q, zb, vers: qo(f, m, [(*P[i], za), (*P[j], za), (*Q[j], zb), (*Q[i], zb)], vers)
            q('lueur_club_ambre', C_, 15.6, C_, 13.2, de); q('club_laiton', A, 13.2, A, 6.8, de)
            q('club_laiton_vif', A, 6.8, B_, 6, (de[0], de[1], -1)); q('club_laiton_vif', B_, 6, C_, 6, (0, 0, -1)); q('club_laiton_sombre', C_, 6, C_, 8, inv); q('club_laiton_sombre', A, 13.2, C_, 13.2, (0, 0, 1))
        bords.append(C_)
    ext = [b for b, c in zip(bords, contours) if aire(c) > 0]; tr = [b for b, c in zip(bords, contours) if aire(c) < 0]      # l'accent est une piece a part
    for k, b in enumerate(ext): aplat(f, 'lueur_club_opale', [b] + (tr if k == 0 else []), 8)
def enseigne(f):
    H = LETTRES['hauteur'] * 16; A = alphabet(H, LETTRES['trait'] * 16); T = LETTRES['texte']; L = [A[c][1] for c in T]; e = (LETTRES['largeur'] * 16 - sum(L)) / (len(T) - 1); x = 8 + LETTRES['largeur'] * 8
    for c, l in zip(T, L): lettre(f, A[c][0], x, 8 - H / 2); x -= l + e
fe = F(enseigne); VIDE = ANNEAU['rayon_int'] - max(math.hypot(a[0] - 8, a[1] - 8) for _, p, _ in fe.f for a in p) / 16
assert VIDE >= VIDE_MINI, f"lettres trop grandes : il ne reste que {VIDE:.2f} bloc jusqu'a l'anneau"
W2 = math.ceil((LETTRES['largeur'] - 1) / 2); cand = occupees(fe, [(x, y, 0) for x in range(-W2, W2 + 1) for y in range(-2, 4)])
ensemble('enseigne_perigee', [fe], boites_de(fe, cand), 'Enseigne PÉRIGÉE', 'PÉRIGÉE sign', groupe=parts(cand, 32), lum=LUM['enseigne'])
# ---------------------------------------------------------------- anneau
def anneau(f, lune):
    a, b, n = ANNEAU['rayon_int'] * 16, ANNEAU['rayon_ext'] * 16, ANNEAU['segments']; w = b - a; C = cercle(8, 8, a, n)
    # de l'interieur vers l'exterieur : trait de lumiere au ras du fond, joue, face en biseau, tube de lumiere, face plate, arete, joue
    # le tube de lumiere est la partie la plus en avant : rien, meme vu de juste dessous, ne peut couper le cercle (controle : cercle_entier.py)
    balaie(f, C, [(0, 16, 'lueur_club_ambre'), (0, 13.5, 'club_laiton_sombre'), (0, 5, 'club_laiton_vif'), (w * .40, -1, 'club_laiton'), (w * .43, -1, 'lueur_club_chaude'), (w * .46, -3.3, 'lueur_club_chaude'), (w * .52, -4.6, 'lueur_club_chaude'), (w * .60, -4.6, 'lueur_club_chaude'), (w * .66, -3.3, 'lueur_club_chaude'), (w * .69, -1, 'club_laiton'), (w * .94, -1, 'club_laiton_vif'), (w, .4, 'club_laiton_sombre'), (w, 16, None)], True)
    for i in range(16):      # couvre-joints entre deux troncons : c'est ainsi qu'un tel anneau se monte
        t = 2 * PI * (i + .5) / 16; u = np.array([math.cos(t), math.sin(t)]); v = np.array([-u[1], u[0]]); c = np.array([8., 8.]); p = lambda r, s: tuple(c + u * r + v * s); z0, z1 = -1.6, -.9; r0, r1 = a + w * .72, a + w * .92; h = 2.2
        qo(f, 'club_laiton_vif', [(*p(r0, -h), z0), (*p(r1, -h), z0), (*p(r1, h), z0), (*p(r0, h), z0)], (0, 0, -1))
        for A, B_, d in ((p(r0, -h), p(r1, -h), -v), (p(r0, h), p(r1, h), v), (p(r0, -h), p(r0, h), -u), (p(r1, -h), p(r1, h), u)): qo(f, 'club_laiton_sombre', [(*A, z0), (*B_, z0), (*B_, z1), (*A, z1)], (*d, 0))
    if lune:                 # le perigee : la lune au plus pres de la terre, au bas de l'anneau, au-dessus de l'entree
        r = 16.6; cy = 8 - b + r + 1.4; balaie(f, cercle(8, cy, r, 28), [(0, -3.2, 'club_laiton_vif'), (1.4, -2.4, 'club_laiton'), (1.4, 6, None)], True); K = [(1, -3.2), (.8, -5.4), (.45, -6.9), (0, -7.4)]; m = 28; uv = lambda x, y: ((8 - x) / (2 * r) + .5, (y - cy) / (2 * r) + .5)
        for (k0, z0), (k1, z1) in zip(K, K[1:]):
            P0, P1 = cercle(8, cy, r * k0, m), cercle(8, cy, r * k1, m) if k1 else [(8, cy)] * m
            for i in range(m): j = (i + 1) % m; q = [(*P0[i], z0), (*P0[j], z0), (*P1[j], z1)] + ([(*P1[i], z1)] if k1 else []); qo(f, 'lueur_club_lune', q, (0, 0, -1), [uv(*c[:2]) for c in q])
fa = [F(anneau, k) for k in (0, 1)]; R_ = math.ceil(ANNEAU['rayon_ext']); cand = occupees(fa[0], [(x, y, 0) for x in range(-R_, R_ + 1) for y in range(-R_, R_ + 1) if ANNEAU['rayon_int'] - 1 < math.hypot(x, y) < ANNEAU['rayon_ext'] + 1])
ybas = min(c[1] for c in cand); LU = [(x, y, 0) for x in range(-2, 3) for y in range(ybas, ybas + 3)]; LU = [c for c in LU if c in cand or c in occupees(fa[1], cand + [d for d in LU if d not in cand])]; tout = cand + [c for c in LU if c not in cand]
tour_ = sorted((c for c in tout if c not in LU), key=lambda c: math.atan2(c[1], c[0])); q_ = parts(tour_, 32); quart = lambda x, y, z: 'perigee' if (x, y, z) in LU else q_(x, y, z)
ensemble('anneau_perigee', fa, boites_de(fa[1], tout), 'Grand anneau de laiton', 'Great brass ring', groupe=quart, variantes_sur=LU, noms=['anneau_perigee', 'anneau_perigee_lune'], lum=LUM['anneau'])
# ---------------------------------------------------------------- arches
def arche(f, L, H, passage=None, fleche=None, double=False):
    """baie de L x H blocs, posee sur le bloc du milieu ; passage : hauteur libre au milieu, en blocs ; fleche : hauteur de l'arc"""
    xc = 8 if L % 2 else 0; X0, X1 = xc - L * 8, xc + L * 8; Y1 = H * 16; r = L * 8 - JAMBE; top = Y1 - CADRE - 1 if passage is None else passage * 16; fl = r if fleche is None else fleche * 16; ys = top - fl; n = 28 if L < 10 else 36
    C = [(X0 + JAMBE, 0)] + [(xc - r * math.cos(PI * i / n), ys + fl * math.sin(PI * i / n)) for i in range(n + 1)] + [(X1 - JAMBE, 0)]      # de gauche a droite : l'exterieur est a gauche du chemin
    C = C[::-1]
    if double: pr = [(CADRE, 13.6, 'club_laiton'), (CADRE - 1, 14.6, 'club_laiton'), (0, 14.6, 'club_laiton_sombre'), (0, 9.4, 'lueur_club_braise'), (0, 6.6, 'club_laiton_sombre'), (0, 1.4, 'club_laiton'), (CADRE - 1, 1.4, 'club_laiton'), (CADRE, 2.4, None)]
    else: pr = [(0, 16, 'club_noir_creux'), (0, 15.2, 'lueur_club_chaude' if L > 9 else 'lueur_club_braise'), (0, 10 if L > 9 else 12.8, 'club_noir'), (0, 4.5, 'club_laiton_sombre'), (0, 1.2, 'club_laiton_vif'), (1.2, .4, 'club_laiton'), (CADRE - 1.2, .4, 'club_laiton_vif'), (CADRE, 1.6, 'club_laiton_sombre'), (CADRE, 3, None)]
    balaie(f, C, pr); E = decale(C, -CADRE, False)            # ecoincons : tole noire, du cadre au bord de la baie
    for z, v in ((2.6, (0, 0, -1)), (13.4, (0, 0, 1)))[:2 if double else 1]: aplat(f, 'club_noir', [[tuple(p) for p in E] + [(X0, 0), (X0, Y1), (X1, Y1), (X1, 0)]], z, v)
    if double: return
    for y in (3.2, H * 16 * .33):                              # deux agrafes de laiton par jambe
        for x in (X0 + JAMBE - CADRE, X1 - JAMBE): f.boite(x - .3, y, 0, x + CADRE + .3, y + 2.2, 1.2, 'club_laiton_vif', 's')
def pose_arche(id, fr, en, L, H, lum, **k):
    fo = F(arche, L, H, **k); a, b = (-(L // 2), L // 2 + 1) if L % 2 else (-L // 2, L // 2); cand = occupees(fo, [(x, y, 0) for x in range(a, b) for y in range(H)]); ensemble(id, [fo], boites_de(fo, cand), fr, en, groupe=parts(cand, 32), lum=lum)
for L, H in ARCHES.items(): pose_arche(f'arche_{L}', f'Arche de laiton, {L} blocs', f'Brass arch, {L} blocks', L, H, LUM['arche'])
pose_arche('arche_porche', "Arche de l'entrée", 'Entrance arch', PORCHE['largeur'], PORCHE['hauteur'], LUM['porche'], passage=PORCHE['passage'], fleche=PORCHE['fleche']); pose_arche('arche_salle', 'Arche de galerie', 'Gallery arch', ARCHE_SALLE['largeur'], ARCHE_SALLE['hauteur'], LUM['arche'], double=True)
# ---------------------------------------------------------------- phases de lune
def phase(f, k, xc):
    """du premier croissant (0) a la pleine lune : la limite d'ombre est une demi-ellipse, comme dans le ciel. La partie eclairee est a droite de celui qui regarde"""
    r = LUNE * 16 - 1.6; n = 32; co = math.cos(PI * (k + 1) / PHASES); balaie(f, cercle(xc, 8, r, n), [(0, 14.8, 'club_laiton_sombre'), (0, 12.6, 'club_laiton_vif'), (1.6, 12.6, 'club_laiton'), (1.6, 16, None)], True)
    bord = [(xc - r * math.sin(PI * i / 16), 8 + r * math.cos(PI * i / 16)) for i in range(17)]; ombre = [(xc - r * co * math.sin(PI * i / 16), 8 + r * math.cos(PI * i / 16)) for i in range(17)]; uv = lambda x, y: ((xc - x) / (2 * r) + .5, (y - 8) / (2 * r) + .5)
    aplat(f, 'club_noir_creux', [cercle(xc, 8, r, n)], 14.8)
    for i in range(16):      # bande a bande, en avant du fond de 0,8 px : rien ne scintille
        p = [(*bord[i], 14), (*bord[i + 1], 14), (*ombre[i + 1], 14), (*ombre[i], 14)]; p = [q for j, q in enumerate(p) if math.dist(q[:2], p[j - 1][:2]) > 1e-4]; len(p) > 2 and qo(f, 'lueur_club_lune', p, (0, 0, -1), [uv(*q[:2]) for q in p])
for id, xc, X, fr, en in (('phase_lune', 8, (-1, 2), 'Phase de lune', 'Moon phase'), ('phase_lune_paire', 0, (-2, 2), 'Phase de lune, baie paire', 'Moon phase, even bay'), ('phase_lune_galerie', 8, (-1, 2), 'Phase de lune, lumière douce', 'Moon phase, soft light')):
    fo = [F(phase, k, xc) for k in range(PHASES)]; c_ = [(x, y, 0) for x in range(*X) for y in (-1, 0, 1)]
    ensemble(id, fo, boites_de(fo[-1], c_), fr, en, groupe=lambda x, y, z: ('bas', 'milieu', 'haut')[y + 1], noms=[f'{id}_{k}' for k in range(PHASES)], lum=4 if 'galerie' in id else LUM['phase'])
# ---------------------------------------------------------------- vitrine
def feuilles(f, x, y, z, h, n, g):
    """plante a longues feuilles, chacune pliee sur sa nervure ; vue des deux cotes"""
    r = np.random.default_rng(g)
    for i in range(n):
        a = 2 * PI * i / n + r.uniform(-.3, .3); H = h * r.uniform(.65, 1); o = h * r.uniform(.16, .34); w = h * .075; d = np.array([math.cos(a), math.sin(a) * .5]); s = np.array([-d[1], d[0]]); s /= np.linalg.norm(s); P = [np.array([x + d[0] * o * t * t, y + H * (t - .22 * t ** 3), z + d[1] * o * t * t]) for t in (0, .45, .8, 1)]; L = [.35, 1, .7, 0]
        for (p, l), (q, l2) in zip(zip(P, L), zip(P[1:], L[1:])):
            c = [p - np.array([s[0], 0, s[1]]) * w * l, p + np.array([s[0], 0, s[1]]) * w * l, q + np.array([s[0], 0, s[1]]) * w * l2, q - np.array([s[0], 0, s[1]]) * w * l2]; c = c[:3] if l2 == 0 else c; m = 'club_feuille_claire' if i % 3 == 0 else 'club_feuille'; f.q(m, c); f.q(m, c[::-1])
def bac(f, x0, x1, z0, z1, h): f.boite(x0, 3, z0, x1, h, z1, 'club_noir', 'dh', b=0); f.boite(x0 - .4, h, z0 - .4, x1 + .4, h + 1, z1 + .4, 'club_laiton', 'h'); f.plat('club_terre', x0 - .4, z0 - .4, x1 + .4, z1 + .4, h + .6)
def vitrine(f, k, l):
    L, H = l * 16, VITRINE_H * 16; X0, X1 = 8 - L / 2, 8 + L / 2; e = 2.4
    f.boite(X0, 0, 1, X1, 3, 16, 'club_noir', 'ds'); f.boite(X0, H - 3, 1, X1, H, 16, 'club_noir', 's'); f.boite(X0, 3, 1, X0 + e, H - 3, 16, 'club_noir', 'dhs'); f.boite(X1 - e, 3, 1, X1, H - 3, 16, 'club_noir', 'dhs')
    f.q('club_noir_creux', [(X1 - e, 3, 15.4), (X0 + e, 3, 15.4), (X0 + e, H - 3, 15.4), (X1 - e, H - 3, 15.4)])
    C = [(X0 + e, 3), (X1 - e, 3), (X1 - e, H - 3), (X0 + e, H - 3)]; balaie(f, C, [(0, 2.2, 'club_laiton_sombre'), (0, .4, 'club_laiton_vif'), (1, .4, 'club_laiton'), (1, 1, None)], True)
    for x, y, lg, g in ((X1 - 9, H - 30, 22, .5), (X1 - 13, H - 32, 26, .25), (X0 + 27, 8, 17, .4)): f.q('club_reflet', [(x, y, 2), (x - g, y, 2), (x - g - lg * .62, y + lg, 2), (x - lg * .62, y + lg, 2)])      # trois reflets : la vitre se devine
    f.boite(X0 + e + 6, H - 3.7, 4, X1 - e - 6, H - 3, 5.4, 'lueur_club_ambre', 'h')         # reglette, derriere le bandeau
    w, h = 32, 45.3; y = 8.5; x0, x1 = 8 - w / 2, 8 + w / 2                                 # l'affiche, 2 x 2,8 blocs
    f.boite(x0 - 1.4, y - 1.4, 12.6, x1 + 1.4, y + h + 1.4, 15.4, 'club_laiton', 's'); f.image(f'lueur_club_affiche_{k}', x0, y, x1, y + h, 12.4)
    if l > 5:                                                                               # deux plantes, loin de l'affiche ; la petite vitrine n'a qu'un banc, rien ne cache le nom
        for i, s in enumerate((-1, 1)): c = 8 + s * (L / 2 - 14); bac(f, c - 7, c + 7, 6, 13, 11); feuilles(f, c, 11, 9.5, 38, 15, 5 + i + 2 * k)
    f.boite(x0 + 1, 3, 5.5, x1 - 1, 4.4, 11, 'club_laiton_sombre', 'dh'); f.boite(x0 - (0 if l > 5 else 14), 4.4, 5, x1 + (0 if l > 5 else 14), 6.4, 11.4, 'club_bois_clair')       # banc de bois au pied de l'affiche
for l in VITRINES:
    fo = [F(vitrine, k, l) for k in (0, 1)]; X = [(x, y, 0) for x in range(-(l // 2), l // 2 + 1) for y in range(VITRINE_H)]
    ensemble(f'vitrine_{l}', fo, [(8 - l * 8, 0, 1, 8 + l * 8, VITRINE_H * 16, 16)], f'Vitrine PÉRIGÉE, {l} blocs', f'PÉRIGÉE display case, {l} blocks', groupe=parts(X, 16), noms=[f'vitrine_{l}_dub', f'vitrine_{l}_uptempo'], lum=LUM['vitrine'])
# ---------------------------------------------------------------- lumieres
def gorge(f, l, r):
    """bandeau d'acier noir ; une braise de lumiere, cachee derriere son nez, rase le mur au-dessus"""
    f.boite(0, 0, 2, 16, 2, 16, 'club_noir', 'eoh'); f.boite(0, 0, 0, 16, 8, 2, 'club_noir', 'eo'); f.boite(0, 1.6, -.5, 16, 2.6, 0, 'club_laiton', 'eos'); f.plat('club_noir_creux', 0, 2, 16, 16, 2); f.boite(0, 2.05, 7, 16, 4, 11, 'lueur_club_braise', 'eod')
    for ok, x0, x1 in ((l, 15.2, 16), (r, 0, .8)):
        if not ok: f.boite(x0, 2, 2, x1, 8, 15, 'club_noir', 'dn')
bloc('gorge_lumiere', gorge, [(0, 0, 0, 16, 8, 16)], 'Gorge lumineuse', 'Light cove', lum=LUM['gorge'], son='metal', cotes=True)
def applique(f):
    """lame verticale : deux fentes de lumiere, en haut et en bas, contre le mur"""
    f.boite(5.2, 1, 15, 10.8, 15, 16, 'club_noir_creux', 's'); P = [(9.6, 2.2), (10.8, .6), (15, .6), (15, 15.4), (10.8, 15.4), (9.6, 13.8)]
    for i in range(6):
        (za, ya), (zb, yb) = P[i], P[(i + 1) % 6]; d = (0, (ya + yb) / 2 - 8, (za + zb) / 2 - 12.6)
        if za == zb == 15: continue
        qo(f, 'club_noir' if za == zb else 'club_noir_arete', [(5.6, ya, za), (10.4, ya, za), (10.4, yb, zb), (5.6, yb, zb)], d)
    for x, d in ((5.6, -1), (10.4, 1)): qo(f, 'club_noir', [(x, y, z) for z, y in P], (d, 0, 0))
    f.boite(7.4, 3, 9, 8.6, 13, 9.6, 'club_laiton', 's'); f.boite(5.2, 7.4, 9.2, 10.8, 8.6, 15, 'club_laiton_vif', 's')
    f.boite(6.4, 15.4, 11.6, 9.6, 15.8, 14.6, 'lueur_club_opale', 'd'); f.boite(6.4, .2, 11.6, 9.6, .6, 14.6, 'lueur_club_opale', 'h')
bloc('applique_rasante', [F(applique)], [(5, 0, 9, 11, 16, 16)], 'Applique rasante', 'Grazing wall light', lum=LUM['applique'], son='metal')
