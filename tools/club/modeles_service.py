"""modeles_service.py : la lumiere de service et les balises de sol. Pixels, 16 = 1 bloc.
service_plafonnier et service_interrupteur ont « lit » : leurs dessins sont ici, service.py ecrit leurs etats ; balise_sol est un bloc ordinaire du registre."""
from outils_club import *
import matieres_club as M
M.matiere('lueur_club_service', M.metal((240, 243, 240), 110, 1., 1, 32)); M.matiere('club_diffuseur', M.metal((26, 26, 28), 111, .8, .8, 32))
def plafonnier(f, lit):
    """reglette de 2,4 px de large et 1,4 d'epaisseur, le long de x ; face lumineuse en retrait de 0,3 px entre deux joues noires"""
    a, b, y0, y1 = 6.8, 9.2, 14.6, 16
    for z, v in ((a, -1), (b, 1)): qo(f, 'club_noir', [(0, y0, z), (16, y0, z), (16, y1, z), (0, y1, z)], (0, 0, v)); w = z - v * .45; qo(f, 'club_noir_arete' if not lit else 'club_noir', [(0, y0, z), (16, y0, z), (16, y0, w), (0, y0, w)], (0, -1, 0)); qo(f, 'club_noir_creux', [(0, y0, w), (16, y0, w), (16, y0 + .3, w), (0, y0 + .3, w)], (0, 0, -v))
    qo(f, 'lueur_club_service' if lit else 'club_diffuseur', [(0, y0 + .3, a + .45), (16, y0 + .3, a + .45), (16, y0 + .3, b - .45), (0, y0 + .3, b - .45)], (0, -1, 0))
    for x, v in ((0, -1), (16, 1)): qo(f, 'club_noir', [(x, y0 + .3, a), (x, y0 + .3, b), (x, y1, b), (x, y1, a)], (v, 0, 0))
def interrupteur(f, lit):
    """plaque noire a filet de laiton, bascule franche, voyant : braise faible eteint, vert clair allume, pour le trouver dans le noir"""
    f.boite(4.6, 3.6, 15.3, 11.4, 13.2, 16, 'club_laiton_sombre', 's'); f.boite(4.9, 3.9, 15, 11.1, 12.9, 15.3, 'club_noir', 's'); y0, y1, z0, z1 = 5, 9.6, 14.9, 14.0; zb, zh = (z1, z0) if lit else (z0, z1)
    qo(f, 'club_noir_arete', [(6.2, y0, zb), (9.8, y0, zb), (9.8, y1, zh), (6.2, y1, zh)], (0, 0, -1)); qo(f, 'club_noir_creux', [(6.2, y0, zb), (9.8, y0, zb), (9.8, y0, 15), (6.2, y0, 15)], (0, -1, 0)); qo(f, 'club_noir', [(6.2, y1, zh), (9.8, y1, zh), (9.8, y1, 15), (6.2, y1, 15)], (0, 1, 0))
    for x, v in ((6.2, -1), (9.8, 1)): qo(f, 'club_noir', [(x, y0, 15), (x, y0, zb), (x, y1, zh), (x, y1, 15)], (v, 0, 0))
    f.boite(7.6, 10, 14.85, 8.4, 10.5, 15, 'lueur_club_allume' if lit else 'lueur_club_braise', 's'); f.image('club_plaque_service', 5.4, 10.9, 10.6, 12.6, 14.95)
M.matiere('lueur_club_allume', M.metal((150, 226, 160), 112, 1, 1, 32)); M.matiere('club_plaque_service', M.plaque('SERVICE', l=128, h=42))
def balise(f, k):
    """0 : trait de 5 x 1 px encastre au ras du sol, contre le dos de la case ; 1 : le meme en contremarche, a 3 px du sol"""
    if k == 0: f.boite(5, 0, 12.6, 11, .2, 14.6, 'club_laiton_sombre', 'd'); f.plat('lueur_club_balise', 5.5, 13.1, 10.5, 14.1, .26)
    else: f.boite(5, 2.6, 15.75, 11, 4.6, 16, 'club_laiton_sombre', 's'); f.image('lueur_club_balise', 5.5, 3.1, 10.5, 4.1, 15.7)
M.matiere('lueur_club_balise', M.metal((228, 180, 128), 113, 1, 1, 32))
bloc('balise_sol', [F(balise, k) for k in (0, 1)], [(5, 0, 12.6, 11, 4.6, 16)], 'Balise de sol', 'Floor marker light', lum=2, son='metal', sol=True)
