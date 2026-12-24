# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the corner houses heritage.py and no69.py share on top of houses.py: a side front that starts at the corner, iron pictures of their own (houses2_tex.py), a thin moulding along any line, zinc roofs with dormers."""
import houses
from houses import *
ZINC = (.27, .30, .335)
def iron(name):
    """The rail picture of this house in place of houses_rail."""
    old = houses.materials
    def materials(also=()):
        o = old(also)
        if not FAR: next(n for n in o['lace'].node_tree.nodes if n.type == 'TEX_IMAGE').image = bpy.data.images.load(str(TEX / f'{name}_rail_c.webp'), check_existing=True); next(n for n in o['lace'].node_tree.nodes if n.type == 'TEX_IMAGE').image.alpha_mode = 'CHANNEL_PACKED'
        return o
    houses.materials = materials
def ledge(m, a, b, o, prof, mat='stone', tint=STONE):
    """Short cornice from a to b with mitred returns and a cover; prof as in moulding, o: depth of the block it sits on."""
    p = [(0, a), (o, a), (o, b), (0, b)]; moulding(m, p, prof, mat, tint, False); r, z = prof[-1]; plate(m, [(0, a - r), (o + r, a - r), (o + r, b + r), (0, b + r)], z, mat, tint); r, z = prof[0]; plate(m, [(0, a - r), (o + r, a - r), (o + r, b + r), (0, b + r)], z, mat, mul(tint, .8), True)
def band(m, pts, w, o, mat='paint', tint=WHITE):
    """Thin raised strip of width w along a line of (y, z) points, left to right."""
    p = np.array(pts, float); d = np.diff(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[-d[:, 1], d[:, 0]]; q = np.array([n[0]] + [(a + b) / (1 + a @ b) for a, b in zip(n, n[1:])] + [n[-1]]) * w / 2; k = len(p)
    v = [(e, *r) for e in (0, o) for g in (p - q, p + q) for r in g]; A, B, C, D = 0, k, 2 * k, 3 * k; f = []
    for i in range(k - 1): f += [[C + i, C + i + 1, D + i + 1, D + i]] + ([] if FAR else [[A + i, A + i + 1, C + i + 1, C + i], [D + i, D + i + 1, B + i + 1, B + i]])
    m.add(v, f, mat, tint=tint)
def dormer(m, c, w, z0, z1, d, back, win, tint=ZINC, arch=0., sash=WHITE, mat='matt'):
    """Dormer box: front d metres behind the house line, back to depth back; win: width, foot and head of its window."""
    q = segment(c, w, z0, z1 - arch, arch) if arch else rect(c, w, z0, z1); a, b, e = win; h = segment(c, a, b, e - arch * .6, arch * .6) if arch else rect(c, a, b, e)
    slab(m, q, [] if FAR else [h], -back, -d, mat, tint, back=False)
    if FAR: pane(m, h, [], -d + .02, 'paint', sash); [face(m, -d + .03, c + s * a / 4 - a * .17, c + s * a / 4 + a * .17, b + .1, e - .1 - arch * .6, 'glass') for s in (-1, 1)]; return
    hole(m, h, -d, -d - .10, mat, mul(tint, .8)); glass(m, h, -d - .10, k=.9); border(m, h, -d - .10, .06, .05, sash); bar(m, -d - .10, -d - .04, c - .05, c + .05, b, e - arch * .2 - .03, 'paint', sash)
def seams(m, path, prof, step, tint=ZINC):
    """Standing seams of a zinc roof up the slopes of prof, on every stretch of the path."""
    if FAR: return
    p = np.array(path, float); d = np.diff(p, axis=0); n = np.hypot(*d.T); d /= n[:, None]; e = np.c_[d[:, 1], -d[:, 0]]
    q = [e[0]] + [(a + b) / (1 + a @ b) for a, b in zip(e, e[1:])] + [e[-1]]
    for i in range(len(d)):
        k = max(1, round(n[i] / step))
        for j in range(1, k):
            f = j / k; tube(m, [(*(p[i] + q[i] * r) * (1 - f) + (p[i + 1] + q[i + 1] * r) * f, z + .012) for r, z in prof], .016, 'matt', 4, tint=mul(tint, .85), up=(d[i][0], d[i][1], 0))
