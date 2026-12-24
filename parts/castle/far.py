# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light far version, without Blender: uv run -q --with numpy --with scipy python parts/castle/far.py
Writes far.bin: 4 counts (corners, indices, trees, 0), corners xyz, colours, indices, trees (x y z height radius kind turn tone). Axes as in three.js. Reads plan.py, trees.json and the city's ground."""
import json, math, struct, sys
import numpy as np
import plan
from plan import HERE, FLAGS
COLOUR = {'stone': 'bbab8d', 'quoin': 'd2c2a2', 'slit': '2a2621', 'batter': 'a99b82', 'old': '7b7567', 'joint': '39362f', 'coping': 'a39b88', 'plaster': 'b0a48f', 'floor': 'a89c86', 'roof': '8f6a52', 'brick': '96553a', 'metal': '4a4c4c', 'pole': 'e8e8e4', 'red': 'c0182b', 'green': '0c5a34', 'yellow': 'e6c227', 'black': '17171a', 'white': 'e9e9e6'}
KINDS = ['pine', 'olive', 'broad', 'cypress', 'small']

def flags(M):
    M.name = 'flags'; t = np.array([.80, -.52]); n = np.array([.52, .80]); W, H = 3.0, 2.0                  # they hang to the south-east, as in photo sky-758, with one soft wave
    for (x, y), top, kind in FLAGS:
        def fan(points, tag, off=0):                                                                          # u along the flag, v down from its top; each triangle in 9 so that it follows the wave
            for k in range(1, len(points) - 1):
                a, b, c = (np.array(points[i], float) for i in (0, k, k + 1)); at = lambda i, j: a + (b - a)*i/3 + (c - a)*j/3
                for i in range(3):
                    for j in range(3 - i):
                        for tri in [(at(i, j), at(i + 1, j), at(i, j + 1))] + ([(at(i + 1, j), at(i + 1, j + 1), at(i, j + 1))] if i + j < 2 else []):
                            q = [(*(np.array([x, y]) + t*W*u + n*(.25*np.sin(u*6.3)*u + off)), top - .6 - v*H - .3*u) for u, v in tri]
                            if off <= 0: M.face(q, tag)
                            if off >= 0: M.face(q[::-1], tag)
        ring = lambda u, v, r, k: [(u + r*H/W*math.cos(i*2*math.pi/k), v + r*math.sin(i*2*math.pi/k)) for i in range(k)]
        if kind == 'pt':
            fan([(0, 0), (.4, 0), (.4, 1), (0, 1)], 'green'); fan([(.4, 0), (1, 0), (1, 1), (.4, 1)], 'red')
            for s in (-1, 1): fan(ring(.4, .5, .25, 8), 'yellow', s*.02); fan([(.31, .36), (.49, .36), (.49, .56), (.4, .68), (.31, .56)], 'red', s*.035); fan([(.35, .42), (.45, .42), (.45, .54), (.4, .6), (.35, .54)], 'white', s*.05)
        else:                                                                                                  # Lisbon: eight wedges, black and white, the arms in the middle
            edge = [(0, 0), (.5, 0), (1, 0), (1, .5), (1, 1), (.5, 1), (0, 1), (0, .5)]
            for i in range(8): fan([(.5, .5), edge[i], edge[(i + 1) % 8]], ('white', 'black')[i % 2])
            for s in (-1, 1): fan([(.40, .32), (.60, .32), (.60, .56), (.5, .7), (.40, .56)], 'yellow', s*.03)

def corners(M):
    """Paler cut stone at the tower corners and an arrow slit in each free face, laid 3 cm before the wall."""
    for M.name, (q, floor, z, top, kind) in plan.TOWERS.items():
        if kind == 'hip': continue
        for i in range(4):
            a, b, L, t, m = plan.unit(q[i], q[(i + 1) % 4]); out = -m*.03; rect = lambda s0, s1, z0, z1, tag: M.face([(*(a + t*s0 + out), z0), (*(a + t*s1 + out), z0), (*(a + t*s1 + out), z1), (*(a + t*s0 + out), z1)], tag)
            low = floor - (17 if M.name == 'lourenco' else 13)
            for k in range(6): z0, z1 = low + (z - low)*k/6, low + (z - low)*(k + 1)/6; rect(-.03, .75 + .35*(k % 2), z0, z1, 'quoin'); rect(L - .75 - .35*(1 - k % 2), L + .03, z0, z1, 'quoin')
            rect(L*.5 - .09, L*.5 + .09, floor - 3.6, floor - 2.0, 'slit')

def foot_trees(M):
    """Trees and shrubs on the slope below the terrace wall (photo sky-758: hardly any of the wall stands bare), clear of houses and ways. Only seen from outside."""
    import shapely; sys.path[:0] = [str(plan.ROOT/p) for p in ('far', 'city', 'tools')]; from osm import load
    ground = plan.city_ground(); *_, T, L, A = load('osm'); near = shapely.box(355, -390, 480, -70); own = shapely.Polygon(plan.OUTLINE)
    shut = shapely.union_all([g.buffer(2.2) for t, g in A.values() if ('building' in t or 'building:part' in t) and g.intersects(near) and own.intersection(g).area < .5*g.area] + [L[i].buffer(2.2) for i, t in T.items() if 'highway' in t and L[i].intersects(near)] + [own.buffer(.3)]); shapely.prepare(shut)
    rnd = np.random.default_rng(11); out = []
    for (e, m, z), (e2, m2, z2) in zip(M.edge, M.edge[1:]):
        for k in range(90):                                        # first the tall ones, then shrubs between them; all sunk so that no stem shows
            u, d = rnd.random(), rnd.uniform(1.2, 13); x, y = e + (e2 - e)*u - (m + (m2 - m)*u)*d; g = float(ground(x, y)); room = min(z, z2) + 1.0 - g
            kind, h = (rnd.choice(['olive', 'broad'], p=[.45, .55]), rnd.uniform(6, 11)) if k < 30 else ('small', rnd.uniform(2.2, 4.2)); h = min(h, room); w = h*rnd.uniform(.36, .50) if k < 30 else h*rnd.uniform(.5, .75)
            if room < 2.5 or h < 2 or shut.contains(shapely.Point(x, y)) or any((x - a[0])**2 + (y - a[1])**2 < (.5*(w + a[4]))**2 for a in out): continue
            out.append((x, y, g - .27*h, h, w, kind))
    print(len(out), 'trees below the wall'); return out

def main():
    M = plan.build(plan.city_ground()); flags(M); corners(M); P, C, I = [], [], []; n = 0; rnd = np.random.default_rng(5); tone = {}
    for p, tag, name in M.f:
        c = np.array([int(COLOUR[tag][i:i + 2], 16) for i in (0, 2, 4)], float)
        if tag in ('stone', 'quoin', 'old', 'batter', 'plaster', 'floor'): c *= tone.setdefault((name, tag), rnd.uniform(.93, 1.05))
        k = len(p); P.append(p); C.append(np.tile(np.r_[c.clip(0, 255), 60 if tag == 'old' else 255], (k, 1))); I += [(n, n + i, n + i + 1) for i in range(1, k - 1)]; n += k
    P, C, I = np.vstack(P), np.vstack(C).round().astype(np.uint8), np.array(I); v = P[I]; vol = np.einsum('ij,ij->', v[:, 0] - P.mean(0), np.cross(v[:, 1] - P.mean(0), v[:, 2] - P.mean(0)))/6
    assert vol > 0, 'faces point inwards'
    T = json.loads((HERE/'trees.json').read_text()); own = len(T); T += foot_trees(M); r = np.random.default_rng(3); t = np.array([[x, z - .3, -y, h + .3, w, KINDS.index(k), r.uniform(0, 6.283) + 12.566*(i >= own), r.uniform(0, 1)] for i, (x, y, z, h, w, k) in enumerate(T)])      # two turns more: a tree below the wall
    t = t[np.argsort(t[:, 5], kind='stable')]
    (HERE/'far.bin').write_bytes(struct.pack('<4I', len(P), I.size, len(t), 0) + np.c_[P[:, 0], P[:, 2], -P[:, 1]].astype('<f4').tobytes() + C.tobytes() + I.astype('<u4').tobytes() + t.astype('<f4').tobytes())
    print(len(I), 'triangles of stone,', len(t), 'trees,', round((HERE/'far.bin').stat().st_size/1e6, 2), 'MB'); assert len(I) < 14000 and np.isfinite(P).all()

if __name__ == '__main__': main()
