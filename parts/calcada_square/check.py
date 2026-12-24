# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rays straight down on the whole square: finds open holes, faces upside down and two surfaces that nearly touch (flicker). About 2 min.
python3 tools/slot.py blender -b --factory-startup -P parts/calcada_square/check.py   -> cache/check.txt, cache/check.png (one colour per mesh, black = open, white = double). With -- --out new: the same for the trial files, results in cache/new/"""
import colorsys, pathlib, sys
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
HERE = pathlib.Path(__file__).resolve().parent; NEW = 'new' in sys.argv; OUT = HERE / ('cache/new' if NEW else 'cache'); ST = .08; log = open(OUT / 'check.txt', 'w')
OPEN = [(-8, -58.6, 8, -42.4), (-8, 39.7, 8, 55.5), (38.8, -17.7, 42, -7), (38.8, 7.5, 42, 15.1)]      # on purpose: two basins, two metro stairs


def load(p, pick=lambda n: True):
    with bpy.data.libraries.load(str(HERE.parent / p / 'part.blend')) as (s, d): d.objects = [o for o in s.objects if pick(o)]
    return [o for o in d.objects if o and o.type == 'MESH' and 'blots' not in o.name]


co, fa, own = [], [], []
for g, os in (('corner', load('calcada_square/cache/new/calcada' if NEW else 'calcada_square/cache/calcada')), ('new', load('calcada_square/cache/new' if NEW else 'calcada_square')), ('signs', load('signs', lambda n: 'island' in n))):
    for o in os:
        k = len(co); co += [tuple(o.matrix_world @ v.co) for v in o.data.vertices]
        for p in o.data.polygons: fa.append([k + i for i in p.vertices]); own.append(g + ' ' + o.name.split('_m')[0].rstrip('_0123456789'))
T = BVHTree.FromPolygons(co, fa); xs, ys = np.arange(-60, 63, ST), np.arange(-114, 106, ST)
im = np.zeros((len(ys), len(xs), 3)); empty = np.zeros(im.shape[:2], bool); col, near, down = {}, {}, []
for j, y in enumerate(ys):
    for i, x in enumerate(xs):
        x_, y_ = x + .0123, y + .0071; h = T.ray_cast((x_, y_, 1), (0, 0, -1))
        if h[0] is None: empty[j, i] = all(T.ray_cast((x_ + a, y_ + b, 1), (0, 0, -1))[0] is None for a, b in ((.005, 0), (-.005, 0), (0, .005), (0, -.005))); continue      # joints under 1 cm do not count
        o = own[h[2]]; im[j, i] = col.setdefault(o, colorsys.hsv_to_rgb(len(col) * .381 % 1, .8, .9)); z = h[0].z
        if h[1].z < 0: down.append((round(x_, 2), round(y_, 2), o))
        b = T.ray_cast((x_, y_, z - .0002), (0, 0, -1))
        if b[0] is not None and z - b[0].z < .003 and z > .03: near.setdefault((o, own[b[2]]), []).append((round(float(x_), 2), round(float(y_), 2))); im[j, i] = 1
# a hole is an empty patch that does not reach the edge of the picture
todo, holes = empty.copy(), []
for s in zip(*np.nonzero(empty)):
    if not todo[s]: continue
    st, px = [s], []; todo[s] = False
    while st:
        a, b = st.pop(); px.append((a, b))
        for q in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
            if 0 <= q[0] < len(ys) and 0 <= q[1] < len(xs) and todo[q]: todo[q] = False; st.append(q)
    p = np.array(px); lo, hi = p.min(0), p.max(0)
    if lo.min() == 0 or hi[0] == len(ys) - 1 or hi[1] == len(xs) - 1: continue
    box = [round(float(v), 2) for v in (xs[lo[1]], ys[lo[0]], xs[hi[1]], ys[hi[0]])]
    if not any(box[0] >= a and box[1] >= b and box[2] <= c and box[3] <= d for a, b, c, d in OPEN): holes.append((len(px), box))
print('HOLES', len(holes), sorted(holes, reverse=True)[:40], file=log); print('DOWN', len(down), down[:10], file=log)
for k, v in sorted(near.items(), key=lambda t: -len(t[1])): print('NEAR', k, len(v), v[:3], file=log)
a = np.ones((*empty.shape, 4), np.float32); a[..., :3] = im
I = bpy.data.images.new('m', len(xs), len(ys)); I.pixels.foreach_set(a.ravel()); I.filepath_raw = str(OUT / 'check.png'); I.file_format = 'PNG'; I.save(); log.close()
assert not holes and not down, 'open holes or faces upside down, see check.txt'
