# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small street things ordered by the central zones, project coordinates, instanced:
  lanterns_bairro.glb (lantern, washing_0..2), lights_aurea.glb (traffic_light), palms_santo_antao.glb (pot_palm*),
  lamps_sao_bento.glb (cluster_lamp, cluster_lamp_far), santa_catarina.glb (bank_0..3, fern_tree, fern_tree_mid).
  uv run -q --with numpy --with pillow --with shapely --with rasterio --with pyproj python parts/trees_lamps/street_small.py [--draw out.png]"""
import importlib.util, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
Z = load('zone_trees', HERE / 'zone_trees.py'); R_, G, H = Z.R_, Z.G, Z.H
box, cyl, tube = H.box, H.cyl, H.tube
J = lambda p: json.loads((PARTS / p).read_text())
IRON, GREEN, CLAY, GLASS, TRUNK = (.012, .016, .014), (.018, .048, .034), (.36, .11, .05), (.62, .50, .24), (.14, .09, .05)
UP = np.array((0., 0, 1))

def join(shapes): return np.concatenate([s[0] for s in shapes]), np.concatenate([s[1] for s in shapes])
def plain(g, name, shapes, at, rough=.55, metal=.3):
    T, C = join(shapes); g.mesh(name, T, C, g.material(f'kit_{rough}_{metal}', rough, metal=metal, double=True), at=at); return len(T)
def ball(c, r, col, n=8):
    z = [math.sin(a) * r for a in np.linspace(-1.45, 1.45, 5)]
    return [cyl(c[0], c[1], c[2] + a, c[2] + b, math.sqrt(r * r - a * a), col, n, math.sqrt(r * r - b * b)) for a, b in zip(z, z[1:])]

def lantern_at(x, y, z, s=1.):
    """Six-sided glass lantern with a dark cap, bottom at z."""
    return [cyl(x, y, z, z + .34 * s, .10 * s, GLASS, 6, .17 * s), cyl(x, y, z + .34 * s, z + .50 * s, .22 * s, IRON, 6, .07 * s), cyl(x, y, z + .5 * s, z + .6 * s, .035 * s, IRON, 6, .008),
            cyl(x, y, z - .04 * s, z, .11 * s, IRON, 6)] + [tube([(x + .10 * s * math.cos(a), y + .10 * s * math.sin(a), z), (x + .17 * s * math.cos(a), y + .17 * s * math.sin(a), z + .34 * s)], .008, IRON, 3) for a in np.arange(6) * math.tau / 6]

def wall_lantern():
    """On a scrolled iron arm standing out along +x from a wall at x = 0 (z = the arm's height)."""
    scroll = [(.02, 0, -.42), (.20, 0, -.40), (.44, 0, -.20), (.66, 0, .02)]
    curl = [(.30 + r * math.cos(a), 0, -.17 + r * math.sin(a)) for a in np.linspace(-.2, 7.2, 15) for r in (.142 - .108 * max(0, (a - 1.6) / 5.6),)]      # grows out of the brace, touches the arm
    return [tube([(0, 0, 0), (.76, 0, 0)], .022, IRON, 4), tube(scroll, .015, IRON, 4), tube(curl, .009, IRON, 3), box(-.005, .035, -.06, .06, -.5, .08, IRON), *lantern_at(.74, 0, .08)]

# ---------- Bairro Alto
def washing(kind):
    """A line on two brackets off a balcony rail (wall at x = 0, +x away from it; the balcony is 0.55 m deep), 1.7 m along y, with cloth hung outside it."""
    R = np.random.default_rng(40 + kind)
    cloth = [[(.75, .73, .68), (.52, .60, .70), (.78, .76, .72)], [(.20, .28, .45), (.55, .10, .08), (.70, .68, .62), (.10, .12, .14)], [(.72, .56, .30), (.35, .48, .40), (.68, .66, .62)]][kind]
    shapes = [tube([(.54, y, 0), (.74, y, .02)], .014, IRON, 3) for y in (-.85, .85)] + [tube([(.72, -.85, .02), (.72, .85, .02)], .004, (.5, .48, .42), 3)]
    y = -.76
    while y < .65:
        w, h = ((R.uniform(.42, .6), R.uniform(.55, .9)), (R.uniform(.26, .38), R.uniform(.42, .7)), (R.uniform(.14, .24), R.uniform(.2, .4)))[kind]
        w = min(w, .78 - y); col = np.array(cloth[R.integers(len(cloth))]) * R.uniform(.8, 1.1)
        ys, zs = np.linspace(y, y + w, 4), np.linspace(.02, .02 - h, 3); fold = R.uniform(.012, .04)
        P = [[(.72 + fold * math.sin(j * 2.3 + i) * (i > 0), ys[j], zs[i] - .025 * (j % 2) * (i == 2)) for j in range(4)] for i in range(3)]
        T = [t for i in range(2) for j in range(3) for t in ([P[i][j], P[i + 1][j], P[i + 1][j + 1]], [P[i][j], P[i + 1][j + 1], P[i][j + 1]])]
        shapes.append(H.flat(T, tuple(col))); y += w + R.uniform(.03, .09)
    return shapes

def bairro():
    g = H.G.Glb(); spots = [s for s in J('bairro_alto/data/spots.json')['spots'] if s[0] == 'lamp']
    plain(g, 'lantern', wall_lantern(), np.array([s[1:5] for s in spots], float))
    balconies = lambda h: [f for f in h['floors'] if len(f) > 2 and f[2] == 'e']
    fronts = J('bairro_alto/data/houses.json'); houses = [h for h in fronts if balconies(h) and h['bays']]; wanted = sum(len(h['floors']) >= 2 for h in fronts) // 8
    R = np.random.default_rng(12); at = [[], [], []]
    for h in R.permutation(np.array(houses, object))[:wanted]:      # about one front in eight, on fronts with balconies
        a, b = np.array(h['a'], float), np.array(h['b'], float); L = np.linalg.norm(b - a); d = (b - a) / L
        floor = balconies(h)[int(R.integers(len(balconies(h))))]; bay = float(h['bays'][int(R.integers(len(h['bays'])))])
        p = a + d * np.clip(bay, .9, max(L - .9, .9)); z = float(np.interp(bay / L, np.linspace(0, 1, len(h['z'])), h['z'])) + floor[0] + .93
        out = np.array((d[1], -d[0])); at[int(R.integers(3))].append((*(p + out * .06), z, math.atan2(out[1], out[0])))      # outward as things.py's lanterns
    for k in range(3): plain(g, f'washing_{k}', washing(k), np.array(at[k]), .9, 0.)
    assert len(spots) > 150 and g.drawn < 90000, (len(spots), g.drawn)
    g.save(HERE / 'lanterns_bairro.glb'); print('bairro', len(spots), 'lanterns', sum(map(len, at)), 'washing lines', g.drawn, 'triangles')

# ---------- Rua Áurea
def traffic_light():
    """Post on the kerb: car signal facing +y (red lit), walkers' signal facing +x (across the street)."""
    lens = lambda y, z, col: cyl(0, y, z - .001, z, .001, col, 3)
    shapes = [cyl(0, 0, -.1, .25, .09, GREEN, 8, .075), cyl(0, 0, .25, 3.0, .055, GREEN, 8), cyl(0, 0, 3.0, 3.95, .03, GREEN, 6), box(-.16, .16, .02, .22, 2.92, 3.90, GREEN)]
    for k, (col, z) in enumerate((((.75, .03, .02), 3.72), ((.09, .05, .004), 3.41), ((.004, .06, .03), 3.10))):
        ring = [(.105 * math.cos(a), .222, z + .105 * math.sin(a)) for a in np.arange(10) * math.tau / 10]
        shapes += [H.flat(H.fan(ring[::-1]), col), tube([(.125 * math.cos(a), .25, z + .125 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .022, GREEN, 4)]
    shapes += [box(.05, .19, -.14, .14, 2.15, 2.70, GREEN), box(.19, .196, -.09, .09, 2.46, 2.64, (.65, .03, .02)), box(.19, .196, -.09, .09, 2.21, 2.39, (.008, .03, .016))]
    return shapes

def aurea():
    g = H.G.Glb(); floor_of = load('central_orders', HERE / 'central_orders.py').floor_of
    kerb = dict(W=lambda y: -40.79 + (y + 200) * .019394, E=lambda y: -34.29 + (y + 200) * .019394)      # parts/aurea_south/build.py KERB
    pts = [(kerb[s](y) + d, y) for y in (-196.6, -249.4, -302.9, -359.6) for s, d in (('W', -.35), ('E', .35))]      # beside the zebra at the head of each
    floor = floor_of(np.load(PARTS / 'aurea_south/cache/floors.npz')['T']); height = load('height', PARTS.parent / 'tools/height.py').height
    def z_at(x, y):      # the zone's floor (the laser is up to 14 cm off here); the laser where the zone has none
        try: return float(floor([(x, y)])[0])
        except AssertionError: return float(height([x], [y])[0][0])
    z = np.array([z_at(*q) for q in pts]); assert np.isfinite(z).all()
    z[[0, 1, 6, 7]] = -1.284, -1.293, -3.318, -3.317      # these stand on parts/cross_justa and cross_vitoria: their ground, told by the zone at 20:33
    # one-way southbound: car signals face north on both kerbs; the east post is the mirror image, its walkers' signal faces -x, across the street
    at = np.array([(x, y, zz, 0.) for (x, y), zz in zip(pts, z)])
    west = traffic_light(); east = [(s[0][:, ::-1] * (-1, 1, 1), s[1][:, ::-1] if np.ndim(s[1]) == 3 else s[1]) for s in west]
    plain(g, 'traffic_light', west, at[0::2]); plain(g, 'traffic_light_east', east, at[1::2])
    g.save(HERE / 'lights_aurea.glb'); print('aurea', len(pts), 'lights', g.drawn, 'triangles')

# ---------- Santo Antão: palms in clay pots in the Moorish courtyard
def santo_antao():
    a, b = np.array((8.1, 251.5)), np.array((20.5, 213.6)); d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0])); cu, cv = (np.array((28., 245.)) - a) @ d, (np.array((28., 245.)) - a) @ n      # plan.py AL, COURT
    at = np.array([(*(a + d * (cu + x) + n * (cv + y)), 4.4, i * 1.7) for i, (x, y) in enumerate(((-3.05, 2.9), (3.05, 2.55), (2.9, -3.05), (-3.05, -2.7)))])      # house.py PALMS
    t = R_.palm(3, fronds=18, h=4.8); T, UV, C, N = (np.concatenate([q[i] if i != 1 else R_.placed('kit_leaves_palm', q[1]) for q in t.m['kit_leaves_palm']]) for i in range(4))
    keep = C[:, 0, 0] < .25      # without the brown dead ones
    g = H.G.Glb(); R_.atlas(); H.G.TEX = HERE / 'cache'
    g.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=g.picture('river_atlas')))))
    G.put(g, 'pot_palm_leaves', T[keep] * .45, UV[keep], C[keep], N[keep], at=at)
    plain(g, 'pot_palm', [cyl(0, 0, 0, .48, .2, CLAY, 12, .31), cyl(0, 0, .48, .56, .35, CLAY, 12), cyl(0, 0, .5, .565, .29, (.05, .03, .02), 12), tube([(0, 0, .5), (.04, .01, 1.4), (.02, 0, 2.3)], .055, TRUNK, 7)], at, .8, 0.)
    g.save(HERE / 'palms_santo_antao.glb'); print('santo_antao 4 palms', g.drawn, 'triangles')

# ---------- São Bento: lamp post with a cluster of eight hanging lanterns round a ball
def cluster(far):
    if far:
        return [cyl(0, 0, 0, 1.3, .24, GREEN, 6, .12), cyl(0, 0, 1.3, 6.4, .09, GREEN, 5, .07), *[cyl(.85 * math.cos(a), .85 * math.sin(a), 5.35, 5.95, .11, GLASS, 4, .2) for a in np.arange(8) * math.tau / 8],
                cyl(0, 0, 6.15, 6.55, .85, GREEN, 8, .05)]
    shapes = [cyl(0, 0, 0, .25, .34, GREEN, 12, .30), cyl(0, 0, .25, .45, .22, GREEN, 12), cyl(0, 0, .45, 1.45, .19, GREEN, 12, .12), cyl(0, 0, 1.45, 1.6, .17, GREEN, 12, .10), cyl(0, 0, 1.6, 6.5, .095, GREEN, 10, .065)]
    shapes += [tube([(.165 * math.cos(a), .165 * math.sin(a), .5), (.115 * math.cos(a), .115 * math.sin(a), 1.4)], .022, GREEN, 3) for a in np.arange(12) * math.tau / 12]      # the flutes
    shapes += ball((0, 0, 6.62), .17, GREEN, 10) + [cyl(0, 0, 6.77, 7.1, .03, GREEN, 6, .006)]
    for i in range(8):
        a = i * math.tau / 8; c, s = math.cos(a), math.sin(a); p = lambda r, z: (r * c, r * s, z)
        shapes += [tube([p(.06, 5.9), p(.35, 6.42), p(.68, 6.45), p(.86, 6.2), p(.86, 6.05)], .022, GREEN, 4), tube([p(.08, 5.55), p(.4, 5.9), p(.55, 6.4)], .012, GREEN, 3), *lantern_at(.86 * c, .86 * s, 5.44, .95)]
    return shapes

def sao_bento():
    g = H.G.Glb(); at = np.array([(x, y, z, 0.) for x, y, z in ((-1216.1, 207.8, 17.7), (-1187.4, 237.1, 17.7), (-1202.6, 194.5, 10.1), (-1173.9, 223.8, 10.1))])
    near = plain(g, 'cluster_lamp', cluster(False), at); far = plain(g, 'cluster_lamp_far', cluster(True), at)
    assert far <= 2000, far
    for tag, top in (('115', 11.5), ('133', 13.3)):      # photo 244: forecourt 11.5 m, street 13.3 m; the zone places these, so new names beside the old
        for name, distant in (('cluster_lamp', False), ('cluster_lamp_far', True)):
            T, C = join(cluster(distant)); rise = top - 7.1; z = T[..., 2]; T = T.copy()
            T[..., 2] = np.where(z > 1.61, z + rise, z)      # everything above the fluted foot moves up, the shaft stretches between
            plain(g, f'{name}_{tag}', [(T, C)], np.array([(0., 0, 0, 0.)]))
    g.save(HERE / 'lamps_sao_bento.glb'); print('sao_bento lamp', near, 'far', far)

# ---------- Santa Catarina: the planted bank and the ferny evergreen behind the Adamastor
def shrub(kind):
    """A low mound of leaf sprigs about 1 m across."""
    R = np.random.default_rng(70 + kind); n = 44
    col = np.array([(.20, .05, .04), (.22, .27, .20), (.09, .17, .035), (.14, .22, .05)][kind]); high = (.28, .55, .75, .5)[kind]
    v = R.normal(size=(n, 3)); v[:, 2] = np.abs(v[:, 2]); v /= np.linalg.norm(v, axis=1)[:, None]; pts = v * (.55, .55, high) * R.uniform(.5, 1, n)[:, None]
    return G.cards(pts, list(v), R.uniform(.26, .46, n), [col * R.uniform(.7, 1.25) * (.6 + .55 * p[2] / high) for p in pts], R)

def santa_catarina():
    spots = J('santa_catarina/data/floor.json')['shrubs']; assert len(spots) > 100, len(spots)
    p = np.array([s[:3] if isinstance(s, list) else (s['x'], s['y'], s['z']) for s in spots], float); R = np.random.default_rng(9)
    patch = (np.floor(p[:, 0] / 5).astype(int) * 7 + np.floor(p[:, 1] / 5).astype(int) * 13) % 4      # colours in patches, not sprinkled
    g = G.leafy()
    for k in range(4):
        rows = np.where(patch == k)[0]; G.add(g, f'bank_{k}', [shrub(k)], at=np.array([(*p[i], R.uniform(0, 6.3), R.uniform(.75, 1.3)) for i in rows]))
    g.save(HERE / 'santa_catarina_bank.glb'); bank = g.drawn
    t = Z.H.G.Glb(); R_.atlas(); H.G.TEX = HERE / 'cache'
    t.J['materials'].append(dict(name='kit_leaves_zone', alphaMode='MASK', alphaCutoff=.42, doubleSided=True, extras=dict(leaf_light=[.75, .35, .42, .25]),
                                 pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0, baseColorTexture=dict(index=t.picture('river_atlas')))))
    for name, cards, size in (('fern_tree', 900, (.75, 1.15)), ('fern_tree_mid', 250, (1.5, 2.1))):
        tree = R_.plane(21, cards, size, 7, 12, r=3.1, low=2.4, stem=2.2, tint=(.10, .185, .075))
        T, UV, C, N = (np.concatenate([q[i] if i != 1 else R_.placed(m, q[1]) for m, l in tree.m.items() for q in l]) for i in range(4))
        G.put(t, name, T, UV, C, N, at=np.array([(-817., -227., 37.2, 1., 18.8 / 9)]))
    t.save(HERE / 'santa_catarina_tree.glb'); print('santa_catarina', len(spots), 'shrubs', bank, 'triangles; tree', t.drawn)

if __name__ == '__main__':
    bairro(); aurea(); santo_antao(); sao_bento(); santa_catarina()
    if '--draw' in sys.argv:
        from PIL import Image
        H.PIECES.clear(); flat = lambda shapes: {'p': [(T[i:i + 1], C[i:i + 1], None) for T, C, *_ in shapes for i in range(len(T))]}
        for k, v in dict(lantern=wall_lantern(), washing_0=washing(0), washing_1=washing(1), washing_2=washing(2), light=traffic_light(), lamp=cluster(False), far=cluster(True)).items(): H.PIECES[k] = flat([(T * (-1, -1, 1) if k.startswith(('wash', 'light')) else T, C) for T, C, *_ in v])      # turned: their faces look to +x, +y
        H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(lantern=.5, washing_0=3, washing_1=5.2, washing_2=7.4, light=9, lamp=11.5, far=14.5), k=100, H=820)
    __import__('noshine').main()      # leaf cards without specular
