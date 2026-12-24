"""decoupe.py : range les faces d'un grand dessin dans les cases de la grille, pour qu'aucun triangle ne sorte loin du bloc qui le porte.

Une face qui tient presque dans une case y reste entiere. Une plus grande est coupee exactement sur les plans de la grille : les morceaux gardent les memes
sommets des deux cotes, donc sans fente. Les cases sont celles qui ont une collision."""
import math
G = 16.0; TOLERE = 5.0; MAXI = 9.0
def _coupe(p, uv, axe, v):
    """polygone convexe coupe par le plan axe=v -> (dessous, dessus)"""
    bas, haut = ([], []), ([], [])
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; ua, ub = uv[i], uv[(i + 1) % len(p)]
        if a[axe] <= v + 1e-6: bas[0].append(a); bas[1].append(ua)
        if a[axe] >= v - 1e-6: haut[0].append(a); haut[1].append(ua)
        if (a[axe] - v) * (b[axe] - v) < 0 and abs(a[axe] - v) > 1e-6 and abs(b[axe] - v) > 1e-6:
            t = (v - a[axe]) / (b[axe] - a[axe]); q = tuple(a[k] + (b[k] - a[k]) * t for k in range(3)); q = q[:axe] + (v,) + q[axe + 1:]; w = tuple(ua[k] + (ub[k] - ua[k]) * t for k in range(2))
            for r in (bas, haut): r[0].append(q); r[1].append(w)
    return bas, haut
def _depasse(p, c): return max(max(c[k] * G - min(a[k] for a in p), max(a[k] for a in p) - (c[k] + 1) * G) for k in range(3))
def _centre(p): return [sum(a[k] for a in p) / len(p) for k in range(3)]
def uv_monde(p):
    """un plaquage regulier, 1 bloc = 1 image, dans le plan meme de la face : rien ne s'etire en diagonale"""
    n = [0, 0, 0]
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; n = [n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]), n[2] + (a[0] - b[0]) * (a[1] + b[1])]
    l = math.sqrt(sum(v * v for v in n)) or 1; n = [v / l for v in n]
    if abs(n[1]) > .8: return [(a[0] / G, a[2] / G) for a in p]
    h = math.hypot(n[0], n[2]); u = (n[2] / h, -n[0] / h); return [((a[0] * u[0] + a[2] * u[1]) / G, a[1] / G) for a in p]
def _dans_image(uv):
    """ramene un morceau dans l'image 0..1, en le glissant ; il n'est serre que s'il est plus grand qu'elle"""
    R = []
    for k in range(2):
        v = [a[k] for a in uv]; lo, hi = min(v), max(v); e = max(hi - lo, 1); d = math.floor(lo + 1e-6); d = max(d, lo + (hi - lo) / e - 0 - 1) if (hi - d) > 1 else d
        R.append([min(max((x - lo) / e + (lo - d), 0), 1) for x in v])
    return list(zip(*R))
def cases(boites):
    """boites de collision -> {case: [boites dans la case, 0..16]}"""
    R = {}
    for x0, y0, z0, x1, y1, z1 in boites:
        for i in range(math.floor(x0 / G + 1e-6), math.ceil(x1 / G - 1e-6)):
            for j in range(math.floor(y0 / G + 1e-6), math.ceil(y1 / G - 1e-6)):
                for k in range(math.floor(z0 / G + 1e-6), math.ceil(z1 / G - 1e-6)):
                    b = [max(x0 - i * G, 0), max(y0 - j * G, 0), max(z0 - k * G, 0), min(x1 - i * G, 16), min(y1 - j * G, 16), min(z1 - k * G, 16)]
                    R.setdefault((i, j, k), []).append([round(v, 3) for v in b])
    return R
def decoupe(forme, permises):
    """-> {case: [faces]} et le plus grand debord en pixels. Les coordonnees rendues sont celles de la case."""
    R = {c: [] for c in permises}; pire = 0
    def range_(m, p, uv, n=0):
        nonlocal pire
        g = _centre(p); c = min(permises, key=lambda c: (max(0, max(max(c[k] * G - g[k], g[k] - (c[k] + 1) * G) for k in range(3))), sum((g[k] - (c[k] + .5) * G) ** 2 for k in range(3))))
        d = _depasse(p, c)
        if d > TOLERE and n < 14:
            # le plan de grille qui coupe le plus franchement la face
            best = None
            for k in range(3):
                lo, hi = min(a[k] for a in p), max(a[k] for a in p)
                for i in range(math.ceil(lo / G + 1e-6), math.floor(hi / G - 1e-6) + 1):
                    q = min(i * G - lo, hi - i * G)
                    if q > 1e-3 and (best is None or q > best[0]): best = (q, k, i * G)
            if best:
                for q, w in _coupe(p, uv, best[1], best[2]):
                    if len(q) > 2: range_(m, q, w, n + 1)
                return
        pire = max(pire, d); assert d <= MAXI, f'une face {m} sort de {d:.1f} px de la case {c} : {p}'
        R[c].append((m, [tuple(a[k] - c[k] * G for k in range(3)) for a in p], _dans_image(uv)))
    for m, p, uv in forme.f: range_(m, p, uv or uv_monde(p))
    return R, pire
