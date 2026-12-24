# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where every plant of the garden stands, without Blender: shared by trees.py (shapes) and walls.py (trunks to bump into)."""
import json, math, pathlib
import numpy as np
import garden, heights, plan
HERE = pathlib.Path(__file__).resolve().parent; SIZE = dict(laurel=6., young=3.4, umbrella=4.2, olive=4.4, cypress=8.5, broad=8.5, cedar=6., cycas=2.9, cone=1.9, palm=6.5, rose=.8, shrub=1.3)
def clear(kind, x, y, s, a):
    """The survey is good to a metre: a tree that would stand on a wall, a path or in water moves to the nearest lawn."""
    if kind in ('young', 'umbrella', 'rose', 'cone'): return kind, x, y, s, a
    def on(u, v): k = next((q[5] for q in reversed(plan.B) if q[0] <= u < q[1] and q[2] <= v < q[3]), ''); return k in ('lawn', 'funnel')
    for d in np.arange(0, 2.6, .25):
        for w in np.arange(0, math.tau, .5):
            u, v = x + d * math.cos(w), y + d * math.sin(w)
            if on(u, v) and on(u + .7, v) and on(u - .7, v) and on(u, v + .7) and on(u, v - .7): return kind, u, v, s, a
    return kind, x, y, s, a
def ground(x, y):
    """Height of the floor at a place, from the last block over it, else the smooth ground."""
    for q in reversed(plan.B):
        if q[0] <= x < q[1] and q[2] <= y < q[3] and q[5] != 'hedge':
            t = min(1, max(0, (max(abs(x - garden.CX), abs(y - garden.CY)) - garden.R0) / (garden.R1 - garden.R0))) if q[7] == 'c' else (x - q[0]) / (q[1] - q[0]) if q[7] == 'x' else (y - q[2]) / (q[3] - q[2]); return q[4] + (q[6] - q[4]) * t
    return float(heights.level(x, y))
def places():
    """[kind, x, y, scale, turn]"""
    r = np.random.default_rng(7); out = []
    for k, x, y, h, _ in json.loads((HERE / 'study/trees.json').read_text()):
        # the laser sees thin trees at half their height: photo 642 shows 18 to 20 m where it says 9, and 15 to 17 m where it says 11 to 13
        if k == 'cypress' and h > 4:
            if y > 5 and -6135 < x < -6090: h = r.uniform(17.5, 19)
            else: k, h = 'broad', r.uniform(12.5, 17)      # old, wide ones (photos 606, 642)
        elif k == 'olive': h *= 1.4
        m = SIZE[k]; h = h if h > .45 * m and k != 'cycas' else m * r.uniform(.8, 1.05); out.append((k, x, y, float(np.clip(h / m, .55, 2.3)), r.uniform(0, math.tau)))
    for y0, y1 in ((10.7, 57.2), (-57.9, -11.5), (-82.3, -62.6)):      # the western strip is one closed grove of old olive trees (photo 636)
        for x in (-83., -77.8, -72.8):
            for y in np.arange(y0 + 2.5, y1 - 2, 5.6):
                u, v = garden.CX + x + r.uniform(-.8, .8), garden.CY + y + r.uniform(-1.2, 1.2)
                if min(math.dist((u, v), q[1:3]) for q in out) > 3.6: out.append(('olive', float(u), float(v), r.uniform(1.25, 1.75), r.uniform(0, math.tau)))
    for x, y in garden.OSM['trees']: west = x < -6205; s = (.95, 1.25) if west else (.8, 1.1); out.append(('umbrella' if west else 'young', x, y, r.uniform(*s), r.uniform(0, math.tau)))      # young trees on the sunken floor, on the south lawn, and the row between the two western roads: places from OpenStreetMap
    for x0, x1 in garden.SQUARES: out += [('cone', garden.CX + x, garden.CY + y, r.uniform(.85, 1.1), r.uniform(0, math.tau)) for x in (x0 + .8, x1 - .8) for y in (52., 68.1)]      # clipped cones at the corners of the northern squares (photo 642)
    for q in plan.B:
        if q[5] == 'roses':
            for x in np.arange(q[0] + .5, q[1] - .3, .95):
                for y in np.arange(q[2] + .5, q[3] - .3, .95): out.append(('rose', float(x + r.uniform(-.2, .2)), float(y + r.uniform(-.2, .2)), r.uniform(.45, .75), r.uniform(0, math.tau)))
    for x0, x1, y0, y1, z, kind, _, _ in plan.B:      # terraces and courts of the CCB: shrubs in the beds, a grove of olive trees in the west garden
        if kind == 'bed' and x1 < -6250:
            w, d = x1 - x0, y1 - y0
            for _ in range(int(w * d / 5)): out.append(('shrub', float(r.uniform(x0 + .6, x1 - .6)), float(r.uniform(y0 + .6, y1 - .6)), r.uniform(.6, 1.35), r.uniform(0, math.tau)))
            if w * d > 90: out += [('olive', float(r.uniform(x0 + 2, x1 - 2)), float(r.uniform(y0 + 2, y1 - 2)), r.uniform(.6, .85), r.uniform(0, math.tau)) for _ in range(int(w * d / 110))]
    out += [('laurel', x, y, s, x + y) for x, y, s in ((-6299, 5, .85), (-6295, 0, 1.0), (-6298.5, -6, .8), (-6292.5, 6, .7), (-6275.5, 1, .65), (-6275.5, 6.3, .75), (-6353.6, -3, 1.2), (-6353.4, 4, 1.05), (-6430, -52, .85), (-6424, -48.5, .8), (-6417.5, -53, 1.0), (-6410, -50, .8), (-6390, -52, .85), (-6382.5, -49, .8), (-6376, -53, .9), (-6370, -47, .8), (-6299.3, -124, .75))]      # big evergreens of the terraces and of the sunk courts (photos 9, 11, 12)
    out += [('olive', x, y, s, x) for x, y, s in ((-6292, -141.5, 1.), (-6275.5, -141, .9), (-6299.5, -133, .95), (-6258.5, -145, .8))]
    out += [('palm', x, y, s, x) for x, y, s in ((-6287, -141, 1.), (-6279.5, -144.5, .85), (-6271, -140.5, 1.05), (-6263, -145, .8), (-6339, -128, 1.), (-6338.5, -140, .85), (-6313, -126, .95), (-6312.5, -141, 1.1))]      # fan of palms on the two southern terraces (photos 309, 398)
    for x in np.arange(-6446, -6352, 8.): out += [('olive', float(x + r.uniform(-.6, .6)), float(y + r.uniform(-.6, .6)), r.uniform(.8, 1.05), r.uniform(0, math.tau)) for y in (-126., -134., -142.) if x < -6372]
    for x, y in r.uniform((-6075, -95), (-6032, 0), (260, 2)):      # the east side is one thick group of cypresses and grey olive trees (photos 636, 642)
        if len(out) and min(math.dist((x, y), q[1:3]) for q in out) > 4.2 and next((k[5] for k in reversed(plan.B) if k[0] <= x < k[1] and k[2] <= y < k[3]), '') == 'lawn': out.append(('olive', float(x), float(y), float(r.uniform(1.2, 1.6)), float(r.uniform(0, math.tau))))
    return [q for q in (clear(*q) if q[1] > -6210 else q for q in out) if on_bed(q)]
def on_bed(q):
    """Keeps a plant of the CCB only where its bed or lawn is really the top floor."""
    return q[1] > -6230 or next((k[5] for k in reversed(plan.B) if k[0] <= q[1] < k[1] and k[2] <= q[2] < k[3]), '') in ('bed', 'lawn')
