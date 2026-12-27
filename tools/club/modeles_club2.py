"""modeles_club2.py : La Face cachee. Une lune noire en eclipse au mur (5 x 5 blocs, un quart de bloc d'epaisseur), un mince croissant de laiton chaud, et son applique. Rien n'est anime."""
from outils_club import *
import matieres_club as M
R_LUNE, R_CADRE, DECAL, BOMBE = 33., 38.6, (1.9, -1.1), 1.7      # px : rayon de la lune, du cadre, decalage (le croissant de lumiere s'ouvre du cote oppose), saillie
def cratere():
    """un relief et son image, tires du meme dessin : l'ombre peinte tombe juste sur la forme"""
    t = 512; r = M.alea(90); yy, xx = np.mgrid[0:t, 0:t] / t; h = M.nuage(r, t, 5, .010)[..., 0] + M.nuage(r, t, 22, .0035)[..., 0]
    for n, a, b in ((9, .055, .12), (30, .022, .05), (150, .006, .018)):
        for _ in range(n):
            x, y = r.uniform(.04, .96, 2); s = r.uniform(a, b); d = np.hypot(xx - x, yy - y) / s; h += s * (.30 * np.exp(-((d - 1) / .16) ** 2) - .34 * (d < 1) * (1 - d ** 4) + (.16 * np.exp(-(d / .16) ** 2) if s > .06 else 0))
    gy, gx = np.gradient(h, 1 / t); ro = np.clip(np.hypot(xx - .5, yy - .5) * 2, 0, 1); ec = np.clip(.62 - .55 * (gx * .75 + gy * .65), .15, 1.9); cote = np.clip((-(xx - .5) * .87 - (yy - .5) * .5) * 2, 0, 1); bord = np.clip((ro - .66) / .34, 0, 1) ** 2.2 * cote ** .8; a = np.array([52, 51, 57.]) * ec[..., None] * (.8 + .2 * (1 - ro[..., None])); return h, a + np.array([150, 98, 52.]) * (bord * ec)[..., None]
H, IM = cratere(); M.matiere('club_face_cachee', M.img(IM))
def couronne():
    """fond du cadre : noir, avec une lueur chaude du seul cote du croissant"""
    t = 512; yy, xx = np.mgrid[0:t, 0:t] / t - .5; k = 2 * R_CADRE; mx, my = -DECAL[0] / k, -DECAL[1] / k; d = np.hypot(xx - mx, yy - my) * k - R_LUNE; cote = np.clip(-(xx * .87 + yy * .5) / np.hypot(xx, yy).clip(1e-6), 0, 1) ** 1.1; a = np.exp(-np.clip(d, 0, 99) / 3.2) * cote; return np.array([15, 14, 16.]) + np.array([232, 158, 88.]) * a[..., None]
M.matiere('lueur_club_couronne', M.img(couronne()))
def face(f):
    cx, cy = 8, 8; uv = lambda x, y: ((cx - x) / (2 * R_CADRE) + .5, (y - cy) / (2 * R_CADRE) + .5); aplat(f, 'lueur_club_couronne', [cercle(cx, cy, R_CADRE, 64)], 15.6, uv=uv)
    balaie(f, cercle(cx, cy, R_CADRE - .4, 64), [(0, 15.6, 'club_laiton_sombre'), (0, 12.6, 'club_laiton'), (.8, 12.6, 'club_noir'), (1.6, 13.2, 'club_noir'), (1.6, 16, None)], True)
    mx, my = cx + DECAL[0], cy + DECAL[1]; A, N = 9, 48; g = {}
    for i in range(A + 1):
        q = math.sin(PI / 2 * i / A)
        for j in range(N):
            t = 2 * PI * j / N; u, v = q * math.cos(t), q * math.sin(t); h = H[int(np.clip((.5 - v / 2) * 511, 0, 511)), int(np.clip((.5 + u / 2) * 511, 0, 511))] * 9 * (1 - q ** 6); g[i, j] = ((mx - u * R_LUNE, my + v * R_LUNE, min(14.6 - BOMBE * math.sqrt(max(0, 1 - q * q)) - h, 15.3)), (.5 + u / 2 * .985, .5 + v / 2 * .985))
    for i in range(A):
        for j in range(N):
            k = (j + 1) % N; p = [g[i, j], g[i + 1, j], g[i + 1, k], g[i, k]] if i else [g[0, 0], g[1, j], g[1, k]]; qo(f, 'club_face_cachee', [a for a, _ in p], (0, 0, -1), [b for _, b in p])
c_ = [(x, y, 0) for x in range(-2, 3) for y in range(-2, 3)]; ensemble('eclipse_c2', [F(face)], [(-32, -32, 12, 48, 48, 16)], 'La Face cachée, lune en éclipse', 'The Dark Side, eclipsed moon', groupe=parts(c_, 25), lum=4)
def eclipse(f):
    """disque noir devant un anneau de laiton allume, decale comme la grande"""
    f.boite(6, 6, 14.6, 10, 10, 16, 'club_noir', 's'); C = cercle(8, 8, 5.4, 24); balaie(f, C, [(0, 14.6, 'club_noir'), (0, 13, 'club_laiton'), (.6, 13, 'club_noir'), (.6, 14.9, None)], True); aplat(f, 'lueur_club_ambre', [C], 14); aplat(f, 'club_noir', [cercle(8, 8, 5.4, 24)], 14.6, (0, 0, 1)); D = cercle(7.5, 7.6, 4.5, 20); balaie(f, D, [(-.8, 12, 'club_noir_arete'), (0, 12.7, 'club_noir'), (0, 13.6, None)], True); aplat(f, 'club_noir', [cercle(7.5, 7.6, 3.7, 20)], 12)
bloc('applique_eclipse', [F(eclipse)], [(2, 2, 12, 14, 14, 16)], 'Applique éclipse', 'Eclipse wall light', lum=7, son='metal')
