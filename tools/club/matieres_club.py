"""matieres_club.py : textures du decor de PERIGEE, 64 px par bloc. Tirage au sort a part : le rig garde exactement les siennes.
Un nom qui commence par « lueur » brille sans lumiere (regle de genere.py)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from registre import matiere
def alea(g): return np.random.default_rng(g)
def nuage(r, t, k, force):
    f = np.fft.rfft2(r.normal(0, 1, (t, t))); y = np.fft.fftfreq(t)[:, None] * t; x = np.fft.rfftfreq(t)[None] * t; a = np.fft.irfft2(f * np.exp(-(x * x + y * y) / (2 * k * k)), (t, t)); return (a / (a.std() + 1e-9) * force)[..., None]
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def metal(c, g, grain=1.6, nua=2., t=64): r = alea(g); return np.full((t, t, 3), c, float) + nuage(r, t, 6, nua) + r.normal(0, grain, (t, t, 1))
def brosse(c, g, br=3.5, axe=0, t=64): r = alea(g); return np.full((t, t, 3), c, float) + (r.normal(0, br, (t, 1, 1)) if axe == 0 else r.normal(0, br, (1, t, 1))) + nuage(r, t, 4, br * .5) + r.normal(0, 1, (t, t, 1))
def bois(c, g, br=6, t=64):
    r = alea(g); l = nuage(r, t, 9, 1)[0, :, 0]; x = np.arange(t); ond = nuage(r, t, 2, 1.6)[..., 0]; a = np.full((t, t, 3), c, float); xx = (x[None] + ond).astype(int) % t; a += (l[xx] * br)[..., None] * np.array([1, .8, .6]); return a + r.normal(0, 1.6, (t, t, 1))
# laiton CHAUD : il tire vers le cuivre, jamais vers le jaune
matiere('club_laiton', metal((174, 124, 70), 1, 1.8, 4)); matiere('club_laiton_vif', metal((203, 151, 91), 2, 1.5, 4)); matiere('club_laiton_sombre', metal((108, 75, 43), 3, 1.6, 4))
matiere('club_noir', metal((41, 42, 46), 4)); matiere('club_noir_arete', metal((66, 67, 72), 5, 2, 3)); matiere('club_noir_creux', metal((22, 22, 25), 6, 1.2, 1.4))
matiere('club_bois', bois((66, 45, 31), 7)); matiere('club_bois_clair', bois((92, 63, 41), 8)); matiere('club_inox', brosse((132, 134, 138), 9)); matiere('club_caoutchouc', metal((24, 24, 25), 10, 2.4, 1))
def marbre():
    r = alea(11); a = metal((25, 25, 29), 12, 1, 2); im = img(a); d = ImageDraw.Draw(im)
    for _ in range(7):
        p = [tuple(r.uniform(-6, 70, 2))]; an = r.uniform(.2, .9)
        for _ in range(9): an += r.normal(0, .35); p.append((p[-1][0] + 9 * np.cos(an), p[-1][1] + 9 * np.sin(an)))
        d.line(p, fill=tuple(int(v) for v in np.array([92, 84, 74]) * r.uniform(.55, 1)), width=1)
    return im.filter(ImageFilter.GaussianBlur(.45))
matiere('club_marbre', marbre())
def velours(c, g): r = alea(g); a = np.full((64, 64, 3), c, float) * (1 + nuage(r, 64, 5, .09)); return a + r.normal(0, 2.6, (64, 64, 1))
matiere('club_velours', velours((92, 24, 38), 13)); matiere('club_velours_clair', velours((118, 34, 50), 14)); matiere('club_cuir', velours((37, 34, 36), 15)); matiere('club_cuir_clair', velours((54, 50, 52), 16))
matiere('club_nuit', velours((30, 37, 62), 17)); matiere('club_nuit_clair', velours((44, 53, 84), 18))
for n, c in (('ambre', (126, 66, 22)), ('vert', (32, 62, 40)), ('clair', (150, 164, 168)), ('noir', (26, 25, 30)), ('rouge', (104, 22, 26)), ('bleu', (40, 66, 104))): matiere('club_verre_' + n, metal(c, 20 + len(n), 1.5, 5))
matiere('club_papier', metal((214, 204, 184), 30, 2, 3)); matiere('club_glace', metal((186, 204, 212), 31, 8, 10)); matiere('club_feuille', velours((38, 62, 40), 32)); matiere('club_feuille_claire', velours((62, 90, 54), 33)); matiere('club_terre', metal((36, 27, 21), 34, 5, 4))
# ---- lumieres fixes
for n, c, g in (('chaude', (255, 206, 140), 40), ('ambre', (232, 142, 66), 41), ('opale', (255, 228, 190), 42), ('froide', (168, 190, 255), 43), ('braise', (136, 70, 31), 44)): matiere('lueur_club_' + n, metal(c, g, 1.2, 2, 32))
def lune(t=128, sombre=False):
    """disque de lune vu de face, l'image couvre tout le diametre"""
    r = alea(50 + sombre); a = np.full((t, t, 3), (214, 176, 124) if not sombre else (52, 51, 56), float); a *= 1 + nuage(r, t, 3.5, .07 if not sombre else .12); yy, xx = np.mgrid[0:t, 0:t] / t
    for x, y, s in ((.36, .33, .15), (.55, .27, .10), (.62, .46, .13), (.33, .55, .12), (.47, .68, .07)): a *= 1 - (.19 * np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / (s * s * .55)))[..., None]
    for _ in range(46):
        x, y = r.uniform(.05, .95, 2); s = r.uniform(.008, .045); d = np.hypot(xx - x, yy - y) / s; a *= 1 - (.12 * (d < .85))[..., None]; a *= 1 + (.10 * ((d >= .85) & (d < 1.25)) * ((xx - x) + (yy - y) < 0))[..., None]
    return a
matiere('lueur_club_lune', lune())
def police(s, nom='bahnschrift.ttf', graisse=600):
    f = ImageFont.truetype('C:/Windows/Fonts/' + nom, s)
    try: f.set_variation_by_axes([graisse, 100])
    except Exception: pass
    return f
def plaque(gros, petit='', l=128, h=48):
    """la plaque de la maison : fond noir, filet dore, comme sur le rig"""
    k = 3; im = Image.new('RGB', (l * k, h * k), (19, 19, 21)); d = ImageDraw.Draw(im); d.rounded_rectangle((9, 9, l * k - 10, h * k - 10), 12, outline=(168, 126, 76), width=4); y = h * k * (.42 if petit else .5); s = int(h * k * (.5 if petit else .6))
    while police(s).getlength(gros) > l * k * .82: s -= 2
    d.text((l * k / 2, y), gros, font=police(s), fill=(238, 234, 224), anchor='mm')
    if petit: d.text((l * k / 2, h * k * .79), ' '.join(petit), font=police(int(h * k * .15), graisse=400), fill=(196, 156, 104), anchor='mm')
    return im.resize((l, h), Image.LANCZOS)
def affiche(k):
    """deux soirees de la maison. 0 : DUB, orbites lentes ; 1 : UP-TEMPO, eclats serres. Dessin fait ici, sans modele"""
    W, H = 768, 1088; fond, vif = (((17, 21, 36), (222, 164, 98)), ((30, 13, 17), (226, 120, 70)))[k]; im = Image.new('RGB', (W, H), fond); d = ImageDraw.Draw(im); c = (W // 2, 430); r = alea(70 + k)
    for _ in range(150): x, y = r.uniform(0, W), r.uniform(0, 780); s = r.uniform(.6, 2.2); d.ellipse((x - s, y - s, x + s, y + s), fill=(120, 116, 120))
    if k == 0:
        for i in range(9): q = 150 + i * 34 + i * i * 2.2; m = 1 - i / 10; d.ellipse((c[0] - q, c[1] - q, c[0] + q, c[1] + q), outline=tuple(int(f + (v - f) * m) for f, v in zip(fond, vif)), width=max(2, 12 - i))
    else:
        for i in range(60):
            a = i * np.pi / 30; p = 300 + 110 * (i % 2) + 60 * (i % 5 == 0); d.polygon([(c[0] + 165 * np.cos(a - .022), c[1] + 165 * np.sin(a - .022)), (c[0] + p * np.cos(a), c[1] + p * np.sin(a)), (c[0] + 165 * np.cos(a + .022), c[1] + 165 * np.sin(a + .022))], fill=vif)
    L = img(lune() * 1.15).resize((264, 264), Image.LANCZOS); m = Image.new('L', (264, 264), 0); md = ImageDraw.Draw(m); md.ellipse((2, 2, 262, 262), fill=255); k or md.ellipse((-74, -8, 172, 246), fill=0); im.paste(L, (c[0] - 132, c[1] - 132), m)
    d.rectangle((0, 778, W, H), fill=fond); d.line((60, 786, W - 60, 786), fill=vif, width=4); s = 170
    while police(s).getlength('PÉRIGÉE') > W - 130: s -= 2
    d.text((W / 2, 890), 'PÉRIGÉE', font=police(s), fill=(240, 230, 212), anchor='mm'); d.text((W / 2, 985), ('NUIT DUB', 'NUIT UP-TEMPO')[k], font=police(66), fill=vif, anchor='mm'); d.text((W / 2, 1042), ('basses longues et profondes', 'kick sec, tête haute')[k], font=police(34, graisse=400), fill=(170, 160, 150), anchor='mm')
    d.rectangle((14, 14, W - 15, H - 15), outline=vif, width=5); return im.resize((256, 512), Image.LANCZOS)
for k in (0, 1): matiere(f'lueur_club_affiche_{k}', affiche(k))
matiere('club_reflet', metal((92, 100, 112), 35, 2, 3, 32))
