# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Building kit of the place on top of parts/buildings/mesh.py. A front is drawn flat (o = out of the wall, y = to the right seen from outside, z = up) and stood on its line a -> b.
Outlines run against the clock, so the outside is on the right of a -> b."""
import math, pathlib, random, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
from mesh import Mesh, box, prism, run, tube, lathe, ball, arc, text, inset
import mats, mesh, study
from place import SIZE as OWN
FAR = '--light' in sys.argv      # the light version for far away: walls, roofs and one dark square per window
if FAR:
    def box(m, o0, o1, y0, y1, z0, z1, mat, b=0., back=False, tint=(1, 1, 1)):
        d = sorted((o1 - o0, y1 - y0, z1 - z0)); d[1]*d[2] > 5 and d[1] > .5 and mesh.box(m, o0, o1, y0, y1, z0, z1, mat, 0., back, tint)
    def run(m, prof, y0, y1, mat, tint=(1, 1, 1), step=0): max(p[1] for p in prof) - min(p[1] for p in prof) > .9 and mesh.run(m, prof, y0, y1, mat, tint=tint, step=99.)
    tube = lathe = ball = text = lambda *a, **k: None
SIZE = {**mats.SIZE, **OWN, 'render': 2.6, 'render': 2.6}; rnd = random.Random(1512); GROUND = study.scan('ground')
hexc = lambda h: tuple(((int(h[i:i+2], 16) / 255 + .055) / 1.055)**2.4 for i in (0, 2, 4))      # vertex colours are linear
def turn(a, b): return a[0]*b[1] - a[1]*b[0]      # numpy no longer crosses flat vectors
def newell(p): q = np.roll(p, -1, 0); n = np.array([((p[:, 1]-q[:, 1])*(p[:, 2]+q[:, 2])).sum(), ((p[:, 2]-q[:, 2])*(p[:, 0]+q[:, 0])).sum(), ((p[:, 0]-q[:, 0])*(p[:, 1]+q[:, 1])).sum()]); return n / (np.linalg.norm(n) + 1e-12)
def uvs(m):
    """Box mapping at real size for every face that has no map yet, in the front's own axes, so courses run level on walls that stand askew."""
    v = np.array(m.v, float)
    for i, (f, mat) in enumerate(zip(m.f, m.m)):
        if i in m.uv: continue
        p = v[f]; n = np.abs(newell(p)); a = int(n.argmax()); s = SIZE.get(mat, 1.); c = p[:, [1, 2]] if a == 0 else p[:, [0, 2]] if a == 1 else p[:, [1, 0]]; m.uv[i] = [(float(x) / s, float(y) / s) for x, y in c]
    return m
class World:
    """Named objects in world metres."""
    def __init__(s): s.ob = {}
    def mesh(s, name): return s.ob.setdefault({'west': 'west', 'mundial': 'mundial'}.get(name.split('_')[0], name), Mesh())      # one object a group: fewer draw calls
    def stand(s, name, m, a, b=None, z=0., deg=None):
        """m drawn flat, stood on the line a -> b (or on point a, its y axis turned by deg)."""
        uvs(m); a = np.asarray(a, float); d = (np.asarray(b, float) - a) if b is not None else np.array([math.cos(math.radians(deg)), math.sin(math.radians(deg))]); d /= np.linalg.norm(d); t = s.mesh(name); n, k = len(t.v), len(t.f)
        t.v += [(a[0] + d[0]*y + d[1]*o, a[1] + d[1]*y - d[0]*o, z + h) for o, y, h in m.v]; t.t += m.t; t.m += m.m; t.s += m.s; t.f += [[n + i for i in f] for f in m.f]; t.uv.update({k + i: u for i, u in m.uv.items()}); return t
POSTS = []      # what a building puts in your way: x, y, radius, from, to
BASE = dict(bronzegold=(.37, .33, .26), bronzesheet=(.36, .31, .23), sheetgrey=(.52, .52, .49), sheetochre=(.50, .31, .13), plate=(.36, .29, .225))      # own colour of a surface whose picture is grey
def ccw(p): p = np.asarray(p, float)[:, :2]; q = np.roll(p, -1, 0); return p if (p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]).sum() > 0 else p[::-1]
def low(a, b, y=None, out=1.2):
    """Ground beside the wall a -> b, at y or the lowest anywhere."""
    a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; t = np.atleast_1d(np.linspace(.3, max(.4, L - .3), 12) if y is None else y); p = a + d*t[:, None] + np.array([d[1], -d[0]])*out; z = study.at(GROUND, *p.T); return float(z.min()) if y is None or np.ndim(y) == 0 else z
CELL = [0]
def pane(m, y0, y1, z0, z1, o, mat='glass'):
    if FAR: return quad(m, y0, y1, z0, z1, o, mat) if (y1 - y0)*(z1 - z0) > .5 else None
    c = rnd.choice([i for i in range(16) if i != CELL[0]]); CELL[0] = c; cx, cy = c % 4, c // 4; t, u = rnd.gauss(0, .004), rnd.gauss(0, .004); q = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; w, h = y1 - y0, z1 - z0
    m.add([(o + t*(p - y0 - w/2) + u*(r - z0 - h/2), p, r) for p, r in q], [[0, 1, 2, 3]], mat, uv=[((cx + .02 + .96*(p - y0)/w)/4, (cy + .01 + .98*(r - z0)/h)/4) for p, r in q] if mat == 'glass' else None)
def quad(m, y0, y1, z0, z1, o, mat, tint=(1, 1, 1)): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat, tint=tint)
def frame(m, y0, y1, z0, z1, o, mat='frame', t=.055, cols=1, rows=1, deep=.05):
    """Metal frame with bars, on the glass at o."""
    if FAR: return
    for p, q in ((y0, y0 + t), (y1 - t, y1)): box(m, o, o + deep, p, q, z0, z1, mat)
    for p, q in ((z0, z0 + t), (z1 - t, z1)): box(m, o, o + deep, y0 + t, y1 - t, p, q, mat)
    for k in range(1, cols): y = y0 + (y1 - y0)*k/cols; box(m, o, o + deep, y - t/2, y + t/2, z0 + t, z1 - t, mat)
    for k in range(1, rows): z = z0 + (z1 - z0)*k/rows; box(m, o, o + deep, y0 + t, y1 - t, z - t/2, z + t/2, mat)
def bars(m, y0, y1, z, h, o, gap=.13, mat='iron', r=.009, turn=0.):
    """Iron rail in front of a window or along an edge; turn > 0 brings its ends back to the wall."""
    if FAR: return
    for zz, rr in ((z + h, .02), (z + .08, .013)): tube(m, ([(o - turn, y0, zz)] if turn else []) + [(o, y0, zz), (o, y1, zz)] + ([(o - turn, y1, zz)] if turn else []), rr, mat, 4)
    n = max(1, round((y1 - y0) / gap)); [tube(m, [(o, y0 + (y1 - y0)*k/n, z + (.0 if k in (0, n) else .08)), (o, y0 + (y1 - y0)*k/n, z + h)], r if 0 < k < n else .016, mat, 3 if 0 < k < n else 4) for k in range(n + 1)]
def window(m, y, z, w, h, kind='plain', d=.24, wall='render', tint=(1, 1, 1), shut=None, cols=2, rail=False, fr='frame', glass='glass', grille=False):
    """One opening: sides, frame, glass, a blind drawn some way down. kind: plain, french (rail in front), shop, slot."""
    y0, y1, z1 = y - w/2, y + w/2, z + h
    if FAR: return quad(m, y0, y1, z, z1, .03, 'glass')
    k = tuple(.80*c for c in tint)
    for p in ([(0, y0, z), (-d, y0, z), (-d, y0, z1), (0, y0, z1)], [(-d, y1, z), (0, y1, z), (0, y1, z1), (-d, y1, z1)], [(0, y0, z1), (-d, y0, z1), (-d, y1, z1), (0, y1, z1)], [(-d, y0, z), (0, y0, z), (0, y1, z), (-d, y1, z)]): m.add(p, [[0, 1, 2, 3]], wall, tint=k)
    shut = rnd.choice((0, 0, 0, .25, .45, .7, 1)) if shut is None else shut; shut < 1 and pane(m, y0, y1, z, z1 - h*shut, -d + .005, glass); frame(m, y0, y1, z, z1, -d + .006, fr, cols=cols)
    if shut: quad(m, y0 + .04, y1 - .04, z1 - h*shut, z1, -d + .10, 'blind'); box(m, -d + .09, -d + .125, y0 + .04, y1 - .04, z1 - h*shut - .05, z1 - h*shut, 'frame')
    if grille: lozenge(m, y, z, w, h/3)
    if rail: bars(m, y0 - .03, y1 + .03, z + .02, 1.0, .03)
def lozenge(m, y, z, w, h):
    """Pale metal grille over the lower third of a window: a frame, a diamond, a smaller one inside it (photo 283)."""
    a, o = w/2 - .03, .035; q = z + .05; c = q + h/2
    for p in ([(-a, q), (a, q)], [(-a, q + h), (a, q + h)], [(-a, q), (-a, q + h)], [(a, q), (a, q + h)], [(0, q), (a, c), (0, q + h), (-a, c), (0, q)], [(0, c - h*.27), (a*.52, c), (0, c + h*.27), (-a*.52, c), (0, c - h*.27)], [(-a, c), (-a*.52, c)], [(a*.52, c), (a, c)]): tube(m, [(o, y + e, f) for e, f in p], .017, 'steel', 4)
def soil(m, y0, y1, top, tint, n=0, seed=8, avoid=(), mat='render', o=.012):
    """Black rain streaks under a roof edge, about one a metre, and the dull strip they start from (photos 154, 190, 283); avoid = [(y, half width, z it must stay above)]."""
    if FAR or y1 - y0 < 1.5: return
    r = random.Random(seed); dark = lambda k: tuple(t*k*e for t, e in zip(tint, (1., .99, .97)))
    y = y0
    while y < y1 - .05:
        e = min(r.uniform(.3, 2.2), y1 - y); h = r.uniform(.08, .42); m.add([(o - .004, y, top - h), (o - .004, y + e, top - r.uniform(.10, .38)), (o - .004, y + e, top), (o - .004, y, top)], [[0, 1, 2, 3]], mat, tint=dark(r.uniform(.66, .86))); y += e + (r.uniform(.2, 1.8) if r.random() < .3 else 0)
    for _ in range(n or round(1.6*(y1 - y0))):
        y = r.uniform(y0 + .2, y1 - .2); w = r.uniform(.03, .13); h = r.uniform(.6, 2.7)
        for a, b, z in avoid:
            if abs(y - a) < b + w: h = min(h, top - z)
        for q in range(4 if h > .2 else 0): quad(m, y - w*(1 - .16*q), y + w*(1 - .16*q), top - h*(q + 1)/4, top - h*q/4, o, mat, dark(.52 + .12*q))
def joints(m, y0, y1, z0, z1, dy, dz, holes, tint, o=.008):
    """Fine lines between the slabs of a wall cladding, broken at the windows."""
    if FAR: return
    for z in np.arange(z0 + dz, z1 - .05, dz):
        y = y0
        for a, b in sorted((a, b) for a, b, c, d in holes if c < z < d and a < y1 and b > y0) + [(y1, y1)]: a > y + .02 and quad(m, y, a, z - .008, z + .008, o, 'panel', tint); y = max(y, b)
    for y in np.arange(y0 + dy, y1 - .05, dy):
        z = z0
        for c, d in sorted((c, d) for a, b, c, d in holes if a < y < b and c < z1 and d > z0) + [(z1, z1)]: c > z + .02 and quad(m, y - .008, y + .008, z, c, o, 'panel', tint); z = max(z, d)
def signs(m, ys, w, top, seed, d=.75):
    """Shop signs in the openings between the pillars: bands of red, dark and white, no names (184, 272)."""
    r = random.Random(seed)
    for y in ys if not FAR else (): h = r.uniform(.5, .8); box(m, -d, -d + .14, y - w/2 + .02, y + w/2 - .02, top - h, top - .04, r.choice(('signred', 'signred', 'frame', 'white')))
def plane(m, y0, y1, z0, z1, holes, mat, tint=(1, 1, 1)):
    """Wall at o = 0 with openings (y0, y1, z0, z1), as few quads as the grid of their edges needs."""
    if FAR: holes = [h for h in holes if (h[1] - h[0])*(h[3] - h[2]) > 14]
    ys = sorted({y0, y1, *[round(h[i], 3) for h in holes for i in (0, 1) if y0 < h[i] < y1]}); zs = sorted({z0, z1, *[round(h[i], 3) for h in holes for i in (2, 3) if z0 < h[i] < z1]})
    for a, b in zip(zs, zs[1:]):
        c = (a + b)/2; hit = [h for h in holes if h[2] < c < h[3]]; free = []
        for p, q in zip(ys, ys[1:]):
            if any(h[0] < (p + q)/2 < h[1] for h in hit): continue
            if free and abs(free[-1][1] - p) < 1e-6: free[-1][1] = q
            else: free.append([p, q])
        for p, q in free: n = 1 if FAR else max(1, round((q - p)/6)); [quad(m, p + (q-p)*k/n, p + (q-p)*(k+1)/n, a, b, 0, mat, tint) for k in range(n)]
def poly_flat(t, pts, z, mat, tint=(1, 1, 1), size=None):
    """Level surface over an outline in world metres."""
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    p = [Vector((x, y, 0)) for x, y in ccw(pts)]; tri = tessellate_polygon([p]); s = size or SIZE.get(mat, 1.); up = lambda f: f if (p[f[1]] - p[f[0]]).cross(p[f[2]] - p[f[0]]).z > 0 else f[::-1]; t.add([(q.x, q.y, z) for q in p], [up(list(f)) for f in tri], mat, tint=tint, uv=[(q.x/s, q.y/s) for q in p])
def hip(t, pts, z, rise, over=.0, mat='tile', tint=(1, 1, 1), gable=False):
    """Hipped (or gabled) tile roof on four corners; the ridge runs along the longer side."""
    p = ccw(pts); p = np.array([p[i] for i in range(4)]); L0, L1 = np.linalg.norm(p[1]-p[0]), np.linalg.norm(p[2]-p[1]); p = p if L0 >= L1 else np.roll(p, -1, 0); L0, L1 = max(L0, L1), min(L0, L1); c = p.mean(0); p = p + (p - c)/np.linalg.norm(p - c, axis=1)[:, None]*over*1.4
    A, B = (p[0] + p[3])/2, (p[1] + p[2])/2; k = 0 if gable else min(.5*L1/L0, .5); R0, R1 = A + (B - A)*k, B + (A - B)*k; P3 = lambda q, h: (q[0], q[1], h); s = SIZE['tile']
    for f in ([(p[0], z), (p[1], z), (R1, z+rise), (R0, z+rise)], [(p[2], z), (p[3], z), (R0, z+rise), (R1, z+rise)], [(p[1], z), (p[2], z), (R1, z+rise)], [(p[3], z), (p[0], z), (R0, z+rise)]):
        q = np.array([P3(*a) for a in f]); e = q[1] - q[0]; e /= np.linalg.norm(e); n = newell(q); g = np.cross(n, e); t.add([tuple(a) for a in q], [list(range(len(q)))], mat if not gable or len(q) == 4 else 'render', tint=tint, uv=[(float((a - q[0]) @ e)/s, float((a - q[0]) @ g)/s) for a in q])
FAILED = []
def each(fs, W, only=None):
    """Run the builders one after the other; one that breaks is reported and the rest still gets built."""
    import time, traceback
    for f in fs:
        if only and f.__name__ not in only: continue
        t = time.time()
        try: f(W); print(f'{f.__name__} {time.time() - t:.1f} s', flush=True)
        except Exception: FAILED.append(f.__name__); print('BROKEN', f.__name__, *traceback.format_exc().splitlines()[-3:], sep='\n   ', flush=True)
