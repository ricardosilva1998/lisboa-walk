# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""For the hills, building sites and markets: stone steps, handrails, washing across the lane, tiled street names, water tap; barriers, warning plates, signs, cones; market stand.

    import sys; sys.path.insert(0, '<repo>/parts/props'); import hills_works
    me = hills_works.stone_steps(2.4, 8, level='near')      # rules, frames and levels as in details.py

GROUND pieces: origin on the ground, front towards +Y. WALL piece (tile_sign): wall at y = 0, stands out towards +Y. clothes_line hangs between walls at x = -span/2 and +span/2.
Sheet: hills_works_tex.py. Counts: NOTES.md, "Hills, roadworks, market". Built on details.py and never changing it."""
import functools, json, math, random
import bpy, numpy as np
from mathutils import Matrix, Vector
import cafe, details as d
from details import Bag, piece, finish, T, Rot, BLACK, DARK, STEEL, IRON, W3
J = json.loads((cafe.TEX / 'hills_works.json').read_text()); CELL, GLYPH = J['cells'], J['glyphs']
cafe.SPEC.update({'works': dict(col='props_works', rough=.45), 'works_stone': dict(col='props_works', rough=.78), 'azulejo': dict(col='props_works', rough=.16)})
RED, WHITE, ORANGE, RUBBER, ZINC, WOOD = (.42, .018, .012), (.78, .78, .76), (.75, .11, .012), (.030, .030, .031), (.42, .43, .44), (.36, .25, .14)

class Works(Bag):
    """details.Bag whose plain paint lies on this file's own sheet: a whole barrier or sign is one material. 'works_stone' takes the stone cell."""
    def add(s, v, n, uv, col, faces, mat):
        if mat in ('plain', 'works_stone'): u0, v0, u1, v1 = CELL['blank' if mat == 'plain' else 'stone']; w = 1 - np.abs(np.asarray(uv, float).reshape(-1, 2) * 1.1 % 2 - 1); uv = w * (u1 - u0, v1 - v0) + (u0, v0); mat = 'works' if mat == 'plain' else mat
        super().add(v, n, uv, col, faces, mat)
    def face(s, p, cell, col=(1, 1, 1), mat='works', out=None):
        """Flat polygon with its corners at the same corners of a cell; out: which way it looks when p runs the other way round"""
        p = np.asarray(p, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n = n / np.linalg.norm(n); u0, v0, u1, v1 = CELL[cell]; t = dict([(3, ((0, 0), (1, 0), (.5, 1)))]).get(len(p), ((0, 0), (1, 0), (1, 1), (0, 1))); s.add(p, [n if out is None else out] * len(p), [(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b) for a, b in t], col, [list(range(len(p)))], mat)
    def striped(s, width, z0, z1, y, x=0., piece=.8, back=True):
        """Red and white board along x, its face at y"""
        n = max(1, round(width / piece)); X = x + width / 2 - np.arange(n + 1) * width / n
        for a, b in zip(X, X[1:]): s.face([(a, y, z0), (b, y, z0), (b, y, z1), (a, y, z1)], 'stripes'); s.face([(b, y - .025, z0), (a, y - .025, z0), (a, y - .025, z1), (b, y - .025, z1)], 'stripes') if back else None
        x0, x1 = X[-1], X[0]; s.quad([(x1, y, z1), (x0, y, z1), (x0, y - .025, z1), (x1, y - .025, z1)], WHITE, CELL['blank'], 'works')
        for q in (x0, x1): s.add([(q, y, z0), (q, y - .025, z0), (q, y - .025, z1), (q, y, z1)], [(np.sign(q - x), 0, 0)] * 4, [(0, 0)] * 4, RED, [[0, 1, 2, 3]], 'plain')

# ---------------------------------------------------------------- the hills
def _rail(g, x, feet, level, colour, high=.92):
    """Iron tubes over the feet [(y, z)], a level bent-down nose at both ends"""
    near = level == 'near'; k = dict(near=7, mid=4, far=3)[level]; F = np.array(feet, float); c = np.array(colour); top = [(x, y, z + high) for y, z in F]
    a, b = np.array(top[0]), np.array(top[-1]); nose = lambda p, s: [p + (0, s * .30, -.13), p + (0, s * .31, -.05), p + (0, s * .24, 0)]; path = [*nose(a, 1), *top, *nose(b, -1)[::-1]] if near else top
    g.tube(cafe.bend(path, 14) if near else [path[0], path[-1]], .021, k, 'plain', c * 1.25, caps=near)
    if level != 'far': g.tube([top[0] - np.array((0, 0, high * .48)), top[-1] - np.array((0, 0, high * .48))], .013, 5 if near else 3, 'plain', c, caps=False)
    for y, z in F: g.tube([(x, y, z), (x, y, z + high)], .017, 6 if near else 3, 'plain', c, caps=False); g.lathe([(.045, 0), (.045, .010), (.024, .022)], (x, y, z), 'plain', c * .8, 7) if near else None
GREEN = (.018, .050, .030)
@piece
def handrail(run=4., rise=2., every=1.3, colour=GREEN, wear=.5, seed=0, level='near'):
    """Iron rail 0.92 high for stairs that are already there. Origin: foot of the lowest post; climbs `rise` over `run` metres towards -Y (rise 0: level)."""
    g = Works(); n = max(1, round(run / every)); _rail(g, 0, [(-run * i / n, rise * i / n) for i in range(n + 1)], level, colour); return finish(g, 'handrail', level, wear, seed, settle=False)

@piece
def stone_steps(width=2.4, count=8, rise=.16, tread=.32, rail='middle', colour=(.60, .57, .50), iron=GREEN, wear=.6, seed=0, level='near'):
    """Limestone steps, hollowed in the middle, joints between the blocks. Front edge of the lowest step at y = 0, climbs towards -Y. rail: 'left' (of someone going up), 'right', 'both', 'middle' or None. Closed at the sides and the back; walking height is the caller's work."""
    assert rail in ('left', 'right', 'both', 'middle', None), rail
    g = Works(); r = random.Random(seed + 3); near = level == 'near'; c = np.array(colour); H = width / 2; m = 'works_stone'; dip = .022 * wear if near else 0
    q = lambda p, n, col: g.add(p, n if np.ndim(n) == 2 else [n] * len(p), [(a[0] * .9 + k, (a[1] + a[2]) * .9) for a in np.asarray(p, float)], col, [list(range(len(p)))], m)
    for i in range(count):
        y, z, k = -i * tread, (i + 1) * rise, i * .37; X, C = [-H, H], [c]
        if near:      # blocks about 0.9 m long, a joint of 6 mm between them
            n = max(1, round(width / .9)); J_ = [-H + width * (j + r.uniform(-.22, .22)) / n for j in range(1, n)]; X, C, a = [], [], -H
            for e in [*J_, H]:
                t = c * r.uniform(.86, 1.06); S = np.linspace(a, e - (.006 if e < H else 0), 3); X += S.tolist(); C += [t, t] + ([c * .28] if e < H else []); a = e
        low = lambda x: dip * math.exp(-(x / (width * .24)) ** 2); b = .014 if near else 0; f, up, mid = (0, 1, 0), (0, 0, 1), (0, .7, .7)
        for x0, x1, t in zip(X, X[1:], C):
            l0, l1 = low(x0), low(x1); q([(x1, y, z - rise), (x0, y, z - rise), (x0, y, z - b - l0), (x1, y, z - b - l1)], f, t * .80)
            if near: q([(x1, y, z - b - l1), (x0, y, z - b - l0), (x0, y - b, z - l0), (x1, y - b, z - l1)], [f, f, up, up], t * 1.08)
            q([(x1, y - b, z - l1), (x0, y - b, z - l0), (x0, y - tread, z), (x1, y - tread, z)], up, t)
        for s in (-1, 1) if level != 'far' else (): q([(s * H, y, 0), (s * H, y - tread, 0), (s * H, y - tread, z), (s * H, y, z)], (s, 0, 0), c * .72)
    L, Z = count * tread, count * rise; q([(-H, -L, 0), (H, -L, 0), (H, -L, Z), (-H, -L, Z)], (0, -1, 0), c * .7)
    if level == 'far': [q([(s * H, 0, 0), (s * H, -L, 0), (s * H, -L, Z), (s * H, 0, rise)], (s, 0, 0), c * .72) for s in (-1, 1)]
    if rail and count > 1:
        n = max(1, round((count - 1) * tread / 1.3)); I = sorted({round(j * (count - 1) / n) for j in range(n + 1)}); feet = [(-(i + .5) * tread, (i + 1) * rise - dip * .9 * (rail == 'middle')) for i in I]
        for x in dict(left=(H - .12,), right=(-H + .12,), both=(H - .12, -H + .12), middle=(0,))[rail]: _rail(g, x, feet, level, iron)
    return finish(g, 'stone_steps', level, wear * .5, seed, settle=False)

def _bag(me):
    """A finished mesh back as arrays: points, normals, uv, colours, faces, materials (details builds one normal, uv and colour for each point)"""
    n = len(me.vertices); get = lambda a, k, w, m: (lambda v: (a.foreach_get(k, v), v.reshape(m, w))[1])(np.empty(m * w, np.float32)); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li); N, U = np.zeros((n, 3)), np.zeros((n, 2))
    N[li] = get(me.corner_normals, 'vector', 3, len(li)); U[li] = get(me.uv_layers['UVMap'].uv, 'vector', 2, len(li)); kinds = [m.name.split('.')[0].removeprefix('props_') for m in me.materials]
    return get(me.vertices, 'co', 3, n).astype(float), N, U, get(me.color_attributes['wear'].data, 'color', 4, n)[:, :3], [list(p.vertices) for p in me.polygons], [kinds[p.material_index] for p in me.polygons]
@piece
def clothes_line(span=4., sag=.16, rise=0., fill=.75, wear=0, seed=0, level='near'):
    """Double line on pulleys between two houses, washing on `fill` of its length (the clothes of details.laundry). Origin: halfway between the two hooks; walls at x = -span/2 and span/2, the hook at +x is `rise` higher. Hangs about sag + 0.9 m down: hooks at least 3.2 m above the lane."""
    g = Bag(); near, H, out = level == 'near', span / 2, .24; w = max(.6, min(span - .5, span * fill)); V, N, U, C, F, M = _bag(d.laundry(w, out=out, seed=seed, level=level)); at = random.Random(seed + 7).uniform(-1, 1) * (span - .4 - w) / 2 * .6
    lies = lambda f: (np.abs(V[f, 0]) > w / 2 - .02).all() or (V[f, 2].min() > -.0185 and V[f, 2].max() < .004); keep = [(f, m) for f, m in zip(F, M) if not lies(f)]; assert keep, 'details.laundry changed: no clothes left'      # its own rods and lines go
    drop = lambda x: -sag * (1 - (np.asarray(x) / H) ** 2) + rise * np.asarray(x) / span; used = np.unique(np.concatenate([f for f, _ in keep])); new = np.full(len(V), -1); new[used] = np.arange(len(used)); P = V[used] + [at, -out * .775, 0]; P[:, 2] += drop(P[:, 0]); k0 = g.k
    g.v.append(P); g.n.append(N[used]); g.uv.append(U[used]); g.c.append(C[used]); g.f += [[int(new[i]) + k0 for i in f] for f, _ in keep]; g.m += [m for _, m in keep]; g.k += len(P)
    for s in (-1, 1): X = np.linspace(-H + .08, H - .08, dict(near=13, mid=5, far=3)[level]); g.tube([(x, s * out * .225, float(drop(x))) for x in X], .0035 if near else .006, 3, 'plain', (.45, .45, .43), caps=False) if level != 'far' or s > 0 else None
    for s in (-1, 1) if level != 'far' else ():      # hook in the wall and the pulley
        z = float(drop(s * H)); g.tube([(s * H, 0, z), (s * (H - .08), 0, z)], .009, 5 if near else 3, 'plain', IRON)
        if near: b = Bag(); b.lathe([(.020, -.011), (out * .225, -.011), (out * .225 - .008, 0), (out * .225, .011), (.020, .011)], (0, 0, 0), 'plain', STEEL, 10); g.put(b, T((s * (H - .08), 0, z)))
    return finish(g, 'clothes_line', level, wear, seed, wall=True)

@piece
def tile_sign(text='BECO DO|CARNEIRO', letter=.050, tile=.14, wear=.4, seed=0, level='near'):
    """Street name on glazed tiles, blue letters and border on white; `|` starts a new line, letter: height of a capital. The panel is as many whole tiles as the text needs. Origin: its centre, on the wall."""
    rows = text.upper().split('|'); bad = {c for r in rows for c in r} - set(GLYPH) - {' '}; assert not bad, f'tile_sign: no letter {bad} on the sheet, add it in hills_works_tex.py'
    g = Works(); r = random.Random(f'{text} {seed}'); near, far = level == 'near', level == 'far'; em = letter / .69; adv = lambda c: .30 if c == ' ' else GLYPH[c][0] + .05; L = [sum(map(adv, q)) * em for q in rows]; band, rh = .040, em * 1.18
    nx, ny = math.ceil((max(L) + 2 * band + .03) / tile), math.ceil((rh * len(rows) + 2 * band) / tile); w, h, o = nx * tile, ny * tile, .012; base = np.array((.80, .80, .76)); tint = [[base * r.uniform(.90, 1.04) * (1, 1, r.uniform(.94, 1.02)) for _ in range(ny)] for _ in range(nx)]; x0, y0 = -w / 2, -h / 2
    u0, v0, u1, v1 = CELL['blank']; BL = [((u0 + u1) / 2, (v0 + v1) / 2)] * 4; mt = 'azulejo' if near else 'works'
    def cuts(a, b, start):      # pieces of a..b: (from, to, tile number, or None on a joint)
        if not near: return [(a, b, 0)]
        e = sorted({a, b, *(q for k in range(1, 99) for q in (start + k * tile - .0012, start + k * tile + .0012) if a < q < b)}); out = []
        for p, q in zip(e, e[1:]): t = ((p + q) / 2 - start) / tile; out.append((p, q, None if abs(t - round(t)) * tile < .0012 and 0 < round(t) else int(t)))
        return out
    def lay(a, b, a1, b1, uv=BL):      # uv: low left, low right, top right, top left
        for p, q, i in cuts(a, a1, x0):
            for s, t, j in cuts(b, b1, y0):
                P = [(p, s), (q, s), (q, t), (p, t)]; joint = i is None or j is None; A = np.array(uv); f = lambda x, y: (lambda m, n: (1 - n) * ((1 - m) * A[0] + m * A[1]) + n * ((1 - m) * A[3] + m * A[2]))((x - a) / (a1 - a), (y - b) / (b1 - b))
                g.add([W3(x, y, o) for x, y in P], [(0, 1, 0)] * 4, BL if joint else [f(*k) for k in P], (.34, .32, .28) if joint else tint[min(i, nx - 1)][min(j, ny - 1)], [[0, 1, 2, 3]], mt)
    box = lambda c: (lambda q: [(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])])(CELL[c]); turn = lambda uv, k: uv[k:] + uv[:k]
    n = 1 if far else nx * 2; m = 1 if far else ny * 2; X = np.linspace(x0 + band, -x0 - band, n + 1); Y = np.linspace(y0 + band, -y0 - band, m + 1)
    for a, b in zip(X, X[1:]): lay(a, -y0 - band, b, -y0, box('band')); lay(a, y0, b, y0 + band, turn(box('band'), 2))
    for a, b in zip(Y, Y[1:]): lay(-x0 - band, a, -x0, b, turn(box('band'), 1)); lay(x0, a, x0 + band, b, turn(box('band'), 3))
    for k, (a, b) in enumerate(((x0, -y0 - band), (-x0 - band, -y0 - band), (-x0 - band, y0), (x0, y0))): lay(a, b, a + band, b + band, turn(box('corner'), k))
    v = (rh * len(rows)) / 2; lay(x0 + band, v, -x0 - band, -y0 - band); lay(x0 + band, y0 + band, -x0 - band, -v)
    for row, l in zip(rows, L):
        u = -l / 2; lay(x0 + band, v - rh, u, v)
        for c in row:
            a = adv(c) * em
            if c == ' ': lay(u, v - rh, u + a, v)
            else: _, (p, q), (s, t) = GLYPH[c]; e = .025 * EMU; lay(u, v - rh, u + a, v, [(p - e, s), (q + e, s), (q + e, t), (p - e, t)])
            u += a
        lay(u, v - rh, -x0 - band, v); v -= rh
    if not far:
        for (a, b), (p, q) in ((((x0, y0), (x0, -y0))), ((x0, -y0), (-x0, -y0)), ((-x0, -y0), (-x0, y0)), ((-x0, y0), (x0, y0))): k = np.array([a + p, b + q]) / np.hypot(a + p, b + q); g.add([W3(a, b, 0), W3(p, q, 0), W3(p, q, o), W3(a, b, o)], [(-k[0], 0, k[1])] * 4, BL, (.50, .47, .41), [[0, 1, 2, 3]], mt)
    return finish(g, 'tile_sign', level, wear, seed, wall=True)
EMU = 60 / 1024      # one em of the letters as a share of the sheet's width

@piece
def water_tap(colour=GREEN, wear=.5, seed=0, level='near'):
    """Public tap: cast-iron post 1.12 m high with a push knob and spout, a stone foot with a grate under the spout. 0.42 wide, 0.62 deep, the post at the origin, spout towards +Y."""
    g = Bag(); near, far = level == 'near', level == 'far'; n = dict(near=14, mid=8, far=6)[level]; c = np.array(colour); st = np.array((.52, .50, .45))
    g.box((.42, .62, .07), T((0, .13, .035)), 'plain', st, .012 if near else 0)
    g.lathe([(.125, .07), (.125, .16), (.095, .20), (.088, .24), (.075, .78), (.098, .80), (.102, .96), (.085, .99), (.105, 1.0), (.100, 1.03), (.055, 1.08), (.018, 1.095), (.022, 1.115), (0, 1.13)] if near else [(.125, .07), (.12, .17), (.085, .22), (.075, .78), (.10, .80), (.10, 1.02), (.05, 1.08), (0, 1.12)] if not far else [(.125, .07), (.08, .22), (.10, 1.02), (0, 1.12)], (0, 0, 0), 'plain', c, n)
    if far: return finish(g, 'water_tap', level, wear, seed)
    if near: [g.tube([(.090 * math.cos(a), .090 * math.sin(a), .25), (.078 * math.cos(a), .078 * math.sin(a), .77)], .008, 3, 'plain', c * 1.15, caps=False) for a in np.arange(8) * math.tau / 8 + .39]
    brass = (.42, .29, .10); g.tube(cafe.bend([(0, .08, .87), (0, .16, .885), (0, .205, .865), (0, .215, .81)], 16) if near else [(0, .08, .88), (0, .20, .87), (0, .215, .81)], .015, 7 if near else 4, 'plain', brass)
    if near: k = Bag(); k.lathe([(.024, 0), (.024, .012), (.015, .014), (.015, .030), (0, .033)], (0, 0, 0), 'plain', (.50, .49, .46), 9); g.put(k, T((0, .098, .94)) @ Rot(-90, 'X'))
    y0, y1 = .19, .40; g.quad([(-.15, y0, .0715), (.15, y0, .0715), (.15, y1, .0715), (-.15, y1, .0715)], np.array(IRON) * 1.8, 'grate'); return finish(g, 'water_tap', level, wear, seed)

# ---------------------------------------------------------------- road works
@piece
def cone(height=.50, bands=2, lean=0, wear=.6, seed=0, level='near'):
    """Orange cone with white bands on a black foot; height 0.50 or 0.75. lean=78 with settle: knocked over."""
    g = Works(); near = level == 'near'; n = dict(near=14, mid=8, far=5)[level]; H, R = height, height * .19; f = height * .56; b = Works(); rad = lambda t: R + (.026 - R) * t; o = np.array(ORANGE)
    b.box((f, f, .035), T((0, 0, .0175)), 'plain', RUBBER, .008 if near else 0); E = [.06] + [q for i in range(bands) for q in ((.68 - .34 * i), (.84 - .34 * i))] + [1.]; E = sorted(E)
    for i, (p, q) in enumerate(zip(E, E[1:])): z = lambda t: .035 + (H - .035) * t; b.lathe([(rad(p), z(p)), (rad(q), z(q))], (0, 0, 0), 'plain', np.array(WHITE) * .92 if i % 2 else o, n)
    b.lathe([(rad(0) + .012, .035), (rad(.06), .035 + (H - .035) * .06)], (0, 0, 0), 'plain', o * .9, n) if near else None; b.lathe([(.026, H), (.014, H - .004), (0, H - .03)] if near else [(.026, H), (0, H)], (0, 0, 0), 'plain', o * .35, n)
    g.put(b, Rot(-lean, 'X')); return finish(g, 'cone', level, wear, seed)

@piece
def barrier(kind='boards', width=None, wear=.6, seed=0, level='near'):
    """Closes a hole or a lane, along x. 'boards': two red and white boards on steel legs (2.0 x 1.0), 'fence': steel crowd fence (2.3 x 1.1), 'block': red or white plastic block filled with water (1.2 x 0.8; seed picks the colour). Put them end to end."""
    g = Works(); near, far = level == 'near', level == 'far'; k = dict(near=7, mid=4, far=3)[level]; z = np.array(ZINC); w = width or dict(boards=2., fence=2.3, block=1.2)[kind]; H = w / 2
    if kind == 'boards':
        [g.striped(w, a, a + .20, .0125) for a in (.78, .42)]
        for s in (-1, 1):
            x = s * (H - .22); g.box((.035, .035, .96), T((x, -.032, .50)), 'plain', z, 0)
            if not far: g.box((.06, .62, .045), T((x, -.03, .0225)), 'plain', RUBBER, .006 if near else 0)
            if near: [g.box((.022, .010, .022), T((x, .016, a)), 'plain', DARK, 0) for a in (.52, .88)]
    elif kind == 'fence':
        c = .09; r = .019; ring = [(-H, 0, .20 + c), (-H, 0, 1.10 - c), (-H + c, 0, 1.10), (H - c, 0, 1.10), (H, 0, 1.10 - c), (H, 0, .20 + c), (H - c, 0, .20), (-H + c, 0, .20), (-H, 0, .20 + c)]; g.tube(ring, r, k, 'plain', z, caps=False); n = dict(near=round(w / .125), mid=round(w / .2), far=round(w / .45))[level]
        for x in np.linspace(-H, H, n + 1)[1:-1]: g.tube([(x, 0, .20), (x, 0, 1.10)], .008 if near else .011, 3, 'plain', z * .92, caps=False)
        for s in (-1, 1): g.box((.05, .56, .010), T((s * (H - .35), 0, .005)), 'plain', z * .8, 0); g.box((.05, .010, .20), T((s * (H - .35), 0, .105)), 'plain', z * .8, 0) if not far else None
        if near: [g.tube([(H + .004, 0, a), (H + .045, 0, a), (H + .045, 0, a + .05)], .007, 4, 'plain', z) for a in (.45, .85)]      # hooks for the next one
    else:
        c = np.array(((.50, .030, .018), (.70, .70, .68))[seed % 2]); Y = [(.20, 0), (.20, .12), (.115, .30), (.085, .72), (.065, .80)]; prof = Y + [(-a, b) for a, b in Y[::-1]] if not far else [Y[0], Y[1], Y[-1], (-Y[-1][0], .80), (-.20, .12), (-.20, 0)]; m = len(prof)
        for (a, b), (e, f) in zip(prof, prof[1:]): t = np.array((0, f - b, a - e)); g.add([(H, a, b), (-H, a, b), (-H, e, f), (H, e, f)], [t / np.linalg.norm(t)] * 4, [(0, 0), (w, 0), (w, .3), (0, .3)], c, [[0, 1, 2, 3]], 'plain')
        for s in (-1, 1): g.add([(s * H, a, b) for a, b in prof], [(s, 0, 0)] * m, [(a, b) for a, b in prof], c * .8, [list(range(m))], 'plain')
        if not far:      # hollows for the fork lift, filler cap
            for x in (-w * .24, w * .24):
                for s in (-1, 1): g.add([(x + a * .11, s * .2015, b) for a, b in ((-1, .004), (1, .004), (1, .085), (-1, .085))], [(0, s, 0)] * 4, [(0, 0)] * 4, c * .10, [[0, 1, 2, 3]], 'plain')
            g.lathe([(.05, .80), (.05, .822), (0, .824)], (w * .28, 0, 0), 'plain', DARK, 9 if near else 5)
        if near: [g.box((.05, .14, .10), T((s * (H + .005), 0, a)), 'plain', c * .7, 0) for s, a in ((-1, .28), (1, .42), (-1, .56), (1, .70))]
    return finish(g, f'barrier_{kind}', level, wear, seed)

@piece
def warning_plate(lamp=True, wear=.6, seed=0, level='near'):
    """Upright red and white plate (0.25 x 1.0) in a heavy rubber foot, with a yellow lamp (does not light): a row of them leads round a hole."""
    g = Works(); near, far = level == 'near', level == 'far'; g.box((.42, .80, .10), T((0, 0, .05)), 'plain', RUBBER, .02 if near else 0); g.box((.05, .035, .95 if far else .12), T((0, 0, .57 if far else .14)), 'plain', ZINC, 0)
    a, b, w = .18, 1.18, .125
    for s in (1, -1): g.face([(-s * w, s * .021, a), (-s * w, s * .021, b), (s * w, s * .021, b), (s * w, s * .021, a)], 'stripes', out=(0, s, 0))
    if not far: g.box((2 * w, .040, b - a), T((0, 0, (a + b) / 2)), 'plain', WHITE, 0)
    if lamp: g.box((.12, .055, .05), T((0, 0, b + .025)), 'plain', DARK, 0) if not far else None; q = Works(); q.lathe([(.078, -.032), (.085, 0), (.078, .032), (0, .040)] if near else [(.08, -.03), (.08, .03), (0, .03)], (0, 0, 0), 'plain', (.72, .33, .01), 12 if near else 6); q.lathe([(0, -.034), (.078, -.032)], (0, 0, 0), 'plain', (.72, .33, .01), 12 if near else 6); g.put(q, T((0, 0, b + .12)) @ Rot(90, 'X'))
    return finish(g, 'warning_plate', level, wear, seed)

SIGNS = ('works', 'narrow', 'keep_right', 'limit', 'detour', 'walk')
@piece
def work_sign(kind='works', bags=True, wear=.5, seed=0, level='near'):
    """Road works sign on a folding steel stand, held by sandbags. kind: 'works' (man digging), 'narrow' (triangles, 0.9), 'keep_right', 'limit' (30) (round, 0.6), 'detour' (DESVIO), 'walk' (PASSAGEM DE PEÕES) (panels, 0.95 x 0.30)."""
    assert kind in SIGNS, kind; g = Works(); near, far = level == 'near', level == 'far'; b, lean = .42, Rot(6, 'X'); s = Works(); k = 6 if near else 3
    if kind in ('works', 'narrow'): P = [(.45, 0, 0), (-.45, 0, 0), (0, 0, .79)]; top = .79
    elif kind in ('keep_right', 'limit'): n = dict(near=24, mid=14, far=8)[level]; P = [(-.30 * math.cos(a), 0, .30 + .30 * math.sin(a)) for a in np.arange(n) * math.tau / n]; top = .60
    else: P = [(.475, 0, 0), (-.475, 0, 0), (-.475, 0, .30), (.475, 0, .30)]; top = .30
    if len(P) > 4: u0, v0, u1, v1 = CELL[kind]; s.add(P, [(0, 1, 0)] * len(P), [(u0 + (u1 - u0) * (.5 - x / .6), v0 + (v1 - v0) * z / .6) for x, _, z in P], (1, 1, 1), [list(range(len(P)))], 'works')
    else: s.face(P, kind)
    s.add(np.array(P) - (0, .012, 0), [(0, -1, 0)] * len(P), [(x, z) for x, _, z in P], np.array(ZINC) * .8, [list(range(len(P)))], 'plain')
    if near: m = len(P); Q = np.array(P); mid = Q.mean(0); [s.add([Q[i], Q[(i + 1) % m], Q[(i + 1) % m] - (0, .012, 0), Q[i] - (0, .012, 0)], [(lambda e: e / np.linalg.norm(e))((Q[i] + Q[(i + 1) % m]) / 2 - mid)] * 4, [(0, 0)] * 4, ZINC, [[0, 1, 2, 3]], 'plain') for i in range(m)]
    g.put(s, T((0, .02, b)) @ lean); w = .28; hz = b + top * .75; hy = lambda z: .004 - math.tan(math.radians(6)) * (z - b); c = np.array(ZINC) * .55
    for x in (-w, w):
        g.tube([(x, .03 + b * .105, 0), (x * (.35 if kind in ('works', 'narrow') else .7), hy(hz) - .012, hz)], .014, k, 'plain', c, caps=False); g.tube([(x, -.52, 0), (x * .35, hy(hz) - .02, hz - .02)], .014, k, 'plain', c, caps=False) if not far or x > 0 else None
    if not far:
        g.tube([(-w, -.42, .10), (w, -.42, .10)], .011, k, 'plain', c, caps=False); g.tube([(-w * .93, .06, .10), (w * .93, .06, .10)], .011, k, 'plain', c, caps=False)
        if bags:      # a sandbag over the rear bar
            r = random.Random(seed); z = .105
            for i in range(2): h = r.uniform(.9, 1.1); o = Works(); o.loft([(-.21, .02, .06, .05), (-.17, .0, .11, .10), (0, .0, .135 * h, .125), (.17, .0, .11, .10), (.21, .02, .06, .05)], (.50, .46, .36), 'plain', 9 if near else 5, .8); g.put(o, T((-.14 + .28 * i, -.42, 0)) @ Rot(r.uniform(-16, 16), 'Z'))
    return finish(g, f'work_sign_{kind}', level, wear, seed)

# ---------------------------------------------------------------- market
@piece
def market_stand(columns=3, goods=('tomato', 'orange', 'greens', 'lemon', 'potato', 'greens'), prices=True, wear=.5, seed=0, level='near'):
    """Wooden crates (details.crate) tilted on a two-storey trestle, price cards in the front row. 0.56 m for each column, 0.95 deep, back at y = 0, buyers stand at +Y. goods: fill for each crate, front row first; None is an empty one."""
    g = Works(); near, far = level == 'near', level == 'far'; r = random.Random(seed); W = columns * .56; c = np.array(WOOD); less = dict(near='mid', mid='far', far='far')[level]
    for row, (y, z) in enumerate(((.72, .42), (.32, .68))):
        for i in range(columns):
            x = W / 2 - (i + .5) * .56 + (r.uniform(-.015, .015) if near else 0); M = T((x, y, z)) @ Rot(-20, 'X') @ Rot(r.uniform(-2, 2) if near else 0, 'Z'); d._crate(g, M, 'wood', (.42 * r.uniform(.85, 1.1), .29, .16), goods[(row * columns + i) % len(goods)], level if near or row == 0 else less, r)
            if prices and not far and row == 0: g.put(_card(near), T((x + .10, y + .165, z + .25)) @ Rot(20, 'X')); g.box((.008, .006, .09), T((x + .10, y + .165, z + .21)), 'plain', c, 0)      # on a stick, above the leaves
        g.box((W, .30, .025), T((0, y, z - .018)) @ Rot(-20, 'X'), 'plain', c, 0)
    for x in np.linspace(-W / 2 + .05, W / 2 - .05, 2 if far else max(2, round(W / 1.2) + 1)):
        g.box((.045, .045, .78), T((x, .06, .39)), 'plain', c * .8, 0); g.box((.045, .045, .345), T((x, .84, .1725)), 'plain', c * .8, 0)
        if not far: g.box((.035, .84, .06), T((x, .45, .24)), 'plain', c * .7, 0); g.box((.045, .045, .60), T((x, .42, .30)), 'plain', c * .8, 0)
    return finish(g, 'market_stand', level, wear, seed)
def _card(near): q = Works(); q.face([(.06, .012, 0), (-.06, .012, 0), (-.06, .0, .085), (.06, .0, .085)], 'price'); q.face([(-.06, .010, 0), (.06, .010, 0), (.06, -.002, .085), (-.06, -.002, .085)], 'blank', (.8, .8, .7)); return q

# every piece once, for tests: name -> (call, 'wall', 'air' or 'ground')
P_ = functools.partial
SET = {'stone_steps': (stone_steps, 'ground'), 'handrail': (handrail, 'ground'), 'clothes_line': (clothes_line, 'air'), 'tile_sign': (tile_sign, 'wall'), 'water_tap': (water_tap, 'ground'), 'cone': (cone, 'ground'), **{f'barrier {k}': (P_(barrier, k), 'ground') for k in ('boards', 'fence', 'block')},
       'warning_plate': (warning_plate, 'ground'), **{f'work_sign {k}': (P_(work_sign, k), 'ground') for k in SIGNS}, 'market_stand': (market_stand, 'ground')}
