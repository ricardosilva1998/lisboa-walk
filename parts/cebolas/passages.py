# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The three arches that lead through the houses of Rua dos Bacalhoeiros up into Alfama (map: building_passage). floors.py lays their floor, rows.py cuts fronts, backs and walls and adds the vaults."""
import math
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
# corners: left and right going in, right and left coming out; z in and out; spring = height of the arch's foot; steps: share of the way where stairs begin; front: rows.py's front and the piece of it that is open
PASS = {'Arco Escuro': dict(c=[(274.60, -623.82), (276.72, -624.96), (279.2, -620.45), (276.80, -619.38)], z=(-5.36, -4.405), tilt=(.125, -.125), spring=2.3, front=('w96322172_0', .3, 2.7)),
    'Portas do Mar': dict(c=[(351.20, -665.70), (353.25, -666.07), (357.70, -657.96), (356.08, -657.06)], z=(-6.53, -6.0), spring=2.5, front=('w96628594_1', -.3, 3.)),
    'Arco da Conceicao': dict(c=[(417.76, -702.90), (419.52, -703.75), (429.65, -685.60), (428.45, -684.68)], z=(-6.93, 1.8), low=-4.35, steps=.60, spring=2.2, front=('w96628632_0', .38, 2.33))}
def section(p, t): a, b, c, d = map(np.array, p['c']); return a + (d - a)*t, b + (c - b)*t
def height(p, t):
    """Middle height of the floor (with steps: the slope through them)."""
    s, z0, z1 = p.get('steps', 1.), p['z'][0], p.get('low', p['z'][1]); return z0 + (z1 - z0)*t/s if t <= s else z1 + (p['z'][1] - z1)*(t - s)/(1 - s)
def floor(add_tri, add_wall):
    """add_tri(three points, material), add_wall(a, b, z0, z1): riser seen from the way up."""
    for p in PASS.values():
        s = p.get('steps', 1.); cut = [(t, height(p, t)) for t in np.linspace(0, s, 5)]
        for (t0, z0), (t1, z1) in zip(cut, cut[1:]): (a, b), (d, c) = section(p, t0), section(p, t1); l, r = p.get('tilt', (0, 0)); a, b, c, d = [*a, z0 + l*t0], [*b, z0 + r*t0], [*c, z1 + r*t1], [*d, z1 + l*t1]; add_tri((a, b, c), 'sett'); add_tri((a, c, d), 'sett')      # tilt: the street across the upper mouth is not level
        if s < 1:
            lo, hi = p['low'], p['z'][1]; n = round((hi - lo)/.17)
            for i in range(n): (a, b), (d, c) = section(p, s + (1 - s)*i/n), section(p, s + (1 - s)*(i + 1)/n); z0, z1 = lo + (hi - lo)*i/n, lo + (hi - lo)*(i + 1)/n; add_wall(tuple(b), tuple(a), z0, z1); add_tri(([*a, z1], [*b, z1], [*c, z1]), 'step'); add_tri(([*a, z1], [*c, z1], [*d, z1]), 'step')
def arch(w, spring, n=10): return [(w/2 - w/2*math.cos(q), spring + w/2*math.sin(q)) for q in np.linspace(0, math.pi, n + 1)]
def vaults(colours):
    """Walls, barrel vault and stone arch rings: triangles and colours."""
    T, C = [], []; plaster, stone = (.46, .43, .37), (.42, .39, .34)
    def quad(a, b, c, d, col): T.extend([[a, b, c], [a, c, d]]); C.extend([col]*2)
    for p in PASS.values():
        ts = np.linspace(0, 1, 7); R = []
        for t in ts: a, b = section(p, t); w = np.hypot(*(b - a)); z = height(p, t); R.append([(*(a + (b - a)*u/w), z + h) for u, h in [(0, -.6), *arch(w, p['spring']), (w, -.6)]])
        for r, q in zip(R, R[1:]):
            for i in range(len(r) - 1): quad(r[i], r[i + 1], q[i + 1], q[i], plaster)
        if 'front' in p:      # wall between the round head and the square hole of the row
            col = colours[p['front'][0]]; col = [(int(col[i:i + 2], 16)/255)**2.2*.9 for i in (0, 2, 4)]
            r = np.array(R[0])[1:-1]; d = (r[-1] - r[0])/np.linalg.norm(r[-1] - r[0]); r = np.r_[[r[0] - d*.2], r, [r[-1] + d*.2]]; top = r[:, 2].max() + .12
            for a, b in zip(r, r[1:]): quad(b, a, [a[0], a[1], top], [b[0], b[1], top], col)
        for r, back in ((R[0], False), (R[-1], True)):      # ring of stone round both mouths, 25 cm wide, 4 cm in front
            a, b = np.array(r[0]), np.array(r[-1]); o = np.array([b[1] - a[1], a[0] - b[0], 0]); o = -o/np.linalg.norm(o)*(1 if back else -1)*.05; m = (a + b)/2; m[2] = r[1][2]
            inner = [np.array(q) for q in r]; out = []
            for q in inner: d = np.array(q) - m; d[2] = max(d[2], 0); out.append(q + d/max(np.linalg.norm(d), 1e-6)*.25)
            for i in range(len(r) - 1): f = [inner[i] + o, out[i] + o, out[i + 1] + o, inner[i + 1] + o]; quad(*(f if not back else f[::-1]), stone); g = [out[i] + o, out[i] - o, out[i + 1] - o, out[i + 1] + o]; quad(*(g if not back else g[::-1]), stone)
    return np.array(T)[:, ::-1], np.array(C)
def mouth(p):
    """Plan of the passage, a little longer at both ends."""
    a, b, c, d = map(np.array, p['c']); f = (d - a)/np.hypot(*(d - a)), (c - b)/np.hypot(*(c - b)); return Polygon([a - f[0]*.7, b - f[1]*.7, c + f[1]*.7, d + f[0]*.7])
def pierce(T, C):
    """Upright triangles that stand across a passage get a round-headed hole."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; up = (np.abs(n[:, 2])/L < .3) & (L > 1e-6); outT, outC, gone = [], [], np.zeros(len(T), bool)
    for p in PASS.values():
        M = mouth(p); way = np.subtract(p['c'][3], p['c'][0]); way = way/np.hypot(*way)
        for j in np.nonzero(up)[0]:
            t = T[j]; q = LineString(t[:, :2]) if np.ptp(t[:, :2], axis=0).max() > 1e-3 else None
            if q is None or not q.intersects(M): continue
            nn = n[j, :2]/np.hypot(*n[j, :2])
            if abs(nn @ way) < .45: continue      # stands along the way, not across
            d = np.array([-nn[1], nn[0]]); o = t[0, :2]; far = LineString([o - d*200, o + d*200]).intersection(M); s = sorted((np.array(e) - o) @ d for e in far.coords); mid = far.centroid; a = np.array(p['c'][0]); t01 = np.clip((np.array(mid.coords[0]) - a) @ way/np.hypot(*np.subtract(p['c'][3], p['c'][0])), 0, 1); z = height(p, t01); w = s[1] - s[0]
            hole = Polygon([(s[0], -40), (s[1], -40), *((s[0] + u, z + h) for u, h in arch(w, p['spring'])[::-1])]); poly = Polygon([((v[:2] - o) @ d, v[2]) for v in t]); rest = poly.difference(hole)
            if rest.area > poly.area - 1e-6: continue
            gone[j] = True
            for g in getattr(rest, 'geoms', [rest]):
                if g.geom_type != 'Polygon' or g.area < 1e-4: continue
                for k in shapely.constrained_delaunay_triangles(g).geoms:
                    v = np.array([[*(o + d*u), h] for u, h in k.exterior.coords[:3]]); v = v if np.cross(v[1] - v[0], v[2] - v[0]) @ n[j] > 0 else v[::-1]; outT.append(v); outC.append(C[j])
    return (np.concatenate([T[~gone], outT]), np.concatenate([C[~gone], outC])) if outT else (T, C)
def walls(W):
    """Stops of the houses with the passages left open, plus the passages' own side walls."""
    out = []; M = [mouth(p) for p in PASS.values()]
    for ax, ay, bx, by, z0, z1 in W:
        l = LineString([(ax, ay), (bx, by)])
        for p, m in zip(PASS.values(), M):
            way = np.subtract(p['c'][3], p['c'][0]); d = np.array([bx - ax, by - ay])
            if l.is_empty or not l.intersects(m) or abs(d @ way) > .85*np.hypot(*d)*np.hypot(*way): continue
            l = l.difference(m)
        for g in getattr(l, 'geoms', [l]):
            if g.geom_type != 'LineString' or g.length < .02: continue
            c = list(g.coords); c = c if np.dot(np.subtract(c[-1], c[0]), (bx - ax, by - ay)) > 0 else c[::-1]; out.append([*(round(v, 2) for v in (*c[0], *c[-1])), z0, z1])
    for p in PASS.values():
        a, b, c, d = p['c']; z = [round(min(p['z']) - 1, 1), round(max(p['z']) + 6, 1)]; out += [[*d, *a, *z], [*a, *d, *z], [*b, *c, *z], [*c, *b, *z]]
    return out
