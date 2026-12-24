# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Road, kerbs, key-pattern pavement, zebra of Santa Justa. World axes: frame G is x, y, z itself. Starts where Rossio's road (y -101.8) and paving (-103.9 west, -102.9 east) end: road 0, pavement .12."""
from base import *
NORTH, STOP, SOUTH, STEP = -101.75, -172.6, -179.4, .12          # STEP: height of the kerb; from STOP on the kerbs are lowered for the crossing
KERB = dict(W=[(-101, -39.0), (-124, -39.1), (-180, -40.15)], E=[(-101, -32.0), (-112, -32.3), (-124, -32.7), (-180, -33.75)])          # north end: Rossio's own kerbs; then 3.2 m of pavement [walk lines OSM 1310961939, 1310961947]
def kx(k, y): return float(np.interp(-y, [-a for a, _ in KERB[k]], [b for _, b in KERB[k]]))
road = lambda y: pave(y) - STEP
def edge(y): return pave(y) - (STEP - .03) * float(np.interp(-y, [-STOP - .8, -STOP], [0, 1]))          # top of the kerb: 3 cm at the crossing
def strip(m, ys, a, b, za, zb, mat, uv=None):
    """Band along the street from line a(y) to line b(y), b east of a, facing up."""
    P = [(f(y), y, z(y)) for y in ys for f, z in ((a, za), (b, zb))]; i0 = len(m.f); m.add(P, [[2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i] for i in range(len(ys) - 1)], mat)
    if uv: m.uv.update({i0 + i: [uv(*P[j][:2]) for j in (2 * i + 2, 2 * i + 3, 2 * i + 1, 2 * i)] for i in range(len(ys) - 1)})
PIC, ROAD = 8.6, 7.0                                      # the road's picture in metres and its repairs: same numbers as in paint.py
CELLS = dict(big=(7.13, .10, 1.4, 3.2), square=(7.13, 3.45, 1.4, 1.4), new=(7.13, 5.0, .66, 3.2), old=(7.87, 5.0, .66, 3.2))          # left, low, width, length
FIX = [('big', -108.1, 5.2), ('square', -116, 2.2), ('new', -125.5, 6.1), ('big', -139.4, 2.2), ('old', -146.5, 4.4), ('big', -153.2, 5.3), ('square', -163, 2.2), ('square', -167.6, 4.9), ('new', -131.5, None), ('old', -158.4, None)]          # cell, middle along the street, metres from the west kerb; None: a trench from kerb to kerb. The squares and one big one lie round the covers of build.py (2.2 m from the kerb)
COVERS = [*(('grate', k, .36, y) for k, y in (('W', -106.), ('E', -112.6), ('W', -128.), ('E', -135.), ('W', -150.), ('E', -156.), ('W', -171.2), ('E', -171.2))), ('round', 'W', 4.9, -167.6), ('square', 'E', 2., -147.), ('round', 'W', 5.0, -120.4), ('square', 'W', -1.9, -119.), ('square', 'E', -1.9, -141.), ('grate', 'W', -.62, -169.6)]          # kind, kerb, metres into the road (minus: on the pavement), y. Grates at the kerb near the crossing: photo of May 2017 (02); the rest is invented
def asphalt(m, ys):
    """The road as one even skin: repairs are cut in, not laid on, so nothing flickers. Across it runs from 5 cm under one kerb stone to 5 cm under the other."""
    a = lambda y: kx('W', y) - .05; w = lambda y: kx('E', y) + .05 - a(y); R = []
    for c, y, d in FIX:
        x0, y0, cw, cl = CELLS[c]
        if d is None: R += [(y - cw / 2, y + cw / 2, t, t + .5, lambda s, r, g=t, x0=x0, y0=y0, cw=cw, cl=cl: (x0 + r * cw, y0 + cl * (s if g else 1 - s))) for t in (0, .5)]          # turned, two mirrored halves
        else: m0 = (d + .05) / w(y); h = cw / 2 / w(y); R.append((y - cl / 2, y + cl / 2, m0 - h, m0 + h, lambda s, r, x0=x0, y0=y0, cw=cw, cl=cl: (x0 + s * cw, y0 + r * cl)))
    for i, p in enumerate(R): assert not any(p[0] < q[1] and q[0] < p[1] and p[2] < q[3] and q[2] < p[3] for q in R[:i]), ('repairs overlap', p)
    ys = sorted({*ys, *(q for p in R for q in p[:2])}); ts = sorted({0., 1., *(q for p in R for q in p[2:4])}); n = len(ts); i0 = len(m.f); F = [(j, i) for j in range(len(ys) - 1) for i in range(n - 1)]
    m.add([(a(y) + t * w(y), y, road(y)) for y in ys for t in ts], [[j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i] for j, i in F], 'asphalt')
    for f, (j, i) in enumerate(F):
        y, t = (ys[j] + ys[j + 1]) / 2, (ts[i] + ts[i + 1]) / 2; p = next((p for p in R if p[0] < y < p[1] and p[2] < t < p[3]), None); uv = (lambda t, y: (t * ROAD, y)) if p is None else (lambda t, y: p[4]((t - p[2]) / (p[3] - p[2]), (y - p[0]) / (p[1] - p[0])))
        m.uv[i0 + f] = [(u / PIC, v / PIC) for u, v in (uv(ts[q], ys[r]) for r, q in ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)))]
def covers(m):
    """Iron covers and drains of parts/props, bent to the slope of the street."""
    props = str(HERE.parent / 'props'); sys.path.append(props); import details; sys.path.remove(props)
    for i, (kind, k, d, y0) in enumerate(COVERS):
        me = details.drain_cover(kind, seed=i % 3); x0 = kx(k, y0) + d * (1 if k == 'W' else -1); z = road if d > 0 else edge if d > -1 else pave; l = {q.vertex_index: tuple(me.uv_layers[0].data[q.index].uv) for q in me.loops}; c = me.color_attributes[0].data
        assert me.color_attributes[0].domain == 'POINT', 'colours of the covers'; m.add([(x0 + v.co.x, y0 + v.co.y, z(y0 + v.co.y) + v.co.z + .002) for v in me.vertices], [list(p.vertices) for p in me.polygons], 'edetail', tint=[tuple(.7 * a for a in q.color[:3]) for q in c], uv=[l[v] for v in range(len(me.vertices))])
TILE = (3.0, 2.4)                                         # metres of one picture of the pavement: across from the kerb to the wall, along the street
def ground():
    u = Unit(); ys = sorted({NORTH, -103.9, -112, STOP + .8, STOP, SOUTH, *map(float, range(-104, -179, -4))}, reverse=True); asphalt(u['sett'], ys); covers(u['covers'])
    for k, g, y0, wall_ in (('W', -1, -103.9, lambda y: wx(min(y, Y0)) - .45), ('E', 1, -102.9, lambda y: ex(min(y, Y0)) + .45 + max(0, min(1, (y - Y0) / 2 + 1)) * .5)):
        q = [y0] + [y for y in ys if y < y0]; K = lambda d, k=k, g=g: lambda y: kx(k, y) + g * d; uv = lambda x, y, k=k, g=g: (g * (x - kx(k, y)) / TILE[0], y / TILE[1]); a, b = K(.30), wall_; za, zb = edge, pave
        mid = K(1.0); strip(u['calcada'], q, *((b, mid) if g < 0 else (mid, b)), pave, pave, 'calcada', uv); strip(u['calcada'], q, *((mid, a) if g < 0 else (a, mid)), *((pave, edge) if g < 0 else (edge, pave)), 'calcada', uv)
        i, o = K(.02), K(.32); strip(u['kerb'], q, *((o, i) if g < 0 else (i, o)), *[lambda y: edge(y) - .012] * 2, 'mortar')          # bed: seen in the joints
        i, o = K(.020), K(.021); lo, hi = (lambda y: road(y) - .06), (lambda y: edge(y) - .012); strip(u['kerb'], q, *((o, i, hi, lo) if g < 0 else (i, o, lo, hi)), 'mortar')          # and upright behind the stones: without it the sky shone through every joint
        r = random.Random(k); y = y0
        while y > SOUTH + .05:                            # kerb stones, 0.8 to 1.3 m, each a little off
            e = max(y - r.uniform(.8, 1.3), SOUTH); d = r.uniform(-.006, .006); s0, s1 = y - .004, e + .004; h = r.uniform(-.004, .004); P = [(kx(k, t) + g * o + d, t, z) for t in (s0, s1) for o, z in ((0, road(t) - .06), (0, edge(t) + h - .015), (.015, edge(t) + h), (.30, edge(t) + h))]
            F = [[i, i + 1, i + 5, i + 4] for i in range(3)]; u['kerb'].add(P, F if g < 0 else [f[::-1] for f in F], 'stone', tint=(r.uniform(.85, 1.05),) * 3); y = e
    a, b = kx('W', -176), kx('E', -176); n = 7; w = (b - a) / (2 * n + 1)          # zebra: long stripes along the street, the way of Santa Justa over the road
    for i in range(n): x = a + (2 * i + 1) * w; strip(u['line'], [-174.0, -177.8], lambda y: x, lambda y: x + w, lambda y: road(y) + .006, lambda y: road(y) + .006, 'wline', lambda x, y: (x / 2, y / 2))
    paint = lambda y0, y1, x0, x1: strip(u['line'], [y0, y1], x0, x1, *[lambda y: road(y) + .006] * 2, 'wline', lambda x, y: (x / 2, y / 2)); mid = lambda e: lambda y: (kx('W', y) + kx('E', y)) / 2 + e; W_ = lambda e: lambda y: kx('W', y) + e
    for y0 in range(-112, -156, -6): paint(y0, y0 - 2., mid(-.06), mid(.06))          # dashes between the two lanes, solid before the crossing [this and the rest: 'Rua do Ouro, Lisbon, Portugal, May 2017 (02)']
    paint(-157., -171.7, mid(-.06), mid(.06)); paint(-171.7, -172.1, W_(.62), lambda y: kx('E', y) - .62)          # stop line, clear of the grates
    q = .42; n = int((kx('E', -173) - kx('W', -173) - .5) / q); [paint(-172.75 - q * (i % 2), -172.75 - q * (i % 2 + 1), W_(.25 + q * i), W_(.25 + q * (i + 1))) for i in range(n)]          # chequered row
    B = dict(B=[(0, .24, 0, 1), (0, .82, 0, .16), (0, .82, .42, .58), (0, .82, .84, 1), (.76, 1, .10, .46), (.76, 1, .54, .90)], U=[(0, .24, .08, 1), (.76, 1, .08, 1), (.10, .90, 0, .16)], S=[(.05, 1, .84, 1), (0, .24, .52, .90), (.05, .95, .42, .58), (.76, 1, .10, .48), (0, .95, 0, .16)])
    lw, lh, y0 = .52, 1.5, -165.6          # read by who drives south: tops of the letters to the south, first letter to the east
    for k, c in enumerate('BUS'):
        for a0, a1, b0, b1 in B[c]: x = 2.60 - k * .72; paint(y0 - lh * b0, y0 - lh * b1, W_(x - lw * a1), W_(x - lw * a0))
    return u
def check(u):
    """Everything faces up, no gap over 1 cm between road, kerb and pavement."""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    V, F = [], []
    for m in u.m.values(): n = len(V); V += m.v; F += [[n + i for i in f] for f in m.f]
    t = BVHTree.FromPolygons(V, F)
    for y in np.arange(-104.2, SOUTH + .1, -1.37):
        for x in np.arange(wx(min(y, Y0)) + .02, ex(min(y, Y0)), .11): h = t.ray_cast(Vector((x, y, 3)), Vector((0, 0, -1))); assert h[0] and h[1].z > .3 and -.2 < h[0].z - pave(y) < .03, (x, y, h)
if __name__ == '__main__': g = ground(); check(g); print('ground ok', kit.tally([g]))
