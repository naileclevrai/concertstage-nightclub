"""genere.py : assemble toutes les familles tools/modeles_*.py -> textures, OBJ, etats, textes, butin, recettes, listes lues par le mod et rig_blocs.json.
Relancable : meme resultat. Voir LISEZMOI.md."""
import os, sys, json, glob, shutil, importlib, gzip, struct
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.dont_write_bytecode = True
import registre as REG, textures as T; from atelier import Forme; from decoupe import decoupe, cases
N = 'cscnightclub'; R = ICI + '/../src/main/resources/'; A = R + f'assets/{N}/'; D = R + f'data/{N}/'
FAMILLES = sorted(os.path.basename(p)[:-3] for p in glob.glob(ICI + '/modeles_*.py'))
for f in FAMILLES: importlib.import_module(f)
for d in ('models', 'blockstates', 'lang', 'textures'): shutil.rmtree(A + d, ignore_errors=True)
for d in ('loot_tables', 'recipes', 'structures'): shutil.rmtree(D + d, ignore_errors=True)
def j(p, o): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8', newline='\n').write(json.dumps(o, ensure_ascii=False, separators=(',', ':')) + '\n')
os.makedirs(A + 'models/obj'); os.makedirs(A + 'textures/block')
servies = set(); tri = {}; deja = {}; Y = (('north', 0), ('east', 90), ('south', 180), ('west', 270)); fr, en, TR = {}, {}, {}; defs, ens, RIG = [], [], {}
def ap(m, y): return {'model': f'{N}:block/{m}', **({'y': y} if y else {})}
def cle(**k): return ','.join(f'{a}={str(v).lower()}' for a, v in sorted(k.items()))
def modele(nom, f, rendu, display=None, objet=False):
    if any('ajouree' in m for m, _, _ in f.f): rendu = 'cutout_mipped'      # de vrais trous
    s = repr(f.f)
    if not objet and (s, rendu) in deja: return deja[s, rendu]
    servies.update(m for m, _, _ in f.f); f.ecrire(A + f'models/obj/{nom}.obj', 'nightclub.mtl'); p = f.f[0][0] if f.f else next(iter(REG.MATIERES))
    o = {'parent': 'minecraft:block/block', 'loader': 'forge:obj', 'model': f'{N}:models/obj/{nom}.obj', 'flip_v': True, 'automatic_culling': False, 'shade_quads': True, 'emissive_ambient': True, 'textures': {'particle': f'{N}:block/{p}'}, 'render_type': 'minecraft:' + rendu}
    if display: o['display'] = display
    j(A + f'models/{"item" if objet else "block"}/{nom}.json', o); tri[nom] = f.triangles(); deja[s, rendu] = nom; return nom
def butin(b, objet): j(D + f'loot_tables/blocks/{b}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{N}:{objet}'}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
def recette(id, r):
    if r: j(D + f'recipes/{id}.json', {'type': 'minecraft:crafting_shaped', 'category': 'building', 'pattern': r[0], 'key': {k: {'item': v} for k, v in r[1].items()}, 'result': {'item': f'{N}:{id}', 'count': r[2] if len(r) > 2 else 1}})
def F(fn, *a): f = Forme(); fn(f, *a); return f
# ---- blocs seuls
for id, b in REG.BLOCS.items():
    fo, rd = b['formes'], b['rendu']; V = {}; props = {}
    if b['cotes']:
        n, fn = fo if isinstance(fo, tuple) else (0, fo)
        for k in range(max(n, 1)):
            for l in (0, 1):
                for r in (0, 1):
                    m = modele(id + (f'_{k}' if n else '') + f'_{l}{r}', F(fn, *([k] if n else []), l, r), rd)
                    for fc, y in Y: V[cle(facing=fc, left=bool(l), right=bool(r), **({'kind': k} if n else {}))] = ap(m, y)
        item = id + ('_0' if n else '') + '_00'; props = {'rang': True, **({'kinds': n} if n else {})}
    else:
        n = len(fo)
        for k, f in enumerate(fo):
            m = modele(id + (f'_{k}' if n > 1 else ''), f, rd)
            for fc, y in Y: V[cle(facing=fc, **({'kind': k} if n > 1 else {}))] = ap(m, y)
            if k == 0: item = m
        if n > 1: props = {'kinds': n}
    j(A + f'blockstates/{id}.json', {'variants': V}); j(A + f'models/item/{id}.json', {'parent': f'{N}:block/{item}'}); TR[id] = {k: tri[v['model'].split('/')[-1]] for k, v in V.items()}
    butin(id, id); recette(id, b['recette']); defs.append({'id': id, 'boites': [list(x) for x in b['boites'] or []], 'lumiere': b['lum'], 'son': b['son'], 'traversable': b['sol'], 'porte': False, **props}); fr[f'block.{N}.{id}'], en[f'block.{N}.{id}'] = b['fr'], b['en']
# ---- ensembles
def tourne(x, z, q):
    for _ in range(q): x, z = -z, x
    return x, z
for id, e in REG.ENSEMBLES.items():
    K = cases(e['boites']); nk = len(e['formes']); sur = None if nk == 1 else (set(map(tuple, e['sur'])) if e['sur'] else set(K)); parts = {}
    for c in sorted(K, key=lambda c: (c[1], c[2], c[0])): parts.setdefault(e['groupe'](*c), []).append(c)
    D_ = [decoupe(f, list(K)) for f in e['formes']]; pire = max(p for _, p in D_); blocs = []
    for suf, L in parts.items():
        b = id + ('_' + suf if suf else ''); v = bool(sur) and any(c in sur for c in L); assert len(L) <= 32, f'{b} : {len(L)} cases'; assert not v or all(c in sur for c in L), b + ' : variantes et cases fixes melangees'
        nb = max(len(L), 2) * 4 * (nk if v else 1); assert nb <= 128, f'{b} : {nb} etats'; V = {}
        for i, c in enumerate(L):
            for k in range(nk if v else 1):
                f = Forme(); f.f = D_[k][0][c]; m = modele(f'{b}_{i}' + (f'_{k}' if v else ''), f, e['rendu'])
                for fc, y in Y: V[cle(facing=fc, part=i, **({'kind': k} if v else {}))] = ap(m, y)
        if len(L) == 1: V.update({q.replace('part=0', 'part=1'): w for q, w in V.items()})      # une propriete a toujours deux valeurs ; la seconde n'est jamais posee
        j(A + f'blockstates/{b}.json', {'variants': V}); TR[b] = {k: tri[v_['model'].split('/')[-1]] for k, v_ in V.items()}; butin(b, id); fr[f'block.{N}.{b}'], en[f'block.{N}.{b}'] = e['fr'], e['en']
        blocs.append({'id': b, 'kinds': nk if v else 0, 'cases': [{'x': c[0], 'y': c[1], 'z': c[2], 'boites': K[c], **({'libre': True} if e['libres'](*c) else {})} for c in L]})
    for suf, L in parts.items():
        if sur:
            for c in L:
                if c not in sur: assert all(D_[k][0][c] == D_[0][0][c] for k in range(nk)), f'{id} : la case {c} change avec la variante'
    # l'objet : le meme dessin, reduit a un bloc
    P = [a for _, p, _ in e['formes'][0].f for a in p]; lo = [min(a[k] for a in P) for k in range(3)]; hi = [max(a[k] for a in P) for k in range(3)]; q = 15.5 / max(hi[k] - lo[k] for k in range(3)); o = Forme()
    o.f = [(m, [tuple(8 + (a[k] - (lo[k] + hi[k]) / 2) * q for k in range(3)) for a in p], uv) for m, p, uv in e['formes'][0].f]
    modele(id, o, e['rendu'], {'gui': {'rotation': [22, 202 if e['diagonale'] else 215, 0], 'scale': [.82, .82, .82]}, 'ground': {'translation': [0, 3, 0], 'scale': [.4, .4, .4]}, 'fixed': {'scale': [.8, .8, .8]}, 'firstperson_righthand': {'rotation': [0, 45, 0], 'scale': [.5, .5, .5]}, 'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [.42, .42, .42]}}, True)
    fr[f'item.{N}.{id}'], en[f'item.{N}.{id}'] = e['fr'], e['en']
    if e['aide']: fr[f'item.{N}.{id}.aide'], en[f'item.{N}.{id}.aide'] = e['aide']
    recette(id, e['recette']); ens.append({'id': id, 'pose': e['pose'], 'diagonale': e['diagonale'], 'suite': e['suite'], 'son': e['son'], 'aide': bool(e['aide']), 'murs': e['murs'], 'blocs': blocs, **({'lumiere': e['lum']} if e.get('lum') else {})})
    total = [sum(sum(len(p) - 2 for _, p, _ in x) for x in d[0].values()) for d in D_]
    for k in range(nk):
        nom = e['noms'][k] if e['noms'] else id
        RIG[nom] = {'objet': f'{N}:{id}', 'triangles': total[k], 'avant': {fc: (y + (45 if e['diagonale'] else 0)) % 360 for fc, y in Y}, 'orientations': {fc: [[*(lambda t: (t[0], c['y'], t[1]))(tourne(c['x'], c['z'], y // 90)), f"{N}:{b['id']}[facing={fc}" + (f',kind={k}' if b['kinds'] else '') + f',part={i}]'] for b in blocs for i, c in enumerate(b['cases'])] for fc, y in Y}}
    print(f'{id} : {len(K)} cases, blocs', {b['id']: len(b['cases']) for b in blocs}, f'triangles {total}, debord {pire:.1f} px')
import service, pleins; pleins.ecrit(j, A, D, N, defs, fr, en, servies, TR); service.ecrit(modele, j, A, D, N, defs, fr, en, TR)      # cubes et dalles opaques, sans avant
textes = json.load(open(ICI + '/textes.json', encoding='utf8')); fr.update(textes['fr']); en.update(textes['en'])
j(A + 'lang/fr_fr.json', fr); j(A + 'lang/en_us.json', en); j(R + f'{N}_blocs.json', defs); j(R + f'{N}_ensembles.json', ens); j(R + 'pack.mcmeta', {'pack': {'description': 'Nightclub', 'pack_format': 15}}); j(ICI + '/triangles.json', TR)
inconnues = servies - set(REG.MATIERES); assert not inconnues, f'textures inconnues : {inconnues}'
for m in sorted(servies): T.image(REG.MATIERES[m]).save(A + f'textures/block/{m}.png')
open(A + 'models/obj/nightclub.mtl', 'w', newline='\n').write(''.join(f'newmtl {m}\nKa {"1 1 1" if m.startswith("lueur") else "0 0 0"}\nKd 1 1 1\nmap_Kd {N}:block/{m}\n' for m in sorted(servies)))
with open(ICI + '/rig_blocs.json', 'w', encoding='utf8', newline='\n') as f:      # une ligne par orientation : lisible et court
    f.write('{\n' + ',\n'.join(f' {json.dumps(n)}: {{"objet": {json.dumps(r["objet"])}, "triangles": {r["triangles"]}, "avant": {json.dumps(r["avant"])}, "orientations": {{\n' + ',\n'.join(f'  "{fc}": {json.dumps(l, separators=(",", ":"))}' for fc, l in r['orientations'].items()) + '}}' for n, r in RIG.items()) + '\n}\n')
# ---- salles vides des tests
def vide(nom, t):
    s = lambda x: struct.pack('>H', len(x)) + x.encode(); d = b'\x0a' + s('') + b'\x03' + s('DataVersion') + struct.pack('>i', 3465) + b'\x09' + s('size') + b'\x03' + struct.pack('>4i', 3, *t)
    d += b'\x09' + s('palette') + b'\x0a' + struct.pack('>i', 1) + b'\x08' + s('Name') + s('minecraft:air') + b'\x00' + b'\x09' + s('blocks') + b'\x0a' + struct.pack('>i', 0) + b'\x09' + s('entities') + b'\x0a' + struct.pack('>i', 0) + b'\x00'
    os.makedirs(D + 'structures', exist_ok=True); open(D + f'structures/{nom}.nbt', 'wb').write(gzip.compress(d, mtime=0))
vide('vide', (7, 6, 7)); vide('grande', (15, 20, 15)); vide('immense', (25, 26, 25))
print('familles', FAMILLES, '|', len(REG.BLOCS), 'blocs', len(REG.ENSEMBLES), 'ensembles', len(tri), 'modeles', len(servies), 'textures', sum(len(v) for v in TR.values()), 'etats')
