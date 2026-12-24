# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Praça Dom Luís I, west half (Cais do Sodré keeps the east): low iron fence between stone posts round the monument, red kiosk, benches, lamps. Shapes from OpenStreetMap; fence and kiosk from photo 48, benches and lamps by rule.     ./run.sh square.py checks itself."""
import numpy as np, shapely, json
from shapely.geometry import LineString, Point, Polygon
import study
from study import HERE
import floors, halt, quay, street, things
from floors import OUT, WAY
from kit import Model, beam
FENCE, PARK, LAWNS = floors.FENCE, Polygon(WAY[40444538]['p']).buffer(0), [Polygon(WAY[i]['p']).buffer(0) for i in (996203668, 996203669, 996203671, 996203683)]
KIOSK = Polygon(WAY[1286260824]['p']).centroid.coords[0]; RED, IRON, WHITE = (.42, .008, .008), (.05, .06, .055), (.72, .70, .66)
z = lambda x, y: (floors.height(x, y) or (float(floors.H(x, y)[0]),))[0]
def ring(r, h, n=8, turn=.39): a = np.arange(n + 1)*2*np.pi/n + turn; return np.c_[KIOSK[0] + r*np.cos(a), KIOSK[1] + r*np.sin(a), np.full(n + 1, h)]
DOME = [(0, 2.3), (1.95, 2.3), (1.95, 2.65), (2.75, 2.62), (2.72, 2.74), (2.2, 2.98), (1.78, 3.22), (1.52, 3.5), (1.46, 3.75), (1.46, 4.0), (1.38, 4.32), (1.18, 4.62), (.88, 4.86), (.5, 5.03), (.12, 5.12), (.1, 5.7), (0, 5.78)]
def turned(m, prof, g, n, col):      # round body with soft light, sharp only where the profile turns by more than 40 degrees
    c = np.array((*KIOSK, g)); w = np.arange(n + 1)*2*np.pi/n; P = np.array(prof, float); E = np.diff(P, axis=0); N = np.c_[E[:, 1], -E[:, 0]]; N /= np.hypot(*N.T)[:, None]
    for k in range(len(E)):
        q = [N[k] if not 0 <= o < len(N) or N[k]@N[o] < .77 else (N[k] + N[o])/np.hypot(*(N[k] + N[o])) for o in (k - 1, k + 1)]; at = lambda r, h, i: c + (r*np.cos(w[i]), r*np.sin(w[i]), h); up = lambda v, i: (v[0]*np.cos(w[i]), v[0]*np.sin(w[i]), v[1])
        for i in range(n): m.tris('plain', [[at(*P[k], i), at(*P[k], i + 1), at(*P[k + 1], i + 1)], [at(*P[k], i), at(*P[k + 1], i + 1), at(*P[k + 1], i)]], col, nor=[[up(q[0], i), up(q[0], i + 1), up(q[1], i + 1)], [up(q[0], i), up(q[1], i + 1), up(q[1], i)]])
def kiosk(m, both):      # eight sides, red panels, hatches with a counter round a lit bar, a door, wide eave, bell roof with white ribs (photo 48)
    g = z(*KIOSK); both(ring(2.2, 0)[:, :2], g - .5, g + 3)
    if m.light:
        P = [(1.9, -.1), (1.9, .95), (1.86, .95), (1.86, 2.3), (1.95, 2.3), (1.95, 2.65), (2.75, 2.62), (2.7, 2.75), (1.75, 3.3), (1.45, 3.7), (1.4, 4.15), (1.1, 4.7), (.6, 5.05), (.12, 5.2), (.1, 5.75), (0, 5.8)]
        for k, ((r0, h0), (r1, h1)) in enumerate(zip(P, P[1:])):
            A, B = ring(r0, g + h0), ring(r1, g + h1)
            for i in range(8): m.quad('darkglass' if k == 2 else 'plain', A[i], A[i + 1], B[i + 1], B[i], (.02, .03, .03) if k == 2 else RED)
        return
    turned(m, DOME, g, 24, RED); turned(m, [(2.77, 2.60), (2.79, 2.64), (2.79, 2.70), (2.74, 2.76)], g, 24, WHITE); turned(m, [(1.48, 3.70), (1.52, 3.73), (1.52, 3.79), (1.48, 3.82)], g, 24, WHITE)
    for t in (np.arange(8) + .5)*np.pi/4 + .39 - np.pi/8:      # ribs, from the ring to the top
        p = [(KIOSK[0] + (r + .015)*np.cos(t), KIOSK[1] + (r + .015)*np.sin(t), g + h) for r, h in DOME[8:15]]; [beam(m, 'plain', a, b, .022, WHITE) for a, b in zip(p, p[1:])]
    A, B, C, D = (ring(r, g + h) for r, h in ((1.9, -.1), (1.9, .99), (1.86, .99), (1.86, 2.3))); T, U, V, W = (ring(r, g + h) for r, h in ((1.86, 1.05), (2.14, 1.05), (2.14, .99), (1.86, .99))); dark = tuple(.55*c for c in RED)
    for i in range(8):
        m.quad('plain', A[i], A[i + 1], B[i + 1], B[i], RED); door = i == 1; lerp = lambda a, b, s: a + (b - a)*s
        if door:      # closed, away from the monument: frame, two panels, handle
            m.quad('plain', C[i], C[i + 1], D[i + 1], D[i], RED); o = np.r_[(A[i] + A[i + 1])[:2]/2 - KIOSK, 0]; o /= np.linalg.norm(o)
            for h0, h1 in ((.12, .98), (1.12, 2.1)): m.quad('plain', *[np.r_[lerp(A[i], A[i + 1], s)[:2], g + h] + .012*o for s, h in ((.24, h0), (.76, h0), (.76, h1), (.24, h1))], dark)
            p = np.r_[lerp(A[i], A[i + 1], .84)[:2], g + 1.05] + .03*o; beam(m, 'plain', p, p + (0, 0, .14), .014, (.5, .42, .2)); continue
        m.quad('shopglass', C[i], C[i + 1], D[i + 1], D[i], (1, 1, 1)); m.quad('plain', W[i], W[i + 1], V[i + 1], V[i], dark); m.quad('plain', V[i], V[i + 1], U[i + 1], U[i], WHITE); m.quad('plain', U[i], U[i + 1], T[i + 1], T[i], WHITE)
        for s in (.24, .76): m.quad('plain', *[np.r_[lerp(A[i], A[i + 1], s + e)[:2], g + h] + .006*np.r_[(A[i] + A[i + 1])[:2]/2 - KIOSK, 0] for e, h in ((-.17, .12), (.17, .12), (.17, .86), (-.17, .86))], dark)      # panels below the counter
    for a in ring(1.88, g)[:-1]: beam(m, 'plain', a, a + (0, 0, 2.5), .05, RED, 6)
def fence(m, both):
    c = np.array(shapely.geometry.polygon.orient(FENCE).segmentize(2.6).exterior.coords); h = [z(*p) for p in c]; both(c, -9, -3)
    for p, a in zip(c[:-1], h):      # limestone with a cap
        for w, h0, h1 in ((.12, -.1, .78), (.155, .78, .85), (.10, .85, .89)): quay.box(m, 'coping', np.r_[p, a], (1, 0, 0), (0, 1, 0), w, w, h0, h1, (1, .98, .94))
    for p, q, a, b in zip(c, c[1:], h, h[1:]): halt.rail(m, [(*p, a), (*q, b)], None, .13, .68, IRON)
def build(m, both, posts):
    kiosk(m, both); fence(m, both); r = np.random.default_rng(8); n = k = 0; T = [t for v in json.loads((HERE / 'data/trees.json').read_text()).values() for t in v if PARK.contains(Point(t[:2]))]
    for G in LAWNS:      # benches on the paving, 60 cm from the lawn, looking away from it
        e = G.buffer(.75).exterior
        for s in np.arange(5, e.length, 11.):
            p, q = (np.array(e.interpolate((s + d) % e.length).coords[0]) for d in (0, .4)); u = (q - p)/np.hypot(*(q - p)); v = np.array([-u[1], u[0]]); v = v if G.distance(Point(p + v)) > G.distance(Point(p - v)) else -v
            if not PARK.buffer(-1.2).intersection(OUT.buffer(-1.5)).contains(Point(p)) or any(L.buffer(.4).contains(Point(p)) for L in LAWNS) or FENCE.distance(Point(p)) < 2 or np.hypot(*(p - KIOSK)) < 5: continue
            things.bench(m, np.array((*p, z(*p))), np.array((*u, 0)), np.array((*v, 0)), r); n += 1
            if n % 3 == 0: a = p + u*2.2; b = z(*a); beam(m, 'plain', (*a, b - .1), (*a, b + 3.4), .06, IRON, 8); quay.box(m, 'plain', (*a, b), (1, 0, 0), (0, 1, 0), .17, .17, 3.4, 3.85, (.75, .74, .66)); quay.box(m, 'plain', (*a, b), (1, 0, 0), (0, 1, 0), .21, .21, 3.85, 3.93, IRON); posts.append((*a, .09, b, b + 3)); k += 1
    return n, k, len(T)
if __name__ == '__main__':
    W, P, m = [], [], Model(); n, k, t = build(m, lambda c, a, b: W.append(LineString(c)), P); assert n >= 8 and k >= 3 and t >= 12, (n, k, t); assert np.ptp([z(*p) for p in FENCE.segmentize(1).exterior.coords]) < .05 and abs(z(-839.2, -509.6) + 6.15) < .02, 'not flat round the monument'; print('square fine', n, 'benches', k, 'lamps', t, 'trees')
