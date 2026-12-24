# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Igreja da Encarnação and Igreja do Loreto, the two church fronts of Largo do Chiado.
python3 tools/slot.py blender -b --factory-startup -P parts/chiado/churches.py -- build encarnacao|loreto [light]     glb/<name>.glb or glb/<name>_light.glb
python3 tools/slot.py blender -b --factory-startup -P parts/chiado/churches.py -- view <cam,cam,...> [light]          cache/churches/<cam>.jpg; several steps in one job: build loreto + view l1090
python3 parts/chiado/churches.py pack     after the builds: smaller files
Facades are drawn as (o out of the wall, y to the right, z up) and stood on their map line; all sizes come from photos fitted to the map (NOTES-churches.md)."""
import json, math, pathlib, sys
if sys.argv[1:] == ['pack']:          # on the main Mac, after the builds: smaller number formats, read by three.js without a decoder (as parts/arch/pack.py)
    import subprocess
    for f, most in (('encarnacao', 7), ('loreto', 7), ('encarnacao_light', .15), ('loreto_light', .15)):
        f = pathlib.Path(__file__).resolve().parent / f'glb/{f}.glb'; tmp = f.with_suffix('.tmp.glb')
        if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]: subprocess.run([str(f.parents[3] / 'node_modules/.bin/gltf-transform'), 'quantize', str(f), str(tmp), '--quantize-position', '16', '--quantize-normal', '8', '--quantize-texcoord', '16'], check=True, capture_output=True); tmp.replace(f)
        mb = f.stat().st_size / 1e6; print(f.name, round(mb, 2), 'MB'); assert mb <= most, f
    sys.exit()
import bpy, bmesh, numpy as np
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
ARG = sys.argv[sys.argv.index('--') + 1:]; sys.argv = sys.argv[:1]          # kit reads --far from the command line
sys.path[:0] = [str(ROOT / 'parts/carmo'), str(ROOT / 'parts/buildings')]
import kit, mats, tex, paint, mesh as K
from kit import Mesh, box, run, prism, tube, lathe, inset, ball, pane, skirt, stand, meet, panel, plate, arc
CACHE = HERE / 'cache/churches'; CARMO = ROOT / 'parts/carmo/tex'; BLD = ROOT / 'parts/buildings/tex'
S = 'stone'; P = 'plaster'; OS = (.70, .65, .575)          # OS: the stone's colour on the plaster picture, for carved pieces that must show no joints
DOOR = (.52, .74, 1.); IRON = (.16, .5, 1.6); WHITE = (.86, .86, .83)

# ---------- small tools ----------
def loc(fr, o, y):
    a, b = np.array(fr[0]), np.array(fr[1]); d = (b - a) / np.hypot(*(b - a)); return (a[0] + d[0] * y + d[1] * o, a[1] + d[1] * y - d[0] * o)
def plan(*segs):
    """One plan line through several facades: [(frame, [(o, y)...])...]; where the frame changes the two lines are carried to their crossing."""
    out = []
    for fr, pts in segs:
        q = [loc(fr, *p) for p in pts]
        if out: d, e = np.subtract(out[-1], out[-2]), np.subtract(q[1], q[0]); out[-1] = meet(out[-1], d, q[0], e); q = q[1:]
        out += q
    return out
def mirrored(pts, W): return [(o, W - y) for o, y in pts[::-1]]
def rect(c, w, z0, z1): return [(c + w / 2, z0), (c + w / 2, z1), (c - w / 2, z1), (c - w / 2, z0)]
def arched(c, w, z0, zs, rise, n=14): return [(c + w / 2, z0)] + [(2 * c - y, z) for y, z in arc(c - w / 2, c + w / 2, zs, rise, n)] + [(c - w / 2, z0)]
def oval(c, z, a, b, n=24): return [(c + a * math.cos(t), z + b * math.sin(t)) for t in np.arange(n) * math.tau / n]
def curve(pts, n=5):
    """Smooth line through points (Catmull-Rom)."""
    p = np.array([2 * np.array(pts[0]) - pts[1], *pts, 2 * np.array(pts[-1]) - pts[-2]], float); r = []
    for i in range(1, len(p) - 2):
        for t in np.arange(n) / n: a, b, c, d = p[i - 1:i + 3]; r.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return r + [tuple(pts[-1])]
def sym(c, half): return [(c + a, z) for a, z in half] + [(c - a, z) for a, z in half[::-1] if abs(a) > 1e-6]          # half: right side, from outside to the middle
def reveal(m, pts, o0, o1, mat=S, tint=(1, 1, 1), closed=True):
    n = len(pts); m.add([(o0, *q) for q in pts] + [(o1, *q) for q in pts], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n if closed else n - 1)], mat, tint=tint)
def sweep(m, pts, sec, mat, tint, closed, smooth, size):
    """kit.sweep with true mitres: that one leans over at a corner between a long and a short side."""
    p = np.asarray(pts, float); e = np.roll(p, -1, 0) - p; e /= np.hypot(*e.T)[:, None] + 1e-9; b = np.roll(e, 1, 0)
    if not closed: e[-1], b[0] = b[-1], e[0]
    t = e + b; t /= np.hypot(*t.T)[:, None] + 1e-9; q = np.c_[t[:, 1], -t[:, 0]] / np.maximum((t * e).sum(1), .5)[:, None]; n, j = len(p), len(sec); s = np.r_[0, np.cumsum(np.hypot(*(np.roll(p, -1, 0) - p).T))] / size; c = [*sec, sec[0]]; w = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(c, float), axis=0).T))] / size; v, f, uv = [], [], []
    for i in range(n if closed else n - 1):          # each side has its own corners, so the picture runs on behind the last one
        k = len(v); v += [(o, *(p[a] + q[a] * r)) for a in (i, (i + 1) % n) for r, o in c]; uv += [(b_, s[i + a]) for a in (0, 1) for b_ in w]; f += [[k + a, k + j + 1 + a, k + j + 2 + a, k + a + 1] for a in range(j)]
    if not closed: f += [list(range(j)), [k + j + 1 + a for a in range(j)][::-1]]
    m.add(v, f, mat, smooth, tint, uv)
def frame(m, pts, sec, closed=False, mat=S, tint=(1, 1, 1), smooth=False): sweep(m, pts, sec[::-1], mat, tint, closed, smooth, 5.76)          # sec: (r away from the opening, o) from the opening outwards
FR = lambda o, w=.26, h=.10: [(0, o - .1), (0, o + h * .30), (w * .20, o + h * .34), (w * .22, o + h * .60), (w * .46, o + h * .60), (w * .48, o + h * .84), (w * .66, o + h * .84), (w * .74, o + h * 1.05), (w * .82, o + h * 1.3), (w * .96, o + h * 1.3), (w, o + h * .9), (w, o - .1)]
def cornice(o, d=.32, h=.28): return [(-h, o - .1), (-h, o + d * .16), (-h * .84, o + d * .22), (-h * .66, o + d * .42), (-h * .56, o + d * .46), (-h * .52, o + d * .80), (-h * .26, o + d * .82), (-h * .16, o + d * .96), (-h * .05, o + d), (0, o + d), (.03, o - .1)]
def wrap(m, y0, y1, o, prof, back=-.4, mat=S, tint=(1, 1, 1)): skirt(m, [(back, y0), (o, y0), (o, y1), (back, y1)], prof, mat, tint)
def disc(m, o, y, z, prof, n=16, mat=S, tint=(1, 1, 1), ay=1., az=1.):
    """Turned piece whose axis points out of the wall: prof [(radius, out)...] from the rim to the middle."""
    k = len(prof); m.add([(o + h, y + ay * r * math.cos(t), z + az * r * math.sin(t)) for r, h in prof for t in np.arange(n) * math.tau / n], [[a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i] for a in range(k - 1) for i in range(n)], mat, True, tint)
def rosette(m, o, y, z, r, petals=10, tint=OS):
    disc(m, o, y, z, [(r, -.02), (r, .05), (r * .92, .08), (r * .80, .08), (r * .74, .03), (r * .70, .03)], 16, P, tint); disc(m, o, y, z, [(r * .72, .02), (0.001, .02)], 12, P, tuple(.7 * x for x in tint))
    for i in range(petals): t = math.tau * i / petals; tube(m, [(o + .03, y + r * a * math.cos(t), z + r * a * math.sin(t)) for a in (.16, .45, .68)], [r * .05, r * .13, r * .08], P, 4, tint=tint)
    ball(m, (o + .05, y, z), (.05, r * .17, r * .17), P, 8, 5, tint)
def scroll(m, o, y, z, r, turn=1, start=0., wide=.09, loops=1.5, mat=P, tint=OS, tail=None):
    """Volute: a band rolled up towards (y, z); tail: more (y, z) points in front of it."""
    t = np.linspace(0, loops * math.tau, int(loops * 9) + 1); q = r * (1 - .80 * t / t[-1]); pts = [(o, *p) for p in tail or []] + [(o + .02 * i / len(t), y + a * math.cos(start + turn * b), z + a * math.sin(start + turn * b)) for i, (a, b) in enumerate(zip(q, t))]
    k = len(tail or []); tube(m, pts, [wide * .5] * k + list(np.linspace(wide * .5, wide * .26, len(t))), mat, 5, True, tint, up=(1, 0, 0)); ball(m, (o + .02, y, z), (wide * .55, r * .20, r * .20), mat, 5, 3, tint)
def leaf(m, o, y, z, ang, l, w=None, lift=.10, tint=OS):
    """Carved acanthus leaf lying on the wall, growing from (y, z) towards ang (degrees), its tip curling out."""
    w = w or l * .42; a = math.radians(ang); n = 7; v = []; f = []
    for i in range(n):
        t = i / (n - 1); b = w * .5 * math.sin(math.pi * min(1, t * .86 + .12)) ** .8 * (1 + .30 * math.cos(t * math.pi * 7)); h = lift * (.45 + .75 * t * t); s = l * t
        for c, e in ((-1, -.03), (-.55, .75 * h + .02), (0, h * .55), (.55, .75 * h + .02), (1, -.03)): u = c * b; v.append((o + (e if abs(c) == 1 and t < .9 else e + .02), y + s * math.cos(a) - u * math.sin(a), z + s * math.sin(a) + u * math.cos(a)))
    for i in range(n - 1): f += [[i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1] for j in range(4)]
    m.add(v, f, P, True, tint)
def shell(m, o, y, z, r, a0=0, a1=180, n=5, tint=OS):
    for i in range(n): t = a0 + (a1 - a0) * (i + .5) / n; leaf(m, o, y, z, t, r * (1 - .14 * abs(i - (n - 1) / 2) / n * 2), r * .42, .10, tint)
    ball(m, (o + .05, y, z), (.07, r * .2, r * .2), P, 6, 4, tint)
def garland(m, pts, o, r=.06, tint=OS, step=.72):
    p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; rr = np.random.default_rng(int(abs(p.sum() * 100)) % 9999)
    if len(p) > 1: tube(m, [(o + r * .3, *q) for q in p], r * .62, P, 4, tint=tuple(.8 * x for x in tint), up=(1, 0, 0))
    for q in np.arange(0, s[-1], r * 2 * step): y, z = [np.interp(q, s, p[:, i]) for i in (0, 1)]; k = r * rr.uniform(.75, 1.2); ball(m, (o + k * .5, y + rr.normal(0, r * .3), z + rr.normal(0, r * .3)), (k * 1.1, k * .85, k * .85), P, 5, 3, tint)
def baluster(m, o, y, z, h, r=.085, n=8, tint=OS):
    lathe(m, [(r * a, h * b) for a, b in ((1.05, 0), (1.05, .08), (.62, .11), (1.02, .34), (.52, .60), (.80, .67), (.62, .73), (.72, .88), (1.05, .92), (1.05, 1))], (o, y, z), P, n, tint)
def joinery(m, o, pts, nx, zs, mat=P, tint=WHITE, bar=.055, centre=.10, glass='glass', gt=(.030, .034, .040), arch=None):
    """Glass in an opening with a painted wooden frame, nx panes across, bars at heights zs."""
    pane(m, pts, [], o - .05, glass, gt); y = [p[0] for p in pts]; z = [p[1] for p in pts]; a, b, z0, z1 = min(y), max(y), min(z), max(z); frame(m, inset(kit.ccw(pts), .07).tolist(), [(-.01, o - .06), (0, o + .03), (.09, o + .03), (.09, o - .06)], True, mat, tint)
    top = lambda q: np.interp(q, *zip(*sorted((p for p in pts if p[1] > z0 + .01), key=lambda p: p[0]))) if arch else z1
    for i in range(1, nx): q = a + (b - a) * i / nx; k = centre if nx % 2 == 0 and i == nx // 2 else bar; box(m, o - .05, o + (.045 if k == centre else .02), q - k / 2, q + k / 2, z0, float(top(q)), mat, .008, tint=tint)
    for h in zs: box(m, o - .05, o + .015, a, b, h - bar / 2, h + bar / 2, mat, .008, tint=tint)
def bars(m, o, c, w, z0, z1, d=2):
    """Forged window grille: straight bars with diagonals."""
    y0, y1 = c - w / 2, c + w / 2; g = lambda a, b, r=.013: tube(m, [(o, *a), (o, *b)], r, 'wood', 4, tint=IRON)
    for i in range(d * 2 + 1): y = y0 + w * i / (d * 2); g((y, z0), (y, z1))
    n = max(2, round((z1 - z0) / w * d))
    for i in range(n + 1): z = z0 + (z1 - z0) * i / n; g((y0, z), (y1, z))
    for i in range(n):
        for j in range(d): a, b, e, f = y0 + w * j / d, y0 + w * (j + 1) / d, z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n; k = (i + j) % 2; g((a, e if k else f), (b, f if k else e), .010)
def niche(m, c, w, z0, zs, o, depth=None, tint=OS, n=12):
    """Half-round niche with a domed head behind an arched opening."""
    r = w / 2; d = depth or r; rows = [(1, z0), (1, zs)] + [(math.cos(t), zs + r * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .07, 7)[1:]]; v = [(o - d * k * math.sin(a), c + r * k * math.cos(a), z) for k, z in rows for a in np.linspace(0, math.pi, n + 1)]; N = n + 1
    m.add(v, [[i * N + j + 1, i * N + j, (i + 1) * N + j, (i + 1) * N + j + 1] for i in range(len(rows) - 1) for j in range(n)] + [[(len(rows) - 1) * N + j for j in range(N)]], P, True, tuple(.92 * x for x in tint)); m.add([(o - d * math.sin(a), c + r * math.cos(a), z0) for a in np.linspace(0, math.pi, N)], [list(range(N))], P, tint=tint)
def cap(w, h, n_eggs=5, lite=False):
    """Composite pilaster capital, standing on z = 0 with its middle at y = 0."""
    m = Mesh(); b = w / 2; wrap(m, -b, b, 0, [(0, 0), (.05, .01), (.07, .05), (.05, .09), (.01, .10)]); box(m, -.3, .015, -b, b, .1, h * .70, S)
    nt = 5 if lite else 7
    for i in range(nt): y = -b + w * (i + .5) / nt; tube(m, [(.02, y, .12), (.02, y, h * .52)], w / nt * .36, P, 4 if lite else 5, tint=OS)
    for s in (-1, 1):
        y = s * (b + .05); z = h * .62; r = w * .285; disc(m, .02, y, z, [(r, -.32), (r, .17), (r * .9, .21), (r * .8, .17)], 8 if lite else 12, P, OS); disc(m, .17, y, z, [(r * .82, 0), (.001, .0)], 12, P, tuple(.6 * x for x in OS)); scroll(m, .22, y, z, r * .86, -s, math.pi / 2, .055, 1.2 if lite else 1.7)
        if lite: continue
        garland(m, [(s * b * .52, h * .5), (s * b * .52, h * .16)], .04, .052); leaf(m, .03, s * b * .2, h * .52, 90 - s * 30, .26, lift=.07)
    for i in range(0 if lite else n_eggs): ball(m, (.10, (i - (n_eggs - 1) / 2) * w * .115, h * .66), (.07, w * .045, .08), P, 6, 4, OS)
    q = [(-.3, -b - .20), (.24, -b - .22), (.27, -b - .12)] + [(.13 + .13 * (2 * t - 1) ** 2, (2 * t - 1) * (b + .06)) for t in np.linspace(.08, .92, 7)] + [(.27, b + .12), (.24, b + .22), (-.3, b + .20)]
    skirt(m, q, [(-.06, h * .84), (-.02, h * .86), (0, h * .92), (.03, h * .94), (.03, h), (-.2, h + .01)]); shell(m, .10, 0, h * .84, .26, 10, 170, 3); return m
def urn(m, o, y, z, h, r, n=12, mat=P, tint=OS): lathe(m, [(r * a, h * b) for a, b in ((.62, 0), (.62, .05), (.34, .08), (.30, .15), (.55, .20), (.62, .26), (.74, .44), (.98, .62), (1.0, .66), (.80, .69), (.45, .73), (.38, .78), (.52, .82), (.50, .88), (.30, .95), (.02, 1))], (o, y, z), mat, n, tint)
def vase(m, o, y, z, h):
    """Square rococo vase with a flame (Encarnação, on the parapet)."""
    r = h * .22; lathe(m, [(r * a, h * b) for a, b in ((.58, 0), (.58, .05), (.28, .09), (.26, .15), (.50, .21), (.62, .29), (.54, .35), (.78, .50), (1., .61), (.97, .65), (.66, .68), (.32, .72), (.28, .76), (.44, .81), (.42, .87), (.22, .95), (.02, 1))], (o, y, z), P, 12, OS)
    for t in np.arange(4) * math.pi / 2 + math.pi / 4: k = Mesh(); scroll(k, 0, 0, h * .60, r * .30, 1, 0, .10, .9); leaf(k, -r * .22, 0, h * .34, 90, h * .20, lift=.05); turn(m, k, o + math.cos(t) * r * .92, y + math.sin(t) * r * .92, z, t)
def turn(m, src, o, y, z, t):
    """Join src turned by t about the upright axis: t = 0 looks out of the wall."""
    k = Mesh(); k.join(src); c, s = math.cos(t), math.sin(t); k.v = [(o + a * c - b * s, y + a * s + b * c, z + h) for a, b, h in k.v]; m.join(k)
def ell(m, c, r, ang=0, seg=14, ring=9):
    """Ellipsoid turned by ang in the plane of the wall."""
    k = Mesh(); ball(k, (0, 0, 0), r, P, seg, ring, OS); a = math.radians(ang); k.v = [(c[0] + o, c[1] + y * math.cos(a) - z * math.sin(a), c[2] + y * math.sin(a) + z * math.cos(a)) for o, y, z in k.v]; m.join(k)
def limb(m, pts, r): tube(m, curve(pts, 4), np.interp(np.linspace(0, 1, (len(pts) - 1) * 4 + 1), np.linspace(0, 1, len(r)), r), P, 10, True, OS); ell(m, pts[0], r[0]); ell(m, pts[-1], r[-1])
def fused(src, voxel, faces, tint=OS):
    """One carved skin out of overlapping shapes, darker in its hollows."""
    f = K.fuse(src, voxel, faces, .55, 1); f.t = [tuple(a * b for a, b in zip(t, tint)) for t in f.t]; return f
def saint(h, kind='john', faces=4600):
    """Standing robed figure, base at z = 0, looking out of the wall: weight on one leg, folds falling from the hip, a cloak across the body."""
    m = Mesh(); s = h / 1.9; n, k = 72, 60; v = []
    for i in range(k):
        z = 1.62 * i / (k - 1); hy = np.interp(z, [0, .15, .5, .85, 1.02, 1.2, 1.38, 1.47, 1.53, 1.62], [.27, .25, .22, .215, .185, .20, .225, .17, .075, .06]); ho = np.interp(z, [0, .15, .5, .85, 1.02, 1.2, 1.38, 1.47, 1.53, 1.62], [.21, .19, .16, .165, .145, .155, .145, .11, .07, .06]); cy = .055 * math.sin((z - .1) * 2.6) - .02; co = .03 * math.sin(z * 2.2)
        for j in range(n):
            t = math.tau * j / n; low = np.clip((1.05 - z) / .8, 0, 1); f = abs(math.sin(3.5 * t + 1.3 * z + .8 * math.sin(2 * t + z * 2))) ** .7 - .5; g = abs(math.sin(5 * (z * 1.15 + .42 * math.sin(t) + .1 * math.cos(2 * t)) + .5)) ** .8 - .5; up = np.clip((z - .75) / .2, 0, 1) * np.clip((1.46 - z) / .1, 0, 1); knee = .055 * math.exp(-((z - .55) / .2) ** 2 - ((t - .55) / .45) ** 2)
            r = 1 + .46 * low * f + .36 * up * g; v.append(((co + ho * r * math.cos(t) + knee), cy + hy * r * math.sin(t), z))
    m.add(v, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(k - 1) for j in range(n)] + [list(range(n))[::-1], [(k - 1) * n + j for j in range(n)]], P, True, OS)
    for q in range(4): w = q * .055; limb(m, [(.10 - .02 * q, -.22, 1.34 - w), (.20, -.05, 1.12 - w), (.20, .12, .98 - w), (.10, .24, .90 - w * .8), (.06, .27, .55 - w)], [.035, .045, .05, .055, .03])          # cloak: folds from the shoulder to the other hip
    hy = -.03; ell(m, (.05, hy, 1.70), (.095, .080, .115)); ell(m, (.015, hy, 1.735), (.105, .098, .105)); ell(m, (.135, hy, 1.69), (.022, .014, .028)); limb(m, [(.0, hy, 1.5), (.03, hy, 1.64)], [.065, .055])
    for sgn in (-1, 1): limb(m, [(-.01, hy + sgn * .085, 1.74), (-.04, hy + sgn * .10, 1.62), (-.03, hy + sgn * .11, 1.50)], [.04, .045, .03])
    if kind in ('peter', 'paul'): limb(m, [(.10, hy, 1.64), (.13, hy, 1.55), (.12, hy, 1.44)], [.06, .055, .025])
    if kind == 'peter': limb(m, [(.0, .20, 1.40), (.10, .33, 1.22), (.17, .30, 1.42)], [.085, .075, .05]); ell(m, (.18, .30, 1.47), (.035, .04, .06)); tube(m, [(.2, .30, 1.42), (.2, .33, 1.66)], .018, P, 6, True, OS); limb(m, [(.0, -.21, 1.40), (.10, -.32, 1.15), (.22, -.14, 1.06)], [.085, .08, .05])
    elif kind == 'mary': limb(m, [(.0, -.20, 1.40), (.10, -.28, 1.15), (.21, -.08, 1.12)], [.08, .075, .045]); limb(m, [(.0, .20, 1.40), (.10, .29, 1.15), (.23, .12, 1.20)], [.08, .075, .045]); ell(m, (.17, .10, 1.32), (.07, .07, .12)); ell(m, (.18, .10, 1.49), (.052, .05, .06)); limb(m, [(-.05, hy, 1.82), (-.1, hy, 1.5), (-.1, hy, .9)], [.10, .17, .19])
    else: limb(m, [(.0, -.21, 1.40), (.08, -.33, 1.16), (.22, -.22, 1.04)], [.085, .08, .05]); limb(m, [(.0, .20, 1.40), (.10, .30, 1.18), (.21, .04, 1.30)], [.085, .075, .045]); box(m, .16, .24, -.32, -.10, .92, 1.20, P, back=True, tint=OS)
    box(m, -.2, .24, -.27, .27, -.06, .03, P, back=True, tint=OS); f = fused(m, .014, faces); f.v = [(a * s, b * s, c * s) for a, b, c in f.v]; return f
def putto(m, y, z, s, flip=1, o=.0):
    p = lambda a, b, c: (o + a * s, y + flip * b * s, z + c * s); ell(m, p(.12, 0, .95), (.13 * s,) * 3); ell(m, p(.08, .03, .60), (.13 * s, .14 * s, .22 * s), 12 * flip); limb(m, [p(.08, .06, .45), p(.16, .20, .25), p(.08, .15, -.05)], [.10 * s, .08 * s, .05 * s]); limb(m, [p(.08, 0, .45), p(.12, -.06, .20), p(.06, .02, -.1)], [.10 * s, .08 * s, .05 * s]); limb(m, [p(.08, -.08, .72), p(.16, -.26, .66), p(.12, -.42, .78)], [.06 * s, .055 * s, .04 * s]); limb(m, [p(.08, .10, .72), p(.12, .26, .58), p(.14, .30, .40)], [.06 * s, .055 * s, .04 * s])
def wing(m, y, z, l, ang, flip=1, o=.06, rows=3):
    for k in range(rows):
        for i in range(7): a = math.radians(ang + (i - 3) * 9 - k * 6); L = l * (1 - .24 * k) * (1 - .05 * i); tube(m, [(o + .035 * k, y, z), (o + .05 + .035 * k, y + flip * L * .5 * math.cos(a), z + L * .5 * math.sin(a)), (o + .03 * k, y + flip * L * math.cos(a), z + L * math.sin(a))], [l * .05, l * .075, l * .035], P, 6, True, OS, .6)
def ironcross(m, o, y, z, h, r=.03):
    """Forged cross with trefoil ends and rays."""
    g = lambda *p: tube(m, [(o, y + a, z + b) for a, b in p], r, 'wood', 6, True, IRON); a = h * .27; zc = h * .70
    for s in (-1, 1): g((s * r * 1.6, 0), (s * r * 1.6, h * .98)); g((-a, zc + s * r * 1.6), (a, zc + s * r * 1.6)); g((s * h * .10, 0), (s * h * .05, h * .10), (s * h * .02, h * .24))
    for u, w in ((0, h), (-a, zc), (a, zc)):
        for t in range(5): b = t * math.tau / 5; ball(m, (o, y + u + .05 * h * math.cos(b), z + w + .05 * h * math.sin(b)), (r, .028 * h, .028 * h), 'wood', 6, 4, IRON)
    for i in range(12): b = i * math.tau / 12 + .26; g((0, zc), (h * .11 * math.cos(b), zc + h * .11 * math.sin(b)))
def steps(m, y0, y1, o1, z1, z0, tread=.33, ends=True):
    """Steps falling outwards from the sill (o1, z1) down below z0, with returns at the ends."""
    n = max(1, math.ceil((z1 - z0) / .17)); e = tread if ends else 0
    for i in range(n + 1): k = Mesh(); box(k, o1 - .6, o1 + tread * i, y0 - e * i, y1 + e * i, z1 - .165 * (i + 1) - (.6 if i == n else 0), z1 - .165 * i, S, .012, tint=(.93, .92, .90)); m.join(k)
def leafdoor(m, o, c, w, z0, z1, top, mat='wood', tint=DOOR, leaves=2):
    """Panelled double door with a fixed panel above; top: outline of the opening."""
    pane(m, top, [], o, mat, tint); a = c - w / 2; zt = min(p[1] for p in top[1:-1])
    for i in range(leaves):
        y0, y1 = a + w * i / leaves + .04, a + w * (i + 1) / leaves - .03; H = z1 - z0
        for f0, f1 in ((.03, .20), (.235, .60), (.635, .97)): panel(m, o, y0 + .10, y1 - .10, z0 + H * f0, z0 + H * f1, .07, mat, tint); panel(m, o + .02, y0 + .26, y1 - .26, z0 + H * f0 + .16, z0 + H * f1 - .16, .05, mat, tint)
        disc(m, o, (y0 + y1) / 2, z0 + H * .417, [(.20, 0), (.20, .06), (.13, .10), (.001, .10)], 14, mat, tint)
    box(m, o - .02, o + .07, c - .05, c + .05, z0, z1, mat, .02, tint=tint); box(m, o - .02, o + .13, a, a + w, z1, z1 + .14, mat, .03, tint=tint)
    return zt
def rail(m, a, b, h=.9, step=2.4):
    """Thin iron railing between two points in space."""
    a, b = np.array(a, float), np.array(b, float); n = max(1, round(np.linalg.norm(b - a) / step))
    for e in (h * .5, h): tube(m, [a + (0, 0, e), b + (0, 0, e)], .018, 'wood', 4, tint=IRON)
    for i in range(n + 1): p = a + (b - a) * i / n; tube(m, [p, p + (0, 0, h)], .018, 'wood', 4, tint=IRON)
def quad(m, a, b, c, d, mat, tint=(1, 1, 1), uv=None): m.add([a, b, c, d], [[0, 1, 2, 3]], mat, tint=tint, uv=uv)
def slope(m, a, b, c, d, tint=(.72, .95, 1.), size=3.44):
    """Tiled roof plane; a-b is the eave (building on the left), c-d the ridge."""
    a, b, c, d = [np.array(p, float) for p in (a, b, c, d)]; e = (b - a) / np.linalg.norm(b - a); up = np.cross(np.cross(e, d - a), e); up /= np.linalg.norm(up); quad(m, a, b, c, d, 'roof', tint, [(float((p - a) @ e) / size, float((p - a) @ up) / size) for p in (a, b, c, d)])
def eave(m, a, b, r=.12, tint=(.62, .86, .92)):
    """Row of tile ends along an eave."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; q = np.array([d[1], -d[0], 0]); n = int(L / .26)
    for i in range(n): p = a + d * (i + .5) * L / n; tube(m, [p - q * .3 + (0, 0, .05), p + q * .06], r, 'roof', 5, True, tint)

# ---------- Igreja da Encarnação ----------
EF = ((-390.6, -263.6), (-410.2, -254.6)); EW = ((-410.2, -254.6), (-436.4, -313.0)); EWID = math.hypot(19.6, 9.0); EC = EWID / 2; ELEN = math.hypot(26.2, 58.4)
YEL = (.93, .76, .42); GREY = (.93, .92, .91)
ENT = [(-.7, 50.72), (.02, 50.72), (.02, 50.98), (.05, 51.0), (.05, 51.26), (.09, 51.30), (.16, 51.42), (.20, 51.48), (.20, 51.57), (0, 51.62), (0, 52.36), (.05, 52.40), (.15, 52.56), (.18, 52.58), (.18, 52.88), (.36, 52.90), (.38, 52.95), (.66, 52.97), (.66, 53.17), (.70, 53.20), (.72, 53.26), (.85, 53.46), (.90, 53.48), (.90, 53.55), (-.6, 53.66)]
PLINTH = lambda z: [(.14, z), (.14, 31.62), (.17, 31.66), (.16, 31.74), (.06, 31.86), (0, 31.90), (-.1, 31.90)]
PEDC = [(-.1, 35.18), (.03, 35.20), (.05, 35.28), (.15, 35.36), (.17, 35.42), (.24, 35.45), (.24, 35.56), (.02, 35.64), (-.4, 35.67)]
BASE = [(.10, 35.62), (.10, 35.92), (.15, 35.95), (.17, 36.02), (.15, 36.09), (.09, 36.12), (.07, 36.18), (.10, 36.21), (.11, 36.26), (.09, 36.31), (.02, 36.34), (.0, 36.42)]
def eside(m, x, out_o):
    """The four openings of a corner bay, one above the other, at y = x on the plane out_o; returns the holes the wall needs."""
    o = out_o; n = 12; q = oval(x, 46.93, .62, .42); reveal(m, q, o, o - .5, tint=GREY); frame(m, q, FR(o, .22, .11), True); joinery(m, o - .42, q, 4, (46.93,), arch=1, centre=.05); h = [q]
    frame(m, [(x + .72, 47.62), (x + .42, 47.78)] + arc(x - .42, x + .42, 47.86, .14, 6)[::-1] + [(x - .42, 47.78), (x - .72, 47.62)], cornice(o, .22, .2)); leaf(m, o, x, 46.35, 270, .34, .5, .08); prism(m, [(x - .6, 47.3), (x + .6, 47.3), (x + .45, 47.75), (x - .45, 47.75)], o - .1, o + .05, S)
    q = arched(x, 1.02, 43.08, 44.30, .32); reveal(m, q, o, o - .5, tint=GREY); frame(m, q, FR(o, .24, .09)); joinery(m, o - .42, q, 4, (43.55, 44.0), arch=1); h.append(q); run(m, [(o - .1, 42.86), (o + .08, 42.88), (o + .13, 43.0), (o + .13, 43.08), (o - .5, 43.12)], x - .80, x + .80, S)
    for s in (-1, 1): box(m, o - .1, o + .08, x + s * .77 - .09, x + s * .77 + .09, 42.62, 42.9, S, .03); rosette(m, o + .06, x + s * .77, 42.68, .12, 6)
    frame(m, [(x + .5, 44.86), (x + .22, 44.98), (x, 45.16), (x - .22, 44.98), (x - .5, 44.86)], cornice(o, .20, .16)); shell(m, o + .05, x, 44.82, .30, 20, 160, 5)
    q = rect(x, 1.05, 37.87, 39.52); reveal(m, q, o, o - .5, tint=GREY); frame(m, q, FR(o, .24, .09)); pane(m, q, [], o - .45, 'glass', (.02, .022, .025)); bars(m, o - .10, x, 1.05, 37.87, 39.52); h.append(q); run(m, [(o - .1, 37.64), (o + .08, 37.66), (o + .13, 37.78), (o + .13, 37.87), (o - .5, 37.9)], x - .86, x + .86, S)
    for s in (-1, 1): box(m, o - .1, o + .09, x + s * .72 - .13, x + s * .72 + .13, 37.42, 37.66, S, .03); [ball(m, (o + .07, x + s * .72 + e, 37.40), (.06, .06, .07), P, 6, 5, OS) for e in (-.07, .07)]; box(m, o - .1, o + .07, x + s * .62 - .12, x + s * .62 + .24 * (s > 0) - .0, 39.62, 39.80, S, .02)
    box(m, o - .1, o + .13, x - .12, x + .12, 39.55, 39.86, S, .03); shell(m, o + .10, x, 39.84, .30, 10, 170, 5)
    a = 1.06 / 2; q = [(x + a, 34.10), (x + a, 34.92), (x + a - .16, 35.10), (x - a + .16, 35.10), (x - a, 34.92), (x - a, 34.10)]; reveal(m, q, o, o - .5, tint=GREY); frame(m, q, FR(o, .20, .08)); pane(m, q, [], o - .45, 'glass', (.02, .022, .025)); bars(m, o - .10, x, 1.06, 34.10, 35.0); h.append(q); run(m, [(o - .1, 33.90), (o + .08, 33.92), (o + .12, 34.02), (o + .12, 34.10), (o - .5, 34.12)], x - .78, x + .78, S)
    for s in (-1, 1): box(m, o - .1, o + .08, x + s * .66 - .11, x + s * .66 + .11, 33.68, 33.92, S, .03)
    run(m, [(o - .1, 40.68), (o + .02, 40.70), (o + .05, 40.80), (o + .05, 40.98), (o + .10, 41.06), (o + .10, 41.13), (o - .1, 41.17)], x - .93, x + .97, S); run(m, [(o - .1, 49.10), (o + .06, 49.14), (o + .06, 49.24), (o - .1, 49.28)], x - 1., x + 1., S); return h
def epil(m, y0, y1, o, back, tone=1.0, capital=True, half=None):
    """Giant pilaster from its attic base to the capital; half: (y0, y1, o) of the strip that stands behind it."""
    t = (tone, tone, tone * .995)
    for a, b, f in [(y0, y1, o)] + ([half] if half else []): box(m, back, f, a, b, 36.38, 50.75, S, .015, tint=t); wrap(m, a, b, f, BASE, back)
    if capital: c = Mesh(); c.join(CAP); m.join(c, (o, (y0 + y1) / 2, 49.22))
def encarnacao():
    global CAP, CAPS
    CAP = cap(1.06, 1.5); CAPS = cap(1.06, 1.5, lite=True); M = Mesh(); f = Mesh(); s = Mesh(); h = Mesh(); W, C = EWID, EC
    # half of the front, mirrored later
    epil(h, 0, 1.07, 0, -.6, 1.03, half=(.98, 1.5, -.12)); epil(h, 3.73, 4.81, .45, -.6, 1.02, half=(3.28, 3.8, .20)); epil(h, 7.68, 8.71, .45, 0, 1.03)
    holes = eside(h, 2.44, -.28); pane(h, [(1.2, 29), (3.5, 29), (3.5, 51), (1.2, 51)], holes, -.28, S)
    o, x = .15, 6.245; q = rect(x, 1.36, 43.45, 46.62); w2 = q; reveal(h, q, o, o - .6, tint=GREY); frame(h, q, FR(o, .30, .12)); joinery(h, o - .45, q, 2, (45.3,), centre=.16); hl = [q]
    box(h, o - .4, o + .06, x - .68, x + .68, 44.10, 44.22, S, .02); box(h, o - .4, o + .06, x - .68, x + .68, 43.42, 43.52, S, .02); [baluster(h, o - .12, x - .54 + .27 * i, 43.52, .58, .085) for i in range(5)]
    frame(h, [(x + .92, 47.62), (x + .52, 47.78)] + curve([(x + .50, 47.80), (x + .28, 48.12), (x, 48.24), (x - .28, 48.12), (x - .50, 47.80)], 4) + [(x - .52, 47.78), (x - .92, 47.62)], cornice(o, .34, .26)); rosette(h, o + .08, x, 47.70, .26, 8); prism(h, [(x - .62, 46.9), (x + .62, 46.9), (x + .50, 47.7), (x, 48.05), (x - .5, 47.7)], o - .1, o + .07, S); shell(h, o + .07, x, 46.98, .30, 180, 360, 5)
    for e in (-1, 1): scroll(h, o + .10, x + e * .62, 47.02, .17, -e, math.pi / 2, .10, 1.4, tail=[(x + e * .60, 47.55), (x + e * .52, 47.3)]); garland(h, [(x + e * .88, 47.0), (x + e * .90, 46.0)], o, .055); leaf(h, o, x + e * .90, 46.0, 270, .45, .2, .07); leaf(h, o, x + e * .92, 43.8, 90, .75, .24, .09); garland(h, [(x + e * .92, 43.8), (x + e * .90, 43.1)], o, .06); scroll(h, o + .08, x + e * .86, 42.86, .20, e, math.pi / 2, .09, 1.4); leaf(h, o, x + e * .78, 42.72, 90 + e * 130, .40, .22, .09)
    run(h, [(o - .1, 43.02), (o + .10, 43.06), (o + .15, 43.2), (o + .15, 43.28), (o - .4, 43.42)], x - .92, x + .92, S); shell(h, o + .10, x, 43.0, .30, 190, 350, 5); thin = [(0, o - .02), (0, o + .035), (.05, o + .035), (.05, o - .02)]
    frame(h, curve([(x + 1.0, 42.55), (x + .55, 42.45), (x + .3, 42.65), (x, 42.35), (x - .3, 42.65), (x - .55, 42.45), (x - 1.0, 42.55)], 4), cornice(o, .12, .12)); frame(h, [(x + .95, 41.72), (x + .95, 42.2), (x + .75, 42.3), (x - .75, 42.3), (x - .95, 42.2), (x - .95, 41.72), (x - .4, 41.72), (x - .4, 41.62), (x + .4, 41.62), (x + .4, 41.72)], thin, True); frame(h, rect(x, 2.36, 41.5, 49.0), thin, True)
    run(h, [(o - .1, 40.78), (o + .03, 40.80), (o + .06, 40.92), (o + .06, 41.08), (o + .13, 41.17), (o + .13, 41.26), (o - .1, 41.31)], 4.81, 7.68, S); run(h, [(o - .1, 49.34), (o + .06, 49.37), (o + .06, 49.47), (o - .1, 49.51)], 4.81, 7.68, S); frame(h, rect(x, 2.36, 36.6, 40.62), thin, True)
    # niche and saint
    q = arched(x, 1.16, 37.85, 39.76, .58); hl.append(q); reveal(h, q, o, o - .12, tint=GREY); niche(h, x, 1.16, 37.85, 39.76, o - .12, .62); frame(h, q, FR(o, .22, .10)); garland(h, [(x + .92 * math.cos(t), 39.76 + .92 * math.sin(t)) for t in np.linspace(.1, math.pi - .1, 24)], o + .02, .06); shell(h, o + .1, x, 40.38, .32, 0, 180, 6); run(h, [(o - .5, 37.62), (o + .10, 37.64), (o + .14, 37.76), (o + .14, 37.85), (o - .5, 37.86)], x - .80, x + .80, S)
    for e in (-1, 1): box(h, o - .1, o + .13, x + e * .70 - .15, x + e * .70 + .15, 39.72, 39.88, S, .03); garland(h, [(x + e * .84, 38.5), (x + e * .86, 37.75)], o, .05); leaf(h, o, x + e * .84, 38.5, 90, .30, .16, .06)
    box(h, o - .62, o + .0, x - .36, x + .36, 37.85, 38.42, S, .03, tint=OS); run(h, [(o - .6, 38.40), (o + .03, 38.42), (o + .07, 38.5), (o + .07, 38.54), (o - .6, 38.56)], x - .40, x + .40, S)
    # side door
    a = .905; q = [(x + a, 30.95), (x + a, 35.2)] + curve([(x + a - .08, 35.38), (x + a - .2, 35.56), (x + .5, 35.70), (x, 35.76), (x - .5, 35.70), (x - a + .2, 35.56), (x - a + .08, 35.38)], 3) + [(x - a, 35.2), (x - a, 30.95)]; hl.append(q); reveal(h, q, o + .3, o - .7, tint=GREY); frame(h, q, FR(o + .3, .24, .10)); leafdoor(h, o + .02, x, 2 * a, 31.0, 34.1, q)
    disc(h, o - .55, x, 34.85, [(.30, 0), (.30, .05), (.24, .08), (.18, .05), (.001, .07)], 18, 'wood', DOOR); frame(h, [(x + .7, 34.35), (x + .7, 35.25), (x + .45, 35.45), (x - .45, 35.45), (x - .7, 35.25), (x - .7, 34.35)], [(0, o - .58), (0, o - .49), (.07, o - .49), (.07, o - .58)], True, 'wood', DOOR)
    b = [(x + a + .22, 30.4), (x + a + .22, 36.6), (x + .5, 37.0), (x, 37.45), (x - .5, 37.0), (x - a - .22, 36.6), (x - a - .22, 30.4)]; pane(h, b, [q], o + .3, S); reveal(h, b[::-1], o + .3, o - .1, closed=False)
    frame(h, [(x + 1.30, 36.72), (x + .92, 36.86)] + curve([(x + .90, 36.88), (x + .45, 37.18), (x, 37.62), (x - .45, 37.18), (x - .90, 36.88)], 4) + [(x - .92, 36.86), (x - 1.30, 36.72)], cornice(o + .28, .45, .32)); ell(h, (o + .42, x, 36.98), (.12, .14, .17)); shell(h, o + .36, x, 37.06, .24, 0, 180, 5); disc(h, o + .28, x, 36.60, [(.30, 0), (.31, .10), (.26, .15), (.22, .10), (.14, .15), (.001, .18)], 18, P, OS, 1., 1.35)
    for e in (-1, 1): scroll(h, o + .42, x + e * .72, 36.10, .20, e, math.pi / 2, .13, 1.4, tail=[(x + e * .98, 36.75), (x + e * .84, 36.45)]); leaf(h, o + .34, x + e * .62, 36.5, 90 - e * 160, .42, .24, .12); leaf(h, o + .34, x + e * .25, 35.98, 90 + e * 100, .55, .28, .12); garland(h, [(x + e * .5, 36.7), (x + e * .42, 36.2)], o + .32, .06)
    shell(h, o + .36, x, 36.02, .36, 190, 350, 6)
    pane(h, [(3.7, 29), (8.71, 29), (8.71, 51), (3.7, 51)], hl, o, S); steps(h, x - 1.25, x + 1.25, .55, 30.95, 30.2)
    # pedestals of the storey below
    for a, b, p in ((-.1, 1.2, .1), (1.1, 1.62, -.02), (3.62, 4.93, .55), (3.17, 3.7, .30), (7.56, 8.71, .55)): box(h, -.6, p, a, b, 31.8, 35.3, S, .015, tint=(1.01, 1.01, 1.0))
    for y0, y1, p in ((.12, .98, .1), (3.84, 4.7, .55)): frame(h, rect((y0 + y1) / 2, y1 - y0 - .1, 32.2, 35.0), [(0, p - .02), (0, p + .02), (.04, p + .02), (.04, p - .02)], True)
    f.join(h); f.join(h, (0, 2 * C, 0), True)
    # middle bay: window
    x = C; r = .885; q = arched(x, 2 * r, 43.45, 46.62, r, 18); reveal(f, q, o, o - .6, tint=GREY); frame(f, q, FR(o, .34, .16)); joinery(f, o - .45, q, 2, (45.2, 46.58), centre=.18, arch=1); hc = [q]; box(f, o - .4, o + .08, x - r, x + r, 44.10, 44.22, S, .02); box(f, o - .4, o + .08, x - r, x + r, 43.42, 43.52, S, .02); [baluster(f, o - .10, x - .75 + .25 * i, 43.52, .58, .085) for i in range(7)]
    frame(f, [(x + 1.62, 48.34), (x + .98, 48.34)] + curve([(x + .96, 48.36), (x + .55, 48.82), (x, 48.98), (x - .55, 48.82), (x - .96, 48.36)], 5) + [(x - .98, 48.34), (x - 1.62, 48.34)], cornice(o, .48, .32)); prism(f, kit.ccw([(x + 1.45, 48.1), (x + .95, 48.1), (x + .5, 48.55), (x, 48.7), (x - .5, 48.55), (x - .95, 48.1), (x - 1.45, 48.1), (x - 1.2, 46.6), (x - r - .1, 46.6)] + arc(x - r - .1, x + r + .1, 46.62, r + .1, 10) + [(x + r + .1, 46.6), (x + 1.2, 46.6)]), o - .1, o + .10, S); rosette(f, o + .14, x, 48.02, .36, 14); garland(f, [(x + 1.27 * math.cos(t), 46.62 + 1.27 * math.sin(t)) for t in np.linspace(.35, math.pi - .35, 26)], o + .08, .07)
    for e in (-1, 1):
        box(f, o - .1, o + .30, x + e * 1.12 - .14, x + e * 1.12 + .14, 47.25, 48.1, S, .04); garland(f, [(x + e * 1.12, 48.0), (x + e * 1.12, 47.0)], o + .28, .07); scroll(f, o + .12, x + e * 1.42, 47.1, .22, -e, math.pi / 2, .12, 1.5, tail=[(x + e * 1.42, 48.0), (x + e * 1.55, 47.6)]); scroll(f, o + .12, x + e * 1.42, 46.45, .20, e, math.pi / 2, .11, 1.5); garland(f, [(x + e * 1.45, 47.0), (x + e * 1.42, 46.3)], o + .05, .08); leaf(f, o, x + e * 1.55, 46.35, 270, .55, .3, .1); leaf(f, o + .05, x + e * 1.5, 47.6, 60 if e > 0 else 120, .5, .3, .12)
        for i in range(5): leaf(f, o, x + e * 1.42, 44.1 + .1 * i, 90 - e * (46 - 13 * i), .62 + .09 * i, .17, .07)
        scroll(f, o + .10, x + e * 1.45, 43.95, .22, -e, 0, .11, 1.5); garland(f, [(x + e * 1.5, 43.7), (x + e * 1.42, 43.0)], o + .04, .10); scroll(f, o + .12, x + e * 1.42, 43.15, .24, e, math.pi / 2, .11, 1.5); rosette(f, o + .08, x + e * 1.45, 42.62, .26, 8); shell(f, o + .06, x + e * 1.45, 42.5, .42, 180, 360, 6); scroll(f, o + .08, x + e * 1.68, 42.05, .16, e, math.pi / 2, .09, 1.4); leaf(f, o + .04, x + e * 1.15, 42.6, 90 + e * 60, .5, .26, .1); scroll(f, o + .10, x + e * .36, 41.80, .17, -e, math.pi / 2, .09, 1.4, tail=[(x + e * 1.75, 41.58), (x + e * 1.3, 41.66), (x + e * .8, 41.55)])
    run(f, [(o - .1, 43.0), (o + .12, 43.05), (o + .18, 43.2), (o + .18, 43.28), (o - .4, 43.42)], x - 1.2, x + 1.2, S); shell(f, o + .14, x, 43.05, .40, 190, 350, 7); rosette(f, o + .05, x, 42.12, .16, 7); frame(f, curve([(x + 1.25, 42.4), (x + .7, 42.7), (x + .35, 42.65), (x, 42.35), (x - .35, 42.65), (x - .7, 42.7), (x - 1.25, 42.4)], 4), cornice(o, .16, .14)); frame(f, rect(x, 3.7, 41.5, 49.2), thin, True)
    run(f, [(o - .1, 40.78), (o + .03, 40.80), (o + .06, 40.92), (o + .06, 41.08), (o + .13, 41.17), (o + .13, 41.26), (o - .1, 41.31)], 8.71, 2 * C - 8.71, S); run(f, [(o - .1, 49.34), (o + .06, 49.37), (o + .06, 49.47), (o - .1, 49.51)], 8.71, 2 * C - 8.71, S); hc.append(eportal(f, o)); pane(f, [(8.6, 29), (2 * C - 8.6, 29), (2 * C - 8.6, 51), (8.6, 51)], hc, o, S)
    for sgn, k in ((-1, 'mary'), (1, 'john')): t = saint(1.62, k); f.join(t, (o - .40, C + sgn * (C - 6.245), 38.56), sgn > 0)
    pediment(f)
    for y in (2.4, 6.2, 9.3, W - 9.3, W - 6.2, W - 2.4): u = -.14 if abs(y - C) > 8 else .45; pane(f, rect(y, .34, 51.92, 52.03), [], u + .006, 'glass', (.02, .02, .02))          # air slots
    # parapet with vases
    for y0, y1 in ((-.02, 1.2), (3.6, 4.9), (W - 4.9, W - 3.6), (W - 1.2, W + .02)): box(f, -1.35, -.05, y0, y1, 53.5, 56.0, S, .02); wrap(f, y0, y1, -.05, [(0, 55.62), (.05, 55.66), (.14, 55.84), (.17, 55.88), (.17, 56.0), (-.5, 56.06)], -1.35); frame(f, rect((y0 + y1) / 2, .7, 54.3, 55.3), [(0, -.07), (0, -.02), (.05, -.02), (.05, -.07)], True); vase(f, -.70, (y0 + y1) / 2, 56.04, 2.35)
    for y0, y1 in ((1.2, 3.6), (W - 3.6, W - 1.2)): run(f, [(-.9, 53.5), (-.28, 53.5), (-.28, 55.60), (-.24, 55.64), (-.15, 55.82), (-.12, 55.86), (-.12, 55.97), (-1.0, 56.02)], y0, y1, S); frame(f, rect((y0 + y1) / 2, 1.9, 54.3, 55.25), [(0, -.30), (0, -.25), (.05, -.25), (.05, -.30)], True)
    esides(M, s); stand(M, f, *EF); stand(M, s, *EW)
    fp = [(-1.5, -.1), (.1, -.1), (.1, 1.2), (-.02, 1.2), (-.02, 1.62), (-.2, 1.62), (-.2, 3.17), (.30, 3.17), (.30, 3.62), (.55, 3.62), (.55, 4.93), (.2, 4.93), (.2, 5.10)]; mid = [(.2, 7.40), (.2, 7.56), (.55, 7.56), (.55, 8.55)]
    sp = [(.1, 0), (.1, 1.0), (-.18, 1.0), (-.18, 3.02), (-.02, 3.02), (-.02, 3.45), (.1, 3.45), (.1, 5.25), (-.18, 5.25), (-.18, ELEN)]; west = plan((EF, mirrored(fp, W)), (EW, sp))
    for line in (plan((EF, fp)), plan((EF, mid)), plan((EF, mirrored(mid, W))), west): skirt(M, line, PLINTH(23.4), S); skirt(M, line, PEDC, S)
    ep = [(-6, 0), (0, 0), (0, 1.15), (-.14, 1.15), (-.14, 3.66), (.45, 3.66), (.45, W - 3.66), (-.14, W - 3.66), (-.14, W - 1.15), (0, W - 1.15), (0, W)]; es = [(0, 0), (0, 1.0), (-.14, 1.0), (-.14, 3.42), (0, 3.42), (0, 5.12), (-1.2, 5.12)]
    skirt(M, plan((EF, ep), (EW, es)), ENT, S)
    for fr, pts in ((EF, ep[1:]), (EW, es)):
        k = Mesh()
        for (o0, a), (o1, b) in zip(pts, pts[1:]):
            if o0 == o1 and b - a > .5: n = round((b - a) / .205); [box(k, o0 + .1, o0 + .31, a + (b - a) * (i + .5) / n - .065, a + (b - a) * (i + .5) / n + .065, 52.63, 52.89, S) for i in range(n)]
        stand(M, k, *fr)
    return M
def eportal(m, o):
    """Main portal: free columns, broken scrolled gable, crown with a relief of the Annunciation. Returns the hole."""
    x = EC; z0 = 30.95; q = sym(x, [(1.325, z0), (1.325, 35.35), (1.18, 35.48), (1.12, 35.72), (1.02, 35.95), (.86, 36.10), (.80, 36.22), (.4, 36.24)]); d = .62
    reveal(m, q, o + d, o - .7, tint=GREY); frame(m, q, FR(o + d, .34, .12)); leafdoor(m, o + .22, x, 2.65, z0 + .05, 34.55, q); prism(m, [(x - .1, 34.7), (x + .1, 34.7), (x + .16, 36.2), (x - .16, 36.2)], o + .22, o + .34, 'wood', tint=DOOR)
    for e in (-1, 1): z = [(x + e * a, b) for a, b in ((.28, 34.95), (1.12, 34.95), (.98, 35.55), (.70, 35.95), (.28, 35.95))]; kit.panel_poly(m, o + .23, z, .06, 'wood', DOOR); y = [(x + e * a, b) for a, b in ((.45, 35.12), (.90, 35.12), (.80, 35.5), (.60, 35.75), (.45, 35.75))]; kit.panel_poly(m, o + .27, y, .06, 'wood', DOOR)
    b = [(x + 1.68, 29.5), (x + 1.68, 37.3), (x - 1.68, 37.3), (x - 1.68, 29.5)]; pane(m, b, [q], o + d, S); reveal(m, b[::-1], o + d, o - .1, closed=False)
    body = curve([(1.62, 36.95), (1.50, 37.35), (1.20, 37.85), (1.02, 38.35), (1.12, 38.85), (.85, 39.15), (.45, 39.45), (0, 39.75)], 4); pts = kit.ccw(sym(x, body)); prism(m, pts, o - .1, o + d + .12, S)
    for e in (-1, 1):
        y = x + e * 2.30; box(m, o - .1, 1.30, y - .36, y + .36, 29.4, 32.0, S, .02); wrap(m, y - .36, y + .36, 1.30, [(.06, 29.4), (.06, 30.95), (0, 31.05)], o - .1); wrap(m, y - .36, y + .36, 1.30, [(0, 31.72), (.07, 31.82), (.08, 31.98), (-.4, 32.02)], o - .1)
        lathe(m, [(.29, 32.0), (.29, 32.10), (.30, 32.14), (.28, 32.20), (.235, 32.24), (.235, 32.28), (.25, 32.33), (.21, 32.38), (.205, 33.4), (.195, 34.6), (.18, 35.50), (.21, 35.53), (.21, 35.58), (.18, 35.60)], (.92, y, 0), S, 20, (1.10, 1.10, 1.10)); box(m, o - .1, .60, y - .24, y + .24, 32.0, 36.2, S, .02)
        c = Mesh(); c.join(CAPS); c.v = [(a * .5, b * .5, h * .44) for a, b, h in c.v]
        for t in (0, math.pi / 2, -math.pi / 2): k = Mesh(); k.join(c); k.v = [(a + .20, b, h) for a, b, h in k.v]; turn(m, k, .92, y, 35.60, t)
        yo = (min(y - .32, y + .32), max(y - .32, y + .32)); box(m, o - .1, 1.24, *yo, 36.24, 37.25, S, .01); wrap(m, *yo, 1.24, [(0, 36.24), (.03, 36.40), (.08, 36.46), (.08, 36.52), (0, 36.56), (0, 36.98), (.06, 37.02), (.16, 37.14), (.24, 37.18), (.24, 37.30), (-.6, 37.34)], o - .1); garland(m, [(y - .26, 36.77), (y + .26, 36.77)], 1.22, .085); garland(m, [(y - .24, 36.68), (y + .24, 36.68)], 1.22, .06)
        a = [(x + e * 1.62, 36.24), (x + e * 1.62, 37.3)]; ya, yb = sorted((x + e * 1.60, y)); run(m, [(o + d, 36.24), (o + d + .10, 36.46), (o + d + .10, 36.52), (o + d + .02, 36.56), (o + d + .02, 36.98), (o + d + .18, 37.14), (o + d + .26, 37.18), (o + d + .26, 37.30), (o, 37.34)], ya, yb, S)
        g = curve([(x + e * 2.98, 37.36), (x + e * 2.72, 37.60), (x + e * 2.45, 38.05), (x + e * 2.05, 38.20), (x + e * 1.72, 38.02)], 5); g = g if e > 0 else g[::-1]; frame(m, g, cornice(o + .62, .62, .34)); prism(m, kit.ccw([(x + e * 2.72, 37.32), (x + e * 1.72, 37.32), (x + e * 1.72, 37.75), (x + e * 2.05, 37.95), (x + e * 2.40, 37.8), (x + e * 2.6, 37.45)]), o - .1, o + .82, S)
        scroll(m, o + .55, x + e * 1.72, 37.72, .22, e, math.pi / 2, .16, 1.5); scroll(m, o + d + .15, x + e * 1.38, 37.55, .22, -e, 0, .14, 1.5, tail=[(x + e * 1.05, 38.5), (x + e * 1.12, 38.1)]); garland(m, [(x + e * 1.05, 38.6), (x + e * 1.10, 38.1), (x + e * 1.42, 37.4)], o + d + .10, .09); leaf(m, o + .5, x + e * 1.75, 38.1, 90 - e * 20, .5, .4, .2); leaf(m, o + .5, x + e * 1.60, 38.0, 90 + e * 40, .5, .36, .2)
        for i in range(3): leaf(m, o + d + .1, x + e * (.25 + .28 * i), 36.75, 90 - e * (35 + 18 * i), .55, .36, .18)
        garland(m, [(x + e * .25, 36.72), (x + e * 1.15, 36.72)], o + d + .06, .14); garland(m, [(x + e * .35, 36.95), (x + e * 1.10, 36.88)], o + d + .06, .12); garland(m, [(x + e * .78, 38.55), (x + e * .80, 37.55)], o + d + .10, .085); shell(m, o + d + .12, x + e * .98, 37.12, .34, 90 - e * 20 - 70, 90 - e * 20 + 70, 5); leaf(m, o + d + .1, x + e * 1.0, 37.2, 90 + e * 130, .4, .3, .15); garland(m, [(x + e * 1.50, 36.5), (x + e * 1.42, 35.9)], o + d + .05, .10)
        # corner ornaments in the panel above
        scroll(m, o + .08, x + e * 1.55, 40.15, .20, -e, 0, .10, 1.5); [leaf(m, o, x + e * 1.60, 40.2, 90 + e * a_, l, .22, .10) for a_, l in ((90, .75), (60, .55), (180, .75), (150, .5), (120, .45))]; scroll(m, o + .08, x + e * 1.62, 38.55, .15, -e, 0, .08, 1.4, tail=[(x + e * 1.25, 39.05), (x + e * 1.5, 38.95)])
    crown = curve([(x + 1.42, 38.90), (x + 1.05, 39.00), (x + .62, 39.42), (x + .28, 39.62), (x, 39.95), (x - .28, 39.62), (x - .62, 39.42), (x - 1.05, 39.00), (x - 1.42, 38.90)], 4); frame(m, crown, cornice(o + d, .58, .40)); shell(m, o + d + .30, x, 39.92, .42, 0, 180, 7)
    for e in (-1, 1): scroll(m, o + d + .3, x + e * .28, 40.0, .13, -e, math.pi / 2, .09, 1.3); scroll(m, o + d + .3, x + e * .70, 39.62, .13, e, math.pi / 2, .10, 1.4)
    for t in (-38, 0, 38): leaf(m, o + d + .1, x, 38.72, 90 + t, .62, .34, .22)
    r = sym(x, [(.62, 37.42), (.74, 37.52), (.74, 38.52), (.46, 38.54), (.28, 38.72), (0, 38.78)]); frame(m, kit.ccw(r), FR(o + d + .10, .15, .11), True)
    k = Mesh(); u = o + d + .12; box(k, u - .1, u, x - .74, x + .74, 37.42, 38.6, P, back=True)          # Annunciation: angel on clouds left, Mary kneeling right
    for a, b, c, g, h in ((-.42, 38.05, .16, .30, 30), (-.30, 38.32, .07, .09, 0), (-.50, 37.75, .20, .22, 0), (-.25, 37.62, .16, .14, 0), (.36, 37.78, .15, .30, -12), (.33, 38.10, .07, .09, 0), (.42, 37.55, .26, .13, 0), (.10, 38.50, .09, .07, 0), (-.05, 38.55, .08, .07, 0), (.22, 38.52, .07, .06, 0)): ell(k, (u, x + a, b), (.12, c, g), h)
    limb(k, [(u + .06, x - .40, 38.18), (u + .12, x - .15, 38.12), (u + .1, x - .02, 38.28)], [.05, .04, .03]); limb(k, [(u + .06, x + .30, 37.95), (u + .1, x + .14, 37.90)], [.05, .035]); wing(k, x - .48, 38.12, .42, 40, -1, u, 2)
    for t in range(5): tube(k, [(u, x + .05, 38.5), (u + .02, x + .05 + .1 * t, 37.6)], .012, P, 4, tint=OS)
    m.join(fused(k, .022, 3000)); ell(m, (o + d + .26, x, 37.08), (.16, .16, .20)); ell(m, (o + d + .26, x, 36.98), (.19, .10, .09)); shell(m, o + d + .22, x, 37.15, .30, 0, 180, 6); [leaf(m, o + d + .1, x, 36.9, a_, .60, .3, .2) for a_ in (225, 250, 290, 315)]; leaf(m, o + d + .05, x, 36.7, 270, .62, .28, .2)
    steps(m, x - 1.9, x + 1.9, 1.05, 30.95, 30.2); box(m, -.7, 1.05, x - 1.9, x + 1.9, 29.5, 30.95, S, tint=(.92, .91, .89)); return q
def pediment(m):
    """Gable with dentils and the relief of two angels, clouds, rays and the dove."""
    x = EC; o = .45; a, b = 3.66, 2 * EC - 3.66; h = 57.75; e = .90; y0, y1, zb = a - e, b + e, 53.55; top = [(y1, zb), (x, h + .5), (y0, zb)]; sl = (h + .5 - zb) / (y1 - x); t = math.atan(sl); k = 1 / math.cos(t)
    pane(m, [(a - .2, zb), (b + .2, zb), (x, zb + (b + .2 - x) * sl)], [], o - .30, S, (.98, .97, .95)); p = [(-1.22, o - .35), (-1.22, o + .02), (-1.12, o + .05), (-.98, o + .16), (-.95, o + .18), (-.68, o + .18), (-.66, o + .36), (-.62, o + .40), (-.58, o + .66), (-.38, o + .66), (-.34, o + .70), (-.30, o + .74), (-.08, o + .87), (0, o + .90), (.05, o + .90), (.12, o - 1.2)]
    frame(m, top, p); n = 46
    for s in (-1, 1):
        for i in range(n): u = (i + .7) / n * (y1 - x - 1.7); y = x + s * u; zc = h + .5 - u * sl - .82 * k; w = .062; c = [(y - w, zc - .13 - s * -w * sl * 1), (y + w, zc - .13 - s * w * sl), (y + w, zc + .13 - s * w * sl), (y - w, zc + .13 + s * w * sl)]; prism(m, kit.ccw(c), o + .1, o + .31, S)
    pane(m, [(a - .2, zb), (b + .2, zb), (x, zb + (b + .2 - x) * sl)], [], o - .36, P, OS, flip=True)
    k = Mesh(); u = o - .30; pl = [(x - 4.3, zb), (x + 4.3, zb), (x, zb + 2.25)]; prism(k, pl, u - .12, u + .02, P); k.m = [P] * len(k.m)
    for i in range(6): r = .85 - .10 * i; ell(k, (u + .02, x + (-.0 + .0 * i), zb + .45), (.10 + .035 * i, r, r * .52))
    for s in (-1, 1): [ell(k, (u + .04, x + s * (.85 + .32 * j), zb + .38 - .03 * j), (.12, .42 - .06 * j, .36 - .05 * j)) for j in range(3)]
    for s in (-1, 1):
        g = lambda a_, z, o_=.0: (u + .10 + o_, x + s * a_, zb + z); limb(k, [g(1.72, 1.22), g(2.05, .82, .06), g(2.55, .50, .06), g(3.1, .34, .03), g(3.75, .20)], [.20, .27, .30, .25, .12]); limb(k, [g(2.45, .55, .1), g(2.95, .62, .18), g(3.35, .35, .15), g(3.75, .22, .08)], [.17, .14, .10, .06]); ell(k, g(1.60, 1.56, .08), (.15, .15, .18)); ell(k, g(1.66, 1.62, .04), (.15, .17, .16)); limb(k, [g(1.70, 1.25, .12), g(1.42, .95, .18), g(1.18, 1.05, .12)], [.11, .09, .06]); limb(k, [g(1.90, 1.22, .10), g(1.72, .86, .22), g(1.36, .72, .16)], [.11, .09, .06])
        for j in range(5): limb(k, [g(2.0 + .1 * j, .95 - .1 * j, .14), g(2.6 + .1 * j, .50 - .06 * j, .20), g(3.3 + .15 * j, .16 + .03 * j, .12)], [.03, .05, .04])
        wing(k, x + s * 1.95, zb + 1.18, 1.25, 12, s, u + .06, 3); limb(k, [g(3.5, .55), g(3.85, .42, .05), g(3.95, .16)], [.10, .12, .10])
    dz = zb + 2.0; ell(k, (u + .10, x, dz), (.12, .13, .24)); ell(k, (u + .14, x, dz + .25), (.08, .08, .09)); [wing(k, x + s * .05, dz + .05, .62, 28, s, u + .05, 2) for s in (-1, 1)]
    for i in range(15): t = math.pi + math.pi * (i + .5) / 15; l = 1.55 if i % 2 else 1.2; tube(k, [(u + .01, x + .28 * math.cos(t), dz + .28 * math.sin(t)), (u + .02, x + l * math.cos(t), dz + l * math.sin(t))], [.025, .035], P, 5, tint=OS)
    m.join(fused(k, .034, 9000)); z = h + .35; box(m, -.45, .55, x - .5, x + .5, z - .8, z + .2, S, .02, True); lathe(m, [(.52, 0), (.52, .25), (.40, .32), (.34, .5), (.34, 1.3), (.42, 1.42), (.42, 1.55), (.30, 1.62)], (.05, x, z), P, 4, OS)
    for s in (-1, 1): scroll(m, .10, x + s * .55, z + .32, .26, s, math.pi / 2, .30, 1.5); scroll(m, .3, x + s * .28, z + 1.35, .14, s, math.pi / 2, .14, 1.4)
    ironcross(m, .05, x, z + 1.6, 2.95, .046)
def esides(M, s):
    """Long side on Rua do Alecrim, roofs and the parts behind the front."""
    W, L = EWID, ELEN; epil(s, .0, .95, 0, -.5, 1.02); epil(s, 3.45, 5.15, 0, -.6, 1.02, half=(3.03, 3.6, -.12)); holes = eside(s, 2.10, -.28); pane(s, [(.8, 28.8), (3.2, 28.8), (3.2, 51), (.8, 51)], holes, -.28, S)
    for a, b, p in ((-.1, 1.0, .1), (3.45, 5.25, .1), (2.99, 3.5, -.02)): box(s, -.6, p, a, b, 31.8, 35.3, S, .015)
    o = -.35; y1 = 37.2; hs = []; arcs = (10.1, 17.25, 24.5, 31.85)
    for x in arcs:
        q = arched(x, 2.75, 44.45, 48.75, 1.55, 14); hs.append(q); reveal(s, q, o, o - .75, P, YEL); pane(s, q, [], o - .75, P, tuple(.93 * c for c in YEL)); frame(s, q, FR(o, .36, .12)); run(s, [(o - .7, 44.16), (o + .14, 44.2), (o + .24, 44.34), (o + .24, 44.44), (o - .8, 44.5)], x - 1.9, x + 1.9, S); shell(s, o + .10, x, 50.45, .50, 10, 170, 6); leaf(s, o + .1, x, 50.5, 270, .4, .3, .12)
        for e in (-1, 1): box(s, o - .1, o + .14, x + e * 1.72 - .13, x + e * 1.72 + .13, 43.0, 44.2, S, .03); scroll(s, o + .10, x + e * .95, 50.15, .20, e, math.pi / 2, .12, 1.4)
    for x in (6.5, 13.6, 20.7, 27.9, 35.0): q = oval(x, 42.05, .30, .42, 18); frame(s, q, FR(o, .16, .05), True); pane(s, kit.ccw(q), [], o + .012, P, (.26, .28, .29)); leaf(s, o, x, 41.62, 270, .3, .22, .05)
    pane(s, [(5.1, 36.4), (y1, 36.4), (y1, 52.2), (5.1, 52.2)], hs, o, P, YEL); box(s, o - .3, o + .10, 36.05, y1, 36.4, 51.0, S, .02)
    run(s, [(o - .1, 42.95), (o + .04, 42.98), (o + .10, 43.08), (o + .10, 43.18), (o + .16, 43.26), (o + .16, 43.36), (o - .1, 43.42)], 5.15, y1, S); c = [5.15] + [x + e * 1.72 for x in arcs for e in (-1, 1)] + [y1]
    for a, b in zip(c[::2], c[1::2]): run(s, [(o - .1, 49.1), (o + .05, 49.15), (o + .08, 49.3), (o + .08, 49.45), (o + .14, 49.55), (o + .14, 49.62), (o - .1, 49.66)], a, b, S); box(s, o - .1, o + .03, a, b, 49.6, 50.9, S)
    for x in arcs: pane(s, [(x - 1.8, 50.15), (x - 1.75, 49.2), (x - 1.5, 49.3), (x - .9, 50.2), (x, 50.65), (x + .9, 50.2), (x + 1.5, 49.3), (x + 1.75, 49.2), (x + 1.8, 50.15), (x + 1.8, 50.9), (x - 1.8, 50.9)], [], o + .028, S)
    run(s, [(o - .1, 50.85), (o + .05, 50.88), (o + .08, 51.05), (o + .20, 51.2), (o + .34, 51.32), (o + .60, 51.36), (o + .60, 51.62), (o + .72, 51.80), (o + .76, 51.84), (o + .76, 51.93), (o - .1, 52.1)], 5.15, y1 + .3, S); pane(s, [(5.1, 52.0), (y1, 52.0), (y1, 53.5), (5.1, 53.5)], [], o - .02, P, YEL)
    for x in (8.0, 14.2, 20.5, 26.8, 33.0): box(s, o + .4, o + 1.0, x - .14, x + .14, 51.98, 52.22, S, .04)          # rain spouts
    pane(s, [(5.1, 35.6), (L, 35.6), (L, 36.5), (5.1, 36.5)], [], o + .16, S); run(s, [(o, 36.2), (o + .20, 36.22), (o + .27, 36.32), (o + .27, 36.38), (o - .1, 36.46)], 5.2, L, S); pane(s, [(5.1, 31.8), (L, 31.8), (L, 35.4), (5.1, 35.4)], [], o + .05, 'azul') ; run(s, [(o, 31.85), (o + .3, 31.86), (o + .3, 31.94), (o, 32.12)], 5.2, L, S)
    # lower house behind
    z1 = 44.6; a, b = y1, L; ys = [a + 1.9 + 2.92 * i for i in range(9)]; hs = []
    for y in ys:
        for q, gl in ((arched(y, 1.05, 40.5, 42.55, .22, 6), (41.2, 41.9)), (rect(y, .95, 37.1, 38.6), (37.85,))): hs.append(q); reveal(s, q, o, o - .35, S); frame(s, q, [(0, o - .05), (0, o + .05), (.17, o + .05), (.17, o - .05)], True); joinery(s, o - .25, q, 2, gl, arch=1)
    pane(s, [(a, 36.4), (b, 36.4), (b, z1), (a, z1)], hs, o, P, YEL); run(s, [(o - .1, z1 - .1), (o + .05, z1 - .06), (o + .12, z1 + .1), (o + .36, z1 + .2), (o + .42, z1 + .34), (o - .1, z1 + .42)], a, b, S); hs = []
    for y in ys: q = rect(y, 1.0, 32.9, 34.9); joinery(s, o + .09, q, 2, (34.2,)); frame(s, q, [(0, o), (0, o + .14), (.17, o + .14), (.17, o)], True)
    for y in ys[::2]: box(s, o, o + .55, y - .75, y + .75, 32.62, 32.78, S, .02); [tube(s, [(o + .5, y - .7 + .14 * i, 32.78), (o + .5, y - .7 + .14 * i, 33.7)], .012, 'wood', 4, tint=IRON) for i in range(11)]; tube(s, [(o + .1, y - .72, 33.7), (o + .5, y - .72, 33.7), (o + .5, y + .72, 33.7), (o + .1, y + .72, 33.7)], .02, 'wood', 4, tint=IRON)
    # hidden walls and roofs: u = depth behind the front, y = from the west side inwards
    p = lambda u, y, z: (*loc(EW, -y, u), z); T = Mesh()
    def wallq(u0, y0, u1, y1_, za, zb, mat=P, tint=YEL): quad(T, p(u0, y0, za), p(u1, y1_, za), p(u1, y1_, zb), p(u0, y0, zb), mat, tint)
    r = 59.4; e = 53.9; k = 38.4; g = 4.6
    slope(T, p(g, .0, 53.45), p(k, .0, 53.45), p(k, W / 2, r), p(g, W / 2, r)); slope(T, p(k, W, 53.45), p(g, W, 53.45), p(g, W / 2, r), p(k, W / 2, r)); eave(T, p(5.2, .05, 53.45), p(k, .05, 53.45))
    T.add([p(g, 0, 50), p(g, 0, 53.45), p(g, W / 2, r), p(g, W, 53.45), p(g, W, 50)], [[0, 1, 2, 3, 4]], P, tint=(.8, .78, .74)); T.add([p(k, 0, 44), p(k, 0, 53.45), p(k, W / 2, r), p(k, W, 53.45), p(k, W, 44)], [[4, 3, 2, 1, 0]], P, tint=YEL); quad(T, p(.3, .3, 53.7), p(5, .3, 53.7), p(5, W - .3, 53.7), p(.3, W - .3, 53.7), P, (.55, .53, .5))
    quad(T, p(g, W, 23.4), p(.0, W, 28.4), p(.0, W, 53.5), p(g, W, 53.5), P, (.8, .77, .7)); wallq(L, W, g, W, 23.4, 44.7); wallq(k, W, g, W, 44, 53.5); wallq(L, 0, L, W, 23, 44.9)          # east and south
    c0, c1 = 5.4, W - 5.4; wallq(k, c0, 54, c0, 44, 52.8); wallq(54, c0, 54, c1, 44, 52.8); wallq(54, c1, k, c1, 44, 52.8); slope(T, p(k, c0 - .3, 52.8), p(54.3, c0 - .3, 52.8), p(54.3, W / 2, 55.7), p(k, W / 2, 55.7)); slope(T, p(54.3, c1 + .3, 52.8), p(k, c1 + .3, 52.8), p(k, W / 2, 55.7), p(54.3, W / 2, 55.7)); T.add([p(54, c0, 52.7), p(54, c1, 52.7), p(54, W / 2, 55.6)], [[0, 1, 2]], P, tint=YEL)
    slope(T, p(37.3, -.05, 44.95), p(L + .1, -.05, 44.95), p(L + .1, c0, 46.6), p(37.3, c0, 46.6)); slope(T, p(L + .1, W, 44.95), p(37.3, W, 44.95), p(37.3, c1, 46.6), p(L + .1, c1, 46.6)); slope(T, p(L + .1, c0, 46.6), p(54, c0, 46.6), p(54, W / 2, 47.8), p(L + .1, W / 2, 47.8)); slope(T, p(54, c1, 46.6), p(L + .1, c1, 46.6), p(L + .1, W / 2, 47.8), p(54, W / 2, 47.8)); T.add([p(L, 0, 44.8), p(L, W, 44.8), p(L, c1, 46.6), p(L, W / 2, 47.8), p(L, c0, 46.6)], [[0, 1, 2, 3, 4]], P, tint=YEL); eave(T, p(37.3, -.1, 44.95), p(L, -.1, 44.95))
    rail(T, p(6, .5, 53.75), p(k, .5, 53.75)); M.join(T)

# ---------- Igreja do Loreto ----------
LF = ((-397.9, -232.4), (-381.0, -240.4)); LW = ((-383.0, -195.4), (-397.9, -232.4)); LWID = math.hypot(16.9, 8.0); LC = LWID / 2; LSIDE = math.hypot(14.9, 37.0); LD = 33.5; TOW = 8.3; TD = 7.9
BLUE = (.50, .74, .84); CREAM = (.80, .75, .68); LIME = (.90, .88, .84); PALE = (.40, .43, .43)
LENT = [(-.7, 47.95), (.02, 47.95), (.02, 48.18), (.05, 48.20), (.05, 48.40), (.09, 48.44), (.15, 48.50), (.15, 48.57), (0, 48.62), (0, 49.10), (.06, 49.14), (.12, 49.22), (.60, 49.24), (.60, 49.40), (.64, 49.42), (.66, 49.46), (.80, 49.58), (.84, 49.60), (.84, 49.68), (-.02, 49.74), (-.02, 50.28), (.04, 50.32), (.12, 50.44), (.12, 50.54), (-.9, 50.62)]
LPED = [(-.1, 35.28), (.03, 35.30), (.06, 35.40), (.18, 35.48), (.22, 35.52), (.22, 35.63), (.02, 35.70), (-.4, 35.73)]
LBASE = [(.13, 35.68), (.13, 35.86), (.17, 35.89), (.19, 35.98), (.17, 36.06), (.10, 36.10), (.07, 36.17), (.03, 36.22), (0, 36.32)]
LCAP = [(0, 46.95), (.05, 46.97), (.06, 47.03), (.0, 47.07), (0, 47.36), (.03, 47.38), (.05, 47.44), (.14, 47.56), (.17, 47.60), (.20, 47.62), (.20, 47.80), (.25, 47.86), (.25, 47.95), (-.1, 47.97)]
LPL = lambda z: [(.10, z), (.10, 32.82), (.15, 32.86), (.16, 32.94), (.12, 33.02), (.02, 33.10), (0, 33.12), (-.1, 33.12)]
def lpil(m, y0, y1, o, back, tone=1.0):
    box(m, back, o, y0, y1, 36.2, 48.0, S, .015, tint=(tone, tone, tone)); wrap(m, y0, y1, o, LBASE, back); wrap(m, y0, y1, o, LCAP, back); box(m, back, o + .02, y0 - .02, y1 + .02, 32.9, 35.4, S, .015)
def consoles(pts, d=1.5):
    """Little fluted brackets in the frieze under the cornice."""
    k = Mesh(); b = Mesh()
    for i in range(2): box(b, 0, .02, -.17, .17, 48.62, 49.12, S)
    for i in range(3): tube(b, [(.10, -.11 + .11 * i, 48.66), (.18, -.11 + .11 * i, 48.80), (.24, -.11 + .11 * i, 48.95), (.52, -.11 + .11 * i, 49.12), (.55, -.11 + .11 * i, 49.22)], .062, P, 5, False, OS)
    box(b, 0, .58, -.18, .18, 49.12, 49.24, S)
    for (o0, a), (o1, c) in zip(pts, pts[1:]):
        if o0 == o1 and c - a > .9: n = max(1, round((c - a) / d)); [k.join(b, (o0, a + (c - a) * (i + .5) / n, 0)) for i in range(n)]
    return k
def crownpiece(m, o, x, z, s):
    """Shell cartouche between two leaves over a window."""
    disc(m, o, x, z, [(.34 * s, 0), (.36 * s, .10), (.30 * s, .16), (.22 * s, .12), (.001, .20)], 18, P, OS, 1.1, .85); shell(m, o + .06, x, z + .20 * s, .30 * s, 30, 150, 5)
    for e in (-1, 1): scroll(m, o + .08, x + e * .42 * s, z + .10 * s, .17 * s, -e, math.pi / 2, .09, 1.4); scroll(m, o + .08, x + e * .52 * s, z - .20 * s, .14 * s, e, math.pi / 2, .08, 1.4); [leaf(m, o + .02, x + e * (.42 + .10 * j) * s, z - .14 * j * s, 90 - e * (50 + 32 * j), .34 * s, .17, .07) for j in range(4)]
def obelisk(m, o, y, z, h, k=1.):
    """Ribbed vase carrying a fluted needle and a ball, on a small block."""
    r = .17 * k; box(m, o - r * 1.25, o + r * 1.25, y - r * 1.25, y + r * 1.25, z, z + h * .17, S, .01, True); lathe(m, [(r * .8, h * .17), (r * .55, h * .21), (r * 1.3, h * .27), (r * 1.5, h * .33), (r * 1.25, h * .40), (r * .7, h * .43), (r * 1.15, h * .47), (r * 1.15, h * .50), (r * .75, h * .53), (r * .45, h * .85), (r * .62, h * .87), (r * .25, h * .89)], (o, y, z), P, 14, OS); ball(m, (o, y, z + h * .945), (h * .055,) * 3, P, 10, 7, OS)
    for i in range(12): t = i * math.tau / 12; ball(m, (o + r * 1.32 * math.cos(t), y + r * 1.32 * math.sin(t), z + h * .33), (r * .3, r * .3, h * .055), P, 5, 4, OS)
def lwin(m, o, x, w, z0, zs, tint, crown=0, fr=.32, glass=PALE, nx=3):
    """Arched window with its curtain behind the panes; returns the hole."""
    r = w / 2; q = arched(x, w, z0, zs, r, 16); reveal(m, q, o, o - .5, tint=GREY); frame(m, q, FR(o, fr, .13)); joinery(m, o - .32, q, nx, [zs] + list(np.linspace(z0, zs, 5)[1:-1]), centre=.11, gt=glass, arch=1, bar=.07); frame(m, arc(x - r * .42, x + r * .42, zs, r * .42, 8)[::-1], [(-.03, o - .36), (-.03, o - .28), (.03, o - .28), (.03, o - .36)], False, P, WHITE); box(m, o - .4, o - .26, x - r, x + r, zs - .06, zs + .07, P, tint=WHITE)
    for e in (-1, 1): box(m, o - .1, o + .18, x + e * (r + fr * .5) - fr * .62, x + e * (r + fr * .5) + fr * .62, zs - .08, zs + .06, S, .03)
    return q
def balustrade(m, o, y0, y1, z0, z1, h=.95, th=.30, wall=None, n=None):
    """Stone rail with turned posts on a wall; z0 and z1: height of the walk at both ends; wall: height the wall below goes down to."""
    s = (z1 - z0) / (y1 - y0); L = y1 - y0; a = o - th / 2; b = o + th / 2; z = lambda y: z0 + (y - y0) * s; bl = [(a - .03, .0), (b + .03, .0), (b + .03, .16), (b - .02, .20), (a + .02, .20), (a - .03, .16)]; tp = [(a + .02, h - .22), (b - .02, h - .22), (b + .05, h - .14), (b + .05, h - .02), (b, h), (a, h), (a - .05, h - .02), (a - .05, h - .14)]
    for p in (bl, tp): k = len(p); m.add([(q, y, z(y) + e) for y in (y0, y1) for q, e in p], [[i, (i + 1) % k, k + (i + 1) % k, k + i][::-1] for i in range(k)] + [list(range(k)), [k + i for i in range(k)][::-1]], S)
    n = n or max(2, round(L / .30)); [baluster(m, o, y0 + L * (i + .5) / n, z(y0 + L * (i + .5) / n) + .18 - .03 * (s != 0), h - .38, .10, 8) for i in range(n)]
    if wall is not None: m.add([(b, y0, wall), (b, y1, wall), (b, y1, z1 + .02), (b, y0, z0 + .02), (a, y0, wall), (a, y1, wall), (a, y1, z1 + .02), (a, y0, z0 + .02)], [[0, 1, 2, 3], [5, 4, 7, 6], [1, 5, 6, 2], [4, 0, 3, 7]], S)
def newel(m, o, y, z0, z1, w=.42): box(m, o - w / 2, o + w / 2, y - w / 2, y + w / 2, z0, z1, S, .02, True); skirt(m, [(o - w / 2, y - w / 2), (o + w / 2, y - w / 2), (o + w / 2, y + w / 2), (o - w / 2, y + w / 2)], [(0, z1 - .16), (.05, z1 - .12), (.06, z1), (-w / 2, z1 + .05)], S, closed=True)
def flight(m, o0, o1, y0, z0, y1, z1):
    """Straight flight between two walls, from (y0, z0) up to (y1, z1)."""
    n = round((z1 - z0) / .165); d = (y1 - y0) / n; h = (z1 - z0) / n
    for i in range(n): a, b = sorted((y0 + d * i - .02 * np.sign(d), y0 + d * (i + 1))); box(m, o0, o1, a, b, z0 - .8, z0 + h * (i + 1), S, .012, True, (.92, .91, .89))
def loreto():
    M = Mesh(); f = Mesh(); s = Mesh(); h = Mesh(); W, C = LWID, LC; o = -.32
    lpil(h, 0, 1.25, 0, -.8, 1.02); lpil(h, 4.42, 5.62, 0, -.8, 1.02); x = 2.90; hl = [lwin(h, o, x, 1.30, 42.50, 45.55, 1, nx=2)]; run(h, [(o - .4, 42.16), (o + .14, 42.18), (o + .20, 42.30), (o + .30, 42.36), (o + .30, 42.47), (o - .4, 42.52)], x - 1.25, x + 1.25, S); crownpiece(h, o + .10, x, 46.75, 1.15); box(h, o, o + .24, x - .13, x + .13, 46.12, 46.6, S, .03)
    # niche
    q = arched(x, 1.32, 36.25, 38.66, .66, 16); hl.append(q); reveal(h, q, o, o - .1, tint=GREY); niche(h, x, 1.32, 36.25, 38.66, o - .1, .72); frame(h, q, FR(o, .30, .13)); run(h, [(o - .6, 35.98), (o + .16, 36.0), (o + .22, 36.12), (o + .22, 36.22), (o - .8, 36.25)], x - 1.12, x + 1.12, S)
    for e in (-1, 1): box(h, o - .1, o + .20, x + e * .84 - .22, x + e * .84 + .22, 38.60, 38.76, S, .03)
    kst = lambda m, o, x, z0, z1, w=.24: (box(m, o - .1, o + .16, x - w / 2, x + w / 2, z0, z1, S, .02), [tube(m, [(o + .10, x + (i - 1) * w * .32, z0), (o + .18, x + (i - 1) * w * .32, (z0 + z1) / 2), (o + .26, x + (i - 1) * w * .32, z1 - .05)], w * .17, P, 6, True, OS) for i in range(3)])
    kst(h, o + .05, x, 39.24, 39.88); run(h, [(o - .1, 39.72), (o + .06, 39.74), (o + .10, 39.86), (o + .36, 39.90), (o + .36, 40.02), (o + .46, 40.13), (o + .46, 40.20), (o - .1, 40.26)], x - 1.25, x + 1.25, S); g = curve([(x + .95, 40.24), (x + .70, 40.34), (x + .52, 40.62), (x + .30, 40.86), (x, 40.92), (x - .30, 40.86), (x - .52, 40.62), (x - .70, 40.34), (x - .95, 40.24)], 4); frame(h, g, cornice(o + .05, .26, .20)); prism(h, kit.ccw([(x + .85, 40.2)] + g[2:-2] + [(x - .85, 40.2)]), o - .1, o + .12, S); shell(h, o + .10, x, 40.32, .36, 10, 170, 7); [scroll(h, o + .16, x + e * 1.05, 40.38, .15, -e, -math.pi / 2, .14, 1.4) for e in (-1, 1)]
    box(h, o - .72, o - .02, x - .42, x + .42, 36.24, 36.50, P, .04, True, OS); scroll(h, o - .12, x - .30, 36.62, .12, 1, 0, .10, 1.2); scroll(h, o - .12, x + .30, 36.62, .12, -1, math.pi, .10, 1.2); box(h, o - .62, o - .10, x - .28, x + .28, 36.46, 36.76, P, .05, True, OS); box(h, o - .66, o - .04, x - .34, x + .34, 36.74, 36.86, P, .03, True, OS)
    pane(h, [(1.1, 29), (4.5, 29), (4.5, 48), (1.1, 48)], hl, o, S)
    f.join(h); f.join(h, (0, W, 0), True)
    for sgn, k in ((-1, 'john'), (1, 'peter')): t = saint(2.02, k, 6500); t.t = [tuple(.66 * x for x in y) for y in t.t]; f.join(t, (o - .36, C + sgn * (C - 2.9), 36.90), False)
    # middle: window, portal
    hc = [lwin(f, o, C, 1.98, 42.62, 45.86, 1, fr=.36, nx=3)]; garland(f, [(C + 1.62 * math.cos(t), 45.86 + 1.62 * math.sin(t)) for t in np.linspace(0, math.pi, 44)], o, .085); [garland(f, [(C + e * 1.62, 45.8), (C + e * 1.56, 43.0)], o, .065) for e in (-1, 1)]; [scroll(f, o + .10, C + e * 1.62, 42.82, .24, e, math.pi / 2, .16, 1.8) for e in (-1, 1)]; kst(f, o + .06, C, 46.88, 47.72, .30)
    run(f, [(o - .4, 42.12), (o + .30, 42.14), (o + .34, 42.24), (o + .56, 42.34), (o + .56, 42.46), (o + .62, 42.52), (o + .62, 42.58), (o - .4, 42.64)], C - 1.95, C + 1.95, S); hc.append(lportal(f, o)); pane(f, [(5.5, 29), (W - 5.5, 29), (W - 5.5, 48), (5.5, 48)], hc, o, S); lattic(f)
    # forecourt of the front: landing behind a parapet, one flight at each end
    L = 32.52; op = 3.0; a, b = 5.75, W - 5.75; box(f, -.5, op, a, b, 29.4, L, S, .01, tint=(.90, .89, .87)); n = 4
    for i in range(n): u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; balustrade(f, op, u + .15, v - .15, L, L, wall=29.4, n=5); frame(f, rect((u + v) / 2, (v - u) - .62, 30.95, L - .28), [(0, op + .14), (0, op + .19), (.05, op + .19), (.05, op + .14)], True)
    for i in range(n + 1): newel(f, op, a + (b - a) * i / n, 29.4, L + 1.0, .36)
    run(f, [(op + .24, 29.4), (op + .24, 30.72), (op + .19, 30.80), (op - .1, 30.82)], 2.6, W - 2.6, S); run(f, [(op + .1, L - .10), (op + .22, L - .06), (op + .22, L + .02), (op + .1, L + .06)], a, b, S)
    for y0, y1, g0 in ((2.95, a, 30.58), (W - 2.95, b, 30.48)):
        flight(f, -.4, op, y0, g0, y1, L); u, v = (y0, y1) if y0 < y1 else (y1, y0); zz = (g0 + .12, L) if y0 < y1 else (L, g0 + .12); balustrade(f, op, u, v, *zz, wall=29.4, n=8); newel(f, op, y0 - .22 * np.sign(y1 - y0), 29.4, g0 + 1.15, .46)
        yf = (.1, 2.55) if y0 < y1 else (W - 2.55, W - .1); k = 17; q = [(yf[0] + (yf[1] - yf[0]) * i / k, 31.30 + .62 * math.exp(-((i / k - .5) / .2) ** 2)) for i in range(k + 1)]; tube(f, [(1.0, *p) for p in q], .022, 'wood', 5, tint=IRON); tube(f, [(1.0, yf[0], 30.72), (1.0, yf[1], 30.72)], .022, 'wood', 4, tint=IRON)
        for i, (y, z) in enumerate(q): tube(f, [(1.0, y, 30.3), (1.0, y, z + .08), (1.0, y, z + .20)], [.013, .013, .001], 'wood', 4, tint=IRON); ball(f, (1.0, y, z + .10), (.02, .035, .035), 'wood', 5, 3, IRON)
        for y in yf: tube(f, [(-.2, y, 31.25), (1.0, y, 31.25)], .02, 'wood', 4, tint=IRON); [tube(f, [(.2 * i, y, 30.3), (.2 * i, y, 31.45)], .013, 'wood', 4, tint=IRON) for i in range(5)]
    lside(M, s); stand(M, f, *LF); stand(M, s, *LW); e = -.2; q = LSIDE
    fp = [(0, 0), (0, 1.25), (e, 1.25), (e, 4.42), (0, 4.42), (0, 5.62), (e, 5.62), (e, 7.0)]; sp = [(.1, 0), (.1, TOW), (e, TOW)]
    for y in PW: sp += [(e, y - .55), (0, y - .55), (0, y + .55), (e, y + .55)]
    sp += [(e, q - 1.3), (0, q - 1.3), (0, q)]; cut = [i for i, p in enumerate(sp) if p == (e, PW[2] + .55)][0]; bay = 27.2
    left = plan((LW, [(-.5, 0)] + sp[:cut + 1] + [(e, bay - 1.75)])); right = plan((LW, [(e, bay + 1.75)] + sp[cut + 1:]), (LF, fp)); east = plan((LF, mirrored(fp, W) + [(-4, W)]))
    for l in (left, right, east): skirt(M, l, LPL(28.8), S); skirt(M, l, LPED, S)
    fe = [(0, 0), (0, W), (-6, W)]; se = [(-7.9, 0), (.1, 0), (.1, TOW), (-.05, TOW), (-.05, q)]; se[-1] = (-.05, q); skirt(M, plan((LW, se), (LF, fe)), LENT, S); stand(M, consoles([(0, .05), (0, W)]), *LF); stand(M, consoles([(.1, .1), (.1, TOW)]), *LW); stand(M, consoles([(-.05, TOW + .1), (-.05, q)]), *LW)
    return M
def lportal(m, o):
    """Front portal: fluted columns on pedestals, arch with two figures, arms with putti in front of a framed tablet, obelisks."""
    x = LC; z0 = 32.55; r = 1.095; q = arched(x, 2 * r, z0, 36.95, r, 18); d = .30; reveal(m, q, o + d, o - .6, tint=GREY); leafdoor(m, o + .02, x, 2 * r, z0, 36.6, q, tint=(.17, .30, .55)); shell(m, o + .07, x, 36.85, .8, 0, 180, 7, (.05, .045, .04))
    b = [(x + 2.25, 30), (x + 2.25, 39.1), (x - 2.25, 39.1), (x - 2.25, 30)]; pane(m, b, [q], o + d, S); reveal(m, b[::-1], o + d, o - .1, closed=False); a = [(x + r * math.cos(t), 36.95 + r * math.sin(t)) for t in np.linspace(0, math.pi, 21)]; frame(m, a, FR(o + d, .34, .14))
    for e in (-1, 1): box(m, o, o + d + .10, x + e * (r + .17) - .17, x + e * (r + .17) + .17, z0, 36.72, S, .02); box(m, o, o + d + .18, x + e * (r + .17) - .24, x + e * (r + .17) + .24, 36.70, 36.96, S, .04); box(m, o, o + d + .16, x + e * (r + .17) - .22, x + e * (r + .17) + .22, z0, z0 + .5, S, .02)
    box(m, o, .16, x - .17, x + .17, 37.95, 38.72, S, .03); [tube(m, [(.18, x + i * .1, 38.0), (.28, x + i * .1, 38.35), (.40, x + i * .1, 38.68)], .055, P, 6, True, OS) for i in (-1, 0, 1)]
    k = Mesh()          # reclining figures on the arch
    for e in (-1, 1): g = lambda a_, z, u=.0: (o + d + .06 + u, x + e * a_, z); limb(k, [g(1.38, 38.38), g(1.42, 38.15, .05), g(1.42, 37.92, .05)], [.11, .14, .15]); ell(k, g(1.35, 38.61, .06), (.10, .095, .12)); limb(k, [g(1.42, 37.92, .05), g(1.15, 38.08, .16), g(.98, 37.98, .10)], [.14, .11, .06]); limb(k, [g(1.45, 37.90, .05), g(1.40, 37.55, .14), g(1.42, 37.1, .06)], [.14, .12, .07]); limb(k, [g(1.32, 38.38, .04), g(1.12, 38.28, .14), g(.92, 38.38, .1)], [.06, .055, .04]); [limb(k, [g(1.34 + .06 * j, 37.9, .14), g(1.33 + .08 * j, 37.5, .2), g(1.30 + .10 * j, 37.0, .08)], [.03, .04, .03]) for j in range(3)]
    for e in (-1, 1): ell(k, (o + d + .10, x + e * 1.40, 37.72), (.16, .15, .30), -e * 8); ell(k, (o + d + .16, x + e * 1.24, 37.98), (.12, .24, .12), e * 20)
    m.join(fused(k, .026, 3500)); co = .42
    for e in (-1, 1):
        y = x + e * 1.86; box(m, o, .98, y - .40, y + .40, 30, 34.38, S, .02); wrap(m, y - .40, y + .40, .98, [(.05, 32.4), (.05, 32.78), (0, 32.86)], o); wrap(m, y - .40, y + .40, .98, [(0, 34.14), (.06, 34.22), (.09, 34.30), (.09, 34.38), (-.5, 34.42)], o); box(m, o, .02, y - .34, y + .34, 34.4, 39.0, S, .02)
        lathe(m, [(.38, 34.40), (.38, 34.50), (.39, 34.54), (.37, 34.60), (.33, 34.63), (.32, 34.67), (.34, 34.71), (.31, 34.76), (.285, 34.80)], (co, y, 0), P, 20, OS); N = 40; v = []; hz = [34.8, 35.92, 35.95, 36.02, 36.05, 37.2, 38.5, 38.55]; rad = [.285, .284, .30, .30, .28, .272, .25, .25]; dep = [.35, .35, 0, 0, 1, 1, 1, 0]
        for z, a_, g in zip(hz, rad, dep): v += [(co + a_ * (1 - .085 * g * (i % 2)) * math.cos(math.tau * i / N), y + a_ * (1 - .085 * g * (i % 2)) * math.sin(math.tau * i / N), z) for i in range(N)]
        m.add(v, [[j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i] for j in range(len(hz) - 1) for i in range(N)], P, False, tuple(1.05 * c for c in OS)); lathe(m, [(.25, 38.5), (.29, 38.53), (.29, 38.57), (.26, 38.60), (.26, 38.72), (.35, 38.84), (.36, 38.86)], (co, y, 0), P, 20, OS); box(m, o, co + .39, y - .39, y + .39, 38.85, 39.0, S, .03)
        box(m, o, co + .30, y - .32, y + .32, 38.98, 39.8, S, .015); [tube(m, [(co + .31, y + i * .13, 39.36), (co + .31, y + i * .13, 39.70)], .045, P, 5, tint=OS) for i in (-1, 0, 1)]; wrap(m, y - .32, y + .32, co + .30, [(0, 39.22), (.05, 39.26), (.05, 39.32), (0, 39.34)], o); obelisk(m, co - .05, y + e * .02, 40.12, 1.98, 1.15)
    ent = [(0, 39.0), (.04, 39.02), (.04, 39.24), (.08, 39.30), (0, 39.36), (0, 39.70), (.06, 39.74), (.12, 39.84), (.34, 39.88), (.34, 39.98), (.42, 40.08), (.42, 40.14), (-1.2, 40.18)]; ya, yb = x - 1.86, x + 1.86; skirt(m, [(o, ya - .32), (.72, ya - .32), (.72, ya + .32), (.05, ya + .32), (.05, yb - .32), (.72, yb - .32), (.72, yb + .32), (o, yb + .32)], ent, S)
    box(m, o, .02, x - 1.55, x + 1.55, 40.1, 42.15, S); frame(m, rect(x, 2.56, 40.42, 41.62), FR(.02, .26, .16), True); garland(m, [(x + a_, z) for a_, z in ((1.41, 40.3), (1.41, 41.75), (-1.41, 41.75), (-1.41, 40.3), (1.41, 40.3))], .10, .035); box(m, 0, .09, x - .82, x + .82, 40.82, 41.34, S, .03, tint=(1.12, 1.12, 1.12))
    for e in (-1, 1):
        for zz, st_ in ((41.38, 1), (40.72, -1)): scroll(m, .08, x + e * 1.02, zz, .14, e * st_, 0, .08, 1.4); scroll(m, .08, x + e * .40, 41.46 if st_ > 0 else 40.70, .10, -e * st_, 0, .07, 1.4); leaf(m, .03, x + e * .9, zz + .06 * st_, 90 - e * 90, .32, .2, .09)
        scroll(m, .10, x + e * .28, 41.92, .15, -e, 0, .08, 1.4, tail=[(x + e * 1.4, 41.84), (x + e * 1.0, 41.98), (x + e * .6, 41.86)]); scroll(m, .10, x + e * 1.5, 41.95, .12, e, 0, .08, 1.4)
    z = 40.02; u = .52; shield = curve([(x, z - .62), (x + .22, z - .52), (x + .46, z - .20), (x + .40, z + .12), (x + .48, z + .42), (x + .20, z + .50), (x, z + .44)], 4); shield = shield + [(2 * x - a_, b_) for a_, b_ in shield[-2:0:-1]]; prism(m, kit.ccw(shield), 0, u, P, .05, OS); frame(m, kit.ccw(shield), [(-.05, u - .05), (-.05, u + .03), (0, u + .08), (.07, u + .07), (.10, u - .1)], True, P, OS, True); k = Mesh()
    ell(k, (u, x, z + .72), (.16, .17, .24)); ell(k, (u, x, z + .98), (.05, .05, .07)); [ell(k, (u + .02, x, z + .60 + .12 * i), (.17, .19 - .02 * i, .035)) for i in range(3)]; ell(k, (u, x + .30, z + .66), (.13, .14, .15)); [limb(k, [(u - .1, x + e * .1, z + .55), (u - .05, x + e * .4, z + .52), (u - .1, x + e * .62, z + .72)], [.07, .08, .04]) for e in (-1, 1)]; putto(k, x - .80, z - .50, .98, 1, u - .22); putto(k, x + .80, z - .50, .98, -1, u - .22); ell(k, (u + .06, x + .12, z + .02), (.05, .10, .10)); ell(k, (u + .06, x - .16, z + .05), (.05, .08, .13), 30); ell(k, (u + .06, x, z - .25), (.05, .12, .07)); m.join(fused(k, .022, 5000))
    for e in (-1, 1): [leaf(m, .15, x + e * (.35 + .05 * j), z + .50 - .1 * j, 90 - e * (28 + 24 * j), .72, .28, .2) for j in range(3)]; leaf(m, .2, x + e * .6, z - .45, 90 - e * 115, .5, .26, .14); scroll(m, u - .05, x + e * .42, z - .42, .13, e, 0, .10, 1.4)
    return q
def lattic(m):
    """Upper gable with the Madonna of Loreto, sweeping side walls, vases and cross."""
    x = LC; o = -.25; z0 = 50.55; half = 4.42; q = arched(x, 1.46, 51.35, 54.15, .73, 16); body = [(x - half, z0), (x + half, z0), (x + half, 55.6), (x - half, 55.6)]; pane(m, body, [q], o, S); reveal(m, q, o, o - .1); niche(m, x, 1.46, 51.35, 54.15, o - .1, .68, LIME); frame(m, q, FR(o, .22, .11)); quad(m, (o - 1.0, x + half, z0), (o - 1.0, x - half, z0), (o - 1.0, x - half, 56.8), (o - 1.0, x + half, 56.8), P, LIME); leaf(m, o + .1, x, 54.9, 90, .45, .4, .2); shell(m, o + .12, x, 54.95, .35, 0, 180, 6)
    pl = [(x - half, x - half + 1.0, .14), (x - 1.95, x - 1.10, .22), (x + 1.10, x + 1.95, .22), (x + half - 1.0, x + half, .14)]
    for a, b, p in pl:
        box(m, o - 1.0, o + p, a, b, z0, 55.4, S, .015, tint=(1.02, 1.02, 1.02)); wrap(m, a, b, o + p, [(.08, z0), (.08, z0 + .28), (.10, z0 + .36), (.03, z0 + .44), (0, z0 + .5)], o - 1.0)
        if p > .2:
            wrap(m, a, b, o + p, [(0, 54.62), (.04, 54.65), (0, 54.70)], o); box(m, o, o + p + .16, a - .08, b + .08, 55.32, 55.42, S, .02); c = (a + b) / 2
            for e in (-1, 1): scroll(m, o + p + .08, c + e * .36, 55.18, .15, -e, math.pi / 2, .11, 1.4); leaf(m, o + p, c + e * .18, 54.72, 90, .5, .2, .10)
            leaf(m, o + p, c, 54.72, 90, .55, .22, .12); garland(m, [(c - .28, 55.0), (c, 54.84), (c + .28, 55.0)], o + p + .04, .05)
        else: wrap(m, a, b, o + p, [(0, 55.0), (.04, 55.04), (.10, 55.18), (.13, 55.22), (.13, 55.36), (0, 55.42)], o - 1.0)
    pa = [(o - 1.0, x - half), (o + .14, x - half), (o + .14, x - 1.95), (o + .24, x - 1.95), (o + .24, x + 1.95), (o + .14, x + 1.95), (o + .14, x + half), (o - 1.0, x + half)]; skirt(m, pa, [(0, 55.40), (.02, 55.42), (.02, 55.60), (.07, 55.68), (.07, 55.72), (0, 55.75), (0, 56.12), (.06, 56.16), (.16, 56.30), (.44, 56.34), (.44, 56.50), (.50, 56.54), (.62, 56.68), (.64, 56.70), (.64, 56.78), (-.5, 56.9)], S); quad(m, (o - 1.0, x - half, 56.78), (o + .2, x - half, 56.80), (o + .2, x + half, 56.80), (o - 1.0, x + half, 56.78), S)
    for e in (-1, 1): c = x + e * 2.68; t = [(o, o - .02)]; s_ = [(0, o - .02), (0, o + .06), (.07, o + .06), (.07, o - .02)]; frame(m, kit.ccw([(c - .42, 51.4), (c + .42, 51.4), (c + .42, 54.3), (c + .30, 54.3), (c + .30, 54.75), (c - .30, 54.75), (c - .30, 54.3), (c - .42, 54.3)]), s_, True); frame(m, kit.ccw([(c - .42, 52.75), (c + .42, 52.75), (c + .42, 52.80), (c - .42, 52.80)]), s_, True)
    for e in (-1, 1):          # swept walls down to the corners
        g = [(x + e * a, z) for a, z in curve([(half, 55.05), (half + .18, 54.0), (half + .75, 52.75), (half + 1.7, 51.75), (half + 2.75, 51.42)], 5)]; p = [(x + e * half, z0)] + g + [(x + e * (half + 3.3), 51.0), (x + e * (half + 3.3), z0)]; prism(m, kit.ccw(p), o - .75, o - .02, S); pane(m, kit.ccw(p), [], o - .75, S, flip=True)
        gg = g[::-1] if e > 0 else g; frame(m, gg, [(-.26, o - .1), (-.26, o + .05), (-.18, o + .06), (-.10, o + .12), (-.04, o + .20), (.03, o + .20), (.05, o - .75)]); scroll(m, o - .02, x + e * (half + 2.95), 51.05, .36, e, math.pi / 2, .26, 1.7); garland(m, [(x + e * (half + .16), 55.3), (x + e * (half + .22), 54.7)], o + .1, .10)
    for y in (1.0, 2 * x - 1.0):          # corner finials
        lathe(m, [(.34, 50.55), (.30, 50.75), (.24, 51.05), (.30, 51.15)], (-.35, y, 0), P, 10, OS); lathe(m, [(.30, 51.12), (.62, 51.30), (.66, 51.40), (.60, 51.50), (.42, 51.72), (.27, 52.2), (.17, 52.95), (.24, 53.02), (.22, 53.10), (.12, 53.14)], (-.35, y, 0), P, 8, OS); ball(m, (-.35, y, 53.32), (.21,) * 3, P, 12, 8, OS); [leaf(m, -.35 + .50 * math.cos(t), y + .55 * math.sin(t), 51.55, 270, .42, .3, .10) for t in (0, -.8, .8)]; tube(m, [(-.35, y, 53.5), (-.35, y, 54.0)], .015, 'wood', 4, tint=IRON); tube(m, [(-.35, y - .13, 53.85), (-.35, y + .13, 53.85)], .015, 'wood', 4, tint=IRON)
        k = Mesh(); ell(k, (.62, y, 50.05), (.35, .13, .15)); ell(k, (.95, y, 50.18), (.17, .13, .17)); limb(k, [(.55, y, 50.1), (.75, y, 49.85), (.9, y, 49.72)], [.13, .09, .06]); ell(k, (.72, y, 50.42), (.22, .15, .13)); m.join(fused(k, .03, 600))
    for y in (x - 3.95, x - 1.55, x + 1.55, x + 3.95): box(m, o - .55, o + .30, y - .38, y + .38, 56.8, 57.12, S, .03, True); urn(m, o - .12, y, 57.1, 1.75, .30)
    k = Mesh(); u = o + .10; [ell(k, (u, x + a, z), (.24, b, c)) for a, z, b, c in ((0, 57.35, .85, .5), (0, 57.9, .45, .55), (.0, 58.35, .28, .24))]; [ell(k, (u + .24, x + a, z), (.13, .15, .17)) for a, z in ((-.28, 57.75), (.24, 57.95), (.0, 58.2))]; [wing(k, x + e * .25, 57.7, .75, -12, e, u + .1, 2) for e in (-1, 1)]; m.join(fused(k, .034, 2600)); garland(m, [(x - 1.3, 57.0), (x, 57.35), (x + 1.3, 57.0)], u + .16, .12); ironcross(m, u, x, 58.45, 2.6, .040)
    # the Madonna: a stiff bell-shaped robe with bands of cord, the Child on one arm, cherubs at the foot
    n, r_ = 40, 30; v = []; u = o - .42; zb = 52.05
    for i in range(r_):
        t = i / (r_ - 1); b = .50 - .24 * t - .05 * math.sin(t * math.pi); 
        for j in range(n): w = math.tau * j / n; q_ = 1 + .05 * math.cos(9 * w) * (1 - t * .6) + (.05 if i % 5 == 0 else 0); v.append((u + .72 * b * q_ * math.cos(w), x + b * q_ * math.sin(w), zb + 1.42 * t))
    m.add(v, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(r_ - 1) for j in range(n)] + [[(r_ - 1) * n + j for j in range(n)]], P, True, LIME); k = Mesh(); ell(k, (u + .02, x, zb + 1.44), (.17, .24, .12)); ell(k, (u + .03, x - .02, zb + 1.66), (.12, .11, .14)); lathe(k, [(.13, zb + 1.74), (.15, zb + 1.86), (.10, zb + 1.96), (.03, zb + 2.02)], (u + .02, x - .02, 0), P, 12, OS); ell(k, (u + .16, x + .20, zb + 1.42), (.09, .09, .14)); ell(k, (u + .17, x + .21, zb + 1.62), (.075, .07, .085)); m.join(fused(k, .02, 1600, LIME)); k = Mesh(); r = np.random.default_rng(5)
    for a in (-.52, -.26, 0, .26, .52): ell(k, (u + .34, x + a, 51.62 + .10 * (abs(a) < .3)), (.14, .14, .16)); ell(k, (u + .28, x + a + .08, 51.45), (.20, .18, .14)); ell(k, (u + .30, x + a - .08, 51.82), (.12, .10, .12))
    ell(k, (u + .1, x, 51.6), (.35, .62, .28)); [wing(k, x + e * .45, 51.62, .32, 30, e, u + .32, 1) for e in (-1, 1)]; m.join(fused(k, .024, 3500, LIME))
PW = (13.5, 18.6, 24.1, 30.3, 34.7)
def lside(M, s):
    """Long side on Rua da Misericórdia with its own portal and stairs, the bell tower, roofs."""
    q = LSIDE; o = -.32; x = 27.2; lpil(s, q - 1.3, q, 0, -.8, 1.02); [lpil(s, y - .55, y + .55, 0, -.6, 1.0) for y in PW]; hs = []; ledge = lambda c, w: (run(s, [(o - .4, 42.0), (o + .14, 42.02), (o + .20, 42.14), (o + .32, 42.20), (o + .32, 42.32), (o - .4, 42.38)], c - w, c + w, S), [box(s, o - .1, o + .24, c + e * (w - .22) - .14, c + e * (w - .22) + .14, 41.62, 42.03, S, .05) for e in (-1, 1)])
    for c in (10.95, 16.05, 21.35, x, 32.5, 37.0): hs.append(lwin(s, o, c, 1.70, 42.38, 45.62, 1)); ledge(c, 1.34)
    pane(s, [(TOW - .1, 35.6), (x - 1.45, 35.6), (x - 1.45, 37.55), (x + 1.45, 37.55), (x + 1.45, 35.6), (q - 1.2, 35.6), (q - 1.2, 48), (TOW - .1, 48)], hs, o, P, BLUE); d = rect(x, 2.1, 32.55, 37.25); pane(s, [(TOW - .1, 28.8), (q - 1.2, 28.8), (q - 1.2, 35.6), (x + 1.5, 35.6), (x + 1.5, 37.6), (x - 1.5, 37.6), (x - 1.5, 35.6), (TOW - .1, 35.6)], [d], o + .012, S)
    # portal
    u = o + .28; reveal(s, d, u, o - .6, tint=GREY); leafdoor(s, o - .05, x, 2.1, 32.6, 36.3, d, tint=(.17, .30, .55)); frame(s, [(x + 1.05, 32.5), (x + 1.05, 37.25), (x - 1.05, 37.25), (x - 1.05, 32.5)], [(0, o), (0, u + .06), (.12, u + .08), (.14, u + .13), (.28, u + .15), (.30, u + .20), (.42, u + .22), (.42, o)])
    for e in (-1, 1): box(s, o - .1, u + .06, x + e * 1.66 - .20, x + e * 1.66 + .20, 32.4, 38.3, S, .02); box(s, o, u + .16, x + e * 1.66 - .24, x + e * 1.66 + .24, 32.4, 34.6, S, .02); [tube(s, [(u + .30, x + e * 1.66 + i * .13, 38.05), (u + .30, x + e * 1.66 + i * .13, 37.75), (u + .16, x + e * 1.66 + i * .13, 37.35), (u + .10, x + e * 1.66 + i * .13, 36.95)], [.09, .09, .075, .05], P, 6, True, OS) for i in (-1, 0, 1)]; leaf(s, u + .08, x + e * 1.66, 36.95, 270, .5, .3, .1); box(s, o, u + .12, x + e * .62 - .14, x + e * .62 + .14, 37.72, 38.12, S, .04)
    box(s, o - .1, u + .10, x - 1.75, x + 1.75, 37.6, 38.3, S, .01); box(s, u, u + .15, x - .98, x + .98, 37.78, 38.14, S, .04, tint=(1.1, 1.1, 1.1)); [scroll(s, u + .14, x + e * 1.05, 37.96, .13, e, 0, .07, 1.3) for e in (-1, 1)]
    skirt(s, [(o, x - 1.95), (u + .12, x - 1.95), (u + .12, x + 1.95), (o, x + 1.95)], [(0, 38.24), (.05, 38.28), (.10, 38.36), (.12, 38.38), (.12, 38.50), (.36, 38.54), (.36, 38.68), (.46, 38.82), (.50, 38.84), (.50, 38.92), (-.6, 39.0)], S); [box(s, u + .2, u + .36, x - 1.93 + .16 * i, x - 1.84 + .16 * i, 38.39, 38.51, S) for i in range(25)]
    box(s, o - .1, u + .10, x - 1.12, x + 1.12, 38.95, 40.42, S, .01); frame(s, rect(x, 1.50, 39.18, 40.14), FR(u + .10, .17, .12), True); [box(s, u, u + .26, x + e * 1.12 - .13, x + e * 1.12 + .13, 38.95, 40.40, S, .03) for e in (-1, 1)]; skirt(s, [(o, x - 1.25), (u + .16, x - 1.25), (u + .16, x + 1.25), (o, x + 1.25)], [(0, 40.34), (.06, 40.40), (.18, 40.50), (.20, 40.60), (-.6, 40.66)], S)
    k = Mesh(); w = u + .12; box(k, w - .1, w, x - .74, x + .74, 39.2, 40.12, P, back=True); ell(k, (w + .04, x, 39.62), (.12, .20, .32)); ell(k, (w + .10, x - .01, 39.98), (.08, .08, .10)); ell(k, (w + .12, x + .14, 39.72), (.07, .07, .12)); ell(k, (w + .13, x + .15, 39.87), (.05, .05, .055))
    for e in (-1, 1): ell(k, (w + .03, x + e * .50, 39.52), (.10, .12, .30), e * 10); ell(k, (w + .08, x + e * .46, 39.88), (.07, .07, .08)); wing(k, x + e * .52, 39.72, .24, 45, e, w, 2); limb(k, [(w + .05, x + e * .46, 39.70), (w + .12, x + e * .32, 39.62)], [.05, .035])
    s.join(fused(k, .018, 4000)); w = u + .22
    for e in (-1, 1): g = [(x + e * a, z) for a, z in ((1.42, 40.62), (1.25, 40.90), (.98, 41.14), (.62, 41.28))]; g = curve(g if e > 0 else g[::-1], 4); frame(s, g, cornice(o + .05, .42, .2)); prism(s, kit.ccw([(x + e * a, z) for a, z in ((1.25, 40.6), (1.12, 40.85), (.9, 41.0), (.62, 41.1), (.62, 40.6))]), o - .1, o + .16, S); obelisk(s, u + .02, x + e * 1.78, 38.95, 1.95, .95); scroll(s, u, x + e * .42, 40.80, .15, e, math.pi / 2, .10, 1.4); scroll(s, u + .02, x + e * 1.45, 39.25, .20, -e, 0, .12, 1.5, tail=[(x + e * 1.32, 40.1), (x + e * 1.40, 39.7)]); lathe(s, [(.05, 0), (.08, .08), (.05, .16), (.09, .28), (.02, .42)], (u, x + e * .95, 41.18), P, 8, OS)
    lathe(s, [(.10, 40.6), (.12, 41.0), (.24, 41.15), (.12, 41.22), (.10, 41.32), (.20, 41.42), (.06, 41.46)], (u, x, 0), P, 12, OS); box(s, u - .04, u + .04, x - .045, x + .045, 41.4, 41.95, P, .01, True, OS); box(s, u - .04, u + .04, x - .18, x + .18, 41.68, 41.77, P, .01, True, OS)
    # stairs of the side portal
    L = 32.50; op = 1.8; a, b = 23.2, 30.7; box(s, -.6, op, a, b, 29.6, L, S, .01, tint=(.90, .89, .87)); n = 3
    for i in range(n): balustrade(s, op, a + (b - a) * i / n + .14, a + (b - a) * (i + 1) / n - .14, L, L, wall=29.6, n=7)
    for i in range(n + 1): newel(s, op, a + (b - a) * i / n, 29.6, L + .98, .32)
    for y0, y1, g0 in ((21.35, a, 31.85), (32.65, b, 31.12)): flight(s, -.4, op, y0, g0, y1, L); u_, v_ = sorted((y0, y1)); zz = (g0 + .12, L) if y0 < y1 else (L, g0 + .12); balustrade(s, op, u_, v_, *zz, wall=29.6, n=6); newel(s, op, y0 - .2 * np.sign(y1 - y0), 29.6, g0 + 1.12, .42)
    # tower, lower part
    p = .02; w1, w2 = rect(4.0, .62, 41.35, 42.4), rect(3.95, .72, 35.72 + .7, 36.95 + .1); pane(s, [(0, 28.8), (TOW, 28.8), (TOW, 48), (0, 48)], [w1, w2], p, P, CREAM)
    for w in (w1, w2): reveal(s, w, p, p - .3, P, CREAM); frame(s, w, [(0, p - .05), (0, p + .05), (.14, p + .05), (.14, p - .05)], True); pane(s, w, [], p - .28, 'glass', (.02, .022, .025)); bars(s, p - .06, (w[0][0] + w[2][0]) / 2, w[0][0] - w[2][0], w[0][1], w[1][1], 2)
    frame(s, [(4.55, 37.35), (3.95, 37.85), (3.35, 37.35)], cornice(p, .14, .12)); run(s, [(p, 37.15), (p + .10, 37.2), (p + .12, 37.32), (p, 37.38)], 3.3, 4.6, S)
    for a, b in ((0, 1.25), (TOW - 1.25, TOW)): lpil(s, a, b, .16, -.4, 1.0)
    disc(s, p, 4.1, 45.6, [(.62, 0), (.62, .05), (.55, .06)], 28, 'wood', IRON); disc(s, p, 4.1, 45.6, [(.44, .05), (.42, .06), (.40, .05), (.40, 0)], 28, 'wood', IRON); disc(s, p + .005, 4.1, 45.6, [(.40, .0), (.001, .0)], 28, P, CREAM); disc(s, p + .01, 4.1, 45.6, [(.55, .02), (.44, .02)], 28, P, LIME)
    for i in range(12): t = i * math.tau / 12; tube(s, [(p + .05, 4.1 + .45 * math.cos(t), 45.6 + .45 * math.sin(t)), (p + .05, 4.1 + .54 * math.cos(t), 45.6 + .54 * math.sin(t))], .018, 'wood', 4, tint=IRON)
    tube(s, [(p + .07, 4.1, 45.6), (p + .07, 3.85, 45.85)], .022, 'wood', 4, tint=IRON); tube(s, [(p + .07, 4.1, 45.6), (p + .07, 3.75, 45.72)], .016, 'wood', 4, tint=IRON)
    # tower, bell stage: four sides
    cs = [loc(LW, .0, .25), loc(LW, .0, TOW - .1), loc(LW, -TD, TOW - .1), loc(LW, -TD, .25)]; T = Mesh()
    for i in range(4):
        a, b = cs[i], cs[(i + 1) % 4]; w = math.dist(a, b); k = Mesh(); h = arched(w / 2, 1.25, 51.3, 55.2, .625, 12); pane(k, [(0, 50.3), (w, 50.3), (w, 57.4), (0, 57.4)], [h], -.12, P, LIME); reveal(k, h, -.12, -.75, P, LIME); frame(k, h, [(0, -.14), (0, -.08), (.16, -.08), (.16, -.14)], False, P, LIME)
        for c in (0, w - 1.45): box(k, -.2, 0, c, c + 1.45, 50.3, 57.4, P, .02, tint=LIME)
        for e in (-1, 1): box(k, -.2, -.02, w / 2 + e * .75 - .16, w / 2 + e * .75 + .16, 55.08, 55.24, P, .02, tint=LIME)
        lathe(k, [(.42, 0), (.40, .10), (.33, .25), (.27, .55), (.22, .72), (.10, .80), (.02, .82)], (-.55, w / 2, 52.9), 'wood', 14, (.35, .8, 1.6)); box(k, -.72, -.38, w / 2 - .62, w / 2 + .62, 53.75, 53.95, 'wood', .02, True, (.25, 1.1, 2.4)); stand(T, k, a, b)
    skirt(T, cs, [(0, 57.3), (.05, 57.34), (.08, 57.55), (.20, 57.70), (.38, 57.76), (.38, 57.92), (.50, 58.08), (.50, 58.18), (.10, 58.3), (-.2, 58.55)], P, (.70, .68, .63), True); T.add([(*c, 58.3) for c in cs], [[0, 1, 2, 3]], P, tint=(.5, .48, .45)); T.add([(*((np.array(c) - np.mean(cs, 0)) * .82 + np.mean(cs, 0)), 50.7) for c in cs], [[0, 1, 2, 3]], P, tint=(.4, .39, .37)); inner = [tuple((np.array(c) - np.mean(cs, 0)) * .80 + np.mean(cs, 0)) for c in cs]
    # roofs and hidden walls: u along the front from the west wall, v = depth behind the front
    p = lambda u, v, z: (*loc(LF, -v, u), z); W = LWID; zr = 56.6; D = LD
    wl = lambda a, b, za, zb, mat=P, tint=(.78, .74, .68): quad(T, (*a, za), (*b, za), (*b, zb), (*a, zb), mat, tint); A = loc(LW, -.35, TOW); B = loc(LW, -.1, LSIDE); E, G = loc(LF, 0, W), (-366.2, -210.3); Hh = (-375.6, -206.0); N = (-378.2, -204.9)
    ew = lambda t: tuple(np.array(E) + (np.array(G) - np.array(E)) * t); ww = lambda t: tuple(np.array(B) + (np.array(A) - np.array(B)) * t); r0 = tuple((np.array(ww(.02)) + ew(.02)) / 2); r1 = tuple((np.array(A) + G) / 2)
    slope(T, (*A, 51.0), (*ww(.02), 51.0), (*r0, zr), (*r1, zr)); slope(T, (*ew(.02), 51.0), (*G, 51.0), (*r1, zr), (*r0, zr)); T.add([(*ww(.02), 50.4), (*ew(.02), 50.4), (*ew(.02), 51), (*r0, zr), (*ww(.02), 51)], [[0, 1, 2, 3, 4]], P, tint=LIME); T.add([(*G, 28.8), (*A, 28.8), (*A, 51), (*r1, zr), (*G, 51)], [[0, 1, 2, 3, 4]], P, tint=(.78, .74, .68)); wl(E, G, 28.8, 51.0)
    n = loc(LW, -TD, 0); n2 = loc(LW, -TD, TOW); wl(n2, n, 28.8, 51); wl(n, loc(LW, 0, 0), 28.8, 51); eave(T, (*loc(LW, .02, TOW + .1), 50.72), (*loc(LW, .02, LSIDE - 1.6), 50.72)); quad(T, (*loc(LW, .1, TOW), 50.62), (*loc(LW, .1, LSIDE), 50.62), (*loc(LW, -.5, LSIDE), 51.15), (*loc(LW, -.5, TOW), 51.15), 'roof', (.66, .9, .95)); rail(T, (*loc(LW, -.35, TOW + .3), 50.95), (*loc(LW, -.35, LSIDE - 2.6), 50.95)); M.join(T)

# ---------- pictures, dirt, files ----------
def sheets():
    """Large limestone blocks, and the small grey wall tiles of Rua do Alecrim. Painted, nothing from photos."""
    CACHE.mkdir(parents=True, exist_ok=True); tex.TEX = CACHE; fbm, smooth, hexc, save, nor = tex.fbm, tex.smooth, tex.hexc, tex.save, paint.nor; n, z = 1024, 5.76; wob = paint.fbm
    paint.fbm = lambda *a: .13 * wob(*a)          # cut stone: joints almost straight
    idx, d, dz, dx, k = paint.courses(n, z, .48, 19, .16, 1.15, .012); r = np.random.default_rng(20); a, b, f, g = fbm(n, n, 1.8, 2), fbm(n, n, 1.1, 12), fbm(n, n, .7, 60), fbm(n, n, 1.6, 5); s1, s2 = tex.aniso(n, n, 1.4, 10, 2), tex.aniso(n, n, 1.2, 30, 5); t, u = [r.normal(0, 1, k)[idx].astype(np.float32) for _ in range(2)]
    c = hexc('d9cdbf') * (1 + .028 * t + .020 * a + .022 * b + .020 * f)[..., None]; c += (.30 * smooth(-.4, 2.0, u + .5 * g))[..., None] * (hexc('d9c7b6') - c); c += (.24 * smooth(.7, 2.4, .7 * s1 + .5 * g + .3 * s2))[..., None] * (hexc('847b6d') - c); c *= 1 - (.13 * smooth(1.5, 2.5, f + .4 * b))[..., None]
    j = smooth(.0085, .0025, d) * smooth(-2.3, .35, g + .4 * b); c += (.60 * j)[..., None] * (hexc('655b4f') - c); save(c, 'limestone_c', 84); save(nor(.0009 * b + .0007 * f - .005 * j - .0016 * smooth(1.4, 2.4, f) + .0012 * u * smooth(0, .02, d), z), 'limestone_n', 50)
    n, z = 512, 1.96; q = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) * z / n; i = (q // .14).astype(int) % 14; idx = i[0] * 14 + i[1]; k = 196; d = np.minimum(q % .14, .14 - q % .14).min(0); paint.fbm = wob; t = r.normal(0, 1, k)[idx].astype(np.float32); a, f = fbm(n, n, 1.7), fbm(n, n, .8, 30); j = smooth(.006, .002, d); c = hexc('8c868a') * (1 + .10 * t + .03 * a + .02 * f)[..., None]; c += (.7 * j)[..., None] * (hexc('5c5754') - c); save(c, 'azul_c', 80); save(nor(-.002 * j + .0006 * t, z), 'azul_n', 50)
UVS = dict(stone=5.76, plaster=4., azul=1.96, wood=1.1, roof=3.44)
def materials(name):
    m = lambda n, folder, img, r, **k: mats._material(f'{name}_{n}', img=img, rough=r, tint=True, tex=folder, **k)
    return dict(stone=m('stone', CACHE, 'limestone', .82), plaster=m('plaster', CARMO, 'plaster', .85), wood=m('wood', BLD, 'wood', .48), roof=m('roof', CARMO, 'canal_new', .88), glass=mats._material(f'{name}_glass', rough=.10, tint=True), azul=m('azul', CACHE, 'azul', .45))
AXIS = (1, 0); MOST = 114000          # triangles of a full church; 7 MB after pack
def autouv(mat):
    def f(c, n):
        h = np.hypot(n[:, 0], n[:, 1]); t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; flat = np.abs(n[:, 2]) > .75
        if mat == P: a = np.array(AXIS); b = np.array((a[1], -a[0])); t = np.where((np.abs(n[:, :2] @ b) >= np.abs(n[:, :2] @ a))[:, None], a, b)          # carving: only two directions, so that neighbours share their corners (half the file)
        return np.where(flat[:, None], c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2]]) / UVS.get(mat, 2.)
    return f
def cut(ob, d, wide, high, area, long=False):
    """Cut the big faces along the facades and in height, so that the vertices can carry streaks and dirt."""
    bm = bmesh.new(); bm.from_mesh(ob.data); co = np.array([v.co[:] for v in bm.verts])
    for n, step in ((np.array([d[0], d[1], 0]), wide), (np.array([-d[1], d[0], 0]), wide), (np.array([0, 0, 1.]), high)):
        q = co @ n; bm.faces.ensure_lookup_table(); big = {f: (min(v.co @ Vector(n) for v in f.verts), max(v.co @ Vector(n) for v in f.verts)) for f in bm.faces if (a := f.calc_area()) > area or long and a > .25 and max(e.calc_length() for e in f.edges) > 2.5}          # long: slivers too, on plain plaster: they would smear a dark corner over the wall
        big = list(big)
        for k in np.arange(math.ceil(q.min() / step), q.max() / step) * step:
            w = Vector(n); hit = [f for f in big if f.is_valid and min(v.co @ w for v in f.verts) < k - 1e-3 and max(v.co @ w for v in f.verts) > k + 1e-3]
            if hit: g = bmesh.ops.bisect_plane(bm, geom=[*{v for f in hit for v in f.verts}, *{e for f in hit for e in f.edges}, *hit], dist=1e-4, plane_co=w * k, plane_no=w)['geom']; big = [f for f in big if f.is_valid and f not in set(hit)] + [f for f in g if isinstance(f, bmesh.types.BMFace)]
    bm.to_mesh(ob.data); bm.free()
def ground():
    g = json.loads((HERE / 'data/ground.json').read_text()); z = np.array(g['z'], float); s = g.get('step', 2)
    def f(x, y): i, j = np.clip((y - g['y0']) / s, 0, z.shape[0] - 1.01), np.clip((x - g['x0']) / s, 0, z.shape[1] - 1.01); a, b = int(i), int(j); u, v = i - a, j - b; return (z[a, b] * (1 - u) + z[a + 1, b] * u) * (1 - v) + (z[a, b + 1] * (1 - u) + z[a + 1, b + 1] * u) * v
    return f
def weather(obs, grime):
    """Dirt from the shape itself: dark in the hollows and on ledges, streaks under everything that sticks out, splashes at the foot."""
    V, F = [], []
    for o in obs: n = len(V); V += [v.co[:] for v in o.data.vertices]; F += [[n + i for i in p.vertices] for p in o.data.polygons]
    tree = BVHTree.FromPolygons(V, F); g = ground(); r = np.random.default_rng(4); D = [Vector(d) for d in (lambda q: q / np.linalg.norm(q, axis=1)[:, None])(r.normal(0, 1, (30, 3)))]; up = Vector((0, 0, 1))
    for o in obs:
        kind = o.name.split('_')[-1]; a = o.data.color_attributes['Col']
        if kind == 'glass': continue
        c = np.empty(len(o.data.vertices) * 4, np.float32); a.data.foreach_get('color', c); c = c.reshape(-1, 4); ston = kind in ('stone', 'plaster')
        for i, v in enumerate(o.data.vertices):
            p, n = v.co, v.normal; q = p + n * .025; k = 0.
            for d in D:
                e = d if d.dot(n) > 0 else -d; h = tree.ray_cast(q, e, 4.)[3]
                if h is not None: k += (.75 * max(0, 1 - h / 1.4) + .25 * (1 - h / 4)) * 2 * e.dot(n)
            k = min(1, k / len(D) * 1.45); m = noise.noise(p * .35) + .5 * noise.noise(p * 1.1); t = (1 - .62 * k) * (1 + .05 * m)          # corner shade: reaches 1.4 m, a little up to 4 m; moderate, because the real walk shades corners a little itself
            if ston:
                if n.z > .45: t *= 1 - (.24 + .16 * max(-1, min(1, m * 1.6))) * grime
                elif n.z > -.6:
                    h = tree.ray_cast(p + Vector((n.x, n.y, 0)) * .05 + up * .02, up, 5.)[3]
                    if h is not None:
                        w = Vector((p.x * 2.6, p.y * 2.6, p.z * .10)); s = noise.noise(w) + .6 * noise.noise(w * 2.3); t *= 1 - grime * (.12 + .62 * max(0, s + .06)) * math.exp(-h / 1.6) * (.35 + .65 * min(1, h / .15))
                h = p.z - g(p.x, p.y)
                if h < 2.2: t *= 1 - .18 * grime * (1 - max(0, h) / 2.2) * (1 + .8 * m)
            t = max(.20, min(1.1, t)); c[i, :3] *= (t, t * (1 - .005 * (1 - t)), t * (1 - .02 * (1 - t)))
        o.data.color_attributes.remove(a); a = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); m = c[:, :3].max(); a.data.foreach_set('color', np.clip(c, 0, 1).ravel()); o.data.color_attributes.active_color = a
def export(name, obs):
    f = HERE / f'glb/{name}.glb'; f.parent.mkdir(exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; tris = {}
    for o in obs: o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
    bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=82, export_tangents=False); n, mb = sum(tris.values()), f.stat().st_size / 1e6; print('TRIS', name, n, tris, 'MB', round(mb, 2), flush=True); return n, mb
def scale_tints(m):
    """glTF vertex colours stop at 1: glass, wood and iron tints above it are cut there."""
    m.t = [tuple(min(1., x) for x in t) for t in m.t]
def build(name):
    import time; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sheets(); M = materials(name); m = dict(encarnacao=encarnacao, loreto=loreto)[name](); print('shapes', round(time.time() - t0), 's', len(m.f), 'faces', flush=True)
    if name == 'loreto': k = np.array(m.t); st = np.array([a == S for a in m.m]); k = k * (.99, .985, .97); m.t = [tuple(x) for x in k]
    m.m = [S if a == 'dressed' else a for a in m.m]; scale_tints(m); fr = dict(encarnacao=EF, loreto=LF)[name]; d = np.subtract(fr[1], fr[0]); d = d / np.hypot(*d); global AXIS; AXIS = tuple(d); coll = bpy.context.scene.collection; obs = []
    for k, p in m.split(lambda mat, c: mat).items(): o = K.build(p, f'{name}_{k}', coll, M, autouv, lightmap=False); o.data.validate(); obs.append(o)
    print('objects', round(time.time() - t0), 's', flush=True)
    count = lambda o: (o.data.calc_loop_triangles(), len(o.data.loop_triangles))[1]; at = {o.name.split('_')[-1]: o for o in obs}; p = at[P]; cut(at[S], d, .75, 1.1, .8); full = p.data; p.data = full.copy(); n = count(p); wall = (.8, 1.1, 1.2, True)
    cut(p, d, *wall); extra = count(p) - n; p.data = full; ratio = (MOST - extra - sum(count(o) for o in obs) + n) / n; print('carving kept', round(min(1, ratio), 2), 'cells', extra, flush=True)          # thin out the carving first, by what the cells will add
    if ratio < 1: a = p.modifiers.new('d', 'DECIMATE'); a.ratio = ratio; bpy.context.view_layer.objects.active = p; bpy.ops.object.modifier_apply(modifier='d')
    cut(p, d, *wall)
    print('cut', round(time.time() - t0), 's', {o.name: count(o) for o in obs}, flush=True)
    for o in obs: K.unwrap(o)
    print('unwrapped', round(time.time() - t0), 's', flush=True); weather(obs, dict(encarnacao=1.05, loreto=1.)[name]); print('dirt', round(time.time() - t0), 's', flush=True)
    n, mb = export(name, obs); assert n <= 130000, 'too heavy'; print('done', round(time.time() - t0), 's')

# ---------- light versions, for far away ----------
def light(name):
    """The same outline from plain blocks: two materials without pictures, colours in the vertices, doors and windows as dark set-back shapes."""
    bpy.ops.wm.read_factory_settings(use_empty=True); m = Mesh(); WL, DK = 'wall', 'dark'; st, bl = ((.51, .46, .38), (.64, .52, .29)) if name == 'encarnacao' else ((.49, .43, .35), (.38, .55, .62)); RF = (.36, .13, .06); GL, DR = (.03, .035, .04), (.05, .02, .015)
    def bx(k, o0, o1, y0, y1, z0, z1, t=st): box(k, o0, o1, y0, y1, z0, z1, WL, 0, tint=t)
    def op(k, o, x, w, z0, z1, arch=0, t=GL): q = [(x + w / 2, z0), (x + w / 2, z1 - arch)] + ([(x + w * .3, z1 - arch * .25), (x - w * .3, z1 - arch * .25)] if arch else []) + [(x - w / 2, z1 - arch), (x - w / 2, z0)]; pane(k, q if arch else q, [], o + .02, DK, t)
    def tri(p, t): m.add(p, [list(range(len(p)))], WL, tint=t)
    band = lambda z0, z1, d: [(0, z0), (d, z0 + (z1 - z0) * .4), (d, z1), (-.6, z1 + .1)]
    f, s = Mesh(), Mesh()
    if name == 'encarnacao':
        W, C, L = EWID, EC, ELEN; pane(f, [(0, 28.8), (W, 28.8), (W, 53.6), (0, 53.6)], [], 0, WL, st)
        for a, b in ((0, 1.2), (3.5, 4.8), (7.6, 8.7)): [bx(f, -.1, .45, *p, 30, 51.2) for p in ((a, b), (W - b, W - a))]
        for x, w, z0, z1, ar in ((2.44, 1, 43.1, 45, .3), (2.44, 1, 37.9, 39.5, 0), (2.44, 1, 34.1, 35.1, 0), (2.44, 1.2, 46.5, 47.35, .2), (6.245, 1.36, 43.45, 46.6, 0), (6.245, 1.16, 37.85, 40.3, .5), (6.245, 1.8, 30.95, 35.7, .3)): [op(f, 0, y, w, z0, z1, ar, DR if z0 == 30.95 else (.25, .22, .18) if z0 == 37.85 else GL) for y in (x, W - x)]
        # seen 170 m off from Rua Garrett, at the end of the street: stone of one colour read as a blank sheet. Painted shade beside the pilasters and under the cornices, pale surrounds round the openings
        dk, hi = tuple(.45 * c for c in st), tuple(min(.95, 1.18 * c) for c in st); paint = lambda y0, y1, z0, z1, o, t: pane(f, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], [], o, WL, t)
        for a, b in ((0, 1.2), (3.5, 4.8), (7.6, 8.7)):
            for u, v in ((a, b), (W - b, W - a)): paint(v, v + .42, 30, 51.2, .012, dk); paint(u - .14, u, 30, 51.2, .012, dk); paint(u + .25, v - .25, 30.4, 50.8, .46, hi)
        for z0, z1 in ((34.5, 35.3), (41.0, 41.5), (51.3, 52.55)): paint(0, W, z0, z1, .02, dk)
        for x, w, z0, z1 in ((2.44, 1, 43.1, 45), (2.44, 1, 37.9, 39.5), (2.44, 1.2, 46.5, 47.35), (6.245, 1.36, 43.45, 46.6), (6.245, 1.16, 37.85, 40.3), (6.245, 1.8, 30.95, 35.7)):
            for y in (x, W - x): paint(y - w / 2 - .3, y + w / 2 + .3, z0 - .3, z1 + .35, .014, hi); prism(f, [(y - w / 2 - .45, z1 + .4), (y + w / 2 + .45, z1 + .4), (y, z1 + 1.15)], 0, .3, WL, tint=hi); paint(y - w / 2 - .45, y + w / 2 + .45, z1 + .12, z1 + .4, .03, dk)
        op(f, 0, C, 1.77, 43.45, 47.5, .8); bx(f, -.1, .75, C - 2.7, C - 1.35, 30, 37.3); bx(f, -.1, .75, C + 1.35, C + 2.7, 30, 37.3); bx(f, -.1, .75, C - 1.35, C + 1.35, 36.2, 39.6); op(f, 0, C, 2.65, 30.95, 36.2, .5, DR); bx(f, -.1, 1.05, C - 1.9, C + 1.9, 29.5, 30.9)
        for a, b in ((0, 4.9), (W - 4.9, W)): bx(f, -1.2, 0, a, b, 53.5, 56)
        for y in (.6, 4.25, W - 4.25, W - .6): lathe(f, [(.2, 56), (.42, 57.1), (.2, 57.7), (.02, 58.4)], (-.6, y, 0), WL, 6, st)
        a, b = 2.75, W - 2.75; prism(f, [(a, 53.5), (b, 53.5), (C, 58.2)], -.6, 1.3, WL, tint=st); pane(f, [(a + 2.8, 53.75), (b - 2.8, 53.75), (C, 56.6)], [], 1.32, WL, tuple(.62 * c for c in st)); bx(f, -.4, .5, C - .4, C + .4, 58, 60); bx(f, 0, .08, C - .05, C + .05, 60, 62.8, (.05, .05, .05)); bx(f, 0, .08, C - .6, C + .6, 61.8, 61.9, (.05, .05, .05))
        pane(s, [(0, 28.4), (5.15, 28.4), (5.15, 53.6), (0, 53.6)], [], 0, WL, st); pane(s, [(5.15, 23.2), (37.2, 23.2), (37.2, 53.6), (5.15, 53.6)], [], -.3, WL, bl); pane(s, [(37.2, 23.2), (L, 23.2), (L, 44.9), (37.2, 44.9)], [], -.3, WL, bl); pane(s, [(5.15, 32.1), (L, 32.1), (L, 35.4), (5.15, 35.4)], [], -.25, WL, (.24, .22, .23)); pane(s, [(5.15, 23.2), (L, 23.2), (L, 32.1), (5.15, 32.1)], [], -.2, WL, st)
        for x in (10.1, 17.25, 24.5, 31.85): op(s, -.3, x, 3.4, 44.2, 50.7, 1.7, st); op(s, -.27, x, 2.7, 44.5, 50.3, 1.5, tuple(.8 * c for c in bl))
        for y in [39.1 + 2.92 * i for i in range(9)]: op(s, -.3, y, 1.05, 40.5, 42.7); op(s, -.3, y, .95, 37.1, 38.6); op(s, -.2, y, 1, 32.9, 34.9)
        for z, x, w in ((43.1, 2.1, 1), (37.9, 2.1, 1), (34.1, 2.1, 1)): op(s, 0, x, w, z, z + 1.6)
        for a, b in ((0, 1), (3.3, 5.15)): bx(s, -.1, .12, a, b, 30, 51)
        run(s, [(-.3, 36.4), (0, 36.2), (0, 35.5), (-.3, 35.4)][::-1], 5.15, L, WL, tint=st); run(s, [(-.3, 51), (.4, 51.4), (.4, 51.9), (-.3, 52)], 5.15, 37.4, WL, tint=st)
        stand(m, f, *EF); stand(m, s, *EW); skirt(m, plan((EF, [(-6, 0), (0, 0), (.35, 3.6), (.35, W - 3.6), (0, W)]), (EW, [(0, 0), (0, 5.15), (-1, 5.15)])), band(52.5, 53.55, .85), WL, tint=st); skirt(m, plan((EF, [(0, 0), (.4, 3.6), (.4, W - 3.6), (0, W)]), (EW, [(0, 0), (0, 5.15)])), band(35.2, 35.6, .3), WL, tint=st)
        p = lambda u, y, z: (*loc(EW, -y, u), z); r = lambda *q, t=RF: tri([p(*v) for v in q], t)
        r((4.6, -.3, 53.4), (38.4, -.3, 53.4), (38.4, C, 59.4), (4.6, C, 59.4)); r((38.4, W, 53.4), (4.6, W, 53.4), (4.6, C, 59.4), (38.4, C, 59.4)); r((4.6, 0, 50), (4.6, 0, 53.4), (4.6, C, 59.4), (4.6, W, 53.4), (4.6, W, 50), t=st); r((38.4, 0, 53.4), (38.4, 0, 44), (38.4, W, 44), (38.4, W, 53.4), (38.4, C, 59.4), t=bl); r((0, W, 53.6), (4.6, W, 53.6), (4.6, 0, 53.6), (0, 0, 53.6), t=st)
        r((L, W, 23.2), (0, W, 23.2), (0, W, 44.9), (L, W, 44.9), t=bl); r((38.4, W, 44.9), (0, W, 44.9), (0, W, 53.6), (38.4, W, 53.6), t=bl); r((L, 0, 23.2), (L, W, 23.2), (L, W, 44.9), (L, 0, 44.9), t=bl); a, b = 5.4, W - 5.4
        r((38, a, 52.8), (54, a, 52.8), (54, C, 55.7), (38, C, 55.7)); r((54, b, 52.8), (38, b, 52.8), (38, C, 55.7), (54, C, 55.7)); r((38, a, 44), (54, a, 44), (54, a, 52.8), (38, a, 52.8), t=bl); r((54, b, 44), (38, b, 44), (38, b, 52.8), (54, b, 52.8), t=bl); r((54, a, 44), (54, b, 44), (54, b, 52.8), (54, C, 55.7), (54, a, 52.8), t=bl); r((37.2, -.1, 44.9), (L, -.1, 44.9), (L, C, 47.8), (37.2, C, 47.8)); r((L, W, 44.9), (37.2, W, 44.9), (37.2, C, 47.8), (L, C, 47.8)); r((L, 0, 44.9), (L, W, 44.9), (L, C, 47.8), t=bl)
    else:
        W, C, L = LWID, LC, LSIDE; pane(f, [(0, 28.8), (W, 28.8), (W, 50.6), (0, 50.6)], [], -.25, WL, st)
        for a, b in ((0, 1.25), (4.42, 5.62)): [bx(f, -.3, 0, *p, 29, 48.5) for p in ((a, b), (W - b, W - a))]
        for x in (2.9, W - 2.9): op(f, -.25, x, 1.3, 42.5, 46.2, .6); op(f, -.25, x, 1.32, 36.25, 39.3, .6, (.16, .13, .10)); bx(f, -.25, .1, x - 1.2, x + 1.2, 39.9, 40.3); bx(f, -.25, .05, x - .35, x + .35, 36.3, 38.6, (.38, .34, .28)); bx(f, -.25, .1, x - 1.2, x + 1.2, 42.1, 42.45)
        op(f, -.25, C, 1.98, 42.62, 46.85, .95); op(f, -.25, C, 2.2, 32.55, 38.05, 1.1, (.03, .04, .055)); bx(f, -.3, .8, C - 2.7, C + 2.7, 39, 40.15); [bx(f, -.3, .75, C + e * 1.86 - .33, C + e * 1.86 + .33, 30, 39) for e in (-1, 1)]; bx(f, -.3, .1, C - 1.55, C + 1.55, 40.1, 42.1); [lathe(f, [(.28, 40.1), (.3, 40.8), (.1, 41.1), (.05, 42.1)], (.3, C + e * 1.9, 0), WL, 5, st) for e in (-1, 1)]
        bx(f, -.3, 3.15, 5.75, W - 5.75, 29.4, 33.4); [prism(f, kit.ccw([(y, 29.4), (yy, 29.4), (yy, 33.4), (y, 31.4)]), -.3, 3.15, WL, tint=st) for y, yy in ((2.95, 5.75), (W - 2.95, W - 5.75))]
        h = 4.42; bx(f, -1.2, 0, C - h, C + h, 50.5, 56); bx(f, -1.4, .4, C - h - .4, C + h + .4, 56, 56.85); op(f, 0, C, 1.46, 51.35, 54.9, .7, (.12, .10, .08)); lathe(f, [(.5, 52), (.25, 53.5), (.05, 54.1)], (-.1, C, 0), WL, 7, (.60, .57, .52)); prism(f, [(C - 1.3, 56.8), (C + 1.3, 56.8), (C, 58.7)], -.6, .2, WL, tint=st); bx(f, -.2, -.12, C - .05, C + .05, 58.6, 61.1, (.05, .05, .05)); bx(f, -.2, -.12, C - .5, C + .5, 60.2, 60.3, (.05, .05, .05))
        for e in (-1, 1): prism(f, kit.ccw([(C + e * a, z) for a, z in ((h, 50.5), (h + 3.2, 50.5), (h + 3.2, 51.2), (h + 1.7, 51.75), (h + .75, 52.75), (h + .1, 55))]), -1, -.25, WL, tint=st); [lathe(f, [(.2, 56.8), (.36, 57.8), (.1, 58.6)], (-.3, C + e * a, 0), WL, 6, st) for a in (1.55, 3.95)]; lathe(f, [(.3, 50.6), (.62, 51.4), (.2, 52.6), (.1, 53.5)], (-.35, C + e * (C - 1), 0), WL, 6, st)
        pane(s, [(TOW, 28.8), (L, 28.8), (L, 35.5), (TOW, 35.5)], [], -.25, WL, st); pane(s, [(TOW, 35.5), (L, 35.5), (L, 50.6), (TOW, 50.6)], [], -.25, WL, bl); bx(s, -.5, .15, 0, TOW, 28.8, 50.6, (.47, .43, .37)); bx(s, -.3, 0, L - 1.3, L, 29, 48.5); [bx(s, -.3, 0, y - .55, y + .55, 29, 48.5) for y in PW]
        for c in (10.95, 16.05, 21.35, 27.2, 32.5, 37.0): op(s, -.25, c, 2.3, 42.2, 46.8, 1.1, st); op(s, -.22, c, 1.7, 42.38, 46.45, .8, (.30, .33, .33))
        x = 27.2; op(s, -.25, x, 2.1, 32.55, 37.25, 0, (.03, .04, .055)); bx(s, -.3, .3, x - 2.2, x + 2.2, 38.3, 38.95); [bx(s, -.3, .1, x + e * 1.6 - .5, x + e * 1.6 + .5, 32, 38.3) for e in (-1, 1)]; bx(s, -.3, .1, x - 1.15, x + 1.15, 38.9, 40.6); bx(s, -.3, 1.95, 23.2, 30.7, 29.6, 33.35); [prism(s, kit.ccw([(y, 29.4), (yy, 29.4), (yy, 33.35), (y, zz)]), -.3, 1.95, WL, tint=st) for y, yy, zz in ((21.35, 23.2, 32.8), (32.65, 30.7, 32.1))]
        disc(s, .15, 4.1, 45.6, [(.6, .02), (.001, .02)], 10, DK, GL); op(s, .15, 4, .62, 41.35, 42.4); op(s, .15, 3.95, .72, 36.4, 37)
        stand(m, f, *LF); stand(m, s, *LW); pl = plan((LW, [(-7.9, 0), (.1, 0), (.1, TOW), (0, TOW), (0, L)]), (LF, [(0, 0), (0, W), (-6, W)])); skirt(m, pl, band(48.6, 49.7, .75), WL, tint=st); cs = [loc(LW, *q) for q in ((0, .25), (0, TOW - .1), (-TD, TOW - .1), (-TD, .25))]
        for a, b in zip(cs, cs[1:] + cs[:1]): k = Mesh(); w = math.dist(a, b); pane(k, [(0, 50.3), (w, 50.3), (w, 57.4), (0, 57.4)], [], 0, WL, (.62, .60, .56)); op(k, 0, w / 2, 1.25, 51.3, 55.8, .6); stand(m, k, a, b)
        skirt(m, cs, [(0, 57.4), (.5, 57.8), (.5, 58.2), (-.2, 58.55)], WL, (.55, .53, .49), True); tri([(*c, 58.4) for c in cs], (.4, .38, .35)); A, B, E, G = loc(LW, 0, TOW), loc(LW, 0, L), loc(LF, 0, W), (-366.2, -210.3); r0 = tuple((np.array(B) + E) / 2); r1 = tuple((np.array(A) + G) / 2); z = 50.8
        tri([(*A, z), (*B, z), (*r0, 56.4), (*r1, 56.4)], RF); tri([(*E, z), (*G, z), (*r1, 56.4), (*r0, 56.4)], RF); tri([(*B, 50), (*E, 50), (*E, z), (*r0, 56.4), (*B, z)], st); n, n2 = loc(LW, -TD, 0), loc(LW, -TD, TOW)
        for a, b in ((E, G), (G, A), (n2, n), (n, loc(LW, 0, 0))): tri([(*a, 28.8), (*b, 28.8), (*b, z), (*a, z)], (.50, .47, .42))
        tri([(*G, z), (*A, z), (*r1, 56.4)], (.50, .47, .42))
    mt = lambda n, r: mats._material(f'{name}_light_{n}', rough=r, tint=True); M = dict(wall=mt('wall', .85), dark=mt('dark', .3)); obs = [K.build(p, f'{name}_light_{k}', bpy.context.scene.collection, M, autouv, lightmap=True) for k, p in m.split(lambda a, c: a).items()]; n, mb = export(name + '_light', obs); assert n <= 2000 and mb <= .150, 'light version too heavy'

# ---------- test pictures ----------
CAMS = {'e1125': ((-405.92, -224.43, 33.0), (-1.522, .292), 43.6, (853, 1280), 0, 0), 'e956': ((-412.11, -212.6, 32.97), (-1.371, .012), 55.8, (1100, 1257), .422, .13), 'e955': ((-389.5, -235.1, 32.0), (-1.999, .126), 43.4, (978, 1280), .463, 0), 'l1090': ((-393.91, -261.86, 32.43), (1.375, .401), 45.3, (853, 1280), 0, 0), 'l1091': ((-412.16, -252.02, 31.3), (.649, .349), 45.5, (853, 1314), 0, 0), 'l954': ((-430.1, -235.2, 34.36), (.248, .031), 32.9, (1280, 960), .237, .027),
        'eport': ((-396.8, -247.5, 32.0), (-1.98, .22), 30, (1280, 853), 0, 0), 'lport': ((-394.0, -247.5, 32.0), (1.13, .30), 26, (1280, 853), 0, 0), 'both': ((-440., -232., 33.2), (-.30, .13), 30, (1280, 853), 0, 0), 'ewest': ((-431., -262., 30.6), (-.75, .22), 24, (1280, 853), 0, 0), 'lwest': ((-408., -207., 33.2), (-.16, .22), 24, (1280, 853), 0, 0), 'near': ((-401.5, -246.5, 31.7), (-1.55, .30), 24, (1280, 853), 0, 0), 'air': ((-470., -200., 90.), (-.6, -.45), 40, (1280, 853), 0, 0), 'air2': ((-340., -330., 95.), (2.3, -.45), 40, (1280, 853), 0, 0), 'crown': ((-394.5, -243., 36.), (-1.98, .50), 70, (1280, 853), 0, 0), 'top': ((-398., -255., 32.), (1.13, .70), 60, (1280, 853), 0, 0)}
def view(names, suf='', half=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; L = json.loads((ROOT / 'layout.json').read_text())
    for n in ('encarnacao', 'loreto'):
        f = HERE / f'glb/{n}{suf}.glb'; f = f if f.exists() else HERE / f'glb/{n}.glb'
        if f.exists(): bpy.ops.import_scene.gltf(filepath=str(f))
    fl = HERE / 'glb/floor_light.glb'; fl.exists() and bpy.ops.import_scene.gltf(filepath=str(fl)); enc = [o for o in s.collection.all_objects if o.name.startswith('encarnacao')]
    g = ground(); xs, ys = np.arange(-470, -330, 2.), np.arange(-330, -186, 2.); me = bpy.data.meshes.new('g'); me.from_pydata([(x, y, g(x, y) - (3 if fl.exists() else .02)) for y in ys for x in xs], [], [[j * len(xs) + i, j * len(xs) + i + 1, (j + 1) * len(xs) + i + 1, (j + 1) * len(xs) + i] for j in range(len(ys) - 1) for i in range(len(xs) - 1)]); mt = bpy.data.materials.new('g'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.30, .29, .27, 1); me.materials.append(mt); s.collection.objects.link(bpy.data.objects.new('g', me))
    for fr, a, b, z1 in ((EF, -16, -.05, 50), (LF, LWID + .05, LWID + 18, 52)): c = [loc(fr, o, y) for o, y in ((-.2, a), (-.2, b), (-13, b), (-13, a))]; me = bpy.data.meshes.new('h'); me.from_pydata([(*p, z) for z in (25, z1) for p in c], [], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4, 5, 6, 7]]); s.collection.objects.link(bpy.data.objects.new('h', me))
    # light: copied from look.py, which copies tools/render.py
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False; d = Vector(L['sun']['to_sun_xyz']).normalized(); sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .06
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.2; sun.color = (1, .96, .90); sun.angle = math.radians(.53); o = bpy.data.objects.new('sun', sun); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(o)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); s.collection.objects.link(co); s.camera = co; cam.sensor_fit = 'HORIZONTAL'; cam.clip_end = 2000; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.view_settings.view_transform = 'AgX'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90
    try: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(q, 'use', True) for q in p.devices]; s.cycles.device = 'GPU'
    except Exception as e: print('no GPU:', e)
    for n in names:
        eye, (yaw, pit), mm, res, sy, sx = CAMS[n]; [setattr(o, 'hide_render', n == 'l1090') for o in enc]; co.location = eye; f = Vector((math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit))); co.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler(); cam.lens = mm; cam.shift_y = sy; cam.shift_x = sx; s.render.resolution_x, s.render.resolution_y = res; shade = n[0] == 'e' and n != 'ewest' or n in ('crown', 'near'); s.view_settings.exposure = 1. if shade else 0.; s.render.filepath = str(CACHE / f'{n}{suf}.jpg'); bpy.ops.render.render(write_still=True); print('picture', n, flush=True)
if __name__ == '__main__':
    for a in ' '.join(ARG).split(' + '):          # several steps in one job, joined by +
        a = a.split()
        if a[0] == 'view': view(a[1].split(','), '_light' if 'light' in a else '')
        else: (light if 'light' in a else build)(a[1])
