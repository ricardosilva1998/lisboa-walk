# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Museu Militar at Santa Apolónia, state of 2022, whole building with both yards. Heights and bays: measure.py; pictures: pictures.py; outline: ../santa_apolonia/data/city.json, 3600903001001.
python3 tools/slot.py blender -b --factory-startup -P parts/museu_militar/museum.py -- --shot front,south      -> museum.blend, museum.glb, museum_far.glb, shots/museum-*.jpg (pieces and export: parts/avenida/houses.py to houses3.py, not ours: do not change)
Frame: project metres moved by ORG, z true height. Fronts are drawn flat (o out, t from left to right seen from outside, z up) and stood up by on().
--draft: pictures even when a check of the export fails."""
import inspect, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'avenida'))
import houses, houses2, houses3
from houses3 import *
HERE = houses.HERE = pathlib.Path(__file__).resolve().parent; ORG = (1200., -480.); H.update(name='museum', place=Matrix.Translation((*ORG, 0)))
at = lambda x, y: (x - ORG[0], y - ORG[1]); SCAN = np.load(HERE / 'cache/scan.npz')
def low_ground(x, y): return float(SCAN['g'][int((y - float(SCAN['y0'])) * 2 + .5), int((x - float(SCAN['x0'])) * 2 + .5)])
FIGURES = [n for n in ('patria', 'crest_museum') if (HERE.parent / f'statues/cache/{n}.npz').exists()]      # pieces by the statues session: ../statues/cache/<name>.npz (v, f, uv) with ../statues/tex/<name>*.webp
def figure(t, name, o, y, z, k=1., cell=0.):
    """One of their pieces with its foot (or the middle of its back) at o, y, z, k times as big; its front looks to +o. cell: points closer than about this many metres become one, for a small copy."""
    q = np.load(HERE.parent / f'statues/cache/{name}.npz'); v, f, uv = q['v'], q['f'], q['uv']
    if cell: _, first, to = np.unique(np.round(v / cell).astype(int), axis=0, return_index=True, return_inverse=True); v, f = v[first], to.reshape(-1)[f]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0]); f, uv = f[ok], uv[ok]; one = np.unique(np.sort(f, 1), axis=0, return_index=True)[1]; f, uv = f[one], uv[one]
    i = len(t.f); t.add([(o + a, y + b, z + c) for a, b, c in (v * k).tolist()], f.tolist(), name); t.uv.update({i + j: [tuple(c) for c in u] for j, u in enumerate(uv.tolist())})
def tiled(m, i0):
    """Clay tiles on the faces from number i0 on: rows level, columns up the slope."""
    for i in range(i0, len(m.f)):
        p = np.array([m.v[j] for j in m.f[i]], float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); h = np.cross((0, 0, 1.), n); h = h / np.linalg.norm(h) if np.linalg.norm(h) > .01 else np.array((1., 0, 0)); m.m[i] = 'roof'; m.uv[i] = [(float(q @ h) / ROOF, float(q @ np.cross(n, h)) / ROOF) for q in p]
ROOFMEAN, ROOF = (0.408, 0.202, 0.161), 3.4      # metres across the tile picture (15 columns, 10 rows), parts/maat's
old = houses.materials
def materials(also=()):
    o = old(('mosaic',))
    if not FAR:
        for k, f in (('lace', 'iron_c'), ('mosaic', 'tiles_c')): n = next(n for n in o[k].node_tree.nodes if n.type == 'TEX_IMAGE'); n.image = bpy.data.images.load(str(HERE / f'tex/{f}.webp'), check_existing=True); n.image.alpha_mode = 'CHANNEL_PACKED'
        o['roof'] = houses.mats._material('muum_roof', img='rooftile', rough=.9, tint=True, tex=HERE.parent / 'maat/tex'); o['roof'].use_backface_culling = True
        for k in FIGURES: o[k] = houses.mats._material('muum_' + k, img=k, figures=HERE.parent / 'statues/tex'); o[k].use_backface_culling = True
    return o
houses.materials = materials; houses.MEAN['roof'] = ROOFMEAN; houses.FARTINT = {**houses.FARTINT, 'mosaic': (.42, .50, .62)}

PLASTER, STONE, YELLOW, GREEN, SASH, TILE, GREY = (.71, .675, .55), (.63, .60, .53), (.67, .495, .20), (.012, .040, .034), (.72, .72, .69), (.34, .125, .075), (.36, .35, .33); OCHRE = (.60, .405, .10)
G, PAR, C0, C1 = -6.55, 3.97, 2.15, 2.87      # pavement, top of the parapet, cornice of the low wings
UP, MID, FLOOR, LOW, SILL = (.20, 1.24), -.39, -2.96, -4.11, -5.69      # small upper window, head of the tall one, balcony, ground floor window
A, B, C, D = at(1193.73, -534.25), at(1269.53, -484.99), at(1240.12, -437.28), at(1167.92, -492.46); W0 = at(1175.6, -484.6)
S_BAYS = [3.22, 7.78, 11.93, 16.83, 20.67, 25.18, 29.14, 33.89, 37.78, 42.25, 46.2, 49.95, 53.6, 57.7, 61.07, 65.27, 69.15, 74.51, 77.8, 81.77, 85.15, 88.19]; S_DOORS = [22.95, 42.25, 53.6, 71.9]
E_BAYS = [2.2, 5.34, 8.48, 11.62, 14.77, 17.9, 21.05 - .35, 33.0, 36.2, 39.4, 42.6, 45.8, 49.0]; W_BAYS = [2.4, 5.3, 8.22, 11.04, 13.96, 16.7, 33.4, 36.9, 39.9, 43.4, 46.8]
SILLS = {45.8: -5.25, 49.0: -4.80}      # east front: the street climbs towards the north (Santa Apolónia's floor.glb: -6.33 at the gate, -5.6 and -5.2 at these two), so their ground windows start higher
COLS = [31.4, 35.35, 39.25, 43.2, 47.2, 51.2, 55.15, 59.1, 63.0]; PO = 3.0      # porch: middles of its columns, distance from the wall
T, TW = 26.87, 24.65      # middles of the east portal and of the west block
tone = lambda c, a=.05: mul(c, 1 if FAR else RND.uniform(1 - a, 1 + a))

# ---- shade painted into the corners: the page lights every face with the whole open sky, also under a roof (Santa Apolónia does the same for the pavement: porch() in its indoor.py)
FADE = (28.35, 30.85, 63.55, 66.05)      # along the south front: the porch from the second to the third, its shade fades out over 2.5 m beside it
def under_porch(o, t, z):
    """Share of the light at a point of the south front, o out of its wall."""
    if z > 2.9: return 1.
    end = min(1, max(0, min(t - FADE[0], FADE[3] - t) / 2.5)); low = .68 - .14 * min(1, max(0, (z + 5) / 6.6)); return 1 - (1 - low) * (1 - min(1, max(0, o / (PO + .36))) ** 4) * end
def dim(m, i0, at_):
    """Paints the corners from number i0 on with at_(point); panes and metal have their own light."""
    skip = {i for f, k in zip(m.f, m.m) if k in ('glass', 'metal', 'bulb') for i in f}
    for i in range(i0, len(m.v)):
        if i not in skip: m.t[i] = mul(m.t[i], at_(m.v[i]))
def shaded(*fs):
    def g(m):
        i = len(m.v); [f(m) for f in fs]; a = np.array(A); d = (np.array(B) - a) / math.dist(A, B); dim(m, i, lambda p: under_porch(float((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0]), float((p[0] - a[0]) * d[0] + (p[1] - a[1]) * d[1]), p[2]))
    return g

# ---- small pieces
def lens(c, w, z0, z1, g=0., r=.13):
    """Window with a bent head and a bent foot."""
    n = L(4, 2); a = w / 2 + g; q = np.linspace(1, -1, n + 1); return [(c + a * k, z1 + g - r * k * k) for k in q] + [(c + a * k, z0 - g + r * k * k) for k in -q]
def lace(t, c, w, z0, z1, o, uv):
    if not FAR: u0, u1, v0, v1 = uv; t.add([(o, c - w / 2, z0), (o, c + w / 2, z0), (o, c + w / 2, z1), (o, c - w / 2, z1)], [[0, 1, 2, 3]], 'lace', tint=ONE, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
RAIL, GRILLE, BARS, PANES, EMBLEM = (0, 1, .503, .998), (.002, .498, .002, .498), (.503, .998, .002, .298), (.5 + .5 / 7, .5 + 1.5 / 7, .06, .24), (.652, .848, .302, .498)      # PANES: two by three panes out of BARS
def frame_(t, q, u, o=.05, back=-.24, tint=STONE):
    """Stone surround u round the opening q and the inner faces of the opening."""
    if FAR: return
    slab(t, u, [q], -.02, o, 'stone', tint, back=False); hole(t, q, o, back, tint=tint)
def upper(t, c):
    q, u = lens(c, 1.4, *UP), lens(c, 1.4, *UP, .17); frame_(t, q, u, tint=tone(STONE))
    if FAR: face(t, .05, c - .7, c + .7, *UP, 'glass'); return
    glass(t, q, -.24, k=1.3); border(t, q, -.24, .05, .10, GREEN); lace(t, c, 1.36, *UP, -.17, BARS)
def tall(t, c, rail=True):
    z1 = MID - .2; q = segment(c, 1.38, FLOOR, z1, .2, L(4, 2)); u = segment(c, 1.74, FLOOR, z1 + .14, .24, L(4, 2)); frame_(t, q, u, tint=tone(STONE))
    if FAR: face(t, .03, c - .69, c + .69, FLOOR, z1 + .14, 'paint', mul(SASH, .8)); [face(t, .05, c + k * .33 - .25, c + k * .33 + .25, FLOOR + .35, z1 + .05, 'glass') for k in (-1, 1)]
    else: border(t, q, -.2, .05, .10, GREEN); shut(t, c, 1.29, FLOOR + .02, z1 - .04, -.2, SASH, None, (.30, .53, .76), .30, segment(c, 1.29, FLOOR + .02, z1 - .04, .19, 4), k=1.15)
    if not rail: return
    a, b, o, h = c - 1.1, c + 1.1, .52, 1.0; FAR or bar(t, 0, o + .06, a - .04, b + .04, FLOOR - .10, FLOOR, tint=STONE, b=.02); FAR or bar(t, 0, o, a, b, FLOOR - .22, FLOOR - .10, tint=mul(STONE, .9))
    if FAR: face(t, o, a, b, FLOOR, FLOOR + h * .9, 'paint', (.30, .29, .25)); return
    lace(t, c, 2.2, FLOOR, FLOOR + h, o, RAIL)
    for y in (a, b): side(t, y, 0, o, FLOOR, h, wide=2.4); lathe(t, [(.02, 0), (.02, h + .07), (.05, h + .12), (.0, h + .24)], (o, y, FLOOR), 'paint', 4, IRON)
def ground_window(t, c, z0=SILL, z1=LOW, w=1.46):
    q = rect(c, w, z0, z1); frame_(t, q, rect(c, w + .42, z0 - .22, z1 + .21), back=-.34, tint=tone(STONE))
    if FAR: face(t, .05, c - w / 2, c + w / 2, z0, z1, 'glass'); return
    glass(t, q, -.34, k=.6); lace(t, c, w, z0, z1, -.04, GRILLE)
def door(t, c, w=1.55, top=-3.62):
    z1 = top - .2; q = segment(c, w, G - .3, z1, .2, L(6, 2)); frame_(t, q, segment(c, w + .44, G - .3, z1 + .18, .24, L(6, 2)), .07, -.30, tone(STONE)); pane(t, q, [], -.30 if not FAR else .05, 'paint', mul(GREEN, .7))
    if FAR: return
    bar(t, .02, .13, c - .12, c + .12, top - .04, top + .24, tint=STONE, b=.02); bar(t, -.3, -.25, c - .03, c + .03, G, z1 + .1, 'paint', GREEN)
    for s in (-1, 1): [bar(t, -.3, -.27, c + s * w * .26 - w * .17, c + s * w * .26 + w * .17, a, b, 'paint', mul(GREEN, 1.15), b=.015) for a, b in ((G + .15, G + .8), (G + .95, z1 - .75), (z1 - .62, z1 - .05))]
def capital(t, y, o, z0, z1, r, square=False):
    """Corinthian: bell, two rings of leaves, scrolls at the corners, cover plate. r: radius of the shaft, or half its width."""
    h = z1 - z0; a = r * 1.5
    if FAR: loft(t, o, y, [(r * 1.1, 0), (a * 1.35, h)], z0, 4, .5, 'stone', STONE); return
    s = tone(STONE); bar(t, o - r * 1.02, o + r * 1.02, y - r * 1.02, y + r * 1.02, z0, z1 - h * .12, tint=mul(s, .72), back=True) if square else lathe(t, [(r, 0), (r * 1.1, .02), (r * 1.1, h * .06), (r * .97, h * .08), (r * .97, h * .5), (r * 1.25, h * .86)], (o, y, z0), 'stone', 12, mul(s, .72))
    ring_ = [(q, r * math.cos(q), r * math.sin(q)) for q in np.arange(8) * PI / 4] if not square else [(q, *(np.array([math.cos(q), math.sin(q)]) * r + np.array([-math.sin(q), math.cos(q)]) * r * e)) for q in np.arange(4) * PI / 2 for e in (-.62, 0, .62)]
    k = h * .40 / .30
    for lift, turn_ in ((.06, 0), (.34, PI / 8 if not square else 0)):
        for q, da, db in ring_:
            if turn_: da, db = r * math.cos(q + turn_), r * math.sin(q + turn_)
            leaf_(t, o + da, y + db, z0 + h * lift, q + turn_, k * (1 if lift < .1 else 1.15), s)
    for q in np.arange(4) * PI / 2 + PI / 4:
        e, u = math.cos(q), math.sin(q); R = a * 1.30; c = (o + e * R, y + u * R, z0 + h * .76); tube(t, [(c[0] - u * .05, c[1] + e * .05, c[2]), (c[0] + u * .05, c[1] - e * .05, c[2])], h * .13, 'stone', 7, True, s); tube(t, [(o + e * r * .95, y + u * r * .95, z0 + h * .5), (o + e * R * .82, y + u * R * .82, z0 + h * .82), (c[0], c[1], c[2] + h * .1)], h * .045, 'stone', 4, tint=s)
    bar(t, o - a, o + a, y - a, y + a, z1 - h * .13, z1, tint=s, back=True, b=.02)
def leaf_(t, *q): from kit import leaf; leaf(t, *q[:5], 'stone', q[5])
from kit import loft      # noqa: E402
def column(t, y, o, zf, z0, z1, zc, r):
    """Pedestal from below the pavement to zf, base to z0, swelling shaft to z1, capital to zc."""
    s = tone(STONE, .03); k = r * 1.72
    if FAR: bar(t, o - k, o + k, y - k, y + k, G - .6, zf, tint=s); lathe(t, [(r, 0), (r * .88, z1 - zf)], (o, y, zf), 'stone', 4, s); capital(t, y, o, z1, zc, r * .86); return
    bar(t, o - k, o + k, y - k, y + k, G - .6, zf - .12, tint=mul(s, .95), back=True, b=.015); bar(t, o - k - .05, o + k + .05, y - k - .05, y + k + .05, zf - .12, zf, tint=s, back=True, b=.02); n = L(16, 6); h = z0 - zf
    lathe(t, [(r * 1.42, 0), (r * 1.42, h * .28), (r * 1.48, h * .36), (r * 1.42, h * .52), (r * 1.16, h * .60), (r * 1.14, h * .74), (r * 1.28, h * .84), (r * 1.10, h * .94), (r * 1.02, h)] if not FAR else [(r * 1.4, 0), (r * 1.05, h)], (o, y, zf), 'stone', n, s); H_ = z1 - z0
    lathe(t, [(r * a, H_ * b) for a, b in ((1.02, 0), (1, .02), (1, .34), (.965, .6), (.91, .82), (.86, .985), (.93, .99), (.93, 1.))] if not FAR else [(r, 0), (r * .86, H_)], (o, y, z0), 'stone', n, mul(s, 1.05)); capital(t, y, o, z1, zc, r * .86)
def pier(t, y, o, zf, z0, z1, zc, r):
    s = tone(STONE, .03); k = r * 1.3
    if FAR: bar(t, o - r, o + r, y - r, y + r, G - .6, z1, tint=s); capital(t, y, o, z1, zc, r, True); return
    bar(t, o - k, o + k, y - k, y + k, G - .6, zf - .12, tint=mul(s, .95), back=True, b=.015); bar(t, o - k - .05, o + k + .05, y - k - .05, y + k + .05, zf - .12, zf, tint=s, back=True, b=.02)
    if not FAR: bar(t, o - r * 1.18, o + r * 1.18, y - r * 1.18, y + r * 1.18, zf, zf + .24, tint=s, back=True, b=.05); bar(t, o - r * 1.09, o + r * 1.09, y - r * 1.09, y + r * 1.09, zf + .24, z0, tint=s, back=True, b=.04)
    bar(t, o - r, o + r, y - r, y + r, zf, z1, tint=mul(s, 1.05), back=True, b=.03); capital(t, y, o, z1, zc, r, True)

# ---- low wings: plaster fronts with three rows of windows
def holes(bays, doors, skip=()):
    q = [] if FAR else [x for c in bays for x in (lens(c, 1.4, *UP), segment(c, 1.38, FLOOR, MID - .2, .2, 4))]
    return q if FAR else q + [rect(c, 1.46, SILLS.get(c, SILL), LOW) for c in bays if c not in skip] + [segment(c, 1.55, G - .3, -3.82, .2, 6) for c in doors]
def bays_(t, bays, doors, skip=()): [(upper(t, c), tall(t, c), c in skip or ground_window(t, c, SILLS.get(c, SILL))) for c in bays]; [door(t, c) for c in doors]
def plaster(t, line, hs, seed=3, base=PLASTER, foot=G, ledges=(C0, PAR), step=2.3):
    q = Mesh(); pane(q, line, hs, 0, 'plain', base); wear(q, base, weather(seed, base, mul(base, 1.09), mul(base, .62), foot, ledges), step); t.join(q)
def low_front(a, b, bays, doors, skip, cuts, stop=(), seed=3):
    """cuts: stretches (t0, t1) of the front that are drawn."""
    def f(t, n):
        for i, (x0, x1) in enumerate(cuts):
            x1 = min(x1, n); mine = lambda s: [c for c in s if x0 < c < x1]; plaster(t, [(x0, G - .6), (x1, G - .6), (x1, PAR - .19), (x0, PAR - .19)], holes(mine(bays), mine(doors), skip), seed + i); bays_(t, mine(bays), mine(doors), skip)
            if FAR: continue
            e = sorted([x0, *[v for c in mine(doors) for v in (c - 1., c + 1.)], *(FADE * 2 if n > 60 else ()), x1]); [bar(t, 0, .05, p, q, G - .6, G + .52, tint=mul(STONE, .93), b=.015) for p, q in zip(e[::2], e[1::2])]; pane(t, [(x0, PAR - 1.2), (x1, PAR - 1.2), (x1, PAR), (x0, PAR)], [], -.42, 'plain', PLASTER, True)
        for x in stop: [bar(t, 0, .06, *((x, x + .85) if x < n / 2 else (x - .85, x)), z0, z1, tint=tone(STONE), b=.012) for z0, z1 in zip(*(lambda z: (z, z[1:]))(np.linspace(G + .52, C0, L(13, 2))))]
    return lambda m: on(m, a, b, f)
def spot_(a, b, t, o=0.): a, b = np.array(a), np.array(b); d = (b - a) / np.hypot(*(b - a)); return tuple(a + d * t + np.array([d[1], -d[0]]) * o)
def low_ledges(m):
    q = [(0, C0), (.06, C0 + .02), (.08, C0 + .20), (.16, C0 + .30), (.18, C0 + .42), (.34, C0 + .52), (.37, C1 - .06), (.0, C1 + .02)] if not FAR else [(0, C0), (.35, C1 - .1), (0, C1)]
    for p in ([W0, D, spot_(D, A, 18.9)], [spot_(D, A, 30.4), A, *[spot_(A, B, t) for t in FADE], B, spot_(B, C, 22.4)], [spot_(B, C, 31.4), spot_(B, C, 56.)]): moulding(m, p, q); moulding(m, p, [(-.42, PAR - .19), (.05, PAR - .19), (.07, PAR - .06), (-.42, PAR)] if not FAR else [(0, PAR - .2), (-.4, PAR)], caps=not FAR)
south = low_front(A, B, S_BAYS, S_DOORS, (42.25, 53.6), [(0, 90.4)] if not FAR else list(zip((0, *FADE), (*FADE, 90.4))), (0, 90.4)); east = low_front(B, C, E_BAYS, [], (), [(0, 22.4), (31.4, 57.)], (0,), 11); west = low_front(D, A, W_BAYS, [], (), [(0, 18.9), (30.4, 49.2)], (0, 49.12), 21)
def west_end(m): on(m, W0, D, lambda t, n: pane(t, [(0, -4), (n, -4), (n, PAR), (0, PAR)], [], 0, 'plain', PLASTER))

# ---- south: porch with columns and piers, clock
def porch(m):
    def f(t, n):
        a, b, o1, z0, z1 = COLS[0] - .55, COLS[-1] + .55, PO + .52, 1.62, 3.16
        for i, c in enumerate(COLS): (pier if i % 4 == 0 else column)(t, c, PO, G + .72, G + 1.16, .74, z0, .5 if i % 4 == 0 else .36)
        for c in COLS[::4]: bar(t, 0, .2, c - .45, c + .45, G - .6, .74, tint=tone(STONE), b=.02); FAR or capital(t, c, .02, .74, z0, .34, True)
        bar(t, PO - .5, o1, a, b, z0, z1 - .5, tint=STONE, back=True); [bar(t, 0, PO - .5, *q, z0, z1 - .5, tint=STONE, back=True) for q in ((a, a + 1.02), (b - 1.02, b))]; bar(t, 0, PO, a, b, z1 - .5, z1 - .3, 'plain', mul(PLASTER, .9), True)
        FAR or [bar(t, 0, PO - .5, c - .28, c + .28, z0 + .12, z1 - .5, tint=mul(STONE, .92), back=True) for c in COLS[1:-1]]
        path = [(0, a), (o1, a), (o1, b), (0, b)]; FAR or (moulding(t, path, [(0, z0 + .30), (.05, z0 + .32), (.06, z0 + .40), (0, z0 + .42)]), bar(t, o1, o1 + .07, COLS[4] - .8, COLS[4] + .8, z0, z1 - .5, tint=STONE))
        moulding(t, path, [(0, z1 - .52), (.06, z1 - .5), (.10, z1 - .36), (.24, z1 - .30), (.27, z1 - .22), (.44, z1 - .15), (.48, z1 - .02), (0, z1)] if not FAR else [(0, z1 - .5), (.45, z1 - .15), (0, z1)]); z2 = 4.1
        if FAR: face(t, o1 - .15, a, b, z1, z2, 'stone', mul(STONE, .8)); [on(t, p, q, lambda u, k: face(u, 0, 0, k, z1, z2, 'stone', mul(STONE, .8))) for p, q in (((0, a), (o1 - .15, a)), ((o1 - .15, b), (0, b)))]
        else: balustrade(t, a, b, o1 - .05, z1, z2, [a + .4, *COLS[1:-1], b - .4], .62, .34, STONE, .16, .15, .28, (3, 4))
        for y in () if FAR else (a + .33, b - .07): bar(t, 0, o1 - .33, y - .28, y, z1, z1 + .16, tint=STONE, back=True); bar(t, 0, o1 - .33, y - .3, y + .02, z2 - .15, z2, tint=STONE, back=True); FAR or [pots(t, y - .14, o, z1 + .16, z2 - .15, .1, STONE) for o in np.arange(.2, o1 - .4, .30)]
        c, zc = COLS[4], 5.05; k = L(28, 10); o0, o_ = o1 - .42, o1 - .04; arc = lambda r, p, q, n_: [(c + r * math.cos(w), zc + r * math.sin(w)) for w in np.linspace(p, q, n_ + 1)]      # clock
        slab(t, [(c + 1.95, z2), (c + 1.8, z2 + .22), (c + 1.25, z2 + .30), (c + .95, z2 + .62), *arc(.86, -.35, PI + .35, k // 2), (c - .95, z2 + .62), (c - 1.25, z2 + .30), (c - 1.8, z2 + .22), (c - 1.95, z2)], [], o0, o_, 'stone', STONE); slab(t, arc(.80, 0, 2 * PI, k)[:-1], [arc(.62, 0, 2 * PI, k)[:-1]], o_, o_ + .10, 'stone', mul(STONE, 1.08), back=False) if not FAR else 0; pane(t, arc(.63, 0, 2 * PI, k)[:-1], [], o_ + .03, 'paint', (.76, .76, .72)); FAR or lathe(t, [(.16, 0), (.10, .06), (.12, .16), (0, .24)], (o0 + .18, c, zc + .84), 'stone', 8, STONE)
        if FAR: return
        hand = lambda ang, l0, l1, w: t.add([(o_ + .05, c + l * math.sin(ang) + s * w * math.cos(ang), zc + l * math.cos(ang) - s * w * math.sin(ang)) for l, s in ((l0, -1), (l0, 1), (l1, 1), (l1, -1))], [[0, 3, 2, 1]], 'paint', tint=(.02, .02, .02)); [hand(i * PI / 6, .47 if i % 3 else .42, .57, .016 if i % 3 else .026) for i in range(12)]; hand(5.4, -.1, .30, .03); hand(1.05, -.1, .47, .02)
        for s in (-1, 1): tube(t, [(o0, c + s * 1.52, z2 + .30), (o_ + .04, c + s * 1.52, z2 + .30)], .26, 'stone', 12, True, STONE)
        for c_ in ((COLS[3] + COLS[4]) / 2 - .35, (COLS[4] + COLS[5]) / 2 + .35): bar(t, o1, o1 + .03, c_ - 1.15, c_ + 1.15, z0 + .46, z1 - .56, tint=mul(STONE, 1.08))
    on(m, A, B, f)
def sign_south(m): on(m, A, B, lambda t, n: [lettering(t, s, c, 2.18, 1.75, PO + .56, tint=(.03, .03, .03)) for s, c in (('MUSEU', (COLS[3] + COLS[4]) / 2 - .35), ('MILITAR', (COLS[4] + COLS[5]) / 2 + .35))])

# ---- east: gate with paired columns, broken gable
ARCH = lambda g=0.: bow(T, 3. + 2 * g, G - .3, -1.72, L(18, 4))
def passage(t):
    """Way through to the yard: light only from its two ends."""
    i = len(t.v); q = (-.55, -1.5, -3., -4.9, -6.8, -8.3, -9.3); [hole(t, ARCH(), a, b, 'plain', PLASTER) for a, b in zip(q, q[1:])]; dim(t, i, lambda p: .40 + .45 * math.exp(-min(-.55 - p[0], p[0] + 9.3) / 1.3))
def portal(m):
    def f(t, n):
        z0, z1, z2 = 2.96, 4.42, 5.16; a0, a1 = T - 4.62, T + 4.62; i0, i1 = T - 1.95, T + 1.95      # outer and inner edge of the two pairs
        pane(t, [(i0, G - .6), (i1, G - .6), (i1, z2), (i0, z2)], [] if FAR else [ARCH()], .22, 'stone', STONE); FAR or (hole(t, ARCH(), .22, -.55, tint=STONE), passage(t))
        if not FAR: joints(t, .22, i0, i1, np.arange(G + .55, 1.0, .62), [(T - 2.35, T + 2.35, G - 1, .55)], STONE, .02); K.prism(t, [(T - .38, -.24), (T + .38, -.24), (T + .52, .62), (T - .52, .62)], .22, .34, 'stone', .02, STONE); [K.prism(t, ccw([(T + s * 1.5 * math.cos(q) , -1.72 + 1.5 * math.sin(q)), (T + s * 1.95 * math.cos(q - .05), -1.72 + 2.15 * math.sin(q)), (T + s * 1.95 * math.cos(q + .30), -1.72 + 2.15 * math.sin(q + .30)), (T + s * 1.5 * math.cos(q + .30), -1.72 + 1.5 * math.sin(q + .30))]), .22, .27, 'stone', .015, tone(STONE)) for s in (-1, 1) for q in (.10, .46, .82)]
        for a, b in ((a0, i0), (i1, a1)):
            ashlar(t, .5, a, b, G - .6, z0, .62, STONE); bar(t, .5, 1.5, a - .02, b + .02, G - .6, G + 1.18, tint=mul(STONE, .96), b=.02); bar(t, .5, 1.56, a - .08, b + .08, G + 1.18, G + 1.42, tint=STONE, b=.03)
            for y in (a + .78, b - .56): column(t, y, .92, G + 1.42, G + 1.86, 1.96, z0, .41) if FAR else column_only(t, y, .92, G + 1.42, G + 1.86, 1.96, z0, .41)
            bar(t, 0, 1.38, a - .02, b, z0, z1, tint=STONE); ledge(t, a - .02, b, 1.38, [(0, z0 + .28), (.05, z0 + .30), (.08, z0 + .42), (.0, z0 + .44)]) if not FAR else 0
            ledge(t, a - .02, b, 1.38, [(0, z1 - .10), (.08, z1 - .04), (.12, z1 + .16), (.30, z1 + .24), (.36, z1 + .34), (.62, z1 + .44), (.66, z2 - .10), (.72, z2)] if not FAR else [(0, z1), (.7, z2 - .2), (.72, z2)])
            if FAR: continue
            c = (a + b) / 2; tube(t, [(1.40, c + .85 * s, z0 + .98 - .28 * (1 - s * s)) for s in np.linspace(-1, 1, 9)], [.05, .08, .10, .12, .13, .12, .10, .08, .05], 'stone', 6, tint=mul(STONE, .92)); [ball(t, (1.44, c + s * .85, z0 + .98), (.08, .11, .13), 'stone', 7, 5, STONE) for s in (-1, 1)]
        for s in (-1, 1):      # the two halves of the broken gable, rolled in at the top
            C_ = lambda r, k0, k1, n_: [(T + s * (1.25 + r * math.cos(w)), z2 - 1.75 + r * math.sin(w)) for w in np.linspace(k0, k1, n_ + 1)]; q = C_(4.15, .435, .98, L(9, 3)); e = C_(3.62, .98, .50, L(7, 2)); slab(t, ccw(q + e), [], .15, 1.55, 'stone', STONE); y, z = q[-1]; y, z = y + s * .12, z - .33
            if not FAR: slab(t, ccw(C_(4.25, .425, .97, 9) + C_(4.05, .97, .425, 9)), [], .1, 1.72, 'stone', STONE); tube(t, [(.10, y, z), (1.66, y, z)], .36, 'stone', 14, True, STONE); tube(t, [(1.66, y, z), (1.75, y, z)], .15, 'stone', 10, True, STONE); slab(t, ccw(C_(3.64, .47, .93, 7) + [(T + s * 4.0, z2)]), [], .3, .7, 'stone', mul(STONE, .9))
        v = lambda s, o_: [(T + s * (1.75 + 1.1 * (1 - k) ** 2 + o_), z2 + 2.45 * k) for k in np.linspace(0, 1, L(8, 2))]; slab(t, ccw(v(1, 0) + v(-1, 0)[::-1]), [], .05, .45, 'stone', STONE)      # attic behind the group, which stands free before it
        top = lambda dz, w: [(T + w * k, z2 + 2.45 + dz + .32 * k * k) for k in np.linspace(1, -1, L(10, 3))]
        for d0, d1, w, o_ in ((-.1, .22, 2.05, .55), (.20, .50, 2.35, .65), (.48, .72, 2.55, .75)) if not FAR else ((-.1, .7, 2.4, .7),): slab(t, ccw(top(d1, w) + top(d0, w)[::-1]), [], -.1, o_, 'stone', STONE)
        w = lambda s, o_: [(T + s * (1.75 + 1.1 * (1 - k) ** 2 + o_), z2 + 2.45 * k) for k in np.linspace(0, .63, 7)]; FAR or [(tube(t, [(.05, T + s * 2.05, z2 + 1.55), (1.1, T + s * 2.05, z2 + 1.55)], .30, 'stone', 12, True, STONE), slab(t, ccw(w(s, .42) + w(s, -.05)[::-1]), [], .1, 1.0, 'stone', STONE)) for s in (-1, 1)]      # scrolls beside it
        gz = -2.32
        if FAR: pane(t, ARCH(), [], .24, 'paint', mul(GREEN, .8)); return
        q = [p for p in ARCH() if p[1] > gz]; q = [(T + 1.5, gz)] + q + [(T - 1.5, gz)]; pane(t, q, [], -.45, 'paint', GREEN); pane(t, q, [], -.55, 'paint', GREEN, True); bar(t, -.55, -.38, T - 1.5, T + 1.5, gz - .1, gz + .62, 'paint', mul(GREEN, 1.3), True)      # head of the gate, its leaves stand open inside
        [bar(t, -2.0, -.55, *sorted((T + s * 1.42, T + s * 1.5)), G - .1, gz - .1, 'paint', GREEN, True) for s in (-1, 1)]
        if not FAR: border(t, q, -.45, .12, .05, mul(GREEN, 1.3)); K.prism(t, [(T - 1.2, gz + .12), (T + 1.2, gz + .12), (T + 1.32, gz + .29), (T + 1.2, gz + .46), (T - 1.2, gz + .46), (T - 1.32, gz + .29)], -.38, -.35, 'metal', 0, (.40, .31, .12)); lace(t, T, .72, -1.55, -.83, -.40, EMBLEM)
    on(m, B, C, f)
def column_only(t, y, o, zf, z0, z1, zc, r):      # the pedestal is shared by a pair
    q = Mesh(); column(q, y, o, zf, z0, z1, zc, r); keep = [i for i, f in enumerate(q.f) if max(q.v[a][2] for a in f) > zf + .001]; q.uv = {j: q.uv[i] for j, i in enumerate(keep) if i in q.uv}; q.f, q.m, q.s = ([x[i] for i in keep] for x in (q.f, q.m, q.s)); t.join(q)
def sign_east(m): on(m, B, C, lambda t, n: lettering(t, 'MUSEU  MILITAR', T, -2.10, 2.15, -.345, tint=(.02, .03, .025)))
def arms(m):
    """Coat of arms over the gate, by the statues session, and a small one in the west gable. Before the attic their group: a woman with sword and flag."""
    def far_(t, n): loft(t, 1.3, T, [(1.5, -1.1), (.8, .6), (.42, 2.3), (.2, 3.4)], 5.16, 4, 1., 'stone', STONE); t.add([(1.2, T + .3, 8.4), (1.2, T + 1.9, 6.2), (1.2, T - .1, 11.1), (1.2, T - .8, 8.9)], [[0, 1, 2], [0, 2, 3]], 'stone', tint=STONE)
    FAR and on(m, B, C, far_); FAR or on(m, B, C, lambda t, n: figure(t, 'patria', 1.23, T, 5.16)); FAR or on(m, B, C, lambda t, n: figure(t, 'crest_museum', .215, T, 2.3)); FAR or on(m, D, A, lambda t, n: figure(t, 'crest_museum', 3.51, TW, 3.62, .5, .085))

# ---- west: block with a big bent gable and trophies
def west_block(m):
    O, a, b, top = 3.3, 18.85, 30.45, 5.05; o2 = O + .55; gate = bow(TW, 2.05, G - .3, -3.4, L(14, 4)); mid = rect(TW, 1.38, -1.75, 1.05); sides = [TW - 3.95, TW + 3.95]
    def f(t, n):
        sq = [rect(c, 1.2, -1.95, .52) for c in sides]; lo = [rect(c, 1.2, -5.35, -3.45) for c in sides]
        for p, q in (((0, a), (O, a)), ((O, b), (0, b))): on(t, p, q, lambda s, k: (pane(s, [(0, G - .6), (k, G - .6), (k, top), (0, top)], [], 0, 'stone', STONE), joints(s, 0, 0, k, np.arange(G + .5, C0, .5), (), STONE, .02)))
        pane(t, [(a, G - .6), (b, G - .6), (b, top), (a, top)], [] if FAR else [*sq, *lo, rect(TW, 3.2, G - .55, 2.0)], O, 'stone', STONE); joints(t, O, a, b, np.arange(G + .5, C0, .5), [(a + 1.15, b - 1.15, -9, 9)], STONE, .025)
        for c, q, l in zip(sides, sq, lo):
            frame_from(t, q, rect(c, 1.62, -2.2, .85), O); frame_from(t, l, rect(c, 1.7, -5.65, -3.15), O)
            if FAR: [pane(t, k, [], O + .05, 'glass') for k in (q, l)]; continue
            border(t, q, O - .22, .06, .12, GREEN); shut(t, c, 1.10, -1.92, .46, O - .22, SASH, -.12, (.33, .66), k=1.1); glass(t, l, O - .3, k=.6); lace(t, c, 1.2, -5.35, -3.45, O - .02, GRILLE); bar(t, O, O + .16, c - 1.0, c + 1.0, -2.32, -2.14, tint=STONE, b=.03); bar(t, O, O + .05, c - .85, c + .85, -2.85, -2.32, tint=mul(STONE, .96), b=.02); bar(t, O, O + .16, c - .98, c + .98, -3.05, -2.88, tint=STONE, b=.03)
            hoodarc(t, c, 2.1, 1.12, .42, O, .30); ball(t, (O + .02, c, .98), (.12, .28, .22), 'stone', 9, 6, mul(STONE, .92)); [tube(t, [(O + .05, c + s * .25, .98), (O + .08, c + s * .5, .92), (O + .03, c + s * .68, 1.1)], [.07, .05, .02], 'stone', 5, tint=STONE) for s in (-1, 1)]
        l, r = TW - 1.6, TW + 1.6; pane(t, [(l, G - .55), (r, G - .55), (r, 2.0), (l, 2.0)], [] if FAR else [mid, gate], o2 - .35, 'stone', STONE)      # middle bay
        if FAR: pane(t, mid, [], o2 - .3, 'glass'); pane(t, gate, [], o2 - .3, 'paint', (.03, .035, .035))
        else:
            hole(t, gate, o2 - .35, O - 6., tint=mul(STONE, .45)); pane(t, gate, [], O - 6., 'paint', (.02, .022, .022)); ring(t, gate, bow(TW, 2.6, G - .3, -3.4, 14), o2 - .35, o2 - .24); hole(t, mid, o2 - .35, o2 - .6); border(t, mid, o2 - .6, .06, .12, GREEN); shut(t, TW, 1.28, -1.72, 1.0, o2 - .6, SASH, .22, (.33, .66), k=1.1); ring(t, mid, rect(TW, 1.85, -2.0, 1.3), o2 - .37, o2 - .28); bar(t, o2 - .35, o2 - .12, TW - 1.45, TW + 1.45, -2.12, -1.92, tint=STONE, b=.03); [bar(t, O - .1, o2 - .35, y - .02, y + .02, G - .55, 2.0, tint=STONE) for y in (l, r)]
            pane(t, [(TW - 1.12, 2.0), (TW, 2.72), (TW + 1.12, 2.0)][::-1], [], o2 - .2, 'stone', mul(STONE, .95)); [tube(t, [(o2 - .2, TW + s * 1.35, 1.95), (o2 - .02, TW + s * .95, 2.05), (o2 - .02, TW, 2.72)], [.05, .09, .09], 'stone', 6, tint=STONE) for s in (-1, 1)]
        for s in (-1, 1):      # pilasters, columns, broken entablature
            c = TW + s * 2.25; ashlar(t, o2 - .1, c - .85, c + .85, G - .6, 1.2, .5, STONE, O); column(t, c + s * .02, o2 + .28, G + .75, G + 1.15, .12, 1.12, .40); bar(t, O, o2 + .70, c - .55, c + .55, 1.12, C0 + .1, tint=STONE); bar(t, O, o2 + .1, c - .85, c + .85, 1.12, C0 + .1, tint=STONE)
            ledge(t, c - .7, c + .7, o2 + .62, [(0, C0 + .06), (.08, C0 + .10), (.10, C0 + .28), (.30, C0 + .40), (.34, C0 + .52), (.50, C1 + .04), (.0, C1 + .10)] if not FAR else [(0, C0), (.45, C1), (0, C1 + .1)])
        for q in ([(0, a), (O, a), (O, TW - 1.6)], [(O, TW + 1.6), (O, b), (0, b)]): moulding(t, q, [(0, C0 - .05), (.10, C0), (.12, C0 + .22), (.30, C0 + .34), (.34, C0 + .50), (.52, C1 - .06), (.54, C1 + .04), (0, C1 + .10)] if not FAR else [(0, C0), (.5, C1), (0, C1 + .1)]); FAR or moulding(t, q, [(0, 1.05), (.07, 1.08), (.09, 1.2), (0, 1.24)])
        for r0, r1, o_ in ((0, .24, O + 1.05), (.22, .42, O + .88), (.40, .56, O + .74)) if not FAR else ((0, .5, O + .9),): slab(t, ccw(segment(TW, 7.2 - 2 * r0, C1 + .08, C1 + .10, 2.02 - r0, L(22, 6))[1:-1] + segment(TW, 7.2 - 2 * r1, C1 + .08, C1 + .10, 2.02 - r1, L(22, 6))[1:-1][::-1]), [], O - .05, o_, 'stone', STONE, back=False)
        pane(t, ccw(segment(TW, 6.5, C1, C1 + .08, 1.6, L(16, 4))), [], O + .22, 'stone', mul(STONE, .97)); q = [(0, a), (O, a), (O, b), (0, b)]; moulding(t, q, [(-.5, top - .22), (0, top - .22), (.10, top - .14), (.24, top - .06), (.26, top + .04), (-.5, top + .10)] if not FAR else [(0, top - .2), (.24, top), (-.5, top + .1)])
        if not FAR: [bar(t, O, O + .07, c - .55, c + .55, C1 + .1, top - .22, tint=STONE, b=.02) for c in (a + .6, b - .6)]; [ring(t, rect(c, 1.5, 3.3, 4.5), rect(c, 1.7, 3.2, 4.6), O, O + .05) for c in (a + 2.1, b - 2.1)]; bar(t, O, O + .5, TW - 2.4, TW + 2.4, top - .05, top + .16, tint=STONE, back=True, b=.03)
        e = [(O - .4, a + .1, top), (O - .4, b - .1, top), (-9., b - .1, top), (-9., a + .1, top), (-1.2, TW - 1.3, 8.75), (-1.2, TW + 1.3, 8.75), (-6., TW + 1.3, 8.75), (-6., TW - 1.3, 8.75)]; i = len(t.f); t.add(e, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], 'matt', tint=TILE); tiled(t, i); [bar(t, -9., 0, y - .02, y + .02, 3., top, 'plain', PLASTER, True) for y in (a, b)]; bar(t, -9.02, -9., a, b, 3., top, 'plain', PLASTER, True)
        FAR or [tube(t, [e[p], e[p + 4]], .09, 'matt', 5, tint=TILE) for p in range(4)]
    on(m, D, A, f)
def sign_west(m): on(m, D, A, lambda t, n: FAR or (bar(t, 2.9, 2.95, TW - 1.0, TW + 1.0, -3.62, -3.24, 'paint', (.62, .62, .58), True), lettering(t, 'MUSEU  MILITAR', TW, -3.53, 1.7, 2.96, tint=(.03, .03, .03))))
def frame_from(t, q, u, o):
    if FAR: pane(t, u, [], o + .03, 'stone', mul(STONE, 1.05)); return
    slab(t, u, [q], o - .02, o + .08, 'stone', STONE, back=False); hole(t, q, o + .08, o - .3)
def hoodarc(t, c, w, z, rise, o, out_): a, b = segment(c, w, z, z, rise, 10)[1:-1], segment(c, w - .24, z, z - .1, rise - .02, 10)[1:-1]; slab(t, ccw(a + b[::-1]), [], o, o + out_, 'stone', STONE, back=False)
def trophies(m):
    """Flags round a cuirass, cannon barrels, stone balls on posts (photo 230), until the statues session has better ones."""
    def f(t, n):
        z, o = 5.18, 3.05; s = mul(STONE, .97)
        def flag(c, z0, ang, h, w): e, u = math.sin(ang), math.cos(ang); q = lambda a, b, d: (o + d, c + e * a + u * b, z0 + u * a - e * b); t.add([q(0, 0, 0), q(h * .35, -w, .02), q(h * .75, -w * .8, .08), q(h, 0, .02), q(h * .75, w * .8, -.04), q(h * .35, w, .05), q(h * .5, 0, .16), q(h * .5, 0, -.14)], [[0, 6, 1], [1, 6, 2], [2, 6, 3], [3, 6, 4], [4, 6, 5], [5, 6, 0], [1, 7, 0], [2, 7, 1], [3, 7, 2], [4, 7, 3], [5, 7, 4], [0, 7, 5]], 'stone', False, tone(s, .08)); tube(t, [q(h * .9, 0, 0), q(h * 1.14, 0, 0)], [.03, .0], 'stone', 4, tint=s)
        big = [(k * .27, 1.95 - .42 * abs(k) / 3) for k in range(-4, 5)] if not FAR else [(0, 2.)]
        for a, h in big: flag(TW + a * .9, z + .45, a, h, .27)
        if FAR: [flag(c, z + .1, 0, 1.4, .7) for c in (TW - 3.9, TW + 3.9)]; bar(t, o - .4, o + .3, TW - 1.7, TW + 1.7, z, z + .55, tint=s, back=True); return
        lathe(t, [(.26, 0), (.36, .25), (.30, .5), (.42, .85), (.44, 1.1), (.20, 1.3), (.12, 1.36)], (o + .28, TW, z + .35), 'stone', 14, s); ball(t, (o + .28, TW, z + 1.88), (.21, .19, .24), 'stone', 10, 8, s); tube(t, [(o + .1, TW, z + 1.95), (o + .28, TW, z + 2.24), (o + .5, TW, z + 2.05)], [.05, .11, .03], 'stone', 6, tint=s); [bar(t, o + .2, o + .5, TW + k * .11 - .045, TW + k * .11 + .045, z, z + .42, tint=s, b=.02) for k in range(-3, 4)]
        bar(t, o - .4, o + .25, TW - 1.75, TW + 1.75, z - .05, z + .22, tint=STONE, back=True, b=.03); [tube(t, [(o + .3, TW + k * .55, z + .42), (o + .35, TW + k * 1.85, z + .34)], [.17, .13], 'stone', 10, True, s) for k in (-1, 1)]; [ball(t, (o + .3, TW + k * 1.0, z + .85), (.12, .36, .40), 'stone', 12, 7, s) for k in (-1, 1)]
        for k in (-1, 1):
            c = TW + k * 3.95; bar(t, o - .3, o + .3, c - 1.0, c + 1.0, z - .06, z + .16, tint=STONE, back=True, b=.03); [flag(c + a * .7, z + .2, a * .95, 1.15 - .12 * abs(a) * 2, .19) for a in np.linspace(-.85, .85, 7)]; tube(t, [(o + .3, c - .95, z + .30), (o + .3, c + .95, z + .36)], [.16, .11], 'stone', 10, True, s); tube(t, [(o + .34, c + k * .1, z + .42), (o + .44, c + k * .1, z + .42)], .34, 'stone', 14, True, s); tube(t, [(o + .44, c + k * .1, z + .42), (o + .50, c + k * .1, z + .42)], .10, 'stone', 8, True, s)
            urn(t, TW + k * 2.45, o + .15, z - .05, 1.15, s, True); ball(t, (o + .15, TW + k * 2.45, z + .55), .30, 'stone', 12, 8, s); c = TW + k * 5.45; lathe(t, [(.34, -.05), (.38, .12), (.24, .24), (.40, .48), (.44, .74), (.30, 1.02), (.10, 1.16), (.14, 1.26), (.0, 1.36)], (o + .1, c, z), 'stone', 10, s)
        tube(t, [(-1.5, TW, 8.6), (-1.5, TW, 12.8)], [.05, .025], 'paint', 6, tint=(.45, .46, .46))
    on(m, D, A, f)

# ---- the high yellow wings, yards, roofs
RING = [at(*p) for p in next(h for h in json.loads((HERE.parent / 'santa_apolonia/data/city.json').read_text())['houses'] if h['id'] == '3600903001001')['ring']][:-1]
i_ = next(i for i, p in enumerate(RING) if math.dist(p, C) < .1); NORTH = [C, *RING[i_ - 1:0:-1]] if i_ > 0 else []
EAVE, HIGH_E, HIGH_N = 15.2, at(1231.04, -422.35), at(1186.8, -420.48); BACK = [at(1158, -484.2), at(1172.3, -486.6), at(1177.5, -481.5), at(1168.4, -477.9), at(1205.3, -457.6), at(1239.6, -438.2)]; TRI = [at(1185.8, -436.9), at(1195.8, -456.3), at(1165.4, -471.1)]      # yard of the wings
YARD = [at(1237.6, -448.8), at(1255.4, -481.4), at(1231.6, -497.4), at(1211.2, -464.6)]; MIDS = [at(1177.5, -481.5), at(1211.2, -464.6), at(1237.6, -448.8), at(1239.6, -444.)]
def outer_high():
    """Outline of the high wings, building on the left: from the station side round the north to the terrace."""
    r = RING; near = lambda p: min(range(len(r)), key=lambda i: math.dist(r[i], p)); a, b = near(C), near(at(1143.9, -483.97)); s = 1 if (r[(near(HIGH_E) - 1) % len(r)] == r[a]) else -1; out = []; i = a
    while True:
        out.append(r[i])
        if i == b: return out
        i = (i + s) % len(r)
def plain_window(t, c, z0, z1, w=1.05, arch=False, bars_=False):
    q = segment(c, w, z0, z1 - .18, .18, L(5, 2)) if arch else rect(c, w, z0, z1); u = segment(c, w + .36, z0 - .18, z1 - .02, .2, L(5, 2)) if arch else rect(c, w + .36, z0 - .18, z1 + .18)
    if FAR: pane(t, q, [], .03, 'glass'); return
    slab(t, u, [q], -.02, .04, 'stone', mul(STONE, 1.08), back=False); hole(t, q, .04, -.16, tint=STONE); glass(t, q, -.16, k=.9)
    lace(t, c, w, z0, z1, -.03 if bars_ else -.13, GRILLE if bars_ else PANES)
ROWS = [(11.6, 13.3, 0, 0), (8.2, 10.0, 0, 0), (4.0, 6.6, 1, 1), (.4, 2.4, 0, 1), (-3.0, -1.0, 0, 1)]
def yellow(a, b, foot, top=EAVE, step=3.7, seed=1, rows=ROWS, quoin=True, given=None):
    """Yellow wall from a to b, building on the left; foot: ground (t) -> z; windows only where a row clears it by 1.1 m, or as given: (t, (z0, z1, arch, bars)). quoin: white strips at both ends, or a list of them."""
    def f(t, n):
        k = max(0, int((n - 1.2) / (step if not FAR else step * 1.35))); cs = [n / 2 + (i - (k - 1) / 2) * step for i in range(k)]; lo = min(foot(0), foot(n)); wins = [(c, r) for c in cs for r in (rows[:2] if FAR else rows) if r[0] > foot(c) + 1.1 and r[1] < top - .8] if given is None else [w for w in given if not FAR or w[1][0] > 8]
        hs = [] if FAR else [segment(c, 1.05, z0, z1 - .18, .18, 5) if ar else rect(c, 1.05, z0, z1) for c, (z0, z1, ar, _) in wins]; plaster(t, [(0, foot(0) - 1.2), (n, foot(n) - 1.2), (n, top), (0, top)], hs, seed, YELLOW, lo, (top,), 3.4); [plain_window(t, c, z0, z1, 1.05, ar, ba) for c, (z0, z1, ar, ba) in wins]
        if n > 2.5: q = [(.0, top - .45), (.10, top - .40), (.12, top - .2), (.34, top - .06), (.36, top + .04), (-.3, top + .1)] if not FAR else [(0, top - .4), (.35, top), (-.3, top + .1)]; moulding(t, [(0, 0), (0, n)], q); (quoin and n > 5 and not FAR) and [bar(t, 0, .05, *y, min(foot(0), foot(n)) - 1.2, top - .45, tint=mul(STONE, 1.05)) for y in (((0, .7), (n - .7, n)) if quoin is True else quoin)]
    return a, b, f
def foot_at(a, b, off=1.6):
    a, b = np.array(a), np.array(b); n = np.hypot(*(b - a)); d = (b - a) / n; g = [low_ground(*(a + d * q + np.array([d[1], -d[0]]) * off + ORG)) for q in np.linspace(.2, n - .2, 9)]; c = np.polyfit(np.linspace(0, n, 9), g, 1); h = np.polyval(c, np.linspace(0, n, 9)); drop = float((h - g).max()); return lambda t: float(np.polyval(c, t)) - max(0, drop)
def high_walls(m):
    r = outer_high(); [on(m, *yellow(a, b, foot_at(a, b), seed=i)) for i, (a, b) in enumerate(zip(r, r[1:])) if math.dist(a, b) > .3]
    p = [at(1143.9, -483.97), *BACK, r[0]]; feet = [1.9, 4.6, 3., 3., 9., 9., 3.]; top_, mid_, low_ = (11.65, 12.8, 0, 0), (8.5, 9.95, 0, 0), (5.1, 6.6, 0, 0)      # west side: windows read in photo 63
    own = {0: [(c, w) for c in (5.7, 8.85, 12.) for w in (top_, mid_, low_)], 1: [(c, w) for c in (1.1, 4.1, 7.2, 10.3) for w in (top_, mid_, low_) if c < 7 or w != top_] + [(c, top_) for c in (6.6, 8.1, 9.6, 11.1)], 2: [(4.4, top_), (4.4, mid_), (2.6, low_)]}; strips = {0: [(0, .7)], 1: [(13.2, 14.5)], 2: [(6.55, 7.25)]}
    [on(m, *yellow(a, b, lambda t, z=z: z, seed=40 + i, quoin=strips.get(i, False), given=own.get(i))) for i, (a, b, z) in enumerate(zip(p, p[1:], feet))]
    [on(m, *yellow(a, b, lambda t: 8., seed=60, quoin=False)) for a, b in zip(TRI, TRI[1:] + TRI[:1])]; plate(m, TRI, 8., 'plain', GREY)
def middle(m):
    """Lower yellow wing between the yards: its row of small windows and its long roof show over the porch (photo 64)."""
    for (a, b), z in zip(zip(MIDS, MIDS[1:]), (-.6, 3., 3.)): on(m, *yellow(a, b, lambda t, z=z: z, 9.35, 2.9, 50, [(7.2, 8.3, 0, 0), (4.4, 5.6, 0, 0)], False))
    p = [*MIDS, BACK[5], BACK[4], BACK[3]]; i = len(m.f); plate(m, p, [9.4] * 4 + [10.9] * 3, 'matt', TILE); tiled(m, i)
    def end(t, n):      # its end towards the station square, under the slope
        w = [rect(n * k, 1.05, 6.2, 7.6) for k in (.3, .7)]; plaster(t, [(0, 2.9), (n, 2.9), (n, 10.9), (0, 9.4)], [] if FAR else w, 57, YELLOW, 3., (9.4,), 3.4); [plain_window(t, n * k, 6.2, 7.6) for k in (.3, .7)]
    on(m, MIDS[3], BACK[5], end)
def beyond(q, cuts):
    """How far a point lies inside the nearest of the lines (a, b), building on their left, eaves .35 m out."""
    return min([((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])) / math.dist(a, b) + .35 for a, b in cuts], default=1.)
def gable_roof(m, a, b, w, z0, z1, hip=True, cuts=(), inner=()):
    """Roof with its ridge from a to b; cuts: lines that trim it to the walls; inner: those of them that lie under another roof."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.hypot(*(b - a)); e = np.array([d[1], -d[0]]) * w / 2; k = d * (w / 2 if hip else 0); v = [(*(a + e), z0), (*(b + e), z0), (*(b - e), z0), (*(a - e), z0), (*(a + k), z1), (*(b - k), z1)]
    for f in ([0, 1, 5, 4], [2, 3, 4, 5], [1, 2, 5], [3, 0, 4]):
        p = [np.array(v[i]) for i in f]
        for c in cuts:
            h = [beyond(q, [c]) for q in p]; o = []
            for i, q in enumerate(p):
                if h[i - 1] * h[i] < 0: o.append(p[i - 1] + (q - p[i - 1]) * h[i - 1] / (h[i - 1] - h[i]))
                if h[i] >= 0: o.append(q)
            p = o
            if len(p) < 3: break
        if len(p) < 3: continue
        m.add([tuple(q) for q in p], [[0, i, i + 1] for i in range(1, len(p) - 1)], 'matt', tint=TILE); tiled(m, len(m.f) - len(p) + 2)
        for q, u in zip(p, p[1:] + p[:1]):      # where a cut goes through the slope: closed down to the cornice
            if cuts and not FAR and max(q[2], u[2]) > z0 + .05 and math.dist(q, u) > .05 and any(abs(beyond(q, [c])) + abs(beyond(u, [c])) < .01 for c in cuts if c not in inner): m.add([(q[0], q[1], z0 - .1), (u[0], u[1], z0 - .1), tuple(u), tuple(q)], [[0, 1, 2, 3]], 'plain', tint=YELLOW)
    if not FAR and not cuts: tube(m, [v[4], v[5]], .10, 'matt', 6, tint=TILE)      # ridge
def roofs(m):
    z = EAVE + .06; r = outer_high(); edge = lambda x, y: next((a, b) for a, b in zip(r, r[1:]) if math.dist(a, at(x, y)) < .3); tip = [edge(1196.8, -438.9), edge(1186.8, -420.5)]; west_, head = edge(1153.4, -469.2), [(at(1143.9, -483.97), BACK[0]), (BACK[0], BACK[1]), (BACK[1], BACK[2]), (BACK[2], BACK[3])]; back = (BACK[3], BACK[4]); ridge = (at(1147, -480.2), at(1175.5, -482.2))
    for a, b, w, h, cuts in (((1146.8, -488.8), (1189.3, -423.3), 11., 2.35, [*tip, ridge]), ((1183, -422.6), (1203, -459.5), 9.3, 2.35, [*tip, back]), ((1196.7, -452), (1236.6, -431.6), 15.2, 1.9, [edge(1240.12, -437.28)]), ((1163.3, -476.9), (1203.7, -454.7), 7.3, 2.3, []), ((1146, -480.2), (1176.5, -482.2), 9., 2.4, [*head, west_])): gable_roof(m, at(*a), at(*b), w, z, z + h, cuts=cuts, inner=[ridge, back])
    p = [*r, *BACK]; k = min(range(len(p)), key=lambda i: math.dist(p[i], TRI[2])); plate(m, [*p[:k + 1], TRI[2], TRI[0], TRI[1], TRI[2], *p[k:]], EAVE, 'matt', TILE)      # closes what the roofs leave open; the small yard is joined to the outline by a cut
    p = [spot_(A, B, .3, -.35), spot_(A, B, 90.1, -.35), spot_(B, C, 56, -.35), YARD[0], YARD[1], YARD[2], YARD[3], MIDS[0], W0, spot_(D, A, .3, -.35)]; plate(m, p, 3.0, 'matt', mul(TILE, .8)); plate(m, [spot_(B, C, 56, -.35), BACK[5], MIDS[3], YARD[0]], 3.0, 'matt', mul(TILE, .8))      # low roofs behind the parapet
    [gable_roof(m, spot_(*q, s0, -5.), spot_(*q, s1, -5.), 8.6, 3.05, 4.75) for q, s0, s1 in (((A, B), 1., 89.6), ((B, C), 1., 55.5), ((D, A), 1.5, 48.5))]; [gable_roof(m, spot_(A, B, c, -9.4), spot_(A, B, c, -34.), 9.2, 3.05, 4.6, False) for c in np.arange(14.5, 50, 9.4)]
def yard(m):
    """Big yard behind the east gate: pale walls, two rows of plain windows, a tiled dado opposite the gate."""
    q = YARD; g = lambda t: -6.95; plate(m, [q[0], q[3], q[2], q[1]], -6.9, 'stone', (.40, .385, .35)); gate = spot_(B, C, T, -9.3)
    for i in range(4):
        a, b = q[i], q[(i + 1) % 4]      # clockwise: the building stands on the left, outside the yard
        def f(t, n, i=i):
            c0 = float((np.array(gate) - np.array(a)) @ ((np.array(b) - np.array(a)) / n)); k = int((n - 2) / 3.4); cs = [n / 2 + (j - (k - 1) / 2) * 3.4 for j in range(k)]; cs = [c for c in cs if i != 0 or abs(c - c0) > 2.4]; rows = [(-5.7, -4.0), (-1.7, 0.2)]; cs = [] if FAR else cs; hs = [rect(c, 1., *r) for c in cs for r in rows] if not FAR else []
            pane(t, [(0, -7.2), (n, -7.2), (n, 3.4), (0, 3.4)], hs + ([bow(c0, 3., G - .3, -1.72, L(18, 4))] if i == 0 else []), 0, 'plain', (.80, .785, .73)); [plain_window(t, c, *r, 1.) for c in cs for r in rows]; FAR or bar(t, 0, .22, 0, n, 3.1, 3.4, tint=STONE)
            if i == 2 and not FAR: [face(t, .012, x0, x1, -6.9, -3.9, 'mosaic', ONE, [(j % 2 / 2, 0), (j % 2 / 2 + .5, 0), (j % 2 / 2 + .5, 1), (j % 2 / 2, 1)]) for j, (x0, x1) in enumerate(zip([0, *[c + .68 for c in cs]], [*[c - .68 for c in cs], n]))]      # one whole picture between two windows
        on(m, a, b, f)
def low_house(m):
    """Low yellow house before the high wing (photo 63; laser: flat roof at 1.85, tiled upper part 4.2 m deep at the high wall). Not seen in any photo: its west side, its ground floor left of t 24 and its windows left of t 12; those go on in the same rhythm."""
    a, b, c = at(1135.27, -497.29), D, at(1143.9, -483.97); e0, e1, f0 = at(1147., -488.1), at(1169.49, -490.85), at(1147., -484.05); steps = [(0, 17.4, 2.88), (17.4, 20.1, 2.28), (20.1, 33.005, 1.95)]; ground = [6.45, 13., 19.5]; doors = [25.5, 29., 32.]
    plate(m, [a, b, W0, BACK[1], BACK[0], c], 1.85, 'plain', (.40, .37, .32))
    def edge(t, x0, x1, z): pane(t, [(x0, 1.8), (x1, 1.8), (x1, z), (x0, z)], [], -.28, 'plain', OCHRE, True); bar(t, -.30, .04, x0, x1, z - .07, z + .01, tint=STONE, back=True)
    def front(t, n):
        cs = [3.2, 6.45, 9.75, 13., 16.3, 19.5, 22.6, 25.5, 28.8, 32.]; row, low = (-1.32, 0.), (-5.0, -3.7); hs = [] if FAR else [rect(x, 1.05, *row) for x in cs] + [rect(x, 1.05, *low) for x in ground] + [rect(x, 1.25, G - .3, -3.7) for x in doors]
        plaster(t, [(0, G - .6), (n, G - .6), (n, 1.95), (20.1, 1.95), (20.1, 2.28), (17.4, 2.28), (17.4, 2.88), (0, 2.88)], hs, 71, OCHRE, G, (1.0,), 3.4)
        [plain_window(t, x, *row) for x in cs]
        if FAR: return
        [plain_window(t, x, *low, bars_=True) for x in ground]; [bar(t, -.12, .03, x - .525, x + .525, -.24, 0., 'plain', SASH) for x in cs]
        for x in doors: q = rect(x, 1.25, G - .3, -3.7); hole(t, q, 0, -.25, tint=STONE); pane(t, q, [], -.25, 'paint', GREEN)
        [edge(t, *q) for q in steps]; bar(t, 0, .06, 23.55, 24.3, G - .6, 1.88, tint=mul(STONE, 1.1)); bar(t, 0, .10, 24.3, n, .92, 1.08, tint=mul(STONE, .85)); [bar(t, 0, .04, *q, -2.48, -2.36, tint=mul(STONE, 1.1)) for q in ((0, 23.55), (24.3, n))]
    on(m, a, b, front); h = foot_at(c, a); on(m, c, a, lambda t, n: (plaster(t, [(0, min(h(0), .2) - .8), (n, G - .6), (n, 2.88), (0, 2.88)], [], 73, OCHRE, G, (2.88,), 3.4), FAR or edge(t, 0, n, 2.88)))
    def upper_(t, n): plaster(t, [(0, 1.7), (n, 1.7), (n, 3.2), (0, 3.2)], [], 75, OCHRE, 1.8, (3.2,), 3.4); FAR or ([pane(t, rect(x, .85, 2.2, 2.85), [], .02, 'glass') for x in (11.6, 14.1, 15.6, 18.2, 19.4)], bar(t, 0, 2.6, 4.7, 7.9, 1.8, 3.3, 'plain', mul(PLASTER, 1.1)))
    on(m, e0, e1, upper_); on(m, f0, e0, lambda t, n: pane(t, [(0, 1.7), (n, 1.7), (n, 3.2), (0, 4.6)], [], 0, 'plain', OCHRE))
    i = len(m.f); m.add([(e0[0] - .1, e0[1] - .38, 3.08), (e1[0] + .1, e1[1] - .38, 3.08), (*W0, 3.95), (*BACK[1], 4.6), (*BACK[0], 4.6), (f0[0] - .1, f0[1], 4.6)], [[0, 1, 3], [1, 2, 3], [0, 3, 4], [0, 4, 5]], 'matt', tint=TILE); tiled(m, i)
def terrace(m):
    """Flat roof between the porch wing and the middle wing."""
    p = [MIDS[0], at(1181, -492.8), at(1206.5, -475.5), at(1203.5, -468.6)]; plate(m, p, 3.05, 'plain', GREY)

PARTS = dict(low=[shaded(south, low_ledges), east, west, west_end], porch=[shaded(porch)], portal=[portal], arms=[arms], westblock=[west_block, trophies], high=[high_walls, middle], roofs=[roofs], yard=[yard, terrace, low_house]); FARPARTS = dict(all=[f for v in PARTS.values() for f in v])
def cam(p, q, mm): return (*at(*p[:2]), p[2]), (*at(*q[:2]), q[2]), mm
E_ = lambda t, o, z: (*[a + b for a, b in zip(spot_(B, C, t, o), ORG)], z); S_ = lambda t, o, z: (*[a + b for a, b in zip(spot_(A, B, t, o), ORG)], z); W_ = lambda t, o, z: (*[a + b for a, b in zip(spot_(D, A, t, o), ORG)], z)
CAMS = dict(front=cam(E_(T - 3, 24, -4.7), E_(T, 0, -.3), 32), south=cam(S_(20, 34, -4.9), S_(47, 0, -1.5), 24), under=cam(S_(27, 9, -4.9), S_(60, 1, -1.8), 24), westfront=cam(W_(TW - 5, 34, -4.6), W_(TW, 3, 0.), 30), corner=cam(S_(-14, 26, -4.8), S_(12, 0, -1.), 22), gate=cam(E_(T, 7, -4.8), E_(T, 0, -2.6), 20), north=cam((1265.4, -428.8, low_ground(1265.4, -428.8) + 1.7), (1245, -447, 0), 20), lowhouse=cam((1146, -531, -4.6), (1156, -494, 1.5), 24), group=cam(E_(T - 4, 13, -4.7), E_(T, .8, 6.3), 32), lane=cam((1129, -495, .5), (1160, -455, 6), 20), above=cam((1330, -590, 55), (1200, -470, 0), 30), porchclose=cam(S_(36, 7, -4.9), S_(43, 2.6, -.5), 28))
def solved(name, w, h):
    p, a = (json.loads((HERE / 'data/measures.json').read_text())['cameras'][name])[:3], json.loads((HERE / 'data/measures.json').read_text())['cameras'][name][3:]; return (*at(*p[:2]), p[2], PI - a[0], a[1], a[2], a[3] * 1000, w, h)
PHOTOS = {'photo64': solved('64', 1280, 960), 'photo234': solved('234', 1280, 960), 'photo63': solved('63', 1280, 1066)}
def scenery(mesh, plain):
    """Ground from the laser scan, 2 m squares, and grey blocks for the neighbours."""
    g = SCAN['g'][::4, ::4]; x = float(SCAN['x0']) + 2 * np.arange(g.shape[1]); y = float(SCAN['y0']) + 2 * np.arange(g.shape[0]); n = len(x); g = np.where(np.isnan(g), -6.6, g); ins = lambda px, py: any(point_in(px, py, r) for r in (YARD,)); v = [(a, b, float(g[j, i]) - (.4 if ins(*at(a, b)) else 0)) for j, b in enumerate(y) for i, a in enumerate(x)]
    mesh('ground', v, [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j in range(len(y) - 1) for i in range(n - 1)], (.19, .185, .175)); f = [(a, b, -6.75) for a, b in ((900, -900), (1700, -900), (1700, -300), (900, -300))]; mesh('far', f, [[0, 1, 2, 3]], (.10, .10, .10))
def point_in(x, y, r):
    c = False
    for (a, b), (d, e) in zip(r, r[1:] + r[:1]): c ^= (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a
    return c
s_ = inspect.getsource(houses.shots); i0, i1 = s_.index("    ground('road'"), s_.index('    w = bpy.data.worlds.new'); houses.scenery = scenery; exec(s_[:i0] + '    scenery(mesh, plain)\n' + s_[i1:], houses.__dict__)
def solid(o):
    """Search tree of an object without its iron pictures: the library's check forgets a whole object when a ray meets a grille first."""
    from mathutils.bvhtree import BVHTree
    k = {i for i, x in enumerate(o.material_slots) if 'lace' in x.material.name}; return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons if p.material_index not in k])
houses.solid = solid; s_ = inspect.getsource(houses.seen)
for a_, b_ in (('BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())', 'solid(o)'), (' and me[k].polygons[q[2]].material_index not in lace[k]', '')): assert s_.count(a_) == 1; s_ = s_.replace(a_, b_)
exec(s_, houses.__dict__)
s_ = inspect.getsource(houses.build)      # no second UV: it is for baked light, which a place in the walk does not have; the statues session's pieces keep their smooth faces, their hollows are in a picture
for a_, b_ in (("lm and not FAR and K.unwrap(ob); ", ''), ("; assert FAR or all('lightmap' in o.data.uv_layers for o in MADE if 'runs' not in o.name), 'no lightmap layer'", ''), ('me.set_sharp_from_angle(', "name.endswith('_arms') or me.set_sharp_from_angle(")): assert s_.count(a_) == 1, a_; s_ = s_.replace(a_, b_)
exec(s_, houses.__dict__)
if __name__ == '__main__':
    if '--draft' in ARG:
        b_ = houses.build
        def soft(*a, **k):
            try: b_(*a, **k)
            except AssertionError as e: print('CHECK FAILED', e)
        houses.build = soft
    eye = lambda q: (*at(*q[:2]), q[2]); run(__file__, PARTS, FARPARTS, dict(south=[sign_south], east=[sign_east], west=[sign_west]), CAMS, PHOTOS, [], eyes=[eye(q) for q in ((1330, -590, 55), (1232, -478, -5.3), (1129, -495, .5), (1265.4, -428.8, -4.8), S_(20, 34, -4.9), S_(60, 30, -4.9), E_(T, 26, -4.7), W_(TW, 30, -4.6))], look=(-75, 75, -6.3, 8), limit=(120000, 7e6))
