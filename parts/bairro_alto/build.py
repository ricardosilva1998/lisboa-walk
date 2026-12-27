# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of the Bairro Alto -> near.glb, light.glb, by plain code, no Blender. First floors.py, floors.py light, floors.py view, backs.py, then
uv run -q --with numpy --with scipy --with "shapely>=2.1" python parts/bairro_alto/build.py
Writer: glb.py (Bica's). Tints and mottling as parts/alfama/build.py floor(). The houses are not in here: near.js lets parts/chiado/rows.js build them."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True
import glb, oldwall
from glb import Glb, noise
A, S, C = PARTS / 'alfama/tex', PARTS / 'calcada_square/tex', PARTS / 'castle/tex'
# picture of a material: files (colour, relief), metres it covers, roughness, round over soft edges
LOOK = dict(asphalt=(PARTS / 'avenida/tex/asphalt_c.webp', PARTS / 'avenida/tex/asphalt_n.webp', 3, .9, True), sett=(PARTS / 'ground/tex/worn_c.webp', PARTS / 'ground/tex/worn_n.webp', 3, .7, True), cubes=(A / 'cubes_c.webp', A / 'cubes_n.webp', 3, .72, True), kerb=(S / 'kerb_color.webp', S / 'kerb_normal.webp', 2.4, .75, False),
    lioz=(S / 'lioz_color.webp', S / 'lioz_normal.webp', 2.4, .7, False), soil=(C / 'gravel.webp', C / 'gravel_n.webp', 3, .95, True), whitewash=(A / 'church_plaster_c.webp', A / 'church_plaster_n.webp', 3, .9, False)); LOOK['step'], LOOK['yard'] = LOOK['lioz'], LOOK['soil']
glb.TEX.update({f'{k}_{w}': v[i] for k, v in LOOK.items() for i, w in enumerate('bn')})
def uvs(T, n, size): a = np.abs(n).argmax(1)[:, None, None]; q = np.where(a == 0, T[..., [1, 2]], np.where(a == 1, T[..., [0, 2]], T[..., [0, 1]]))/size; return q*[1, -1]
def far(g, name, T, col, mat): g.mesh(name, T, np.repeat(np.asarray(col, float)[:, None], 3, 1), mat, .9); g.J['materials'][-1]['doubleSided'] = True
# kind of ground in cache/*.npz: material, how the walk sounds and counts it, tint, colour from far
KINDS = dict(rail=('', 'asphalt', (.34, .33, .31), (.1, .1, .105)), groove=('', 'asphalt', (.02, .019, .018), (.1, .1, .105)), calcada=('cubes', 'calcada', (.93, .91, .87), (.40, .385, .355)), sett=('sett', 'sett', (.66, .66, .68), (.105, .105, .11)), asphalt=('asphalt', 'asphalt', (1, 1, 1), (.10, .10, .105)), lane=('cubes', 'calcada', (.53, .51, .47), (.17, .165, .155)), kerb=('kerb', 'calcada', (.92, .9, .86), (.36, .34, .31)), tread=('step', 'steps', (.90, .87, .82), (.42, .40, .37)), riser=('step', 'steps', (.72, .69, .64), (.33, .31, .28)),
    lioz=('lioz', 'calcada', (.95, .93, .9), (.5, .48, .44)), yard=('yard', 'loose', (.62, .60, .57), (.26, .23, .19)), hill=('soil', 'grass', (.42, .46, .30), (.12, .13, .07)), rubble=('whitewash', 'calcada', (.80, .76, .68), (.45, .42, .36)), concrete=('whitewash', 'calcada', (.74, .71, .65), (.42, .40, .35)))
def read(name):
    """Triangles, kind of each, level or upright, normal."""
    d = np.load(HERE / f'cache/{name}.npz'); X = np.array(json.loads((HERE / 'data/fill.json').read_text())).reshape(-1, 3, 3); T = np.concatenate([d['V'][d['F']].astype(float), X]); K = np.concatenate([d['mats'][d['M']].astype(str), ['calcada'] * len(X)])      # X: slivers between us and a neighbour (fill.py)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); q = (a > 1e-6) & ~np.r_[oldwall.ours(d) if name == 'ground' else np.zeros(len(d['F']), bool), np.zeros(len(X), bool)]; T, K, n = T[q], K[q], n[q]/a[q][:, None]
    return T, K, n[:, 2] > .3, n
def tidy(T, K, up, n):
    """Slivers between kerb and pavement that took the height of the yard, with the bit of wall that led up to them: they stood on the street like a board. Down to the ground beside them, and their walls away."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    def pieces(q, k): v = np.unique((T[q][:, :, :k]*20).round().astype(int).reshape(-1, k), axis=0, return_inverse=True)[1].reshape(-1, 3); m = v.max() + 1; return connected_components(coo_matrix((np.ones(2*len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), (m, m)), False)[1][v[:, 0]]
    q = np.flatnonzero(up & np.isin(K, ('yard', 'hill'))); c = pieces(q, 3); e, f = T[q][:, 1] - T[q][:, 0], T[q][:, 2] - T[q][:, 0]; area = np.abs(e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0]) / 2; thin = q[np.bincount(c, area)[c] < 1.5]
    g = T[up & ~np.isin(K, ('yard', 'hill'))].reshape(-1, 3); d, i = cKDTree(g[:, :2]).query(T[thin][:, :, :2].reshape(-1, 2)); z = T[thin][:, :, 2].reshape(-1); T[thin, :, 2] = np.where(d < 1.5, g[i, 2], z).reshape(-1, 3)
    q = np.flatnonzero(~up & np.isin(K, ('rubble', 'concrete', 'lioz'))); c = pieces(q, 2); xy = T[q][:, :, :2]; size = np.array([np.ptp(xy[c == k].reshape(-1, 2), 0).max() for k in range(c.max() + 1)]); near = cKDTree(T[up].reshape(-1, 3)).query(T[q].reshape(-1, 3))[0].reshape(-1, 3) < .08; high = T[q][:, :, 2] > T[q][:, :, 2].max(1)[:, None] - .05; holds = np.bincount(c, (near & high).any(1), c.max() + 1) > 0; gone = q[(size[c] < 1.3) & ~holds[c]]      # a bit that carries a step or a kerb stays
    print('slivers brought down:', len(thin), 'triangles; loose bits of wall gone:', len(gone)); k = np.setdiff1d(np.arange(len(T)), gone); return T[k], K[k], up[k], n[k]
near, light = Glb(), Glb()
T, K, up, n = tidy(*read('ground')); assert set(K) <= set(KINDS), set(K) - set(KINDS); south = T.mean(1)[:, 1] < -20      # two halves: the one behind you is not drawn
for k in sorted(set(K)):
    pic, sound, tint, _ = KINDS[k]
    if not pic: near.mesh('floor_' + k, T[(K == k) & up], np.array(tint), 'bairro_' + k, .5 if k == 'rail' else 1.); continue      # steel: plain colour, as Chiado's
    *_, size, rough, smooth = LOOK[pic]
    for flat, name in ((True, 'floor_' + sound), (False, 'side')):
        for half in (0, 1):
            q = (K == k) & (up == flat) & (south == half)
            if q.any(): p = T[q]; w = p.reshape(-1, 3)[:, :2]; near.mesh(f'{name}_{k}_{half}', p, np.array(tint)*(1 + .10*noise(w, 9, 3) + .09*noise(w, 2.6, 4)).reshape(-1, 3, 1), 'alfama_' + {'step': 'lioz', 'yard': 'soil'}.get(pic, pic), rough, uvs(p, n[q], size), pic, smooth)
for k, (t, c) in oldwall.walls().items():      # walls of courts, gardens and one-storey houses on a street, instead of the white ones taken out in read()
    p = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p /= np.linalg.norm(p, axis=1)[:, None]; near.mesh('oldwall_' + k, t, c, 'bairro_oldwall' + ('' if k == 'wall' else '_' + k), dict(wall=.94, stone=.85, wood=.6)[k], *([uvs(t, p, 2.4), 'kerb'] if k == 'stone' else []))
near.mesh('core', np.load(HERE / 'cache/core.npz')['T'], np.zeros(3), 'bairro_core', 1.)      # throws the houses' shadow, never drawn (near.js)
F, FK, fup, _ = tidy(*read('floor'))      # carries the walking all the time, never drawn (near.js)
for g in sorted({KINDS[k][1] for k in set(FK)}):
    q = fup & np.isin(FK, [k for k in KINDS if KINDS[k][1] == g])
    if q.any(): far(light, 'walk_' + g, F[q], np.ones((q.sum(), 3)), 'bairro_floor_' + g)
V, VK, vup, _ = read('view'); keep = vup | ~np.isin(VK, ('rubble', 'concrete')); V, VK = V[keep], VK[keep]      # from afar no yard walls: rounded off, they stood before the houses
far(light, 'light_view', V, [KINDS[k][3] for k in VK], 'bairro_far')
d = np.load(HERE / 'cache/backs.npz'); B = d['V'][d['F']].astype(float); tone = lambda i: np.array(oldwall.PAINT[i % 6])      # houses inside the blocks: near.js always shows them; every house its own dull colour, no longer all the same white (27 December)
far(light, 'backs', B[d['M'] != 0], [((.30, .13, .07), (.50, .46, .39))[i - 1] for i in d['M'][d['M'] != 0]], 'bairro_back'); far(light, 'backs_wall', B[d['M'] == 0], [tone(i) for i in d['H'][d['M'] == 0]], 'bairro_back_wall')
near.save(HERE / 'near.glb'); light.save(HERE / 'light.glb'); MB = [(HERE / f).stat().st_size/1e6 for f in ('near.glb', 'light.glb')]; print('MB', MB, 'triangles', len(T), len(F), len(V)); assert sum(MB) < 40
