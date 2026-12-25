# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stadium kit, used by parts/luz/build.py and parts/alvalade/build.py. Own frame of a stadium: x across (east), y along the pitch (north), z over the grass; write() turns it into the project's metres.
A ring runs round the pitch: s counts blocks between two aisles (0 = middle of the east side, against the clock), d metres outward from the front row.
Profiles [(d, z), ...]: going up looks at the pitch, d growing looks up, going down looks outward, d falling looks down."""
import collections, json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
ROOT = pathlib.Path(__file__).resolve().parents[2]; KIT = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(ROOT/'parts/bica')]; sys.dont_write_bytecode = True
import glb
glb.OWN = KIT/'tex'          # tex.py
MAT = dict(floor_asphalt=(.95, 'asphalt', 3.), floor_concrete=(.9, 'concrete', 3.), floor_plaza=(.85, 'calcada', 3.), floor_lawn=(1., 'lawn', 4.), floor_stone=(.8, 'stone', 3.), mirror=(.05, None, 1), concrete=(.9, 'concrete', 3.), paint=(.6, None, 1), metal=(.45, None, 1), fine=(.45, None, 1), roof=(.5, None, 1), glass=(.08, None, 1), pane=(.32, None, 1), dark=(.9, None, 1), net=(.6, None, 1), clear=(.06, None, 1), lamp=(.3, None, 1), mosaic=(.35, 'mosaic', 14.4), mosaic2=(.35, 'mosaic2', 19.2), print=(.55, 'print', 11.), lattice=(.5, 'lattice', 4.), seat_far=(.5, 'seat', 1.))
MEAN = json.loads((KIT/'data/mean.json').read_text()) if (KIT/'data/mean.json').exists() else {}
CONC, WHITE, GREY, DARK = (.36, .35, .33), (.80, .80, .77), (.40, .41, .42), (.012, .013, .015)
bag = collections.defaultdict(lambda: ([], [])); W, posts, seats = [], [], []
def add(layers, m, T, c):
    T = np.asarray(T, float).reshape(-1, 3, 3)
    if len(T):
        c = np.asarray(c, float); C = np.broadcast_to(c if c.ndim != 2 else c[:, None], T.shape)
        for l in layers: bag[l, m][0].append(T); bag[l, m][1].append(C)
def quad(a, b, c, d): a, b, c, d = (np.asarray(v, float).reshape(-1, 3) for v in (a, b, c, d)); return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
def face(T, way): T = np.asarray(T, float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = (n*np.asarray(way, float)).sum(-1) < 0; T = T.copy(); T[m] = T[m][:, ::-1]; return T
def box(c, u, l, w, z0, z1, l1=None, w1=None):          # along u: length l, width w; l1, w1 at the top
    u = np.asarray(u, float)[:2]/np.hypot(*u[:2]); v = np.array([-u[1], u[0]]); q = lambda L, B, z: [np.r_[np.asarray(c, float)[:2] + u*a*L/2 + v*b*B/2, z] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; a, b = q(l, w, z0), q(l if l1 is None else l1, w if w1 is None else w1, z1)
    return np.concatenate([quad(a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]) for i in range(4)] + [quad(*b), quad(*a[::-1])])
def tube(P, r, n=6):          # round bar along points
    P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.broadcast_to(np.asarray(r, float), len(P)); a = np.arange(n)*2*np.pi/n; R = []
    for p, k, q in zip(P, t, r): h = np.cross(k, (0, 0, 1.)); h = h/np.linalg.norm(h) if np.linalg.norm(h) > 1e-3 else np.array([1., 0, 0]); g = np.cross(h, k); R.append(p + q*(np.cos(a)[:, None]*h + np.sin(a)[:, None]*g))
    R = np.array(R); T = [quad(R[:-1, i], R[:-1, (i + 1) % n], R[1:, (i + 1) % n], R[1:, i]) for i in range(n)]; T = np.concatenate(T); m = T.mean(1); near = P[np.linalg.norm(m[:, None] - P[None], axis=2).argmin(1)]; return face(T, m - near) if len(P) == 2 and False else orient(T, P)
def orient(T, P):          # look away from the line P
    m = T.mean(1); a, b = P[:-1], P[1:]; l = b - a; k = np.clip(((m[:, None] - a)*l).sum(-1)/(l*l).sum(-1), 0, 1); q = a + k[..., None]*l; d = np.linalg.norm(m[:, None] - q, axis=2); return face(T, m - q[np.arange(len(m)), d.argmin(1)])
beam = lambda a, b, w: tube([a, b], w*.7071, 4)
def wall(a, b, z0, z1):
    for p, q in ((a, b), (b, a)): W.append([float(v) for v in (*p[:2], *q[:2], z0, z1)])
def walls(pts, z0, z1):
    for p, q in zip(pts[:-1], pts[1:]): wall(p, q, z0, z1)
def flat(g, z):          # polygon -> level triangles, looking up
    out = []
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon' and q.area > 1e-4:
            for t in shapely.constrained_delaunay_triangles(q).geoms: out.append(np.array(t.exterior.coords)[:3, :2])
    T = np.array(out).reshape(-1, 3, 2); return face(np.concatenate([T, np.full((*T.shape[:2], 1), z)], -1), (0, 0, 1))
def oval(a, b, n, k=2880): w = np.arange(k)*2*np.pi/k; c, s = np.cos(w), np.sin(w); r = (abs(c/a)**n + abs(s/b)**n)**(-1/n); return np.c_[r*c, r*s]
class Ring:
    def __init__(o, a, b, n, N, edge):          # front row: a rounded rectangle; edge: outline of the roof (polygon in the own frame)
        p = oval(a, b, n); q = np.r_[p, p[:1]]; l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; o.N, o.length = N, l[-1]; o.k = np.linspace(0, N, 1441); f = lambda v: np.stack([np.interp(v/N*l[-1], l, q[:, i]) for i in (0, 1)], -1); o.C = f(o.k); t = f((o.k + .02*N/36) % N) - f((o.k - .02*N/36) % N); t /= np.hypot(*t.T)[:, None]; o.n = np.c_[t[:, 1], -t[:, 0]]
        o.edge_ = o.reach(edge)
    def reach(o, edge):          # how far a closed line lies from the front row, for every o.k
        E = LineString([*edge, edge[0]]); d = np.array([max((np.hypot(*(np.array(g.coords[0]) - c)) for g in getattr(LineString([c, c + 160*m]).intersection(E), 'geoms', [LineString([c, c + 160*m]).intersection(E)]) if not g.is_empty), default=np.nan) for c, m in zip(o.C, o.n)]); w = np.isnan(d); d[w] = np.interp(o.k[w], o.k[~w], d[~w]); return d
    def _(o, s, A): s = np.mod(np.asarray(s, float), o.N); return np.stack([np.interp(s, o.k, A[:, i]) for i in range(A.shape[1])], -1)
    def edge(o, s): return o._(s, o.edge_[:, None])[..., 0]
    def out(o, s): v = o._(s, o.n); return v/np.linalg.norm(v, axis=-1, keepdims=True)
    def pt(o, s, d, z): s = np.asarray(s, float); p = o._(s, o.C) + o.out(s)*np.broadcast_to(np.asarray(d, float), s.shape)[..., None]; return np.concatenate([p, np.broadcast_to(np.asarray(z, float), s.shape)[..., None]], -1)
    def speed(o, s, d): return float(np.linalg.norm(o.pt(s + .02, d, 0) - o.pt(s - .02, d, 0)))/.04
    def grid(o, m, *more): g = np.unique(np.round(np.r_[np.arange(0, o.N*m + 1)/m, [v % o.N for q in more for v in np.ravel(q)]], 5)); return g[np.r_[True, np.diff(g) > 1e-3]]
    def sweep(o, s, prof, keep=None, z=0):          # d and z may be numbers or one value for every s
        L = [o.pt(s, d, np.asarray(z_) + z) for d, z_ in prof]; k = np.ones(len(s) - 1, bool) if keep is None else keep; return np.concatenate([quad(a[:-1][k], b[:-1][k], b[1:][k], a[1:][k]) for a, b in zip(L[:-1], L[1:])])
    def inside(o, s, cuts):          # slices of the grid that lie in one of the ranges (s0, s1); a range may run over 0
        m = (s[:-1] + s[1:])/2; r = np.zeros(len(m), bool)
        for a, b in cuts: w = (b - a)/2; r |= np.abs((m - (a + b)/2 + o.N/2) % o.N - o.N/2) < w
        return r
    def frame(o, s): return Frame(o, s)
class Frame:          # straight passage outward from the ring at s: t along the ring (against the clock), d outward
    def __init__(o, ring, s): o.r, o.s, o.C, o.n = ring, s, ring._(s, ring.C), ring.out(s); o.t = np.array([-o.n[1], o.n[0]])
    def pt(o, t, d, z): t, d, z = np.broadcast_arrays(*(np.asarray(v, float) for v in (t, d, z))); return np.concatenate([o.C + o.t*t[..., None] + o.n*d[..., None], z[..., None]], -1)
    def span(o, t0, t1, d):          # the same width in units of s, where the passage meets the ring at depth d
        v = np.linspace(-2.5, 2.5, 2001) + o.s; q = o.r.pt(v, d, 0)[:, :2] - o.C; t = q @ o.t; return tuple(np.interp([t0, t1], t, v))
    def up(o, t0, t1, path, way=(0, 0, 1)): a, b = (o.pt(t, *np.array(path, float).T) for t in (t0, t1)); return a, b
    def floor(o, layers, t0, t1, path, c=CONC, m='floor_concrete'):          # path [(d, z), ...]; upright pieces look to the low side
        for (d0, z0), (d1, z1) in zip(path[:-1], path[1:]):
            T = quad(o.pt(t0, d0, z0), o.pt(t0, d1, z1), o.pt(t1, d1, z1), o.pt(t1, d0, z0))
            if abs(d1 - d0) < 1e-6: add(layers, m, face(T, np.r_[o.n*np.sign(STAIR(path)), 0]*-1), np.multiply(c, .8))
            else: add(layers, m, face(T, (0, 0, 1)), c)
    def roof(o, layers, t0, t1, path, c=CONC, m='concrete'): a, b = o.up(t0, t1, path); add(layers, m, face(quad(a[:-1], a[1:], b[1:], b[:-1]), (0, 0, -1)), c)
    def side(o, layers, t, way, low, high, c=CONC, m='concrete', solid=True):          # wall at t along d, looking to way (+1/-1 in t); low and high as paths over the same d
        a, b = o.pt(t, *np.array([(d, z - .45*solid) for d, z in low], float).T), o.pt(t, *np.array(high, float).T); add(layers, m, face(quad(a[:-1], a[1:], b[1:], b[:-1]), np.r_[o.t*way, 0]), c)
        if solid: walls([*a], min(z for _, z in low) - .5, max(z for _, z in high))
    def cross(o, layers, d, way, t0, t1, z0, z1, c=CONC, m='concrete', solid=True):          # wall across, looking outward (+1) or to the pitch (-1)
        q = [o.pt(t, d, z) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))]; add(layers, m, face(quad(*q), np.r_[o.n*way, 0]), c)
        if solid: wall(q[0], q[1], z0 - .3, z1)
STAIR = lambda path: (path[-1][1] - path[0][1])*(path[-1][0] - path[0][0]) or 1          # > 0: rises outward
def steps(d0, z0, d1, z1, rise=.17):
    n = max(1, int(np.ceil(abs(z1 - z0)/rise - 1e-6))); d = np.linspace(d0, d1, n + 1); z = z0 + (z1 - z0)*np.arange(1, n + 1)/n; return [(d0, z0)] + [q for i in range(n) for q in ((d[i], z[i]), (d[i + 1], z[i]))]
def slope(path): return [path[0], path[-1]]
# ---- rows of seats
class Tier:
    """rows (d0, d1, z). limit: function of s, how far out the tier may reach. cuts: (s0, s1, first row, last row + 1), both for the light and the near form if light=True, else near only"""
    def __init__(o, ring, name, rows, low, limit=None, wide=.62): o.r, o.name, o.rows, o.low, o.limit, o.wide, o.cuts, o.free = ring, name, rows, low, limit, wide, [], set()
    def cut(o, a, b, i, j, light=True): o.cuts.append((a, b, i, j, light))
    def form(o, layer, s, colour, m='floor_concrete'):
        z = o.low; r = o.r
        for i, (d0, d1, h) in enumerate(o.rows):
            gone = r.inside(s, [c[:2] for c in o.cuts if c[2] <= i < c[3] and (c[4] or layer == 'n')]); lim = np.full(len(s), 1e9) if o.limit is None else o.limit(s); keep = ~gone & ((lim[:-1] > d0 + .05) | (lim[1:] > d0 + .05)); far = np.maximum(np.minimum(d1, lim), d0)
            col = CONC if layer == 'n' or i in o.free else colour(i)
            if keep.any():
                add(layer, m, r.sweep(s, [(d0, h), (far, h)], keep), col)
                add(layer, m, r.sweep(s, [(d0, z), (d0, h)], keep), np.multiply(col, .78))
            z = h
    def height(o, d):          # level of the row at depth d
        k = [h for a, b, h in o.rows if a - 1e-6 <= d]; return k[-1] if k else o.low
    def aisles(o, at, c=(.50, .49, .46)):          # half steps, near only
        T = []
        for s in at:
            f = o.r.frame(s); lim = 1e9 if o.limit is None else float(o.limit(s)); z = o.low
            for i, (d0, d1, h) in enumerate(o.rows):
                if i and h - z > .1 and d1 < lim and not any(a <= s <= b and p <= i < q for a, b, p, q, _ in o.cuts): c0 = f.pt(0, d0 - .19, 0); T.append(box(c0, f.t, 2*o.wide, .40, z, z + (h - z)/2)[:10])
                z = h
        add('n', 'concrete', np.concatenate(T), c)
    def chairs(o, aisles, tint, gap=.5):          # tint(s array, row, x, y, random) -> colour index
        r = o.r; rng = np.random.default_rng(len(o.name)); aisles = sorted(aisles)
        for b, (a0, a1) in enumerate(zip(aisles, aisles[1:] + [aisles[0] + r.N])):
            chunk = []
            for i, (d0, d1, h) in enumerate(o.rows):
                if i in o.free: continue
                d = d1 - .30; v = r.speed((a0 + a1)/2, d); e = o.wide + .08; s0, s1 = a0 + e/r.speed(a0, d), a1 - e/r.speed(a1, d); n = int((s1 - s0)*v/gap); s = s0 + (s1 - s0)*(np.arange(n) + .5)/n; ok = np.ones(n, bool) if o.limit is None else o.limit(s) > d1 + .1
                for a, c, p, q, _ in o.cuts:
                    if p <= i < q or (q == i and False): ok &= np.abs((s - (a + c)/2 + r.N/2) % r.N - r.N/2) > (c - a)/2 + .3/v
                if not ok.any(): continue
                p, u = r.pt(s, d, h), r.out(s); k = tint(s, i, p, rng); run = np.cumsum(np.r_[0, (np.diff(ok.astype(int)) != 0)]); chunk.append(np.c_[p, np.arctan2(u[:, 1], u[:, 0]), k, run + 100*i][ok])
            if chunk: seats.append((o.name, b, np.concatenate(chunk)))
def vomitory(tier, s, first, w=2.4, open_=None, light=False, c=(.42, .42, .41)):
    """Mouth of a passage in a tier: cuts six rows behind the level row `first`, floor on that row's level, side walls, a door. open_: leave the door open."""
    f = tier.r.frame(s); d0, z = tier.rows[first][1], tier.rows[first][2]; n = 6; d1 = tier.rows[first + n][0]; a, b = f.span(-w/2, w/2, (d0 + d1)/2); tier.cut(a, b, first + 1, first + 1 + n, light); L = 'fn' if light else 'n'; top = tier.rows[first + n][2]
    f.floor(L, -w/2 - .05, w/2 + .05, [(d0 - .02, z), (d1 + .05, z)]); up = [(d, h) for a_, b_, h in tier.rows[first + 1:first + 1 + n] for d in (a_, b_)]
    for g in (-1, 1): f.side('n', g*w/2, -g, [(d0, z), (d1, z)], [(d0, tier.rows[first + 1][2] + .9), (d1, top + .95)], c, solid=False); f.side('n', g*(w/2 + .14), g, [(d0, z), (d1, z)], [(d0, tier.rows[first + 1][2] + .9), (d1, top + .95)], c); add('n', 'concrete', face(quad(*[f.pt(t, d, h) for t, d, h in ((g*w/2, d0, tier.rows[first + 1][2] + .9), (g*(w/2 + .14), d0, tier.rows[first + 1][2] + .9), (g*(w/2 + .14), d1, top + .95), (g*w/2, d1, top + .95))]), (0, 0, 1)), c)
    if open_ is None: f.cross('n', d1, -1, -w/2, w/2, z, top + .95, c); f.cross('n', d1 - .03, -1, -w/2 + .02, w/2 - .02, z, z + 2.3, DARK, 'dark', False)
    else: f.cross('n', d1, -1, -w/2, w/2, z + 2.25, top + .95, c, solid=False)
    f.cross('n', d1 + .12, 1, -w/2, w/2, z + 2.25 if open_ is not None else z, top + .95, c, solid=False); return f, d1, z
# ---- pitch
def field(length, width, lawn, apron, tone, checker=False, soft=0, wear=1.):
    """Grass with stripes, white lines by the rules of the game, goals with nets. lawn, apron: polygons (own frame)."""
    H, V = length/2, width/2; R = lambda x0, x1, y0, y1: shapely.box(x0, y0, x1, y1); n = 18; k = length/n
    for i in range(-n//2 - 3, n//2 + 3):
        for j in range(-6, 6) if checker else [0]:
            g = lawn.intersection(R(*((j*V/4 if j > -6 else -99, (j + 1)*V/4 if j < 5 else 99) if checker else (-99, 99)), i*k, (i + 1)*k))
            if g.area > .1: add('fn', 'floor_lawn', flat(g, 0), tone[(i + (j if checker else 0)) % 2])
    if soft:          # mown grass has no knife edge: a strip of the tone between, and a little wear where the most feet go
        mid = np.mean(tone, 0); e_ = [R(-V, V, i*k - soft, i*k + soft) for i in range(-n//2, n//2 + 1)] + ([R(j*V/4 - soft, j*V/4 + soft, -H, H) for j in range(-4, 5)] if checker else []); add('n', 'floor_lawn', flat(shapely.union_all(e_).intersection(lawn), .004), mid)
        rnd = np.random.default_rng(6); spots = [(rnd.normal(0, 3.2), g*(H - abs(rnd.normal(2.5, 2.2)) - .4), rnd.uniform(.5, 1.5)) for g in (1, -1) for _ in range(9)] + [(rnd.normal(0, 5), rnd.normal(0, 5), rnd.uniform(.4, 1.1)) for _ in range(8)] + [(g*(V - 1.2), rnd.uniform(-H, H), rnd.uniform(.4, 1.)) for g in (-1, 1) for _ in range(10)]
        for a_, f_ in ((1.5, .18), (1., .36)): add('n', 'floor_lawn', flat(shapely.union_all([Polygon([(x + r_*a_*rnd.uniform(.7, 1.2)*np.cos(w_), y + r_*a_*1.5*rnd.uniform(.7, 1.2)*np.sin(w_)) for w_ in np.linspace(0, 2*np.pi, 12)[:-1]]).buffer(0) for x, y, r_ in spots]).intersection(R(-V, V, -H, H)), .006 if a_ > 1 else .008), mid*(1 - f_*wear) + np.array((.12, .115, .035))*f_*wear)
    add('fn', 'floor_asphalt', flat(apron.difference(lawn), 0), (.045, .055, .05)); ln = lambda y0, y1, x0, x1: add('n', 'paint', flat(R(x0, x1, y0, y1), .012), WHITE); w = .06
    for a in (-H, 0, H): ln(a - w, a + w, -V - w, V + w)
    for b in (-V, V): ln(-H, H, b - w, b + w)
    arc = lambda c, r, cut=None: (lambda g: add('n', 'paint', flat(g if cut is None else g.difference(cut), .012), WHITE))(Point(c).buffer(r + w, 32).difference(Point(c).buffer(r - w, 32)))
    arc((0, 0), 9.15); add('n', 'paint', flat(Point(0, 0).buffer(.14), .012), WHITE)
    for g in (1, -1):
        for a, b in ((16.5, 20.16), (5.5, 9.16)): y = g*(H - a); ln(y - w, y + w, -b - w, b + w); [ln(min(y, g*H), max(y, g*H), x - w, x + w) for x in (-b, b)]
        add('n', 'paint', flat(Point(0, g*(H - 11)).buffer(.14), .012), WHITE); arc((0, g*(H - 11)), 9.15, R(-30, 30, *sorted((g*(H - 16.5), g*H)))); y = g*(H + .06)
        for x in (-V, V): add('n', 'paint', flat(Point(x, g*H).buffer(1.06).difference(Point(x, g*H).buffer(.94)).intersection(R(-V, V, -H, H)), .012), WHITE); add('n', 'metal', beam((x, g*H, 0), (x, g*H, 1.6), .04), (.8, .75, .1)); add('n', 'paint', np.concatenate([(q := quad((x, g*H, 1.25), (x - np.sign(x)*.4, g*H, 1.25), (x - np.sign(x)*.4, g*H, 1.58), (x, g*H, 1.58))), q[:, ::-1]]), (.75, .05, .03))
        for x in (-3.72, 3.72): add('n', 'paint', tube([(x, y, 0), (x, y, 2.5)], .06, 8), WHITE); posts.append([x, y, .1, 0, 2.6]); add('n', 'metal', beam((x, y + g*2., 0), (x, y + g*2., 2.45), .06), GREY); posts.append([x, y + g*2., .08, 0, 2.5])
        add('n', 'paint', tube([(-3.78, y, 2.5), (3.78, y, 2.5)], .06, 8), WHITE); z = y + g*2.
        P = lambda x, a, h: (x, a, h); net = [((-3.72, z, 0), (3.72, z, 0), (3.72, z, 2.45), (-3.72, z, 2.45)), ((-3.72, y, 2.5), (3.72, y, 2.5), (3.72, z, 2.45), (-3.72, z, 2.45)), *[((x, y, 0), (x, z, 0), (x, z, 2.45), (x, y, 2.5)) for x in (-3.72, 3.72)]]; add('n', 'net', np.concatenate([quad(*q) for q in net]), WHITE); wall((-3.72, z), (3.72, z), 0, 2.4)
        for x in (-3.72, 3.72): wall((x, y), (x, z), 0, 2.4)
def bench(c, u, n, tint):          # shelter for a team: clear curved roof, n seats; u along it
    u = np.asarray(u, float); v = np.array([-u[1], u[0]]); L = n*.62 + .6; at = lambda a, b, z: np.r_[np.asarray(c) + u*a + v*b, z]; line = [(.55, .1), (.62, 1.2), (.45, 1.9), (0, 2.25), (-.75, 2.35)]
    for (b0, z0), (b1, z1) in zip(line[:-1], line[1:]): add('n', 'net', quad(at(-L/2, b0, z0), at(L/2, b0, z0), at(L/2, b1, z1), at(-L/2, b1, z1)), (.62, .68, .70))
    for a in np.linspace(-L/2, L/2, 6): add('n', 'metal', np.concatenate([beam(at(a, b0, z0), at(a, b1, z1), .05) for (b0, z0), (b1, z1) in zip(line[:-1], line[1:])]), GREY)
    for i in range(n): a = (i - (n - 1)/2)*.62; add('n', 'paint', np.concatenate([box(at(a, .05, 0)[:2], u, .5, .48, .34, .46), box(at(a, .30, 0)[:2], u, .5, .1, .46, 1.12)]), tint)
    walls([at(-L/2, .6, 0), at(L/2, .6, 0)], -.5, 2.3); [wall(at(a, .6, 0), at(a, -.5, 0), -.5, 2.3) for a in (-L/2, L/2)]
# ---- heights from the laser scan
class Laser:
    def __init__(o, place, mid, u, z): L = np.load(ROOT/'parts'/place/'data/laser.npz'); o.x, o.y, o.top, o.low, o.mid, o.u, o.v, o.z = L['x'], L['y'], L['top'], L['ground'], np.array(mid), np.array(u)/np.hypot(*u), np.array([u[1], -u[0]])/np.hypot(*u), z
    def world(o, p): p = np.asarray(p, float); q = o.mid + p[..., :1]*o.v + p[..., 1:2]*o.u; return np.concatenate([q, p[..., 2:] + o.z], -1) if p.shape[-1] > 2 else q
    def own(o, p): p = np.asarray(p, float)[..., :2] - o.mid; return np.stack([p @ o.v, p @ o.u], -1)
    def at(o, p, what='top', r=1, how=np.median): q = o.world(np.asarray(p, float)[..., :2]); i, j = np.round((q[..., 1] - o.y[0])/2).astype(int), np.round((q[..., 0] - o.x[0])/2).astype(int); A = getattr(o, what); return how(np.stack([A[np.clip(i + a, 0, A.shape[0] - 1), np.clip(j + b, 0, A.shape[1] - 1)] for a in range(-r, r + 1) for b in range(-r, r + 1)]), axis=0) - o.z
def smooth(z, n, ring=True):          # along the first axis
    for _ in range(n): z = (np.roll(z, 1, 0) + 2*z + np.roll(z, -1, 0))/4
    return z
# ---- files
def write(P, laser, prefix, tints, name='', extra=None):
    (P/'data').mkdir(exist_ok=True); out = {}
    # seats: one list, cut into chunks (a block of a tier), and the far strip of the same chunks
    A, chunks, T, C, U = [], [], [], [], []; n = k = 0; col = np.array(tints)
    for tier, b, q in seats:
        w = laser.world(q[:, :3]); turn = q[:, 3] + np.arctan2(*laser.v[::-1]); A.append(np.c_[w, turn, q[:, 4]]); o = np.c_[np.cos(turn), np.sin(turn)]; t = np.c_[-o[:, 1], o[:, 0]]; k0 = k
        g = np.r_[True, np.diff(q[:, 5]) != 0]; start = np.flatnonzero(g); stop = np.r_[start[1:], len(q)]
        for a, e in zip(start, stop):
            for i in range(a, e, 9):
                j = min(i + 9, e) - 1; p = lambda m, g_, d, z: np.r_[w[m, :2] + t[m]*g_*.25 + o[m]*d, w[m, 2] + z]; c = col[q[i:j + 1, 4].astype(int)].mean(0); l = [(-.2, .42, 0.), (.2, .40, .42), (.25, .80, 1.)]
                for (d0, z0, v0), (d1, z1, v1) in zip(l[:-1], l[1:]): T.append(quad(p(i, -1, d0, z0), p(i, -1, d1, z1), p(j, 1, d1, z1), p(j, 1, d0, z0))); u0, u1 = 0, j - i + 1; U.append(np.array([[(u0, v0), (u0, v1), (u1, v1)], [(u0, v0), (u1, v1), (u1, v0)]], float)); C.append(np.broadcast_to(c, (2, 3, 3))); k += 6
        chunks.append([*np.round(w.mean(0), 1).tolist(), round(float(np.hypot(*(w[:, :2] - w[:, :2].mean(0)).T).max()), 1), n, len(q), k0, k - k0]); n += len(q)
    A = np.concatenate(A); A[:, :3] -= [*laser.mid, laser.z]; (P/'data/seats.bin').write_bytes(A.astype('<f4').tobytes()); (P/'data/seats.json').write_text(json.dumps(dict(mid=[*laser.mid.tolist(), laser.z], tints=tints, chunks=chunks), separators=(',', ':')))
    q = laser.world(np.array([[w[:2], w[2:4]] for w in W])); (P/'data/walk.json').write_text(json.dumps(dict(walls=[[*np.round(a, 2).tolist(), *np.round(b, 2).tolist(), round(w[4] + laser.z, 2), round(w[5] + laser.z, 2)] for (a, b), w in zip(q, W)], posts=[[*np.round(laser.world(np.array(p[:2])), 2).tolist(), p[2], round(p[3] + laser.z, 2), round(p[4] + laser.z, 2)] for p in posts]), separators=(',', ':')))
    for layer, file in (('f', 'floor.glb'), ('n', 'part.glb')):
        g = glb.Glb(); m_ = {}; have = {m: [np.concatenate(v) for v in p] for (l, m), p in sorted(bag.items()) if l == layer}
        if layer == 'f': some = [have.pop(m) for m in list(have) if not m.startswith('floor_')]; have['paint'] = [np.concatenate(v) for v in zip(*some)]
        for m, (X, col_) in have.items():
            rough, pic, size = MAT[m]; pic = pic if layer == 'n' else None; uv = None; q = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); X_ = X
            if pic: up = np.abs(q[:, 2]) > .7*np.linalg.norm(q, axis=1); h = q[:, :2]/np.maximum(np.hypot(*q[:, :2].T), 1e-9)[:, None]; side = np.stack([(X[..., :2]*np.stack([-h[:, 1], h[:, 0]], -1)[:, None]).sum(-1), X[..., 2]], -1); uv = np.where(up[:, None, None], X[..., :2], side)/size; col_ = np.clip(col_/np.array(MEAN[pic]), 0, 1)
            m_[m] = g.mesh(f'{prefix}_{m}', laser.world(X_), col_, f'{prefix}_{m}', rough, uv, pic, crease=.8 if m in ('roof', 'metal', 'fine') and layer == 'n' and len(X) < 60000 else None); a = g.J['materials'][-1]
            if m == 'net': a['alphaMode'] = 'BLEND'; a['doubleSided'] = True; a['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .22]
            if m == 'clear': a['alphaMode'] = 'BLEND'; a['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .62]          # glass one looks through
            if m == 'mirror': a['alphaMode'] = 'BLEND'; a['pbrMetallicRoughness'].update(baseColorFactor=[1, 1, 1, .62], metallicFactor=.75)          # large panes with the sky in them
            if m == 'lattice': a['alphaMode'] = 'BLEND'; a['doubleSided'] = True
            if m in ('metal', 'fine'): a['pbrMetallicRoughness']['metallicFactor'] = .2
        if layer == 'n': m_['seat_far'] = g.mesh(f'{prefix}_seat_far', np.concatenate(T), np.clip(np.concatenate(C)/np.array(MEAN['seat']), 0, 1), f'{prefix}_seat_far', .75, np.concatenate(U), 'seat'); g.J['materials'][-1]['doubleSided'] = True; assert m_['seat_far']*3 == k, 'a triangle of the seat strip was dropped: the chunks would point at wrong places'
        g.save(P/file); out[file] = sum(m_.values()); print(f'{file}: {sum(m_.values())} triangles, {len(m_)} draws, {(P/file).stat().st_size/1e6:.2f} MB', m_)
    print(len(A), 'seats in', len(chunks), 'chunks,', len(W)//2, 'walls', len(posts), 'posts'); return out
