# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Drawing of the paving: compass rose with the world map, border, waves, slabs, lanes, as polygons in the monument's own frame (shape.py), and as a picture at any scale. No Blender.
uv run -q --with numpy --with pillow --with scipy python parts/padrao/art.py      writes far.webp (what far.js lays on the ground)
Measured in photos 47, 55, 131, 145 (NOTES.md): the points of the star look to true north, the map lies square to the monument."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
import leaves
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
from shape import CENTRE, TURN
C, R = np.array([.5, 55.7]), 11.5                       # middle of the rose, radius of the pale disc round the map
STAR, ARROWS, MAP = np.radians([13.9, -8.6, 1.6])      # clockwise from our axis: rays (true north), arrow tips on the disc, the map
PERIOD, BAND, CREST, FIRST = 5.15, 1.27, -8.5, 88.63    # waves: Rossio's pattern 2.09 times as large; a crest at u = CREST
SLABS = dict(u=(-14., 20.), v=(91.3, 112.7), step=(2.65, 3.57), joint=.2)
WEST = [(-22.0, 97.), (-27.9, 57.), (-33.2, 21.), (-33.5, 14.)]      # line of bollards between the lane by the basin and the waves
WESTKERB, EASTKERB = -35.6, 39.8                         # kerbs: asphalt on both piers beyond them (photos 1 and 33)
RIVERSIDE = np.array([(-66, -11.), (-26.7, -12.1), (1.5, -13.7), (49.7, -14.5), (97.9, -16.), (134, -15.7), (145, -13)])
KINDS = ['quay', 'pale', 'wave', 'asphalt', 'beige', 'red', 'dark', 'marble', 'land', 'leaf', 'slab', 'joint', 'white', 'pink', 'stripe']

pol = lambda r, a: C + np.stack([r * np.sin(a), r * np.cos(a)], -1)      # radius in metres, angle clockwise from the axis
def turn(p, a): p = np.asarray(p, float); c, s = np.cos(a), np.sin(a); return C + np.stack([p[..., 0] * c + p[..., 1] * s, -p[..., 0] * s + p[..., 1] * c], -1)
def disc(r, n=720, a0=0., a1=2 * np.pi): return pol(np.full(n, r), np.linspace(a0, a1, n, endpoint=a1 - a0 < 6.28))
def ring(r0, r1, n=720): return np.vstack([disc(r1, n), disc(r1, n)[:1], disc(r0, n)[:1], disc(r0, n)[::-1]])
def circle(c, r, n=48): a = np.linspace(0, 2 * np.pi, n, endpoint=False); return np.asarray(c) + r * np.stack([np.sin(a), np.cos(a)], -1)
def area(p): q = np.roll(p, -1, 0); return (p[:, 0] * q[:, 1] - q[:, 0] * p[:, 1]).sum() / 2

def waves(u0=-46., u1=52., v0=-24., v1=100.):
    q = PERIOD / 4; x = np.unique(np.concatenate([CREST + k * PERIOD / 2 + PERIOD / 4 * -np.cos(np.linspace(0, np.pi, 25)) for k in range(int((u0 - CREST) / PERIOD * 2) - 1, int((u1 - CREST) / PERIOD * 2) + 2)])); t = ((x - CREST) / PERIOD + .25) % 1
    y = np.where(t < .5, 1, -1) * BAND * np.sqrt(np.maximum(0, 1 - ((np.where(t < .5, t, t - .5) * PERIOD - q) / q) ** 2)); out = []
    for k in range(int((FIRST - v1) / 2 / BAND) - 1, int((FIRST - v0) / 2 / BAND) + 2): top = FIRST - 2 * BAND * k + y; out.append(np.vstack([np.column_stack([x, top]), np.column_stack([x, top - BAND])[::-1]]))
    return out
def ray(a, r0, r1, half):
    """Star point split along its middle: (red half, dark half); half = half width at r0 as an angle."""
    m, t = pol(r0, a), pol(r1, a); return np.array([m, pol(r0 / np.cos(half) * .999, a - half), t]), np.array([m, t, pol(r0 / np.cos(half) * .999, a + half)])
def lily(a, r0=1.405 * R, r1=1.285 * R, half=np.radians(7.8)):
    """Dark arc with a cusp towards the middle, between two rays."""
    s = np.linspace(-1, 1, 41); outer = pol(np.full(41, r0), a + s * half); lobe = r0 - .10 - (r0 - r1 - .1) * np.abs(1 - 2 * np.abs(np.abs(s) - .5)) ** 0 * np.clip(1 - np.abs(s), 0, 1) ** 2.2; return np.vstack([outer, pol(lobe, a + s * half)[::-1]])

def layers():
    """[(kind, [polygons])] from the bottom up."""
    out = []; add = lambda k, p: out.append((k, [np.asarray(q, float) for q in p]))
    lane = np.array(WEST); add('wave', waves()); s = SLABS; (a, b), (c, d) = s['u'], s['v']
    add('pale', [[(a - 60, 97.6), (a, 97.6), (a, c - .55), (b, c - .55), (b, 97.6), (90, 97.6), (90, 140), (a - 60, 140)]])
    add('asphalt', [np.vstack([lane, (lane - [3.65, 0])[::-1]]), [(-25.7, 97.), (-22, 97.), (-18.4, 104.5), (-14.2, 109.4), (-14.2, 112.6), (-20.5, 110.), (-24.4, 104.)], [(WESTKERB, 14.), (WESTKERB, -20), (-90, -20), (-90, 30), (-37.15, 21), (-37.15, 14.)], [(EASTKERB, 9.), (EASTKERB, -20), (170, -20), (170, 9)]])
    add('quay', [np.vstack([lane - [3.65, 0], [(-37.15, 21.), (-90, 21), (-90, 60), (-40, 105), (-26, 105)]])] + [[(k - .15, -20), (k + .15, -20), (k + .15, e), (k - .15, e)] for k, e in ((WESTKERB, 14.), (EASTKERB, 9.))] + [np.vstack([RIVERSIDE, (RIVERSIDE + [0, 2.2])[::-1]]), np.vstack([RIVERSIDE, [(170, -40), (-90, -40)]])])      # kerbs; pale stone edge along the river
    add('slab', [[(a, c), (b, c), (b, d), (a, d)]]); j = s['joint'] / 2
    add('joint', [[(u - j, c), (u + j, c), (u + j, d), (u - j, d)] for u in np.arange(a, b + .1, s['step'][0])] + [[(a, v - j), (b, v - j), (b, v + j), (a, v + j)] for v in np.arange(c, d + .1, s['step'][1])])
    P = turn; L = lambda p: STAR_TOP + turn(np.asarray(p, float), STAR) - C; STAR_TOP = pol(27.4, STAR)      # sign of north among the waves
    add('pink', [L(circle((-1.75, .3), 1.75)), L(circle((1.75, .3), 1.75))]); add('joint', [L(circle((-1.35, .1), 1.15)), L(circle((1.35, .1), 1.15)), L([(-.5, 3.), (0, 6.8), (.5, 3.), (.25, -3.), (-.25, -3.)])]); add('white', [L(circle((-1.2, 0), .7)), L(circle((1.2, 0), .7))] + [L(circle(p, .42, 20)) for p in ((-.75, 4.2), (.75, 4.2), (-.6, 3.1), (.6, 3.1))] + [L([(-.3, 2.6), (.3, 2.6), (.18, -2.), (-.18, -2.)])])
    # rose from outside in
    add('beige', [disc(2.10 * R)]); add('red', [ring(2.075 * R, 2.09 * R), ring(1.945 * R, 1.957 * R)]); add('white', [ring(1.967 * R, 2.065 * R)]); n = 240; g = np.arange(n) * 2 * np.pi / n
    add('dark', [np.array([pol(1.97 * R, a), pol(2.016 * R, a + np.pi / n * .92), pol(2.062 * R, a), pol(2.016 * R, a - np.pi / n * .92)]) for a in g])
    step = np.pi / 8; big = [ray(STAR + i * step, R, 1.935 * R, np.radians(8.6)) for i in range(16)]; small = [ray(STAR + (i + .5) * step, 1.505 * R, 1.925 * R, np.radians(8.1)) for i in range(16)]
    add('dark', [lily(STAR + (i + .5) * step) for i in range(16)]); add('red', [p[0] for p in big + small]); add('dark', [p[1] for p in big + small]); add('beige', [disc(R)])
    # arrows and scallops
    add('dark', [disc(.80 * R)]); dg = np.radians; lobes = []
    for i in range(8):
        a = ARROWS + i * np.pi / 4
        for m, w in ((17.6, 5.9), (28.4, 5.6), (39.6, 0)):
            if w: lobes.append(circle(pol(.822 * R, a + dg(m - .3 if m < 20 else m - 1.)), .1035 * R))
        lobes += [circle(pol(.806 * R, a + dg(s * 6.35)), .048 * R) for s in (1, -1)] + [circle(pol(.845 * R, a + dg(s * 9.)), .078 * R) for s in (1, -1)] + [circle(pol(.838 * R, a + dg(s * 14.6)), .096 * R) for s in (1, -1)]
    add('beige', [np.vstack([disc(.80 * R + .02), disc(.80 * R + .02)[:1], disc(R)[:1], disc(R)[::-1]])] + lobes)
    add('dark', [np.array([pol(.72 * R, a - .035), pol(.835 * R, a - .012), pol(.825 * R, a - .072), pol(R, a), pol(.825 * R, a + .072), pol(.835 * R, a + .012), pol(.72 * R, a + .035)]) for a in ARROWS + np.arange(8) * np.pi / 4])
    add('beige', [disc(.7105 * R)]); m = 288; g = np.arange(m) * 2 * np.pi / m; w = np.pi / m; add('dark', [np.array([pol(.624 * R, a), pol(.661 * R, a + w), pol(.669 * R, a + w), pol(.7085 * R, a), pol(.669 * R, a - w), pol(.661 * R, a - w)]) for a in g])
    d = json.loads((HERE / 'measure/rose_lines.json').read_text()); M = lambda p: turn(p, MAP); add('dark', [disc(.588 * R)]); add('marble', [M(d['top'] + d['low'][::-1])])
    big = sorted((np.array(p) for p in d['land']), key=lambda p: -abs(area(p))); add('land', [M(p) for p in big if area(p) > 0]); add('marble', [M(p) for p in big if area(p) < 0])
    for k, polys in leaves.layers(): add(k, [M(p) for p in polys])
    return out

COLOUR = dict(quay=(150, 144, 133), pale=(196, 187, 172), wave=(104, 105, 106), asphalt=(84, 84, 84), beige=(203, 191, 172), red=(176, 121, 102), dark=(88, 93, 101), marble=(214, 207, 194), land=(168, 110, 97), leaf=(205, 200, 186), shade=(150, 155, 147), slab=(190, 180, 164), joint=(105, 103, 100), white=(214, 208, 196), pink=(188, 143, 129), stripe=(104, 105, 106))
def picture(box, ppm, over=3, colour=COLOUR):
    """Colour picture (h, w, 3) of box = west, south, width, height in project metres."""
    from PIL import Image, ImageDraw
    k = ppm * over; w, h = round(box[2] * k), round(box[3] * k); im = Image.new('RGB', (w, h), colour['pale']); d = ImageDraw.Draw(im); c, s = np.cos(TURN), np.sin(TURN)
    for kind, polys in layers():
        for p in polys:
            x, y = CENTRE[0] + p[:, 0] * c - p[:, 1] * s, CENTRE[1] + p[:, 0] * s + p[:, 1] * c; q = np.column_stack([(x - box[0]) * k, h - (y - box[1]) * k])
            if (q.max(0) > 0).all() and q[:, 0].min() < w and q[:, 1].min() < h: d.polygon([tuple(v) for v in q], fill=colour[kind])
    return np.asarray(im.resize((w // over, h // over), Image.BOX))
def main():
    from PIL import Image
    from scipy.ndimage import gaussian_filter
    from ground import PICTURE
    a = picture(PICTURE, 2048 / PICTURE[2], 4).astype(float); rng = np.random.default_rng(1); n = sum(gaussian_filter(rng.standard_normal(a.shape[:2]), s) * s * g for s, g in ((.6, .8), (6, 2.5), (30, 4.))); a = a * (1 + .02 * n[..., None]); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(HERE / 'far.webp', quality=82, method=6); print(a.shape, (HERE / 'far.webp').stat().st_size // 1000, 'kB')
if __name__ == '__main__': main()
