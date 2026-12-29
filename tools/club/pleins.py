"""pleins.py : les deux laitons en vrais cubes pleins, opaques, et leur dalle. genere.py appelle ecrit() une fois, avant d'ecrire les listes ; Nightclub lit la cle « plein »."""
PLEINS = {'laiton_brosse': ('club_laiton', 'Laiton brossé', 'Brushed brass'), 'laiton_sombre': ('club_laiton_sombre', 'Laiton sombre', 'Dark brass')}
def ecrit(j, A, D, N, defs, fr, en, servies, TR):
    for b, (t, f, e) in PLEINS.items():
        servies.add(t); T = f'{N}:block/{t}'; d = b + '_dalle'; m = lambda x: {'model': f'{N}:block/{x}'}; bute = lambda n, x=None: j(D + f'loot_tables/blocks/{n}.json', {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': f'{N}:{n}', **({'functions': [x]} if x else {})}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
        j(A + f'models/block/{b}.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': T}}); s = {k: T for k in ('bottom', 'top', 'side')}; j(A + f'models/block/{d}.json', {'parent': 'minecraft:block/slab', 'textures': s}); j(A + f'models/block/{d}_haut.json', {'parent': 'minecraft:block/slab_top', 'textures': s})
        j(A + f'blockstates/{b}.json', {'variants': {'': m(b)}}); j(A + f'blockstates/{d}.json', {'variants': {'type=bottom': m(d), 'type=top': m(d + '_haut'), 'type=double': m(b)}})
        for n in (b, d): j(A + f'models/item/{n}.json', {'parent': f'{N}:block/{n}'})
        bute(b); bute(d, {'function': 'minecraft:set_count', 'count': 2, 'add': False, 'conditions': [{'condition': 'minecraft:block_state_property', 'block': f'{N}:{d}', 'properties': {'type': 'double'}}]})
        for n, h, k, x, y in ((b, 16, 'cube', f, e), (d, 8, 'dalle', f'{f}, dalle', f'{e} slab')): defs.append({'id': n, 'plein': k, 'monstre': False, 'boites': [[0, 0, 0, 16, h, 16]], 'lumiere': 0, 'son': 'metal', 'traversable': False, 'porte': False}); fr[f'block.{N}.{n}'], en[f'block.{N}.{n}'] = x, y
        TR[b] = {'': 12}; TR[d] = {'type=bottom': 12, 'type=top': 12, 'type=double': 12}
