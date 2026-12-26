"""modeles_cabine.py : la table du DJ, le devant de la cabine, la grille, la rampe, les filets de laiton et les plaques. Pixels, 16 = 1 bloc.
left=true quand le rang continue du cote horaire de `facing`."""
from outils_club import *
import matieres_club as M
def cote(l, r): return ('e' if l else '') + ('o' if r else '')
def table(f, l, r):
    """plateau de 2,4 px d'epaisseur, dessus a 16 : le materiel se pose dans la case du dessus. Rien dessous qu'un pied a chaque bout du rang"""
    s = cote(l, r); f.boite(0, 13.6, .6, 16, 16, 15.6, 'club_noir', s); f.boite(0, 14.4, .2, 16, 15, .6, 'club_laiton', 'eos')
    for ok, x in ((l, 14.9), (r, 1.1)):
        if ok: continue
        for z in (2, 12.4): f.boite(x - .8, .8, z, x + .8, 13.6, z + 1.6, 'club_noir', 'hd')
        f.boite(x - 1.1, 0, 1, x + 1.1, .8, 15, 'club_noir', 'd'); f.boite(x - .5, 3, 3.6, x + .5, 4, 12.4, 'club_noir', 'ns')
bloc('table_cabine', table, [(0, 12, .5, 16, 16, 15.5)], 'Table de cabine', 'Booth table', son='metal', cotes=True)
def bandeau(f, k, l, r):
    """cube du devant de la cabine : bois sombre cannele. 0 : rainure vide de 5 px sur 2 pour le bandeau LED du proprietaire, filet de laiton dessous ; 1 : lames pleines"""
    s = cote(l, r); f.boite(0, 0, 2, 16, 16, 16, 'club_bois', 'n' + s)
    def lames(y0, y1): cotes(f, rang, lin(0, 1, 6), 2, y0, y1, 1.4, 'club_bois_clair', plein=.24); f.q('club_bois', [(16, y0, 2), (0, y0, 2), (0, y1, 2), (16, y1, 2)])
    f.boite(0, 0, 0, 16, .8, 2, 'club_noir', 's' + s); f.boite(0, 15.2, 0, 16, 16, 2, 'club_noir', 's' + s)
    if k: return lames(.8, 15.2)
    f.q('club_noir_creux', [(16, 5.6, 2), (0, 5.6, 2), (0, 10.6, 2), (16, 10.6, 2)]); lames(.8, 4.4); lames(11.2, 15.2); f.boite(0, 5, 0, 16, 5.6, 2, 'club_noir', 's' + s); f.boite(0, 4.4, .1, 16, 5, 2, 'club_laiton', 's' + s); f.boite(0, 10.6, 0, 16, 11.2, 2, 'club_noir', 's' + s)
bloc('bandeau_cabine', (2, bandeau), [(0, 0, 0, 16, 16, 16)], 'Devant de cabine', 'Booth front', cotes=True)
def maille():
    a = np.zeros((64, 64, 4)); a[..., :3] = M.metal((30, 30, 33), 95, 1.4, 1); y, x = np.mgrid[0:64, 0:64]; a[..., 3] = 255 * (((x + y) % 16 < 2) | ((x - y) % 16 < 2)); return M.Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
M.matiere('club_maille_ajouree', maille())
def grille(f, k, l, r):
    """maille tres ouverte plaquee au dos de la case ; k : 0 rang du bas, 1 rang du haut, 2 rang seul, 3 rang du milieu. Cadre seulement au bord du panneau"""
    f.q('club_maille_ajouree', [(16, 0, 15.2), (0, 0, 15.2), (0, 16, 15.2), (16, 16, 15.2)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    if k in (0, 2): f.boite(0, 0, 14.5, 16, 1, 16, 'club_noir', cote(l, r))
    if k in (1, 2): f.boite(0, 15, 14.5, 16, 16, 16, 'club_noir', cote(l, r))
    y0, y1 = (1 if k in (0, 2) else 0), (15 if k in (1, 2) else 16)
    for ok, a, b in ((l, 15, 16), (r, 0, 1)): ok or f.boite(a, y0, 14.5, b, y1, 16, 'club_noir', 'hd')
bloc('grille_fosse', (4, grille), [(0, 0, 14.5, 16, 16, 16)], 'Grille de niche', 'Sub bay grille', son='metal', cotes=True)
def rampe(f, p):
    """un huitieme de rampe : 2 px de montee par bloc ; facing = sens de la montee"""
    a, b = 2 * p, 2 * p + 2; qo(f, 'club_caoutchouc', [(0, a, 16), (16, a, 16), (16, b, 0), (0, b, 0)], (0, 1, .1)); qo(f, 'club_noir', [(0, 0, 0), (16, 0, 0), (16, b, 0), (0, b, 0)], (0, 0, -1)); a and qo(f, 'club_noir', [(0, 0, 16), (16, 0, 16), (16, a, 16), (0, a, 16)], (0, 0, 1))
    for x, v in ((0, -1), (16, 1)): qo(f, 'club_noir', [(x, 0, 16), (x, 0, 0), (x, b, 0)] + ([(x, a, 16)] if a else []), (v, 0, 0))
    for z in (4, 8, 12): y = b - z / 8; qo(f, 'club_noir_arete', [(1, y + .09, z - .25), (15, y + .09, z - .25), (15, y + .03, z + .25), (1, y + .03, z + .25)], (0, 1, .1))
for p in range(8): bloc(f'rampe_douce_{p}', [F(rampe, p)], [(0, 0, 8, 16, 2 * p + 1, 16), (0, 0, 0, 16, 2 * p + 2, 8)], f'Rampe douce, partie {p + 1} sur 8', f'Gentle ramp, part {p + 1} of 8', son='stone')
# ---------------------------------------------------------------- filets de laiton au sol
T0, T1, T2 = 8 - .75, 8 + .75, .35
def traces(k): return [[(0, T0, 16, T1)], [(T0, T0, 16, T1), (T0, T1, T1, 16)], [(T0, T0, 16, T1)], [(0, T0, 16, T1), (T0, T1, T1, 16)], [(0, T0, 16, T1), (T0, 0, T1, T0), (T0, T1, T1, 16)]][k]       # droit (est-ouest), angle est-sud, bout (part a l'est), te, croix
NF = 5
def filet(f, k):
    for x0, z0, x1, z1 in traces(k): f.boite(x0, 0, z0, x1, T2, z1, 'club_laiton', 'd')
bloc('filet_sol', [F(filet, k) for k in range(NF)], [(0, 0, 7, 16, .5, 9)], 'Filet de laiton au sol', 'Brass floor line', son='metal', sol=True)
def dalle(f, k):
    f.boite(0, 0, 0, 16, 16, 16, 'club_dalle', 'h'); R = traces(k); X = sorted({0, 16, *[v for q in R for v in (q[0], q[2])]}); Z = sorted({0, 16, *[v for q in R for v in (q[1], q[3])]})
    for x0, x1 in zip(X, X[1:]):
        for z0, z1 in zip(Z, Z[1:]): c, d = (x0 + x1) / 2, (z0 + z1) / 2; f.plat('club_laiton' if any(a < c < e and b < d < g for a, b, e, g in R) else 'club_dalle', x0, z0, x1, z1, 16)
M.matiere('club_dalle', M.metal((37, 35, 38), 96, 1.6, 3)); bloc('dalle_filet', [F(dalle, k) for k in range(NF)], [(0, 0, 0, 16, 16, 16)], 'Dalle noire à filet de laiton', 'Black slab with brass line', son='stone')
# ---------------------------------------------------------------- plaques et petits muraux
TEXTES = ['MUR LED', 'COURANT LED', 'RÉSEAU LED', 'CONSOLE LUMIÈRE', 'ÉCRANS', 'RACK LIBRE', 'BANDEAU LED', 'RÉGIE', 'CABINE DJ', 'ACCÈS ÉQUIPE']
for i, t in enumerate(TEXTES): M.matiere(f'club_plaque_{i}', M.plaque(t, l=192, h=64))
def plaquette(f, k): f.boite(2, 6, 15.5, 14, 10, 16, 'club_noir', 's'); f.image(f'club_plaque_{k}', 2.1, 6.1, 13.9, 9.95, 15.4)
bloc('etiquette_club', [F(plaquette, k) for k in range(len(TEXTES))], [(2, 6, 15.3, 14, 10, 16)], 'Plaque murale', 'Wall label', son='metal', sol=True)
def tablette(f, l, r):
    s = cote(l, r); f.boite(0, 15, 11, 16, 17, 16, 'club_marbre', s); f.boite(0, 15.4, 10.6, 16, 16.6, 11, 'club_laiton', 's' + s)
    f.f.append(('club_noir', [(8.5, 15, 12), (8.5, 15, 16), (8.5, 11, 16)], None)); f.f.append(('club_noir', [(7.5, 15, 16), (7.5, 15, 12), (7.5, 11, 16)], None)); qo(f, 'club_noir_arete', [(7.5, 15, 12), (8.5, 15, 12), (8.5, 11, 16), (7.5, 11, 16)], (0, -1, -1))
bloc('tablette_murale', tablette, [(0, 14.5, 10.5, 16, 17, 16)], 'Tablette à verres', 'Drinks shelf', son='stone', cotes=True)
def enseigne_bar(f):
    f.boite(1, 4, 14.8, 15, 12, 16, 'club_noir', 's'); balaie(f, [(1.4, 4.4), (14.6, 4.4), (14.6, 11.6), (1.4, 11.6)], [(-.0, 14.8, 'club_laiton'), (0, 14.4, 'club_laiton_vif'), (.4, 14.4, 'club_laiton'), (.4, 14.8, None)], True); f.image('lueur_club_bar', 2, 5, 14, 11, 14.7)
def mot():
    im = M.Image.new('RGB', (256, 128), (19, 19, 21)); d = M.ImageDraw.Draw(im); d.text((128, 66), 'BAR', font=M.police(104), fill=(255, 198, 128), anchor='mm'); return im
M.matiere('lueur_club_bar', mot()); bloc('enseigne_bar', [F(enseigne_bar)], [(1, 4, 14.3, 15, 12, 16)], 'Enseigne BAR', 'BAR sign', lum=6, son='metal', sol=True)
def panneau(f): f.boite(0, 0, 15.2, 16, 16, 16, 'club_feutre', 's'); [f.boite(i * 3.2 + .6, 0, 14, i * 3.2 + 2.6, 16, 15.2, 'club_bois_clair' if i % 2 else 'club_bois', 's') for i in range(5)]
M.matiere('club_feutre', M.velours((24, 23, 25), 97)); bloc('panneau_acoustique', [F(panneau)], [(0, 0, 14, 16, 16, 16)], 'Panneau acoustique à lames', 'Slatted acoustic panel')
def extincteur(f):
    f.boite(6.6, 3, 15, 9.4, 13, 16, 'club_noir', 's'); f.tour(8, 12.4, [(2.3, 2), (2.5, 2.4), (2.5, 10), (1.5, 11.6), (.8, 11.8), (.8, 12.6)], 'club_rouge', 10, bas=True); f.boite(7.2, 12.6, 9.6, 8.8, 13.2, 13.2, 'club_noir'); f.boite(7.4, 13.8, 9.2, 8.6, 14.3, 13, 'club_noir'); f.boite(7.6, 13.2, 12, 8.4, 13.8, 13, 'club_noir', 'hd'); f.tube([(8.8, 12.6, 12.4), (10.9, 11.6, 11.8), (10.9, 5, 11.6)], .35, 'club_caoutchouc', 4); f.boite(6.4, 5.2, 9.7, 9.6, 8.6, 9.9, 'club_papier', 's')
M.matiere('club_rouge', M.metal((160, 28, 28), 98, 1.5, 3)); bloc('extincteur_mural', [F(extincteur)], [(5, 2, 9, 11, 14, 16)], 'Extincteur mural', 'Wall fire extinguisher', son='metal')
# ---------------------------------------------------------------- lampes
def champignon(f, x, z, y):
    """la lampe de table de la maison : pied et fut de laiton, coiffe noire, dessous lumineux"""
    f.tour(x, z, [(1.8, y), (1.7, y + .5), (.4, y + .9), (.4, y + 5)], 'club_laiton', 8, haut=False); f.tour(x, z, [(2.9, y + 4.4), (2.55, y + 5.5)], 'lueur_club_ambre', 12, haut=False); f.tour(x, z, [(2.6, y + 5.4), (2.1, y + 6.3), (1, y + 6.9)], 'club_noir', 12); f.tour(x, z, [(2.6, y + 4.1), (2.9, y + 4.4)], 'club_laiton_vif', 12, haut=False); f.tour(x, z, [(1, y + 3.4), (2.6, y + 4.1)], 'lueur_club_chaude', 12, haut=False)
def lampe_table(f): import modeles_bar as B; B.table_basse(f, 0); champignon(f, 8, 8.4, 8.2); B.verre(f, 4, 6, 8.2); B.verre(f, 11.8, 5.6, 8.2, 'club_verre_clair')
bloc('table_vip_lampe', [F(lampe_table)], [(1, 0, 1, 15, 8.2, 15)], 'Table basse PÉRIGÉE et sa lampe', 'PÉRIGÉE low table with lamp', son='stone', lum=9)
bloc('lampe_perigee', [F(champignon, 8, 8, 0)], [(5, 0, 5, 11, 7, 11)], 'Petite lampe PÉRIGÉE', 'PÉRIGÉE small lamp', son='metal', lum=9)
def applique_lune(f):
    """demi-lune sur disque de laiton, le mur s'eclaire autour"""
    f.boite(5, 5, 15.2, 11, 11, 16, 'club_noir', 's'); C = cercle(8, 8, 3.6, 16); balaie(f, C, [(0, 15.2, 'lueur_club_ambre'), (0, 13.6, 'club_laiton_sombre'), (0, 12.4, 'club_laiton_vif'), (.6, 12.4, 'club_laiton'), (.6, 14.6, None)], True); aplat(f, 'club_laiton', [C], 12.4)
    P = [(8 - 3.3 * math.sin(PI * i / 10), 8 + 3.3 * math.cos(PI * i / 10)) for i in range(11)] + [(8 - 1.2 * math.sin(PI * i / 10), 8 + 3.3 * math.cos(PI * i / 10)) for i in range(9, 0, -1)]; aplat(f, 'lueur_club_opale', [P], 12.2)
bloc('applique_lune', [F(applique_lune)], [(3.5, 3.5, 12, 12.5, 12.5, 16)], 'Applique demi-lune', 'Half-moon wall light', lum=7, son='metal')
