"""textures.py : le dessin des matieres. Chaque famille declare les siennes avec registre.matiere ; ici, les outils et les matieres communes."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = np.random.default_rng(11)
def image(a): return a if isinstance(a, Image.Image) else Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def uni(c, br=5, t=32): return np.full((t, t, 3), c, float) + R.normal(0, br, (t, t, 1))
def nuage(t, k, force):
    """taches douces qui se raccordent d'un bord a l'autre"""
    f = np.fft.rfft2(R.normal(0, 1, (t, t))); y = np.fft.fftfreq(t)[:, None] * t; x = np.fft.rfftfreq(t)[None] * t; a = np.fft.irfft2(f * np.exp(-(x * x + y * y) / (2 * k * k)), (t, t)); return (a / (a.std() + 1e-9) * force)[..., None]
def bois(c, br=9, t=32):
    a = np.full((t, t, 3), c, float); l = np.cumsum(R.normal(0, 1, t)); l = (l - l.mean()) / (l.std() + 1e-6); a += l[None, :, None] * br; return a + R.normal(0, 3, (t, t, 1))
def brosse(c, br=5, t=32): return np.full((t, t, 3), c, float) + R.normal(0, br, (t, 1, 1)) + R.normal(0, 1.5, (t, t, 1))
def police(s, nom='bahnschrift.ttf', graisse=None):
    f = ImageFont.truetype('C:/Windows/Fonts/' + nom, s)
    if graisse:
        try: f.set_variation_by_axes([graisse, 100])
        except Exception: pass
    return f
