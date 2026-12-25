# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The kit's trees on each ordering zone's own tree list -> parts/trees_lamps/trees_<zone>.glb: nodes `<kind>` and `<kind>_far`, instanced,
project coordinates. One material, so each kind is one draw.
  uv run -q --with numpy --with pillow --with rasterio --with pyproj python parts/trees_lamps/zone_trees.py [zone ...]
Kinds come from the plane and palm of river_trees.py with other settings; each model is 9 m high and scaled to the tree's height."""
import importlib.util, json, math, os, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
R_ = load('river_trees', HERE / 'river_trees.py'); G = load('lavra_trigo', HERE / 'lavra_trigo.py'); H = R_.H

# cards, card size, crown radius and underside at 9 m height, where the trunk forks, leaf tint (25 December: 1.1 to 3.8 times lighter, matched to photos in the page; crowns were black, see NOTES.md)
KINDS = dict(
    plane=(300, (1.15, 1.75), 4.0, 3.0, 2.5, (.312, .464, .099)), lime=(300, (.85, 1.3), 3.0, 2.4, 2.0, (.246, .420, .080)), silver_lime=(300, (.85, 1.3), 3.0, 2.4, 2.0, (.297, .396, .209)),
    celtis=(300, (1.0, 1.5), 3.6, 2.7, 2.3, (.290, .435, .116)), jacaranda=(230, (1.05, 1.55), 3.8, 3.3, 2.6, (.232, .377, .174)), dark=(320, (.9, 1.35), 3.3, 1.9, 1.6, (.187, .341, .088)),
    olive=(220, (.85, 1.25), 3.2, 2.2, 1.6, (.264, .308, .187)), poplar=(240, (.8, 1.2), 1.7, 1.6, 1.4, (.290, .478, .102)), cypress=(320, (.6, .95), 1.1, -.8, .4, (.130, .234, .091)),
    judas=(260, (.9, 1.3), 3.4, 1.8, 1.4, (.246, .392, .102)), casuarina=(240, (.6, 1.0), 2.2, 2.0, 1.8, (.261, .348, .217)),
    pine=(300, (1.0, 1.45), 4.8, 6.3, 4.4, (.285, .513, .190)))
D_ = load('dark_trees', HERE / 'dark_trees.py')      # cedar, evergreen, araucaria
PALM_H = 6.2      # trunk of the tall date palm model; with its fronds about 8.5 m

def cypress(cards, size):
    """A slim dark spindle of upright sprays; river_trees' plane cannot be this narrow."""
    R = np.random.default_rng([11, cards]); t = R_.Tree()
    R_.limb(t, 'kit_bark_plane', [(0, 0, -.2), (0, 0, 1.2)], [.16, .13], 5 if cards > 100 else 3, col=(.17, .12, .08))
    for i in range(cards):
        z = .4 + 8.6 * (i + R.random()) / cards; wide = .85 * max(math.sin(math.pi * ((z - .2) / 9) ** .75), .08) ** .7
        a = i * 2.39996 + R.uniform(-.3, .3); out = np.array((math.cos(a), math.sin(a), 0.)); c = out * wide * .6 * R.uniform(.5, 1.) + (0, 0, z); w = R.uniform(*size) * (.45 + .55 * wide / .85)
        d = R_.unit(np.cross(R_.UP, out) + R.normal(0, .3, 3)); u = R_.unit(R_.UP + out * .25); u = R_.unit(u - d * (u @ d)); u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2)
        q = [c - d * w / 2 - u * w * .8, c + d * w / 2 - u * w * .8, c + d * w / 2 + u * w * .8, c - d * w / 2 + u * w * .8]
        R_.quad(t, 'kit_leaves_plane', q, [(u0, 1 - v0), (u0 + .5, 1 - v0), (u0 + .5, 1 - v0 - .46875), (u0, 1 - v0 - .46875)], np.array(KINDS['cypress'][5]) * R.uniform(.75, 1.25), R_.unit(out + (0, 0, .35)))
    return t

def grown(kind, far):
    if kind == 'palm': return R_.palm(2, fronds=16, segments=3, h=PALM_H) if far else R_.palm(2, h=PALM_H)
    if kind in D_.TINT: return D_.grow(R_, kind, far)
    if kind == 'cypress': return cypress(60, (.9, 1.2)) if far else cypress(300, (.45, .7))
    cards, size, r, low, stem, tint = KINDS[kind]
    if far: t = R_.plane(sorted(KINDS).index(kind), 44, (size[0] * 2.1, size[1] * 2.1), 3, 0, r=r, low=low, stem=stem, tint=tint)
    else: t = R_.plane(sorted(KINDS).index(kind), cards, size, 6, 8, r=r, low=low, stem=stem, tint=tint)
    if kind == 'pine': t.m['kit_bark_plane'] = [(T, UV, C * (.42, .30, .24), N) for T, UV, C, N in t.m['kit_bark_plane']]      # the pine's trunk is dark, reddish
    return t

def meshed(t, tall):
    """One mesh of the tree, scaled so that its top is exactly at `tall`: near and far then change over at one height."""
    T, UV, C, N = (np.concatenate([q[i] if i != 1 else R_.placed(mat, q[1]) for mat, l in t.m.items() for q in l]) for i in range(4))
    wood = np.concatenate([np.full(len(q[0]), 'bark' in mat) for mat, l in t.m.items() for q in l]); C = np.clip(np.where(wood[:, None, None], C * 1.4, C), 0, 1)      # the leaf material reflects half, the rest shines through: made up for on the trunk
    return T * (tall / T[..., 2].max()), UV, C, N

def model(kind):
    """-> near mesh, far mesh (the same tree with few big cards, 110 to 200 triangles), height of both."""
    tall = PALM_H + 2.3 if kind == 'palm' else 9.
    return meshed(grown(kind, False), tall), meshed(grown(kind, True), tall), tall

def kind_of(name):
    n = (name or '').lower()
    for key, kind in (('platanus', 'plane'), ('tomentosa', 'silver_lime'), ('argent', 'silver_lime'), ('prate', 'silver_lime'), ('tilia', 'lime'), ('jacaranda', 'jacaranda'), ('olea', 'olive'),
                      ('schinus', 'olive'), ('pinus', 'pine'), ('cupress', 'cypress'), ('cedrus', 'cedar'), ('lusitanica', 'cedar'), ('araucaria', 'cypress'), ('populus', 'poplar'), ('phoenix', 'palm'), ('washingtonia', 'palm'), ('trachycarpus', 'palm'),
                      ('palm', 'palm'), ('ligustrum', 'dark'), ('ficus', 'dark'), ('magnolia', 'dark'), ('quercus', 'dark'), ('taxus', 'dark'), ('myoporum', 'dark'), ('metrosideros', 'dark'), ('ceratonia', 'dark'), ('cercis', 'judas'), ('casuarina', 'casuarina')):
        if key in n: return kind
    return 'celtis'      # round broad crown: nettle tree, and whatever has no name

J = lambda p: json.loads((PARTS / p).read_text())

def mixed(rows, shares, seed):
    """Laser trees without a species: [x, y, foot, top] -> [x, y, foot, height, kind] in the given shares."""
    R = np.random.default_rng(seed); kinds, p = zip(*shares)
    return [(x, y, z, top - z, str(R.choice(kinds, p=p))) for x, y, z, top, *_ in rows]

def listed(zone):
    if zone == 'dark': return [(0., 0., 0., 18., 'cedar'), (0., 0., 0., 16., 'evergreen'), (0., 0., 0., 20., 'araucaria')]      # one of each on the origin, true size: for places that set their own copies
    if zone == 'estrela': return [(x, y, z, h, kind_of(s)) for x, y, z, h, _, s in J('estrela/data/trees_placed.json')]
    if zone == 'principe_real':      # most have no name: "planes and other round crowns, evergreens in front"
        R = np.random.default_rng(5)
        return [(x, y, z, h, 'araucaria' if s == 'Araucaria' else kind_of(s) if s else str(R.choice(['celtis', 'dark', 'cedar', 'evergreen'], p=[.3, .1, .25, .35] if h > 11 else [.5, .5, 0, 0]))) for x, y, z, h, s, *_ in J('principe_real/data/floor.json')['trees']]
    if zone == 'sao_bento': return [(x, y, z, h, 'dark' if s == 'map' and y > 300 else kind_of(s)) for x, y, z, h, s, *_ in J('sao_bento/data/floor.json')['trees']]      # the unnamed ones behind the garden are the dark ones
    if zone == 'sao_roque':
        d = J('sao_roque/data/trees.json'); height = load('height', PARTS.parent / 'tools/height.py').height
        z = height([t['x'] for t in d], [t['y'] for t in d])[0]; assert np.isfinite(z).all()
        return [(t['x'], t['y'], float(g), float(t['height_m'] or 9), kind_of(t['species'])) for t, g in zip(d, z)]
    if zone == 'sao_carlos': return mixed(J('sao_carlos/data/trees.json'), [('celtis', .6), ('lime', .4)], 1)
    if zone in ('arte_antiga', 'congressos', 'necessidades'):      # the zone's corrected trunks, {kind: [x, y, foot, turn, scale, height]}; the walk stops at them
        kinds = dict(plane='plane', pine='pine', jacaranda='jacaranda', nettle='celtis', young='lime', olive='olive', palm='palm')
        return [(x, y, z, h, kinds[k]) for k, rows in J(f'{zone}/data/trees.json').items() for x, y, z, _, _, h in rows]
    if zone == 'belem_palace': return [(x, y, z, h, 'pine') for x, y, z, h, _, kind in J('belem_palace/data/plants.json') if kind == 'pine']
    if zone == 'junqueira': return [(t[0], t[1], t[2], t[5], kind) for key, kind in (('olive', 'olive'), ('young', 'lime')) for t in J('junqueira/data/trees.json')[key]]
    if zone == 'restelo': return [(t['x'], t['y'], t['z'], t['h'], kind_of(t['kind'])) for t in J('restelo/data/site.json')['trees'] if t['h'] > 3] + [(-6052., 530., 20., 12., 'cypress')]      # the last: the big dark conifer
    if zone == 'parque':      # only what the kit did not have, and the young nettle trees (9 m and under)
        return [(x, y, z, h, 'lime' if 'Celtis' in s else kind_of(s)) for x, y, z, h, s in J('parque/data/plan.json')['trees'] if any(k in s for k in ('Pinus pinea', 'Cupressus', 'Cercis', 'Casuarina')) or ('Celtis' in s and h <= 9)]
    raise KeyError(zone)

ZONES = ('estrela', 'sao_bento', 'principe_real', 'sao_roque', 'sao_carlos', 'arte_antiga', 'congressos', 'necessidades', 'belem_palace', 'junqueira', 'restelo', 'parque', 'dark')

OUT = pathlib.Path(os.environ.get('TREES_OUT', HERE))      # TREES_OUT: a trial beside the files of the project
def build(zone, made):
    rows = listed(zone); g = H.G.Glb(); [R_.ATLAS.pop(k, None) for k in D_.CELLS]; R_.atlas(); R_.ATLAS.update(D_.CELLS); H.G.TEX = HERE / 'cache'; dark = any(r[4] in D_.TINT for r in rows); name = 'dark_atlas' if dark else 'river_atlas'
    if dark: D_.sheet(R_.Image.open(HERE / 'cache/river_atlas.webp').convert('RGBA')).save(HERE / 'cache/dark_atlas.webp', quality=88, exact=True)
    g.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.5, .87, .725, .435]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture(name)))))
    near = far = 0
    for kind in sorted({r[4] for r in rows}):
        if kind not in made: made[kind] = model(kind)
        full, low, tall = made[kind]; full, low = [(T, UV * ((2 / 3, 1) if dark else (1, 1)), C, N) for T, UV, C, N in (full, low)]; mine = [r for r in rows if r[4] == kind]
        at = np.array([(x, y, z, i * 2.39996, min(max(h, 3.), 25.) / tall) for i, (x, y, z, h, _) in enumerate(mine)])
        G.put(g, kind, *full, at=at); G.put(g, kind + '_far', *low, at=at)
        near += len(full[0]) * len(mine); far += len(low[0]) * len(mine)
    g.J['samplers'][0]['wrapS'] = 33071; g.save(OUT / f'trees_{zone}.glb'); kinds = {k: sum(r[4] == k for r in rows) for k in sorted({r[4] for r in rows})}
    print(zone, len(rows), 'trees', kinds, f'near {near // 1000}k far {far // 1000}k')

if __name__ == '__main__':
    made = {}
    for z in sys.argv[1:] or ZONES: build(z, made)
    __import__('noshine').main()      # leaf cards without specular
