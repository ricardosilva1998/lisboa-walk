# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version of the walls, without Blender: uv run -q --with numpy --with scipy --with shapely python parts/castle/near.py
Reads plan.py (all measured numbers), the pictures of paint.py and the city's ground; writes part.glb (metres, y up as glTF wants) and cache/near.npz for build.py."""
import json, math, re, struct, sys
import numpy as np
import shapely
from shapely.geometry import Polygon, box
import plan
from plan import HERE, unit, TOWERS, WALLS, STAIR, BARBICAN, BRIDGE, TERRACES, POLES, FLAGS, MERLON
from paint import REGION, SIDE, PX, GUT
BLOCKS = json.loads((HERE/'blocks.json').read_text()); G = GUT/PX*SIDE; Z = np.array([0, 0, 1.])
rnd = np.random.default_rng(17)
def sines(seed, n, lo, hi): r = np.random.default_rng(seed); d = r.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; return d*(2*math.pi/np.exp(r.uniform(math.log(lo), math.log(hi), n)))[:, None], r.uniform(0, 6.283, n)
WOB = [sines(i, 7, 2.6, 7) for i in (1, 2, 3)]; TINT = sines(4, 12, 2.2, 14); FINE = sines(5, 10, .8, 2.4)
wave = lambda p, k: np.sin(p @ k[0].T + k[1]).mean(-1)*math.sqrt(2*len(k[1]))
def wobble(p): return np.stack([wave(p, k) for k in WOB], -1)*[.022, .022, .012]                       # old walls: nothing is quite straight; the same place always moves the same way, so nothing tears

unit3 = lambda v: v/np.linalg.norm(v)

GATE = (2.2, 2.65)      # the gate's width and height to the top of the opening
class Near:
    def top(s, x, y):
        """Height of our own floor here (grounds() must have run), else of the city's ground."""
        if not s.floor: s.faces = [P for (u, m), b in s.d.items() if u == 'ground' for P in b[0]]; s.floor = shapely.STRtree([Polygon(P[:, :2]) for P in s.faces])
        z = [P[0, 2] - ((np.array([x, y]) - P[0, :2]) @ n[:2])/n[2] for P in (s.faces[i] for i in s.floor.query(shapely.Point(x, y), 'intersects')) for n in [np.cross(P[1] - P[0], P[2] - P[0])] if abs(n[2]) > 1e-9]; return float(max(z)) if z else float(s.ground(x, y))
    def __init__(s): s.floor = None; s.d = {}; s.ground = plan.city_ground(); s.unit = 'castle'; s.skip = {169453294, '169453294'}      # the way over the gate bridge, which is ours
    def put(s, mat, P, N, uv, col, move=True):
        """One convex face: corners against the clock seen from outside."""
        P = np.asarray(P, float); n = len(P); N = np.broadcast_to(np.asarray(N, float), P.shape); col = np.broadcast_to(np.asarray(col, float), (n, 3)); b = s.d.setdefault((s.unit, mat), [[], [], [], [], []])
        b[0].append(P + wobble(P) if move else P); b[1].append(N); b[2].append(np.asarray(uv, float)); b[3].append(col); b[4].append(n)
    def clear(s, unit_, area):
        """Cut the faces of one unit out of an outline seen from above; what is left of a face keeps its picture and tones."""
        shapely.prepare(area)
        for (u, m), b in s.d.items():
            if u != unit_: continue
            new = [[], [], [], [], []]
            for f in zip(*b):
                P, N, UV, C, n = f; flat = Polygon(P[:, :2])
                if not flat.is_valid or not area.intersects(flat): [k.append(v) for k, v in zip(new, f)]; continue
                if area.covers(flat): continue
                M = np.linalg.lstsq(np.c_[P[:, :2], np.ones(n)], np.c_[P[:, 2], N, UV, C], rcond=None)[0]
                for g in shapely.constrained_delaunay_triangles(flat.difference(area)).geoms:
                    if g.area < 1e-4: continue
                    q = np.array(shapely.geometry.polygon.orient(g).exterior.coords)[:-1]; v = np.c_[q, np.ones(len(q))] @ M; [k.append(w) for k, w in zip(new, (np.c_[q, v[:, 0]], v[:, 1:4], v[:, 4:6], v[:, 6:].clip(0, 1), len(q)))]
            s.d[u, m] = new
    def laid(s, xs, ys):
        """Height of the paving that lies on a grid of points, nan where there is none."""
        H = np.full((len(ys), len(xs)), np.nan); d = xs[1] - xs[0]
        for (u, m), b in s.d.items():
            for P in b[0] if u == 'ground' else ():
                for k in range(1, len(P) - 1):
                    a, e, f = P[0], P[k], P[k + 1]; D = (e[0] - a[0])*(f[1] - a[1]) - (e[1] - a[1])*(f[0] - a[0]); lo, hi = np.minimum(np.minimum(a, e), f), np.maximum(np.maximum(a, e), f); i = slice(max(0, math.ceil((lo[0] - xs[0])/d - 1e-6)), max(0, math.floor((hi[0] - xs[0])/d + 1e-6) + 1)); j = slice(max(0, math.ceil((lo[1] - ys[0])/d - 1e-6)), max(0, math.floor((hi[1] - ys[0])/d + 1e-6) + 1)); x, y = np.meshgrid(xs[i], ys[j])
                    if abs(D) < 1e-9 or not x.size: continue
                    v = ((x - a[0])*(f[1] - a[1]) - (y - a[1])*(f[0] - a[0]))/D; w = ((e[0] - a[0])*(y - a[1]) - (e[1] - a[1])*(x - a[0]))/D; z = np.where((v > -1e-6) & (w > -1e-6) & (v + w < 1 + 1e-6), a[2] + v*(e[2] - a[2]) + w*(f[2] - a[2]), np.nan); H[j, i] = np.fmax(H[j, i], z)
        return H
    def tone(s, P, N=None, low=None, warm=0):
        """Broad light and dark, damp and green near the ground, grey and dark towards the top edges."""
        t = .90 + .055*wave(P, TINT) + .03*wave(P, FINE); c = t[:, None]*[1, 1, 1] + (.018*wave(P[:, [1, 2, 0]], TINT))[:, None]*[1, 0, -1.3]
        if low is not None: k = np.clip(1 - (P[:, 2] - low)/1.1, 0, 1)[:, None]; c = c*(1 - k*np.array([.24, .19, .27]))
        return np.clip(c + warm, .05, 1)
    def lay(s, O, U, V, poly, kind, u0=0., v0=0., low=None, dark=1., move=True, out=0., cell=None):
        """Lay a repeating kind of stone on a flat piece: O + u U + v V, poly in (u, v), any shape. kind 'wall' = cut blocks in the lowest 4 m, rubble above."""
        O, U, V = (np.asarray(q, float) for q in (O, U, V)); N = np.cross(U, V); N /= np.linalg.norm(N); poly = poly if isinstance(poly, shapely.Geometry) else Polygon(poly); x, y, w, h = REGION[{'wall': 'rubble', 'head': 'foot'}.get(kind, kind)]; moves = kind in ('wall', 'rubble', 'ashlar'); W, H = w, h; nx, ny = max(1, round(W/(cell or 2))), max(1, round(H/(cell or 2))); cw, ch = W/nx, H/ny; a0, b0, a1, b1 = (0, 0, 0, 0) if poly.is_empty else poly.bounds
        shapely.prepare(poly)
        for i in range(math.floor((a0 + u0)/cw), math.ceil((a1 + u0)/cw)):
            for j in range(math.floor((b0 + v0)/ch), math.ceil((b1 + v0)/ch)):
                c = box(i*cw - u0, j*ch - v0, (i + 1)*cw - u0, (j + 1)*ch - v0); c = c if poly.contains(c) else poly.intersection(c)
                if c.is_empty or c.area < 1e-4: continue
                R = REGION['foot'] if kind == 'wall' and 0 <= (j*ch) < H else (x, y, w, h)
                for g in getattr(c, 'geoms', [c]):
                    if g.geom_type != 'Polygon' or g.area < 1e-4: continue
                    parts = [g] if abs(g.convex_hull.area - g.area) < 1e-6 and not g.interiors else [t for t in shapely.constrained_delaunay_triangles(g).geoms]
                    for t in parts:
                        q = np.array(shapely.geometry.polygon.orient(t).exterior.coords)[:-1]; P = O + q[:, :1]*U + q[:, 1:]*V + N*out; f = (q + [u0, v0] - [i*cw, j*ch])/[W, H] + [((i + ((j//ny)*3 % nx)*moves) % nx)/nx, (j % ny)/ny]; f = np.where([False, kind == 'head'], 1 - f, f)      # each row of pictures starts somewhere else, so nothing stands above itself
                        s.put('stone', P, N, (np.array(R[:2]) + G + f*(np.array(R[2:]) - 2*G))/SIDE, s.tone(P, N, low)*dark, move)
    def quad(s, P, kind, rect, dark=1., move=True, low=None):
        """One picture piece rect = (x, y, w, h in the kind's own metres) on four corners, against the clock from lower left."""
        P = np.asarray(P, float); N = np.cross(P[1] - P[0], P[2] - P[0]); N /= np.linalg.norm(N) + 1e-12; X, Y, W, H = REGION[kind]; x, y, w, h = rect; f = np.array([(x, y), (x + w, y), (x + w, y + h), (x, y + h)])/[W, H]; s.put('stone', P, N, (np.array([X, Y]) + G + f*(np.array([W, H]) - 2*G))/SIDE, s.tone(P, N, low)*dark, move)
    def block(s, P, long=.7, dark=1.):
        """One cut stone from the sheet, the one whose length fits best."""
        best = sorted(BLOCKS, key=lambda b: abs(b[2] - long) + .02*rnd.uniform())[:8]; b = best[rnd.integers(len(best))]; k = rnd.uniform(.88, 1.03)*dark; r = (b[0] + .004, b[1] + .004, b[2] - .008, b[3] - .008); s.quad(P, 'blocks', r if rnd.uniform() < .5 else (r[0] + r[2], r[1], -r[2], r[3]), k)
    def stain(s, a, t, n, z, wide, long):
        """A dark water run on a wall: a = its middle at the top, t along the wall, n outwards."""
        i = rnd.integers(4)/4; m = rnd.uniform() < .5; o = np.asarray(n)*.02; a = np.asarray(a); q = [a - t*wide/2 + o, a + t*wide/2 + o]; P = [(*q[0], z - long), (*q[1], z - long), (*q[1], z), (*q[0], z)]; u = [(i + .25*m, 0), (i + .25*(1 - m), 0), (i + .25*(1 - m), 1), (i + .25*m, 1)]; s.put('stain', P, (*n, 0), u, (1, 1, 1))

    # ---------- pieces
    def face(s, a, b, z0, z1, low, holes=(), kind='wall', u0=None, dark=1., out=0., base=None, cuts=()):
        """Upright wall from a to b, seen with a on the left. z0, z1: height or (at a, at b); low = where the ground meets it; holes = (middle along the wall, width, floor, height to the top of the arch)."""
        a, b, L, t, m = unit(a, b); p, q = z0 if np.ndim(z0) else (z0, z0); r, u = z1 if np.ndim(z1) else (z1, z1); poly = Polygon([(0, p - low), (L, q - low), (L, u - low), (0, r - low)])
        for c, w, f, h in holes: poly = poly.difference(Polygon(s.arch(c, w, f - low, h)))
        for c0, y0, c1, y1 in cuts: poly = poly.difference(box(c0, y0 - low, c1, y1 - low))
        s.lay((*a, low), (*t, 0), Z, poly, kind, (a @ t) % 16 if u0 is None else u0, 0 if base is None else low - base, low=low, dark=dark, out=out)
    def slit(s, a, t, n, c, z, w=.15, h=.95, deep=.42):
        """An arrow slit with depth: narrow outside, dark behind; returns what to cut out of the face."""
        P = lambda x, y, d: (*(np.asarray(a) + t*x - n*d), y); x0, x1, y0, y1 = c - w/2, c + w/2, z, z + h
        for q in ([P(x0, y0, 0), P(x0, y0, deep), P(x0, y1, deep), P(x0, y1, 0)], [P(x1, y0, deep), P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, deep)], [P(x0, y0, 0), P(x1, y0, 0), P(x1, y0, deep), P(x0, y0, deep)], [P(x0, y1, deep), P(x1, y1, deep), P(x1, y1, 0), P(x0, y1, 0)]): s.quad(q, 'ashlar', (1, 1, math.dist(q[0], q[1]), math.dist(q[1], q[2])), .55)
        s.quad([P(x0, y0, deep), P(x1, y0, deep), P(x1, y1, deep), P(x0, y1, deep)], 'iron', (.2, .1, w, .6), .12); return x0, y0, x1, y1
    def high(s, a, b, z0, z1, low, base, cut, holes, blocks, cuts=()):
        """A tower's side: cut blocks below, rubble, cut blocks again from cut upwards, each change ragged; blocks = cut stone all the way."""
        if blocks: return s.face(a, b, z0, z1, low, holes, 'ashlar', base=base, cuts=cuts)
        e = [z0, max(z0, base + 1.3)]; e += [max(e[1], base + 5.3, cut - 4), max(e[1], cut), z1]
        for lo, hi, kind, b0 in zip(e, e[1:], ('ashlar', 'wall', 'head', 'ashlar'), (base, base + 1.3, cut - 4, cut)):
            if hi - lo > .01: s.face(a, b, lo, hi, low, holes, kind, base=b0, cuts=cuts)
        A, B, L, t, m = unit(a, b); n = np.array([t[1], -t[0], 0.]); ta = np.array([*t, 0.])          # single cut stones over each change, else it is a ruled line
        for z in e[1:-1]:
            x = rnd.uniform(0, .5)
            while x < L - .3:
                w = rnd.uniform(.3, .7); w = min(w, L - x); y0, y1 = z - rnd.uniform(.08, .32), z + rnd.uniform(.08, .32)
                if y0 > max(low, z0 if np.ndim(z0) == 0 else max(z0)) + .1 and not any(c - cw/2 - w < x < c + cw/2 and f - .5 < y1 and y0 < f + h + .5 for c, cw, f, h in holes): s.block([np.array([*A, 0.]) + ta*(x + i) + n*.012 + Z*y for i, y in ((0, y0), (w, y0), (w, y1), (0, y1))], w)
                x += w + rnd.uniform(.05, .5)
    def rag(s, c, w, y0, y1, row=.066):
        """Outline of a brick patch: its edges jump by whole bricks every few rows."""
        left, right = [], []; y = y0; dl = dr = 0
        while y < y1 - .02:
            e = min(y1, y + row*rnd.integers(1, 5)); dl, dr = (.6*d + rnd.uniform(-.17, .17) for d in (dl, dr)); x0, x1 = c - w/2 + dl, c + w/2 + dr
            if x1 - x0 < .1: x0, x1 = c - .05, c + .05
            left += [(x0, y), (x0, e)]; right += [(x1, y), (x1, e)]; y = e
        return Polygon(right + left[::-1]).buffer(0)
    def render(s, p, q, zz, losses, deep=.045, band=.85):
        """Old plaster on the parapet: bricks under it, large pieces fallen off, the lower edge broken; the plaster has a thickness."""
        p, q, L, t, m = unit(p, q); h0, h1 = zz; O = (*p, h0); U = (*t, (h1 - h0)/L); n = -m; x = np.r_[0, np.sort(rnd.uniform(.1, L - .1, round(L/.42))), L]; y = -band - .04 + np.cumsum(rnd.normal(0, .05, len(x))); y = np.clip(y - np.linspace(y[0] + band, y[-1] + band, len(x)), -band - .22, -band + .16)
        body = Polygon([(L, 0), (0, 0), *zip(x, y)]); s.lay(O, U, Z, [(0, -band - .02), (L, -band - .02), (L, 0), (0, 0)], 'brick', rnd.uniform(0, 3), dark=.95)
        for c, w, y0, y1 in losses:
            body = body.difference(s.rag(c + w/2, w, y0, y1)).difference(s.rag(c + w/2 + rnd.uniform(-.4, .4), w*.55, y0 - .16, y1 + .1))      # broken along the courses of the brick
        for g in getattr(body, 'geoms', [body]):
            if g.area < .02: continue
            g = shapely.geometry.polygon.orient(g); s.lay(O, U, Z, g, 'plaster', (p @ t) % 4.8, 1.2, out=deep)
            for line in (g.exterior, *g.interiors):
                for (x0, y0), (x1, y1) in zip(line.coords, line.coords[1:]):
                    if y0 > -.01 and y1 > -.01: continue
                    P = lambda x_, y_, d: np.array(O) + np.array(U)*x_ + Z*y_ + np.array([*n, 0])*d; s.quad([P(x0, y0, 0), P(x1, y1, 0), P(x1, y1, deep), P(x0, y0, deep)], 'plaster', (1, 1, max(math.hypot(x1 - x0, y1 - y0), .02), deep), .80)
    def rise(s, w, h): return .55 if (w, h) == GATE else w/2
    def arch(s, c, w, f, h, n=10): r = w/2; up = s.rise(w, h); return [(c - r, f - .02), (c + r, f - .02)] + [(c + r*math.cos(k), f + h - up + up*abs(math.sin(k))**(1 if up == r else .6)) for k in np.linspace(0, math.pi, n + 1)]
    def passage(s, a, b, holes, thick, kind='ashlar', ring=(1, 1), dark=.8):
        """Jambs and vault through the wall for each hole of face a -> b, and cut stones round the opening on both sides; thick = depth behind the face."""
        a, b, L, t, m = unit(a, b)
        for c, w, f, h in holes:
            line = s.arch(c, w, f, h); line = line[1:] + line[:1]; P = lambda q, d: np.array([*(a + t*q[0] + m*d), q[1]]); run = 0
            for p, q in zip(line, line[1:]):
                n = math.dist(p, q); k = max(1, round(thick/1.2)); 
                for i in range(k): d0, d1 = thick*i/k - .05*(i == 0), thick*(i + 1)/k + .05*(i == k - 1); s.quad([P(q, d0), P(q, d1), P(p, d1), P(p, d0)], 'rubble' if (w, h) == GATE else 'ashlar', (max(d0, 0) % 3.4, run % 3.4, d1 - d0, n), dark)
                run += n
            r = w/2; top = f + h - r
            for side, on in zip((0, 1), ring):
                if not on or (w, h) == GATE: continue
                o = lambda x, z: np.array([*(a + t*x + m*(-.010 if side == 0 else thick + .010)), z]); fl = (lambda q: q) if side == 0 else (lambda q: [q[1], q[0], q[3], q[2]])
                nv = max(7, round(math.pi*(r + .2)/.36) | 1)
                for i in range(nv): k0, k1 = math.pi*i/nv, math.pi*(i + 1)/nv; R = r + .42 + .05*(i % 2); s.block(fl([o(c + R*math.cos(k1), top + R*math.sin(k1)), o(c + r*math.cos(k1), top + r*math.sin(k1)), o(c + r*math.cos(k0), top + r*math.sin(k0)), o(c + R*math.cos(k0), top + R*math.sin(k0))][::-1]) if False else fl([o(c + r*math.cos(k1), top + r*math.sin(k1)), o(c + r*math.cos(k0), top + r*math.sin(k0)), o(c + R*math.cos(k0), top + R*math.sin(k0)), o(c + R*math.cos(k1), top + R*math.sin(k1))]), .45)
                z = f; j = 0
                while z < top - .05:
                    e = min(top, z + rnd.uniform(.30, .38)); e = top if top - e < .15 else e
                    for sg in (-1, 1): wd = (.34, .62)[(j + (sg > 0)) % 2]; x0, x1 = sorted((c + sg*r, c + sg*(r + wd))); s.block(fl([o(x0, z), o(x1, z), o(x1, e), o(x0, e)]), wd)
                    z = e; j += 1
    def shut(s, a, b, hole, deep, kind='wood', dark=1.):
        """Close an opening of face a -> b, deep metres behind the face."""
        a, b, L, t, m = unit(a, b); s.lay((*(a + m*deep), 0), (*t, 0), Z, s.arch(*hole), kind, .0, 0, dark=dark, move=False, cell=1.0)
    def lathe(s, x, y, z, line, kind='ashlar', sides=12, dark=1., turn=0.):
        """Round (or many-sided) body from (radius, height) pairs, bottom to top."""
        c = [np.array([math.cos(k), math.sin(k)]) for k in np.arange(sides + 1)*2*math.pi/sides + turn]
        for (r0, h0), (r1, h1) in zip(line, line[1:]):
            for k in range(sides):
                P = [(x + c[k][0]*r0, y + c[k][1]*r0, z + h0), (x + c[k + 1][0]*r0, y + c[k + 1][1]*r0, z + h0), (x + c[k + 1][0]*r1, y + c[k + 1][1]*r1, z + h1), (x + c[k][0]*r1, y + c[k][1]*r1, z + h1)]
                if r1 < 1e-3: P = P[:3]
                elif r0 < 1e-3: P = [P[0], P[2], P[3]]
                N = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])); N = N/(np.linalg.norm(N) + 1e-12); X, Y, W, H = REGION[kind]; w = 6.283*max(r0, r1)/sides; f = np.array([(k*w, h0), (k*w + w, h0), (k*w + w, h1 + abs(r1 - r0)), (k*w, h1 + abs(r1 - r0))])[:len(P)]; f = np.minimum(f + .13, [W*.98, H*.98])
                if sides >= 8: nn = [np.array([*(c[k + q]*(math.hypot(N[0], N[1]))), N[2]]) for q in (0, 1, 1, 0)][:len(P)]
                else: nn = N
                s.put('stone', P, nn, (np.array([X, Y]) + G + f*(np.array([W, H]) - 2*G)/[W, H])/SIDE, s.tone(np.array(P))*dark, False)
    def merlon(s, a, t, m, wide, thick, z0, z1, kind='merlon'):
        """One tooth of the battlement: a = its near left corner on the outer edge, t along, m inwards."""
        plain = kind == 'plaster'; z1 = z1 + rnd.normal(0, .025 if plain else .055); u0 = rnd.uniform(0, 3.2); base = np.array([a, a + t*wide, a + t*wide + m*thick, a + m*thick]); c = base.mean(0); W = REGION[kind][3]; H = z1 - z0; lean = rnd.normal(0, .008 if plain else .018, (4, 2)); lost = np.where(rnd.uniform(size=4) < (.05 if plain else .20), rnd.uniform(.06, .20, 4), 0) + rnd.uniform(0, .02, 4)
        ring = [np.c_[base, [z0]*4]] + [np.c_[base + lean + (c - base)/np.linalg.norm(c - base, axis=1)[:, None]*(e + lost[:, None]*f), z1 - d - lost*g] for e, d, f, g in ((.004, .07, .15, 1.), (.018, .018, .55, .75), (.06, 0, .8, .45))]
        for lo, hi, v0, v1 in ((0, 1, 0, H - .07), (1, 2, H - .07, H - .015), (2, 3, H - .015, H + .03)):
            for i in range(4): j = (i + 1) % 4; L = (wide, thick)[i % 2]; k = (W - H - .08 if not plain else 1.) + v0; s.quad([ring[lo][i], ring[lo][j], ring[hi][j], ring[hi][i]], kind, (u0 + (0, .9)[i % 2], k, L, v1 - v0), (.98 if lo == 0 else .90)*(1 if not plain else (1, .82, .74)[lo]))
        s.quad(ring[3], kind, (u0, W - .5, wide, .45), .84)
    def teeth(s, a, b, z, high, wide, gap, thick, corner, kind='merlon'):
        """Battlement along a -> b, outside on the right hand. z = sill height, one or (at a, at b)."""
        a, b, L, t, m = unit(a, b); n = max(1, round((L - wide)/(wide + gap))) if corner else max(1, round(L/(wide + gap))); z0, z1 = z if np.ndim(z) else (z, z); gaps = []
        for i in range(n + 1 if corner else n):
            c = i*(L - wide)/n if corner else (i + .5)*L/n - wide/2; k = (c + wide/2)/L; h = z0 + (z1 - z0)*k; out = .045*(kind == 'plaster'); s.merlon(a + t*c - m*out, t, m, wide*(rnd.uniform(.97, 1.02) if corner or out else rnd.uniform(.88, 1.08)), thick + out, h - .03 - abs(z1 - z0)/L*wide*.55, h + high, kind); gaps.append((c + wide + ((L - wide)/n - wide if corner else L/n - wide)/2, h))
        return [g for g in gaps if g[0] < L]
    def wall(s, a, b, l, r, foot, z, sides='', doors=(), low=None, sill=None, high=None, thick=None, wide=None, gap=None, kind='wall', cap='slab', parapet=None, teeth='merlon', ends=True, rail=True, stains=.8, gaps=(), losses=()):
        """A wall with a walk on top along a -> b, l and r metres to each side; battlement on sides L and R; doors = (middle, width, floor, height)."""
        w, g, si, hi = MERLON['wall']; sill, high, thick, wide, gap = (d if v is None else v for v, d in ((sill, si), (high, hi), (thick, MERLON['thick']), (wide, w), (gap, g))); a, b, L, t, m = unit(a, b); z0, z1 = z if np.ndim(z) else (z, z); f0, f1 = foot if np.ndim(foot) else (foot, foot)
        A = {'R': (a - m*r, b - m*r), 'L': (b + m*l, a + m*l)}; W = l + r
        for side, (p, q) in A.items():
            up = sill if side in sides else 0; h = [(c if side == 'R' else L - c, w_, f, hh) for c, w_, f, hh in doors]; zz = (z0 + up, z1 + up) if side == 'R' else (z1 + up, z0 + up); ff = (f0, f1) if side == 'R' else (f1, f0); gl = s.lowest(p, q, -1) if low is None else low
            if parapet and side in sides: s.face(p, q, ff, (zz[0] - up - .85 + sill, zz[1] - up - .85 + sill), gl, h, kind); s.render(p, q, zz, losses)
            else:
                n_ = -unit(p, q)[4]; T = unit(p, q)[3]; cuts = [s.slit(p, T, n_, c, zz[0] + (zz[1] - zz[0])*c/L - .80, .10, .62) for c in np.arange(2.2 + rnd.uniform(0, 1), L - 1, 4.1)] if side in sides and L > 6 else []; s.face(p, q, ff, zz, gl, h, kind, cuts=cuts)
            if side == 'R' and h: s.passage(p, q, h, W)
            if side in sides:
                n_ = -unit(p, q)[4]; T = unit(p, q)[3]; inner = p - n_*thick, q - n_*thick; s.face(inner[1], inner[0], (zz[1] - sill - .03, zz[0] - sill - .03), zz[::-1], zz[0] - sill - 6, (), parapet or 'rubble', dark=.93); s.lay((*p, zz[0]), (*T, (zz[1] - zz[0])/L), (*-n_, 0), [(0, 0), (L, 0), (L, thick), (0, thick)], 'slab', rnd.uniform(0, 4), dark=.88)
                for e, sg, zt in ((p, 1, zz[0]), (q, -1, zz[1])): s.face(*((e - n_*thick, e) if sg > 0 else (e, e - n_*thick)), zt - sill - .03, zt, zt - 7, (), parapet or 'rubble')      # the parapet's two ends
                for c, hh in s.teeth(p, q, zz, high, wide, gap, thick, False, teeth):
                    if rnd.uniform() < stains: s.stain(p + T*c, T, n_, hh + .02, rnd.uniform(.5, 1.3), min(rnd.uniform(1.6, 5.5), hh - gl))
            elif rail and W >= 1.5 and 'LR'.replace(side, '') in sides:
                o = m*(l - .1) if side == 'L' else -m*(r - .1); at = 0
                for g0, g1 in (*gaps, (L, L)):
                    if g0 - at > .4: s.rail([(*(a + o + t*c), z0 + (z1 - z0)*c/L) for c in (at, g0)])
                    at = g1
        s.lay((*(a - m*r), z0), (*t, (z1 - z0)/L), (*m, 0), [(0, 0), (L, 0), (L, W), (0, W)], cap, rnd.uniform(0, 4))
        if ends:
            for p, q, f, zt in ((b - m*r, b + m*l, f1, z1), (a + m*l, a - m*r, f0, z0)): s.face(p, q, f, zt, s.lowest(p, q, -1), (), kind)
    def lowest(s, a, b, side=-1):
        """Lowest ground at the foot of a face (outside is on the right of a -> b)."""
        a, b, L, t, m = unit(a, b); return min(float(s.ground(*(a + t*L*k - m*.4))) for k in np.linspace(.03, .97, 7)) - .05
    def bar(s, a, b, r=.02, sides=6, kind='iron', dark=.9):
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d = (b - a)/L; x = np.cross(d, Z if abs(d[2]) < .9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x); c = [x*math.cos(k) + y*math.sin(k) for k in np.arange(sides + 1)*2*math.pi/sides]; X, Y, W, H = REGION[kind]; w, h = .1, min(L, .5)
        for p, q in zip(c, c[1:]): s.put('stone', [a + p*r, a + q*r, b + q*r, b + p*r], [p, q, q, p], (np.array([X, Y]) + G + np.array([(.1, .1), (.1 + w, .1), (.1 + w, .1 + h), (.1, .1 + h)]))/SIDE, np.broadcast_to(dark, (4, 3)) if np.ndim(dark) else (dark,)*3, False)
    def rail(s, line, high=1.0):
        old, s.unit = s.unit, 'rail'                                                                  # its own mesh: near.js does not count rails as walls
        for a, b in zip(line, line[1:]):
            a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, round(L/1.9))
            for i in range(n + 1): p = a + (b - a)*i/n; s.bar(p, p + Z*high, .021); s.lathe(*p, [(.0, high - .036), (.031, high - .012), (.031, high + .012), (.0, high + .036)], 'iron', 6, .9); s.lathe(*p, [(.05, -.01), (.05, .012), (0, .014)], 'iron', 6, .8)
            for h in (high, high*.52): s.bar(a + Z*h, b + Z*h, .021 if h == high else .015)
        s.unit = old
    def rope(s, line, high=.55):
        """A low fence: wooden posts and a rope that hangs a little."""
        old, s.unit = s.unit, 'rail'
        for a, b in zip(line, line[1:]):
            a, b = np.array(a, float), np.array(b, float); n = max(1, round(math.dist(a, b)/2.3)); P = [np.array([*(a + (b - a)*i/n), s.top(*(a + (b - a)*i/n))]) for i in range(n + 1)]
            for p in P: s.bar(p - Z*.2, p + Z*high + [*rnd.normal(0, .02, 2), 0], .04, 7, 'plaster', np.array([.86, .74, .58])); s.lathe(*(p + Z*high), [(.04, -.01), (.03, .02), (0, .025)], 'plaster', 7, .9)
            for p, q in zip(P, P[1:]):
                c = [p + (q - p)*k + Z*(high - .07 - .5*k*(1 - k)) for k in np.linspace(0, 1, 7)]; [s.bar(u, v, .013, 5, 'plaster', 1.25) for u, v in zip(c, c[1:])]
        s.unit = old
    def tuft(s, p, size, cell, cards, tone, lean=.12):
        """Upright crossed pictures of one plant; cell 2 = fescue, 3 = wild grass. All leaves are lit from above."""
        a0 = rnd.uniform(0, 3.14)
        for k in range(cards):
            a = a0 + k*math.pi/cards; x = np.array([math.cos(a), math.sin(a), 0])*size/2; up = Z*size*rnd.uniform(.72, .95) + [*rnd.normal(0, lean*size, 2), 0]; p = np.asarray(p, float); u, v = cell % 2*.5, .5 - cell//2*.5; e = .004; o = rnd.uniform(-.1, .1)*size*np.array([-x[1], x[0], 0])/size
            s.put('leaf', [p + o - x, p + o + x, p + o + x + up, p + o - x + up], np.array([[*(q*.8/size), 1.] for q in (-x[:2], x[:2], x[:2], -x[:2])]), [(u + e, v + e), (u + .5 - e, v + e), (u + .5 - e, v + .46), (u + e, v + .46)], np.clip(np.array([.46 if cell == 2 else .62]*2 + [1.05]*2)[:, None]*tone, 0, 1)*np.ones(3), False)
    def soil(s, x, y, r):
        """Earth and soft shade on the ground round a trunk or a post."""
        g = np.linspace(-r, r, 3); a = rnd.uniform(0, 6.28); c, d = math.cos(a), math.sin(a); at = lambda u, v: ((q := (x + c*u - d*v, y + d*u + c*v)), (*q, s.top(*q) + .012))[1]
        for i in range(2):
            for j in range(2): s.put('soil', [at(g[i], g[j]), at(g[i + 1], g[j]), at(g[i + 1], g[j + 1]), at(g[i], g[j + 1])], Z, [(k/2, l/2) for k, l in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))], (1, 1, 1), False)
    def steps(s, a, b, wide, z0, z1, foot, n=None):
        """A straight stair from a (at z0) up to b (at z1), wide to the left of the line, closed down to foot."""
        a, b, L, t, m = unit(a, b); n = n or max(2, round((z1 - z0)/.175)); d, h = L/n, (z1 - z0)/n
        for i in range(n):
            p, q, z = a + t*d*i, a + t*d*(i + 1), z0 + h*(i + 1); u = rnd.uniform(0, 3); s.quad([(*(p + m*wide), z - h), (*p, z - h), (*p, z), (*(p + m*wide), z)], 'slab', (u, .1, wide, h), .80); s.quad([(*p, z), (*q, z), (*(q + m*wide), z), (*(p + m*wide), z)], 'slab', (u, .3, d, wide), 1.)
        for off, flip in ((0, False), (wide, True)):
            P = [(*(a + m*off), foot), (*(b + m*off), foot)]; poly = [(0, foot), (L, foot), (L, z1)] + [c for i in range(n - 1, -1, -1) for c in ((d*i, z0 + h*(i + 1)), (d*i, z0 + h*i))]
            if flip: s.lay((*(b + m*off), 0), (*-t, 0), Z, [(L - u, v) for u, v in poly][::-1], 'rubble', 1.3, dark=.95)
            else: s.lay((*a, 0), (*t, 0), Z, poly, 'rubble', 2.1, dark=.95)
    def box(s, q, z0, z1, kind='ashlar', top='slab', dark=1., low=None):
        """An upright body on a flat outline against the clock."""
        for a, b in zip(q, q[1:] + q[:1]): s.face(a, b, z0, z1, z0 if low is None else low, (), kind, dark=dark)
        q = np.array(q, float); o = q[0]; t = (q[1] - o)/np.linalg.norm(q[1] - o); m = np.array([-t[1], t[0]]); s.lay((*o, z1), (*t, 0), (*m, 0), [((p - o) @ t, (p - o) @ m) for p in q], top, rnd.uniform(0, 4), dark=dark)
    def cover(s, areas, by_kind, inside, lift=.03, cell=4.0):
        """Paving laid on the city's own ground triangles: areas = (outline, material) first, elsewhere inside the outline by the city's kind of ground."""
        import city
        x0, y0, x1, y1 = inside.bounds; T, K, W = city.ground(x0, y0, x1, y1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; todo = [((Polygon(o) if isinstance(o, list) else o).buffer(0), m) for o, m in areas]; rest = inside.difference(shapely.unary_union([p for p, _ in todo])); shapely.prepare(rest); e = 1.2
        def slope(p): d = np.array([float(s.ground(p[0] - e, p[1])) - float(s.ground(p[0] + e, p[1])), float(s.ground(p[0], p[1] - e)) - float(s.ground(p[0], p[1] + e)), 2*e]); return d/np.linalg.norm(d)
        edge_ = shapely.LineString([*TERRACES['west'][0], *TERRACES['park'][0], *TERRACES['square'][0]])      # scraps of the city's ground hang on the terrace wall
        for t, k, nn, way in zip(T, K, n, W):
            if nn[2] < .3 or way in s.skip or (t[:, 2].mean() > float(s.ground(*t[:, :2].mean(0))) + .5 and edge_.distance(shapely.Point(t[:, :2].mean(0))) < 3): continue                                                  # asphalt lies a kerb lower in the city; here all is one level (.16)
            tri = Polygon(t[:, :2]); jobs = [(p, m) for p, m in todo if p.intersects(tri)] + ([(rest, by_kind[k])] if k in by_kind and rest.intersects(tri) else [])
            for area, mat in jobs:
                g0 = tri.intersection(area); a0, b0, a1, b1 = g0.bounds
                for i in range(math.floor(a0/cell), math.ceil(a1/cell)):
                    for j in range(math.floor(b0/cell), math.ceil(b1/cell)):
                        c = g0.intersection(box(i*cell, j*cell, (i + 1)*cell, (j + 1)*cell))
                        for g in getattr(c, 'geoms', [c]):
                            if g.geom_type != 'Polygon' or g.area < 1e-3: continue
                            for f in ([g] if abs(g.convex_hull.area - g.area) < 1e-6 and not g.interiors else shapely.constrained_delaunay_triangles(g).geoms):
                                q = np.array(shapely.geometry.polygon.orient(f).exterior.coords)[:-1]; z = t[0, 2] + (.16 if k == 'asphalt' else 0) - ((q - t[0, :2]) @ nn[:2])/nn[2]; g_ = (q[:, 0] > 480.9) & (q[:, 0] < 484.9) & (q[:, 1] > -186) & (q[:, 1] < -180.3); z = np.where(g_, np.minimum(z, 84.24 + .25*np.maximum(q[:, 1] + 183.4, 0)), z)      # the city's ground humps up in the gate's passage
                                P = np.c_[q, z + lift]; N = np.array([slope(p) for p in q])*.7 + nn*.3; N /= np.linalg.norm(N, axis=1)[:, None]; down = -nn[:2]/(np.linalg.norm(nn[:2]) + 1e-9); along = np.array([-down[1], down[0]])
                                if nn[2] < .78 and mat != 'grass': u_ = np.array([*along, 0]); v_ = np.cross(nn, u_); o_ = np.array([*q[0], z[0] + lift]); s.lay(o_, u_, v_, Polygon([((p_ - o_) @ u_, (p_ - o_) @ v_) for p_ in np.c_[q, z + lift]]), 'rubble', q[0] @ along % 8, 0, dark=.85, move=False); continue
                                uv = q if nn[2] > .93 else np.c_[q @ along, q @ down/nn[2]]; s.put(mat, P, N, uv/{'grass': 3}.get(mat, 4), s.tone(P)*(1.04 if mat != 'grass' else 1.0), False)

    def tower(s, name, q, floor, sill, top, kind, doors={}, up_from=None):
        """Four faces with cut corner stones, a floor behind the battlement; kind: open, hip (tiled roof) or the number of the side without parapet."""
        q = [np.array(p, float) for p in q]; th = MERLON['thick']; tw, tg = MERLON['tower']; lows = [s.lowest(q[i], q[(i + 1) % 4]) for i in range(4)]; base = min(lows); blocks = name in ('keep', 'west')
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; up = sill if i != kind else floor; L = math.dist(a, b); t = (b - a)/L; n = np.array([t[1], -t[0]]); h = [d[:4] for d in doors.get(i, ())]; cut = up_from or floor - 1.5; cuts = [s.slit(a, t, n, L/2 + rnd.uniform(-.4, .4), floor - 3.2)] if kind != 'hip' else []; s.high(a, b, lows[i] - 1.6, up, lows[i], base, cut, h, blocks or up - base < 7, cuts)
            if h: s.passage(a, b, h, .75, ring=(1, 0), dark=.7)
            for d in doors.get(i, ()): s.shut(a, b, d[:4], .7, *d[4:])
        for i in range(4):                                                                                 # corner stones, long and short in turn on the two sides
            p, a, b = q[i], q[i - 1], q[(i + 1) % 4]; u, v = (p - a)/math.dist(p, a), (b - p)/math.dist(p, b); nu, nv = np.array([u[1], -u[0]]), np.array([v[1], -v[0]]); z = min(lows[i - 1], lows[i]) - .3; j = i; top_ = sill if kind != i and kind != (i - 1) % 4 else floor
            while z < top_ - .02:
                e = min(top_, z + rnd.uniform(.29, .37)); e = top_ if top_ - e < .15 else e; w1, w2 = [(1.08, .54), (.54, 1.08)][j % 2]; w1, w2 = w1*rnd.uniform(.8, 1.15), w2*rnd.uniform(.8, 1.15); d = (.92 if z < lows[i] + .6 else 1)*rnd.uniform(.9, 1.06); o = rnd.uniform(.008, .034); corner = p + (nu + nv)*o/(1 + nu @ nv)
                s.block([(*(p + nu*o - u*w1), z), (*corner, z), (*corner, e), (*(p + nu*o - u*w1), e)], w1, d); s.block([(*corner, z), (*(p + nv*o + v*w2), z), (*(p + nv*o + v*w2), e), (*corner, e)], w2, d)
                if rnd.uniform() < .5: x_ = rnd.uniform(.45, .8); s.block([(*(p + nu*.007 - u*(w1 + x_)), z), (*(p + nu*.007 - u*w1), z), (*(p + nu*.007 - u*w1), e), (*(p + nu*.007 - u*(w1 + x_)), e)], x_, d*rnd.uniform(.88, 1))      # the corner reaches into the wall unevenly
                if rnd.uniform() < .5: x_ = rnd.uniform(.45, .8); s.block([(*(p + nv*.007 + v*w2), z), (*(p + nv*.007 + v*(w2 + x_)), z), (*(p + nv*.007 + v*(w2 + x_)), e), (*(p + nv*.007 + v*w2), e)], x_, d*rnd.uniform(.88, 1))
                z = e; j += 1
        c = np.mean(q, 0)
        if kind == 'hip':
            e = [c + (p - c)*(1 + .5/math.dist(p, c)) for p in q]; zt = sill - .13; col = lambda k: (.02 + .2*(k % 15), .16)
            s.quad([(*p, zt) for p in e[::-1]], 'wood', (.05, .05, 1.4, .6), .55)                          # closed from below
            def roll(P, Q, side, up, r, dark):                                                              # a row of round cover tiles from P up to Q
                L = np.linalg.norm(Q - P); m_ = max(1, math.ceil(L/1.4)); X, Y, W, H = REGION['roof']; k = rnd.integers(15); ang = np.linspace(0, math.pi, 5); N = [side*math.cos(w) + up*math.sin(w) for w in ang]
                for g in range(m_):
                    A, B = P + (Q - P)*g/m_, P + (Q - P)*(g + 1)/m_
                    for w in range(4): s.put('stone', [A + N[w]*r, A + N[w + 1]*r, B + N[w + 1]*r, B + N[w]*r], [N[w], N[w + 1], N[w + 1], N[w]], (np.array([X, Y]) + G + np.array([(col(k)[0] + .04*w, .02), (col(k)[0] + .04*w + .04, .02), (col(k)[0] + .04*w + .04, .02 + L/m_), (col(k)[0] + .04*w, .02 + L/m_)]))/SIDE, np.full(3, dark)*[1, .97, .93], False)
                for w in (0, 1): s.quad([P + N[w]*r, P + N[3 - w]*r, P + N[4 - w]*r, P + N[w + 1]*r][:4] if False else [P + N[0]*r, P + N[4]*r, P + N[3]*r, P + N[1]*r] if w == 0 else [P + N[1]*r, P + N[3]*r, P + N[2]*r, P + N[2]*r], 'roof', (.03, .03, .14, .1), .45, False)
            for i in range(4):
                a, b = e[i], e[(i + 1) % 4]; L = math.dist(a, b); t = (b - a)/L; n = np.array([t[1], -t[0]]); x = (c - a) @ t; foot = a + t*x; V = np.array([*(c - foot), top - sill]); D = np.linalg.norm(V); V /= D; T = np.array([*t, 0]); N = np.cross(T, V); O = np.array([*a, sill])
                s.lay(O, T, V, [(0, 0), (L, 0), (x, D)], 'roof', cell=1.6, dark=.62, move=False); s.quad([(*a, zt), (*b, zt), (*b, sill), (*a, sill)], 'wood', (.1, .1, 1.2, .13), .7, False); n_ = round(L/.235)
                for k in range(n_): w = (k + .5)*L/n_; run = D*(w/x if w < x else (L - w)/(L - x)); run > .15 and roll(O + T*w - V*.05, O + T*w + V*run, T, N, .078, rnd.uniform(.84, 1.06))
                P, Q = np.array([*a, sill]) + Z*.03, np.array([*c, top]) + Z*.05; d = unit3(Q - P); side = unit3(np.cross(Z, d)); roll(P - d*.04, Q, -side, unit3(np.cross(d, -side))*np.sign(np.cross(d, -side)[2]), .115, .98)      # the ridge over each corner
                for g in (1, -1):                                                                          # bedded in mortar down to the tiles on both sides, or the sky shows under it
                    q = [P, P + d*.34 + side*g*.2 - Z*.27, Q + side*g*.1 - Z*.16, Q]; s.quad(q if np.cross(q[1] - q[0], q[2] - q[0])[2] > 0 else q[::-1], 'plaster', (.1, .1, .5, .5), .8, False)
            s.lathe(*c, top - .06, [(.2, 0), (.17, .16), (.06, .24), (0, .25)], 'roof', 8, .95)
            return
        s.lay((*q[0], floor), (*(q[1] - q[0])/math.dist(q[0], q[1]), 0), (*np.array([-(q[1] - q[0])[1], (q[1] - q[0])[0]])/math.dist(q[0], q[1]), 0), [((p - q[0]) @ (q[1] - q[0])/math.dist(q[0], q[1]), (p - q[0]) @ np.array([-(q[1] - q[0])[1], (q[1] - q[0])[0]])/math.dist(q[0], q[1])) for p in q], 'slab', 1)
        for i in range(4):
            if i == kind: continue
            a, b, L, t, m = unit(q[i], q[(i + 1) % 4])
            for e_, near_ in ((a, (i - 1) % 4), (b, (i + 1) % 4)):                                       # where no parapet follows round the corner, this one gets an end
                if near_ == kind: s.face(*((e_ + m*th, e_) if e_ is a else (e_, e_ + m*th)), floor - .03, sill, floor - 7, (), 'ashlar')
            s.face(b + m*th, a + m*th, floor - .03, sill, floor - 7, (), 'rubble', dark=.93); s.lay((*a, sill), (*t, 0), (*m, 0), [(0, 0), (L, 0), (L, th), (0, th)], 'slab', rnd.uniform(0, 4), dark=.88)
            for c_, h in s.teeth(a, b, sill, top - sill, tw, tg, th, True):
                if rnd.uniform() < .7: s.stain(a + t*c_, t, -m, h + .02, rnd.uniform(.5, 1.5), rnd.uniform(1.5, 6))

def castle(s):
    DOOR = {'mid': [(5.35, 1.6, 86.0, 3.0), (43.6, 1.7, 86.1, 2.9)], 's2': [(2.05, 2.0, 84.9, 3.3)], 'n1': [(7.7, 1.2, 87.0, 2.2)], 'ruin2': [(6.5, 1.5, 85.4, 2.9)], 's1': [(12.0, 1.4, 88.25, 2.3)]}      # places from the map, sizes from photos 741, 745, 751
    win = lambda L: [(L/2, .85, 95.55, 1.65, 'ashlar', .10)]; T = {'keep': {1: [(8.3, 2.1, 84.3, 3.7, 'ashlar', .75)]}, 'west': {1: [(8.2, 1.1, 96.7, 2.1, 'wood', .8)]}, 'bell': {i: win(6.8) for i in range(4)}, 'north': {i: win(5.2) for i in range(4)}}; T['bell'][3] = T['bell'][3] + [(3.0, 1.5, 86.7, 2.6, 'wood', .8)]; T['bell'][1] = T['bell'][1] + [(3.6, 1.5, 86.4, 2.6, 'wood', .8)]
    for name, (q, floor, sill, top, kind) in TOWERS.items(): s.tower(name, q, floor, sill, top, kind, T.get(name, {}), 94.6 if kind == 'hip' else None)
    for name, (a, b, l, r, z, side) in WALLS.items():
        A, B, L, t, m = unit(a, b); f = min(float(s.ground(*(A + t*L*k + m*o))) for k in (0, .25, .5, .75, 1) for o in (-r, l)) - 1.2;
        if name == 'mid': s.wall(a, A + t*3.2, l, r, f, z, '', ()); a = A + t*3.2; DOOR['mid'] = [(d[0] - 3.2, *d[1:]) for d in DOOR['mid']]                      # open to the walk beside the keep
        if name == 'e1': s.steps(A - m*r, A - m*r + t*2, l + r, 92.6, z, 83); a = A + t*2
        if name == 'w4':                                                                              # open in the battlement where the long stairs go down
            c, h = (np.array(STAIR['a']) - A) @ t, STAIR['half'] - MERLON['thick']; s.wall(A, A + t*(c - h), l, r, f, z, 'L'); s.wall(A + t*(c - h), A + t*(c + h), l, r, f, z, ''); s.rail([(*(A + t*k - m*(r - .1)), z) for k in (c - h, c + h)]); a = A + t*(c + h)
        s.wall(a, b, l, r, f, z, side, DOOR.get(name, ()), gaps={'w3': [(8.0, 9.9)], 'w1': [(5.0, 12)], 'mid': [(3.4, 5.6), (57, 60)], 'n1': [(11.6, 16)], 'e2': [(0, 1.6), (18.6, 23)], 's2': [(21.2, 25)], 'e1': [(13.4, 19)]}.get(name, ()), rail=name[:4] not in ('link', 'cour') and side != '')
    # the long wall down to the tower of São Lourenço, stairs on top between two parapets
    A, B, L, t, m = unit(STAIR['a'], STAIR['b']); w, (z0, z1), n = STAIR['half'], STAIR['z'], STAIR['steps']; th = MERLON['thick']; IN = .25                      # the wall's own top lies IN under the steps
    for i, (p, q, u, v) in enumerate(P := plan.stair_pieces()): s.wall(p - t*.1*(i == 0), q + t*.12*(i == len(P) - 1), w, w, min(float(s.ground(*c)) for c in (p, q, p + m*2, q + m*2, p - m*2, q - m*2)) - 1.2, (u - IN, v - IN), 'LR', sill=.95 + IN, high=.85, stains=0, ends=False)      # no stains: they are level at the top and would stand over the slope
    o, d, h = w - th + .06, (L - .1 - STAIR['landing'])/(n - 1), (z0 - z1)/n; edge = [-.3, *(STAIR['landing'] + d*k for k in range(n)), L + .25]
    for k, (e, f) in enumerate(zip(edge, edge[1:])):
        z = z0 - h*k - .012*(k == n); u = rnd.uniform(0, 3); at = lambda c, side, z: (*(A + t*c + m*side), z); s.quad([at(e, -o, z), at(f, -o, z), at(f, o, z), at(e, o, z)], 'slab', (u, .3, f - e, 2*o), rnd.uniform(.92, 1.03))
        if k < n: s.quad([at(f, -o, z - h - .02), at(f, o, z - h - .02), at(f, o, z), at(f, -o, z)], 'slab', (u, .1, 2*o, h), .80)
    q, floor, sill, top, _ = TOWERS['lourenco']; a, b, L_, t_, m_ = unit(q[1], q[2]); c = (B - a) @ t_                                    # the tower's parapet to both sides of them
    for g, (p, q) in enumerate(((a, a + t_*(c - w + th/2)), (a + t_*(c + w - th/2), b))):
        s.face(p, q, floor - .03, sill, floor - 7, (), 'ashlar'); s.face(q + m_*th, p + m_*th, floor - .03, sill, floor - 7, (), 'rubble', dark=.93); s.lay((*p, sill), (*t_, 0), (*m_, 0), [(0, 0), ((q - p) @ t_, 0), ((q - p) @ t_, th), (0, th)], 'slab', rnd.uniform(0, 4), dark=.88)
        e = p if g else q; s.face(*((e + m_*th, e) if g else (e, e + m_*th)), floor - .03, sill, floor - 7, (), 'ashlar'); s.teeth(p, q, sill, top - sill, *MERLON['tower'], th, True)
    for k, (a, b, out, zb, z, top, thick) in enumerate(BARBICAN):                                         # outer wall: battered foot, grey rendered battlement
        A, B, L, t, m = unit(a, b); lo = s.lowest(A - m*out, B - m*out); start = 0; door = [(next(c for c in np.linspace(0, L, 400) if ((A + t*c)[0] - BRIDGE['a'][0])*t[0] >= 0), 2.2, 84.2, 2.65)] if k == 2 else []; f = lo - 1.5
        if out:
            if k == 2: start = door[0][0] + 4.3                                                       # the sloping foot begins right of the gate (photo 636)
            slope = math.hypot(out, zb - lo); V = np.array([*(m*out), zb - lo])/slope; poly = Polygon([(start, -1.5), (L, -1.5), (L, slope), (start, slope)])
            s.lay((*(A - m*out), lo), (*t, 0), V, poly, 'rubble', rnd.uniform(0, 8), low=lo, dark=np.array([.70, .70, .73]))
            for e, sg in ((A + t*start, 1), (B, -1)): s.lay((*e, lo), (*(-m if sg > 0 else m), 0), Z, [(0, -1.5), (out, -1.5), (out, 0), (0, zb - lo)] if sg > 0 else [(-out, -1.5), (0, -1.5), (0, zb - lo), (-out, 0)], 'rubble', 1)
            if k in (2, 4):                                                                          # ragged ribs of brick set in the slope, a weep hole over some (photo 636)
                for c in np.arange(start + .7, L - .4, 1.25):
                    c += rnd.normal(0, .12); y0, y1 = rnd.uniform(.02, .30)*slope, slope*rnd.uniform(.72, .99); poly_ = s.rag(c, rnd.uniform(.26, .46), y0, y1).intersection(Polygon([(start, 0), (L, 0), (L, slope), (start, slope)]))
                    if rnd.uniform() < .4: poly_ = poly_.difference(box(c - 2, (g := rnd.uniform(y0, y1)), c + 2, g + rnd.uniform(.15, .4)))
                    s.lay((*(A - m*out), lo), (*t, 0), V, poly_, 'brick', rnd.uniform(0, 3), rnd.uniform(0, 2), out=.014, dark=rnd.uniform(.72, .92), low=lo)
                    if rnd.uniform() < .55: q_ = A + t*c - m*.012; zb_, zb = zb, zb + rnd.uniform(-.05, .25); s.quad([(*(q_ - t*.05), zb + .04), (*(q_ + t*.05), zb + .04), (*(q_ + t*.05), zb + .26), (*(q_ - t*.05), zb + .26)], 'iron', (.2, .1, .1, .2), .12); zb = zb_
        if k in (2, 3):                                                                              # a few single bricks used as wedges between the stones
            for _ in range(9): c, y = rnd.uniform(4 if k == 2 else 1, L - 1), rnd.uniform(lo + (3.5 if k == 2 else 1.5), z - 2.2); s.lay((*(A - m*.012), 0), (*t, 0), Z, box(c, y, c + rnd.uniform(.18, .5), y + .066*rnd.integers(1, 3)), 'brick', rnd.uniform(0, 3), rnd.uniform(0, 2), dark=.9)
        losses = [(1.0, 1.5, -1.0, -.42), (4.6, 2.9, -1.05, -.16)] if k == 2 else [(L*rnd.uniform(.25, .75), rnd.uniform(1.2, 2.4), -1.0, rnd.uniform(-.6, -.3))] if k != 1 else []      # photo 636: two large ones over the gate
        s.wall(A, B, thick, 0, f, z - .85, 'R', door, low=lo, sill=.85, high=top - z, thick=.45, wide=1.75, gap=.36, parapet='plaster', teeth='plaster', rail=k != 1, stains=.6, gaps=[(18.1, 19.7)] if k == 2 else (), losses=losses)
        if k == 2:                                                                                    # the steps from the lane up to this walk, photo 742
            zw = z - .85; at = lambda c, d: A + t*c + m*(thick + d); s.steps(at(11.5, 0), at(18.1, 0), 1.25, 84.0, zw, 82.6); s.box([at(18.1, 0), at(19.7, 0), at(19.7, 1.25), at(18.1, 1.25)], 82.8, zw, 'rubble', low=84)
            s.rail([(*at(11.6, 1.2), 84.15), (*at(18.1, 1.2), zw), (*at(19.65, 1.2), zw), (*at(19.65, .05), zw)])
    # the bridge to the gate: two brick arches, low parapets
    D = BRIDGE; a, b, L, t, m = unit(D['a'], D['b']); w = D['width']/2; lo = min(float(s.ground(*(a + t*k))) for k in (2, 5, 8, 11)) - 1.2; zt = lambda c: D['deck'][0] + (D['deck'][1] - D['deck'][0])*c/L; body = Polygon([(0, lo), (L, lo), (L, zt(L) + .60), (0, zt(0) + .60)]); holes = [Polygon([(c - r, lo - 9), (c + r, lo - 9)] + [(c + r*math.cos(k), top - r + r*math.sin(k)) for k in np.linspace(0, math.pi, 13)]) for c, r, top in D['arches']]
    for h in holes: body = body.difference(h)
    s.lay((*(a - m*w), 0), (*t, 0), Z, body, 'rubble', 0, 0, low=lo + 1); s.lay((*(b + m*w), 0), (*-t, 0), Z, shapely.affinity.scale(body, -1, 1, origin=(L/2, 0)), 'rubble', 3, 0, low=lo + 1)
    for c, r, top in D['arches']:
        line = [(c + r, min(lo, top - r))] + [(c + r*math.cos(k), top - r + r*math.sin(k)) for k in np.linspace(0, math.pi, 13)] + [(c - r, min(lo, top - r))]; run = 0
        for p, q in zip(line, line[1:]):
            P = lambda c_, d: (*(a + t*c_[0] + m*d), c_[1]); n = math.dist(p, q); s.quad([P(q, -w), P(q, w), P(p, w), P(p, -w)], 'brick', (0, run % .8, 3.2, min(n, 1.5)), .8); run += n
            if q[1] > top - r + .01 or p[1] > top - r + .01:
                for d, g in ((-w - .012, 1), (w + .012, -1)): e = [((x - c)*1.17 + c, (y - top + r)*1.17 + top - r) for x, y in (p, q)]; s.quad([P(p, d), P(e[0], d), P(e[1], d), P(q, d)][::g], 'brick', (0, 0, r*.17, n), .95)
    s.lay((*(a - m*w), zt(0)), (*t, (zt(L) - zt(0))/L), (*m, 0), [(0, 0), (L, 0), (L, 2*w), (0, 2*w)], 'slab', 2)
    for g in (-1, 1):                                                                              # the low walls, chunky and flush with the deck (photo 636)
        x = -1.0
        while x < L - .05:
            e = min(L, x + rnd.uniform(.7, 1.5)); e = L if L - e < .5 else e; h = .78 + rnd.normal(0, .025); o0, o1 = w - .52 + rnd.normal(0, .012), w + .05 + rnd.normal(0, .012)
            q = [a + t*(x - .02) + m*g*o0, a + t*e + m*g*o0, a + t*e + m*g*o1, a + t*(x - .02) + m*g*o1]; q = q if g > 0 else q[::-1]; z = [zt(max((p - a) @ t, 0.)) for p in q]
            for i in range(4): j = (i + 1) % 4; s.face(q[i], q[j], (z[i] - .25, z[j] - .25), (z[i] + h, z[j] + h), min(z) - .25, (), 'rubble')
            s.quad([(*p, z_ + h) for p, z_ in zip(q, z)], 'slab', (rnd.uniform(0, 3), rnd.uniform(0, 3), e - x, .57), .95); x = e
    s.quad([(481.5, -183.5, 84.26), (484.0, -183.5, 84.26), (484.6, -180.3, 85.02), (482.1, -180.3, 85.02)], 'slab', (.4, .3, 2.4, 3.2))                 # the city's ground dips behind the gate
    # yards: the stair to the walk by the flag tower, the raised platform with its steps, the walk beside the keep
    s.steps((476.4, -113.68), (471.3, -116.4), 1.7, 87.25, 90.75, 86.5); s.box([(469.2, -119.0), (470.57, -119.83), (472.1, -117.9), (471.3, -116.4), (470.0, -116.9)], 86.5, 90.75, 'rubble', low=87.6); s.steps((469.2, -119.0), (466.5, -123.44), 1.6, 90.75, 94.45, 86.5); s.box([(466.5, -123.44), (465.8, -124.6), (467.2, -125.43), (467.87, -124.27)], 86.5, 94.45, 'rubble', low=87.6)
    s.rail([(471.95, -118.1, 90.75), (470.6, -119.75, 90.75), (467.9, -124.2, 94.45), (467.2, -125.35, 94.45), (465.9, -124.6, 94.45)])
    tops = []
    for a, b, l, r, *_ in WALLS.values(): A, B, L, t, m = unit(a, b); tops.append(Polygon([A - m*r, B - m*r, B + m*l, A + m*l]))
    for q, z in plan.LINKS:                                                                       # slits up to .8 m between a link and the walks it joins get a floor too
        near_ = [Polygon(q)] + [t for t in tops if t.distance(Polygon(q)) < .8]; j = shapely.unary_union(near_); s.lay((0, 0, z - .03), (1, 0, 0), (0, 1, 0), j.buffer(.4, join_style='mitre').buffer(-.4, join_style='mitre').buffer(.02).intersection(Polygon(q).buffer(1.2)).difference(j.buffer(-.1)), 'slab')
    for q, z in plan.LINKS: lo = min(float(s.ground(*p)) for p in q); s.box(q, lo - 1, z, 'rubble', low=lo)
    s.steps((455.4, -151.9), (452.5, -152.9), 1.1, 92.1, 94.5, 87); A, B, L, t, m = unit(*WALLS['w1'][:2]); s.steps(A + t*4, A + t*.4, 1.2, 94.5, 96.7, 90)
    s.box([(486.9, -172.3), (507.4, -176.6), (508.6, -169.2), (486.9, -166.2)], 85, 89.3, 'rubble', low=85.75); s.steps((497.2, -164.7), (496.7, -167.7), 0 + 2.4, 85.8, 89.3, 85)
    s.box([(475.0, -169.4), (483.1, -172.1), (483.5, -169.6), (475.8, -166.9)], 85, 94.15, 'rubble', low=85.5); s.box([(452.4, -154.2), (457.0, -154.4), (457.4, -151.2), (453.4, -150.6)], 86.5, 92.1, 'rubble', low=88.1)
    q = np.array(TOWERS['keep'][0]).mean(0); C = [(q[0] + .42*math.cos(k), q[1] + .42*math.sin(k)) for k in np.arange(16)*math.pi/8]
    s.lathe(*q, 99.6, [(f, z*.25 + dz) for z in range(18) for f, dz in ((.42, 0.), (.47, .12))] + [(.42, 4.5)], 'iron', 16)      # the ribbed pipe on the keep and its pale cap (photo 741)
    s.lathe(*q, 104.05, [(.50, 0), (.50, .55), (.40, .66), (0, .68)], 'plaster', 16, 1.15)
    for x, y, z in [(*p, z) for p, z, _ in FLAGS] + list(POLES): s.bar((x, y, z - (12.4 if z > 104 else 3.4)), (x, y, z), .06 if z > 104 else .035, 8)

    t, n, W, H = np.array([.80, -.52]), np.array([.52, .80]), 3.0, 2.0; t = t/np.linalg.norm(t); n = n/np.linalg.norm(n)                       # as in far.py
    for (x, y), top, kind in FLAGS:
        w = lambda u, v: .20*math.sin(u*2.6 + v*.7)*min(1, u/.8) + .06*math.sin(u*6 + 2*v)*min(1, u/.8); at = lambda u, v: np.array([*(np.array([x, y]) + t*u*.97 + n*w(u, v)), top - .12 - v - .10*u*u/3])
        for i in range(14):
            for j in range(6): c = [(W*i/14, H*(j + 1)/6), (W*(i + 1)/14, H*(j + 1)/6), (W*(i + 1)/14, H*j/6), (W*i/14, H*j/6)]; s.put('flag', [at(*q) for q in c], [np.cross(at(u + .02, v) - at(u - .02, v), at(u, v - .02) - at(u, v + .02))/.0016 for u, v in c], [((u/W + (kind != 'pt'))/2, 1 - v/H) for u, v in c], (1, 1, 1), False)

BED = [(488.5, -175.2), (503.4, -178.3), (502.9, -180.9), (488.0, -178.4)]                          # low grey-green plants beside the lane, photo 741

def grounds(s):
    s.unit = 'ground'; hill = Polygon(plan.OUTLINE).buffer(0)
    east = [(486.5, -108.8), (500, -115.2), (506, -118.6), (523.6, -130.2), (513.8, -152), (507.6, -169.5), (486.6, -166.6), (483.6, -170.5), (472.6, -167.0), (471.0, -163.5), (497, -118.5)]; sand = [(503, -127), (514, -134), (508.5, -150), (501, -160), (492, -160), (489, -147), (497, -133)]
    west = [(470.6, -115.4), (484.0, -109.0), (499, -114.8), (468.5, -163.2), (453.2, -158.5), (456.4, -148.5), (461.5, -134.2), (469.8, -119.4)]; lane = [(482.6, -172.9), (505.6, -177.7), (504.6, -182.0), (513, -184), (514.6, -174.6), (512, -170), (517.5, -153), (520.8, -156.3), (518.9, -166.8), (514.9, -187.0), (502.2, -184.8), (482, -181.6)]
    high = [(449.4, -166.6), (452.6, -161.8), (473.0, -168.8), (470.9, -178.4)]; bed = BED; P = lambda o: (Polygon(o) if isinstance(o, list) else o).buffer(0); ring = lambda g: [(list(q.exterior.coords), ) for q in getattr(g, 'geoms', [g])][0][0]
    from shapely.geometry import LineString
    path = LineString([(466, -299), (447, -307), (436, -316), (424, -324), (411.5, -329)]).buffer(1.25, cap_style='flat'); ramp = LineString([(490.2, -126.9), (494.6, -129.7)]).buffer(1.0, cap_style='flat')      # by eye from photos 734, 735, 748
    square = [(390, -299), (399, -305), (400.9, -307.0), (404.6, -307.4), (409.2, -307.2), (413.6, -304.6), (416.2, -300.6), (418, -296), (430, -297.5), (447, -300), (462, -301.5), (467, -296), (472, -300), (474, -313), (470, -326), (465.5, -342), (443, -355), (443.6, -358), (438.5, -358.7), (428.9, -364.8), (421.6, -361.8), (412.3, -336.6), (406.8, -323.8), (401, -305.5)]      # Praça de Armas: cobbled up to the parapets (photos 733 to 735)
    round_ = shapely.affinity.rotate(box(plan.STATUE[0] - 3.6, plan.STATUE[1] - 3.6, plan.STATUE[0] + 3.6, plan.STATUE[1] + 3.6), 0)      # slabs round the king
    areas = [([(480.6, -186), (484.4, -186), (485.0, -180.2), (481.0, -180.2)], 'slabs'), (ramp, 'slabs'), (P(sand).difference(ramp), 'gravel'), (P(east).difference(P(sand)).difference(ramp), 'cobble'), (P(west).difference(ramp).difference(P(east)), 'gravel'), (bed, 'grass'), (P(lane).difference(P(bed)), 'cobble'), (high, 'gravel'), ([(480.9, -197.8), (485.4, -197.8), (485.6, -201.2), (480.6, -201.2)], 'cobble'), (P(path).intersection(P(square)).union(round_), 'slabs'), (P(square).difference(P(path)).difference(round_), 'cobble')]
    wide = [P(k).buffer(.9 if m_ in ('gravel', 'cobble') else 0) for k, m_ in areas]; own = shapely.unary_union([P(k) for k, _ in areas])      # under the walls each floor goes on, so that no green shows at their feet
    areas = [(shapely.unary_union([P(k), w_.difference(own)]), m_) for (k, m_), w_ in zip(areas, wide)]
    s.cover(areas, {'green': 'grass', 'path': 'gravel', 'block': 'gravel', 'square': 'cobble', 'asphalt': 'cobble', 'pavement': 'cobble', 'lane': 'cobble', 'sett': 'cobble'}, hill)
    H = .4; xs = np.arange(484, 503.7, H); y0 = lambda x: min(-179.9, -178.5 - .1678*(x - 488)); good = np.array([np.median([s.top(x + d, y0(x)) for d in (-.6, -.3, 0, .3, .6)]) for x in xs])      # beside the lane's wall the city's ground sinks into the moat: the lane goes on level to the wall, photos 741 and 742
    Z_ = [[np.array([x, y0(x) - H*k, g - .02*H*k + .01]) for k in range(11)] for x, g in zip(xs, good)]
    for i in range(len(xs) - 1):
        for k in range(10):
            q = np.array([Z_[i][k], Z_[i][k + 1], Z_[i + 1][k + 1], Z_[i + 1][k]]); inside = q[:, 1].min() > -181.5 - .1587*(q[0, 0] - 481.2)
            if inside and any(p[2] > s.top(*p[:2]) for p in q):
                for T_ in (q[:3], q[[0, 2, 3]]): N = np.cross(T_[1] - T_[0], T_[2] - T_[0]); s.put('cobble', T_, N/np.linalg.norm(N), T_[:, :2]/4, s.tone(T_), False)
    s.floor = None

def plants(s):
    """The bed of blue-green fescue in the lane with its rope (photo 741), wild grass at the feet of walls, earth round trunks and posts."""
    s.unit = 'plants'; bed = Polygon(BED).buffer(0); a, b, c, d = bed.bounds
    for x in np.arange(a, c, .27):
        for y in np.arange(b, d, .24):
            q = np.array([x, y]) + rnd.uniform(-.15, .15, 2)
            if bed.buffer(-.06 - .12*rnd.uniform()**2).contains(shapely.Point(q)): s.tuft((*q, s.top(*q) - .02), rnd.uniform(.24, .38), 2, 3, rnd.uniform(.85, 1.1))
    s.rope([BED[1], BED[2], BED[3]])
    body = [Polygon(q) for q, *_ in TOWERS.values()]; line = [(p, q) for t_, *_ in TOWERS.values() for p, q in zip(t_, t_[1:] + t_[:1])]
    for a, b, l, r, *_ in WALLS.values(): A, B, L, t, m = unit(a, b); body.append(Polygon([A - m*r, B - m*r, B + m*l, A + m*l])); line += [(A - m*r, B - m*r), (B + m*l, A + m*l)]
    for a, b, out, *_, thick in BARBICAN: A, B, L, t, m = unit(a, b); body.append(Polygon([A - m*out, B - m*out, B + m*thick, A + m*thick])); line += [(A - m*out, B - m*out)]
    body = shapely.unary_union(body + [bed.buffer(.3), Polygon([(480, -199), (486, -199), (486, -178), (480, -178)])]); shapely.prepare(body); n = 0
    for p, q in line:
        A, B, L, t, m = unit(p, q)
        for c in np.arange(.4, L - .2, 1.3):
            c += rnd.uniform(-.25, .25); o = A + t*c - m*rnd.uniform(.05, .28)**1.0
            if wave(np.array([[*o, 0.]]), TINT)[0] + rnd.uniform(-.7, .7) > .5 and not body.contains(shapely.Point(o)): s.tuft((*o, s.top(*o) - .02), rnd.uniform(.16, .46), 3, 2, rnd.uniform(.85, 1.15)); n += 1
    moat = Polygon([(470, -187.5), (512, -192.5), (512, -198), (470, -198)]).difference(box(480.3, -200, 486.2, -180))      # rough grass in the dry moat either side of the bridge (photo 636)
    for _ in range(330):
        o = np.array([rnd.uniform(470, 512), rnd.uniform(-198, -187.5)])
        if moat.contains(shapely.Point(o)) and not body.contains(shapely.Point(o)): s.tuft((*o, s.top(*o) - .03), rnd.uniform(.18, .50), 3, 2, rnd.uniform(.80, 1.15)); n += 1
    ours = Polygon(plan.OUTLINE).buffer(0); trees = json.loads((HERE/'trees.json').read_text())
    for x, y, z, h, r, kind in trees:
        if ours.contains(shapely.Point(x, y)): s.soil(x, y, min(1.5, .45 + .06*h)*rnd.uniform(.85, 1.15))
    for x, y in plan.LAMPS: s.soil(x, y, .48)
    for x, y in plan.BOLLARDS: s.soil(x, y, .42)
    s.soil(*plan.STATUE, 2.0); print('wild tufts', n)

GARDEN = [(400.9, -307.0), (404.6, -307.4), (409.2, -307.2), (413.6, -304.6), (416.2, -300.6)]
def feet(s):
    """trees.json was measured over the city's old ground: every tree stands on our own floor, its measured top stays. far.py must run after this."""
    T = json.loads((HERE/'trees.json').read_text()); ours = Polygon(plan.OUTLINE).buffer(0); n = 0
    ring = np.array([(0, 0)] + [(d*math.cos(a), d*math.sin(a)) for d in (.4, .8) for a in np.arange(8)*math.pi/4]); tries = [(d*math.cos(a), d*math.sin(a)) for d in (0, .5, 1, 1.5, 2, 2.5, 3) for a in np.arange(12 if d else 1)*math.pi/6]; gone = []
    F = [P for (u, m), b in s.d.items() if u != 'ground' and not re.search('stain|leaf|soil|flag', m) for P in b[0]]; tall = np.array([P[:, 2].max() for P in F]); walls = shapely.STRtree([shapely.MultiPoint(P[:, :2]).convex_hull for P in F])
    stone = lambda q, z, d: bool((tall[walls.query(shapely.Point(q), 'dwithin', d)] > z + .6).any())      # masonry standing over this spot: a moved tree ended inside a wall (review-4.md, second look)
    for t in T:      # never over an edge: a trunk with one side in the air moves to the nearest level spot (review-4.md)
        if not ours.contains(shapely.Point(t[:2])): continue
        for dx, dy in tries:
            q = np.array([t[0] + dx, t[1] + dy]); h = [s.top(*(q + o)) for o in ring]
            if not (dx or dy): own = h[:9]
            if max(own) - min(own) < .4 or max(h) - min(h) < .45 and ours.contains(shapely.Point(q)) and all(o is t or math.dist(o[:2], q) > 1.2 for o in T) and not stone(q, min(h), .7): break      # on a slope it stays and is set deeper
        else:
            if max(own) - min(own) > 1.2: gone.append(t); continue
            dx = dy = 0; q, h = np.array(t[:2]), own
        if dx or dy: print('tree moved', t[:2], '->', q.round(2).tolist()); t[0], t[1] = (round(float(v), 2) for v in q)
        z = round(max(min(h), min(h[:9]) - .45), 2)      # wide roots reach .8 m out: up to 45 cm deeper where the ground falls there
        if abs(z - t[2]) > .02: n += 1; t[3] = round(max(t[2] + t[3] - z, .4*t[3], 1.5), 2); t[2] = z
    inside = [t for t in T if ours.contains(shapely.Point(t[:2])) and stone(t[:2], t[2] + .4, .01) or math.dist(t[:2], (530.9, -133.9)) < .1]; gone += inside; print('trees growing through stone, left out:', [t[:2] for t in inside])      # the last one finds only a spot so close to the wall that its crown stands in it
    print('trees without a level spot, left out:', [t[:2] for t in gone]); T = [t for t in T if t not in gone]
    line = shapely.LineString([*TERRACES['west'][0], *TERRACES['park'][0][1:], *TERRACES['square'][0][1:]]); T = [t for t in T if line.distance(shapely.Point(t[:2])) > .65]      # none in the terrace wall
    steps = shapely.LineString([STAIR['a'], STAIR['b']])                                               # branches are cut back to the parapet of the long stairs; the pine arches high over them
    for t in T: t[4] = t[4] if t[5] == 'pine' else round(min(t[4], max(steps.distance(shapely.Point(t[:2])) - 1.1, .8)), 2)
    (HERE/'trees.json').write_text('[' + ',\n'.join(json.dumps(t) for t in T) + ']\n'); print('trees set on the paving:', n)

def mend(s):
    """Behind the terrace wall the city's ground breaks off or sags by metres, and cover() lays nothing on steep ground: a pit in the paving. Such ground is filled evenly from the good ground round it.
    Returns how high the paving stands at a point of the wall."""
    from scipy.sparse import csr_matrix; from scipy.sparse.linalg import spsolve
    names = ('west', 'park', 'square'); chain = [*TERRACES['west'][0], *TERRACES['park'][0][1:], *TERRACES['square'][0][1:]]; H = .5; xs, ys = np.arange(370, 482, H), np.arange(-372, -86, H); X, Y = np.meshgrid(xs, ys); G_ = np.asarray(s.ground(X, Y), float); L_ = s.laid(xs, ys) - .035; G_ = np.where(np.abs(L_ - G_) < .8, L_, G_); pts = np.c_[X.ravel(), Y.ravel()]
    P = Polygon(chain + [(520, -300), (560, -200), (520, -80)]).buffer(0); inside = shapely.contains_xy(P, X, Y); reach = shapely.contains_xy(P.buffer(.25), X, Y); bad = np.zeros(X.shape, bool); rows = np.array([0, .6, 1.2, 2.0, 3.0, 4.2, 5.4, 6.6, 7.8, 9.0, 10.5, 12.0])
    for a, b in zip(chain, chain[1:]):
        A, B, L, t, m = unit(a, b)
        c = np.linspace(0, L, max(3, round(L/.5) + 1)); g = np.array([np.asarray(s.ground(*(A[:, None] + t[:, None]*c + (m*d)[:, None])), float) for d in rows]); good = np.ones_like(g, bool); z = g.copy()
        for k in range(len(rows) - 2, -1, -1): good[k] = g[k] > z[k + 1] - .12 - .17*(rows[k + 1] - rows[k]); z[k] = np.where(good[k], g[k], z[k + 1])
        u, d = (pts - A) @ t, (pts - A) @ m; at = (d > -.3) & (d < 12) & (u > -2.5) & (u < L + 2.5); k = abs(d[at][:, None] - rows).argmin(1); i = (u[at]/L*(len(c) - 1)).round().clip(0, len(c) - 1).astype(int); bad.ravel()[np.flatnonzero(at)] |= ~good[k, i]
    wide = lambda q: q | np.pad(q, 1)[2:, 1:-1] | np.pad(q, 1)[:-2, 1:-1] | np.pad(q, 1)[1:-1, 2:] | np.pad(q, 1)[1:-1, :-2]
    yard = shapely.contains_xy(Polygon(TERRACES['square'][0]).buffer(-1.2).difference(shapely.Point(*plan.STATUE).buffer(2.2)).difference(shapely.LineString(GARDEN).buffer(1.2)), X, Y); ledge = np.zeros(X.shape, bool)      # two of the city's paths meet on the square with a step of 40 cm: spread over some metres
    for axis in (0, 1): dz = np.abs(np.diff(G_, axis=axis)) > .13; ledge |= np.pad(dz, ((0, 1), (0, 0)) if axis == 0 else ((0, 0), (0, 1))) | np.pad(dz, ((1, 0), (0, 0)) if axis == 0 else ((0, 0), (1, 0)))
    ledge &= yard; print('ledges on the square', round(ledge.sum()*H*H, 1), 'm2 at', [(float(X[k]), float(Y[k])) for k in map(tuple, np.argwhere(ledge)[::12])])
    for _ in range(4): ledge = wide(ledge) & yard
    bad |= ledge; bad = wide(wide(bad)) & inside; free = bad | (reach & ~inside & wide(wide(bad))); n = -np.ones(X.shape, int); n[free] = range(free.sum()); I, J, V, R = [], [], [], np.zeros(free.sum())
    for r, c in np.argwhere(free):
        o = n[r, c]; w = 0
        for r2, c2 in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if free[r2, c2]: I.append(o); J.append(n[r2, c2]); V.append(-1); w += 1
            elif inside[r2, c2]: R[o] += G_[r2, c2]; w += 1
        I.append(o); J.append(o); V.append(w + 1e-9)
    Z_ = G_.copy(); Z_[free] = spsolve(csr_matrix((V, (I, J))), R); known = free | inside; s.unit = 'ground'; q_ = free[:-1, :-1] | free[1:, :-1] | free[:-1, 1:] | free[1:, 1:]; all_ = known[:-1, :-1] & known[1:, :-1] & known[:-1, 1:] & known[1:, 1:]; square = Polygon(TERRACES['square'][0]).buffer(.6)
    s.clear('ground', shapely.unary_union([box(X[r, c], Y[r, c], X[r, c] + H, Y[r, c] + H) for r, c in np.argwhere(q_ & all_)]))      # else the old pieces stick out as shards
    for r, c in np.argwhere(q_ & all_):
        q = [np.array([X[a, b], Y[a, b], Z_[a, b] + .035]) for a, b in ((r, c), (r, c + 1), (r + 1, c + 1), (r + 1, c))]; mat = 'cobble' if square.covers(shapely.Point(q[0][:2])) else 'gravel'
        for T_ in (q[:3], [q[0], *q[2:]]): T_ = np.array(T_); N = np.cross(T_[1] - T_[0], T_[2] - T_[0]); s.put(mat, T_, N/np.linalg.norm(N), T_[:, :2]/4, s.tone(T_), False)
    at_ = q_ & all_; s.mended = lambda x, y: float(Z_[round((y + 372)/H), round((x - 370)/H)]) + .035 if 370 <= x < 481 and -372 <= y < -87 and at_[int((y + 372)//H), int((x - 370)//H)] else float(s.ground(x, y))
    cell = q_ & all_                                                                                    # a short apron under the rim: no slit where old paving lies a little lower
    for r, c in np.argwhere(cell):
        for (r2, c2), (a, b) in zip(((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)), (((r, c), (r, c + 1)), ((r, c + 1), (r + 1, c + 1)), ((r + 1, c + 1), (r + 1, c)), ((r + 1, c), (r, c)))):
            if 0 <= r2 < cell.shape[0] and 0 <= c2 < cell.shape[1] and cell[r2, c2]: continue
            A, B = (np.array([X[k], Y[k], Z_[k] + .035]) for k in (a, b)); q = np.array([A - Z*.3, B - Z*.3, B, A]); N = np.cross(B - A, Z); s.put('cobble', q, N/np.linalg.norm(N), np.c_[np.array([0, H, H, 0]) + X[a], q[:, 2]]/4, s.tone(q)*.8, False)
    print('mended', round(free.sum()*H*H), 'm2, deepest', round(float((Z_ - G_)[bad].max()), 1), 'm'); s.unit = 'terrace'
    def paved(e, m): q = known & (np.hypot(X - e[0], Y - e[1]) < 3.1) & (((X - e[0])*m[0] + (Y - e[1])*m[1]) < 2.2) & free; return Z_[q].max() if q.any() else -99.
    return paved

def terraces(s):
    s.unit = 'terrace'
    paved = mend(s)
    for name, (line, over, thick) in TERRACES.items():
        inner = lambda e, m: float(s.ground(*(e + m*2))) + over; legs = [unit(a, b) for a, b in zip(line, line[1:])]; turn = [max(inner(np.array(c, float), g[4]) for g in legs[max(0, i - 1):i + 1]) for i, c in enumerate(line)]      # round a corner the top runs on at one height
        for k, (A, B, L, t, m) in enumerate(legs):
            n = max(1, round(L/6))
            for i in range(n): p, q = A + t*L*i/n, A + t*L*(i + 1)/n; z = (turn[k] if i == 0 else inner(p, m), turn[k + 1] if i == n - 1 else inner(q, m)); z = tuple(plan.MOURA_TOP[k] + (plan.MOURA_TOP[k + 1] - plan.MOURA_TOP[k])*j/n for j in (i, i + 1)) if name == 'moura' else z; z = tuple(max(h, paved(e, m) + over - .1) for h, e in zip(z, (p, q))) if name in ('west', 'park', 'square') else z; lo = s.lowest(p - m*.5, q - m*.5); s.wall(p - t*.01, q + t*.01, thick/2, thick/2, min(lo, *(float(s.ground(*c)) for c in (p, q))) - 1.2, z, '', low=lo, ends=i in (0, n - 1), kind='wall', rail=False)
    line = GARDEN      # the low rough wall that holds the garden behind the square (photo 734); east of it one walks up
    for a, b, h in zip(line, line[1:], (78.15, 78.45, 78.40, 78.15)): s.wall(a, b, .28, .28, 75.6, h, '', low=77.0, kind='rubble', rail=False)
    for x, y in plan.BOLLARDS: z = float(s.ground(x, y)); s.lathe(x, y, z - .3, [(.20, 0), (.20, .45), (.17, .50), (.16, 1.08), (.19, 1.11), (.19, 1.17), (.13, 1.27), (0, 1.32)], 'pale')
    x, y = plan.STATUE; z = float(s.ground(x, y))                                                                      # the pedestal; the king comes with the statues' method
    for r, h0, h1 in ((1.25, -.4, .18), (1.0, .18, .40), (.80, .40, .62), (.62, .62, 2.35), (.74, 2.35, 2.55)): s.box([(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)], z + h0, z + h1, 'pale', 'pale', low=z)
    (HERE/'lamps.json').write_text(json.dumps([[x, y, round(s.mended(x, y), 3)] for x, y in plan.LAMPS]))      # woods.py stands the lamps of parts/props there

TEX = {'stone': ('wall', 'wall_n', .93), 'cobble': ('cobble', 'cobble_n', .9), 'slabs': ('slabs', 'slabs_n', .85), 'flag': ('flags', None, .8), 'gravel': ('gravel', 'gravel_n', .97), 'grass': ('grass', 'grass_n', .95), 'stain': ('stain', None, .95), 'soil': ('soil', None, 1.), 'leaf': ('plants', None, .8)}
def write(s, path, light=True):
    """part.glb: one mesh per unit and material, pictures inside."""
    g = dict(asset=dict(version='2.0', generator='parts/castle/near.py'), extensionsUsed=['EXT_texture_webp', 'KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987)], accessors=[], bufferViews=[], buffers=[]); blob = bytearray(); mats = {}; tris = 0; keep = {}
    def view(b, target=None):
        while len(blob) % 4: blob.append(0)
        g['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **({'target': target} if target else {}))); blob.extend(b); return len(g['bufferViews']) - 1
    def acc(a, comp, typ, target=34962, stride=None, **k):
        v = view(a.tobytes(), target)
        if stride: g['bufferViews'][v]['byteStride'] = stride
        g['accessors'].append(dict(bufferView=v, componentType=comp, count=len(a), type=typ, **k)); return len(g['accessors']) - 1
    def tex(n): g['images'].append(dict(name=n, mimeType='image/webp', bufferView=view((HERE/'tex'/f'{n}.webp').read_bytes()))); g['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(g['images']) - 1)))); return dict(index=len(g['textures']) - 1)
    rects = [(u, m, i) for (u, m), b in s.d.items() for i in range(len(b[4]))]
    cut = {}
    for (u, m), b in s.d.items():
        for f in zip(*b): c = f[0].mean(0); cut.setdefault((f'{u}_{int((c[0] - 380)//32)}{int((c[1] + 370)//32)}', m), [[], [], [], [], []]); [k.append(v) for k, v in zip(cut[f'{u}_{int((c[0] - 380)//32)}{int((c[1] + 370)//32)}', m], f)]
    for (u, m), (P, N, UV, C, cnt) in cut.items():
        if m not in mats: c, n, rough = TEX[m]; mats[m] = len(g['materials']); g['materials'].append(dict(name=f'castle_{m}', pbrMetallicRoughness=dict(baseColorTexture=tex(c), metallicFactor=0, roughnessFactor=rough), **({'normalTexture': dict(tex(n), scale=.62 if m == 'stone' else 1)} if n else {}), **({'alphaMode': 'BLEND'} if m in ('stain', 'soil') else {'alphaMode': 'MASK', 'alphaCutoff': .4, 'doubleSided': True} if m == 'leaf' else {'doubleSided': True} if m == 'flag' else {})))
        lm = lightmap(P) if light else np.zeros((1, 2)); cnt = np.array(cnt); at = np.r_[0, np.cumsum(cnt)[:-1]]; I = np.concatenate([np.stack([at[cnt > k + 2], at[cnt > k + 2] + k + 1, at[cnt > k + 2] + k + 2], 1) for k in range(cnt.max() - 2)]); P, N, UV, C = (np.concatenate(a) for a in (P, N, UV, C)); keep[f'{u}_{m}'] = dict(P=P, N=N, UV=UV, C=C, I=I, L=lm); y = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4'); uv = lambda a: np.c_[a[:, 0], 1 - a[:, 1]].astype('<f4'); p = y(P); tris += len(I); small = lambda a: (a*127).round().astype('i1'); pair = lambda a: acc((uv(a).clip(0, 1)*65535 + .5).astype('<u2'), 5123, 'VEC2', normalized=True) if a.min() > -1e-4 and a.max() < 1.0001 else acc(uv(a), 5126, 'VEC2')      # short numbers: a third of the file saved
        assert np.isfinite(p).all() and np.isfinite(UV).all(); col = np.c_[np.where(C <= .04045, C/12.92, ((C + .055)/1.055)**2.4)*255 + .5, np.full(len(C), 255)].clip(0, 255).astype(np.uint8)
        g['meshes'].append(dict(name=f'castle_{u}_{m}', primitives=[dict(attributes=dict(POSITION=acc(p, 5126, 'VEC3', min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=acc(small(np.c_[y(N)/(np.linalg.norm(N, axis=1)[:, None] + 1e-9), np.zeros(len(N))]), 5120, 'VEC3', normalized=True, stride=4), TEXCOORD_0=pair(UV), COLOR_0=acc(col, 5121, 'VEC4', normalized=True), **(dict(TEXCOORD_1=pair(lm)) if light else {})), indices=acc(I.ravel().astype('<u4'), 5125, 'SCALAR', 34963) if len(P) > 65535 else acc(I.ravel().astype('<u2'), 5123, 'SCALAR', 34963), material=mats[m])])); g['nodes'].append(dict(name=f'castle_{u}_{m}', mesh=len(g['meshes']) - 1)); g['scenes'][0]['nodes'].append(len(g['nodes']) - 1)
    while len(blob) % 4: blob.append(0)
    g['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(g, separators=(',', ':')).encode(); js += b' '*(-len(js) % 4); path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
    (HERE/'cache').mkdir(exist_ok=True); np.savez(HERE/'cache'/f'{path.stem}.npz', **{f'{k}/{a}': v for k, d in keep.items() for a, v in d.items()}); print(f'{path.name}: {tris} triangles, {sum(len(d["P"]) for d in keep.values())} corners, {path.stat().st_size/1e6:.1f} MB'); return tris

def lightmap(faces):
    """A second layout without overlaps: every face gets its own place, shelves sorted by height."""
    F = []
    for P in faces: t = P[1] - P[0]; t = t/(np.linalg.norm(t) + 1e-9); n = np.cross(t, P[2] - P[0]); m = np.cross(n/(np.linalg.norm(n) + 1e-9), t); q = np.c_[(P - P[0]) @ t, (P - P[0]) @ m]; F.append(q - q.min(0))
    size = np.array([f.max(0) for f in F]) + .06; o = np.argsort(-size[:, 1]); wide = max(math.sqrt((size[:, 0]*size[:, 1]).sum())*1.04, size[:, 0].max()); x = y = high = 0; at = np.zeros((len(F), 2))
    for i in o:
        if x + size[i, 0] > wide: x = 0; y += high; high = 0
        at[i] = x, y; x += size[i, 0]; high = max(high, size[i, 1])
    k = max(wide, y + high); return np.concatenate([(f + a + .03)/k for f, a in zip(F, at)])

if __name__ == '__main__':
    s = Near(); castle(s); grounds(s); terraces(s); s.floor = None; feet(s); plants(s); n = write(s, HERE/'part.glb'); assert n < 400000
