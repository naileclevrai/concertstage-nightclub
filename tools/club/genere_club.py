"""genere_club.py : assemble les familles du decor (club/modeles_*.py), fait les memes controles que genere.py, et ecrit SEULEMENT dans club/sortie.
OBJ entiers, textures, textes fr et en, registre et triangles. Le mod n'est pas touche."""
import json, glob, importlib, shutil
from outils_club import *
from decoupe import cases
from PIL import Image
FAM = sorted(os.path.basename(p)[:-3] for p in glob.glob(ICI + '/modeles_*.py')); ou = {}
for m in FAM:
    avant = set(REG.BLOCS) | set(REG.ENSEMBLES); importlib.import_module(m)
    for i in (set(REG.BLOCS) | set(REG.ENSEMBLES)) - avant: ou[i] = m
S = ICI + '/sortie/'; TX = S + 'cscnightclub/textures/block/'
HAUTS = {'penderie', 'casiers_club', 'vasque_perigee', 'armoire_pharmacie', 'point_eau'}      # meubles de 2 blocs dans une seule case : laisser l'air au-dessus
def tri(L): return sum(len(p) - 2 for _, p, _ in L)
PIECES = {}          # nom -> [(case, faces)], pour les images
def verifie_tout(dit=True):
    T, REGI, serv = {}, [], set()
    for id, b in REG.BLOCS.items():
        fo = b['formes']; v = {}
        if b['cotes']:
            n, fn = fo if isinstance(fo, tuple) else (0, fo)
            for k in range(max(n, 1)):
                for l in (0, 1):
                    for r in (0, 1): v[(f'{id}_{k}' if n else id) + f'_{l}{r}'] = F(fn, *([k] if n else []), l, r)
            etats = 16 * max(n, 1); nv = max(n, 1)
        else: v = {id + (f'_{k}' if len(fo) > 1 else ''): f for k, f in enumerate(fo)}; etats = 4 * len(fo); nv = len(fo)
        assert etats <= 128, id
        for n, f in v.items(): A = np.concatenate([np.array(p) for _, p, _ in f.f]); d = max(-A.min(), A[:, (0, 2)].max() - 16, A[:, 1].max() - (34 if id in HAUTS else 16)); assert d <= 9, f'{n} depasse de {d:.1f}'; PIECES[n] = [((0, 0, 0), list(f.f))]; T[n] = f.triangles(); serv |= {m for m, _, _ in f.f}
        REGI.append(dict(id=id, sorte='bloc', famille=ou[id], fr=b['fr'], en=b['en'], lumiere=b['lum'], etats=etats, triangles=[min(T[n] for n in v), max(T[n] for n in v)], collision=b['boites'], traversable=b['sol'], rang=b['cotes'], variantes=nv))
    for id, e in REG.ENSEMBLES.items():
        K = cases(e['boites']); nk = len(e['formes']); D = [decoupe(f, list(K)) for f in e['formes']]; sur = None if nk == 1 else (set(e['sur']) if e['sur'] else set(K)); P = {}; N = [e['noms'][k] if e['noms'] else id for k in range(nk)]
        for c in K: P.setdefault(e['groupe'](*c), []).append(c)
        for s, L in P.items(): v = bool(sur) and any(c in sur for c in L); assert not v or all(c in sur for c in L), (id, s); assert len(L) <= 32, (id, s, len(L)); ne = max(len(L), 2) * 4 * (nk if v else 1); assert ne <= 128, (id, s, ne)
        for c in K: assert not sur or c in sur or all(D[k][0][c] == D[0][0][c] for k in range(nk)), (id, c, 'change avec la variante')
        for k, n in enumerate(N): PIECES[n] = list(D[k][0].items()); T[n] = sum(tri(L) for L in D[k][0].values()); serv |= {m for L in D[k][0].values() for m, _, _ in L}
        vide = [c for c in K if not any(D[k][0][c] for k in range(nk))]
        REGI.append(dict(id=id, sorte='ensemble', famille=ou[id], fr=e['fr'], en=e['en'], lumiere=e.get('lum', 0), cases=len(K), cases_vides=len(vide), blocs={(id + '_' + s if s else id): len(L) for s, L in P.items()}, debord_px=round(max(p for _, p in D), 1), triangles=[min(T[n] for n in N), max(T[n] for n in N)], noms=e['noms'], etendue=[[min(c[a] for c in K), max(c[a] for c in K)] for a in range(3)]))
    assert not serv - set(REG.MATIERES), serv - set(REG.MATIERES)
    if dit:
        for r in REGI: print(f"{r['id']:26} tri {r['triangles'][0]:5} a {r['triangles'][1]:5}  lum {r['lumiere']:2} ", f"cases {r['cases']} {r['blocs']} debord {r['debord_px']} vides {r['cases_vides']}" if r['sorte'] == 'ensemble' else f"etats {r['etats']}")
    return T, REGI, serv
def textures(serv=None):
    os.makedirs(TX, exist_ok=True)
    for m in serv or REG.MATIERES: M_ = REG.MATIERES[m]; (M_ if isinstance(M_, Image.Image) else Image.fromarray(np.clip(M_, 0, 255).astype(np.uint8))).save(TX + m + '.png')
def ecrit():
    T, R, serv = verifie_tout(); inutiles = [m for m in REG.MATIERES if m not in serv]; print('matieres', len(serv), '| non servies :', inutiles)
    if os.path.isdir(S): shutil.rmtree(S)
    textures(serv); os.makedirs(S + 'obj'); j = lambda n, o: open(S + n, 'w', encoding='utf8', newline='\n').write(json.dumps(o, ensure_ascii=False, indent=1) + '\n')
    for n, L in PIECES.items():
        f = Forme()
        for c, fs in L: f.f += [(m, [tuple(p[i] + 16 * c[i] for i in range(3)) for p in q], uv) for m, q, uv in fs]
        f.ecrire(S + f'obj/{n}.obj', 'club.mtl')
    open(S + 'obj/club.mtl', 'w', newline='\n').write(''.join(f'newmtl {m}\nKa {"1 1 1" if m.startswith("lueur") else "0 0 0"}\nKd 1 1 1\nmap_Kd ../cscnightclub/textures/block/{m}.png\n' for m in sorted(serv)))
    for g in ('fr', 'en'): j(f'textes_{g}.json', {('item' if r['sorte'] == 'ensemble' else 'block') + '.cscnightclub.' + r['id']: r[g] for r in R})
    j('registre_club.json', R); j('triangles_club.json', T); return T, R
if __name__ == '__main__': ecrit()
