# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Figures of the King José monument as smooth volumes (parts/statues/sdf.py), in the monument's frame (see model.py). South = -y is where horse and king look.
bodies(name, near) -> [(name, material, vertices, faces)]; names: king (horse, rider, snakes: bronze), east (Fame, elephant, fallen man), west (Triumph, horse, fallen man).
Stage: masses. Positions read from the photos with measure/cam.py."""
import importlib.util, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True
_p = pathlib.Path(__file__).resolve().parent.parent / 'statues/sdf.py'; _s = importlib.util.spec_from_file_location('statue_sdf', _p); sdf = importlib.util.module_from_spec(_s); _s.loader.exec_module(sdf)      # by path: parts/monument has another sdf.py
Field, ell, tube, V = sdf.Field, sdf.ell, sdf.tube, sdf.V
X = (1, 0, 0)

def limb(F, *p, k=.08, nrm=None):
    """Limb through (x, y, z, half width) points."""
    p = np.array(p, float); return F.add(tube(p[:, :3], p[:, 3], nrm=nrm), k)

def horse(F, x, body, neck, head, legs, tail, k=.15):
    """body: (y, z, half height, half width) from chest to rump; neck and head: (x, y, z, half depth, half width)."""
    b = np.array(body, float); F.add(tube(np.column_stack([np.full(len(b), x), b[:, :2]]), b[:, 2], b[:, 3], X), k)
    n = np.array(neck, float); F.add(tube(n[:, :3], n[:, 3], n[:, 4], X), k * 1.6); h = np.array(head, float); F.add(tube(h[:, :3], h[:, 3], h[:, 4], X), k * .7)
    for l in legs: limb(F, *l, k=k)
    limb(F, *tail, k=.06)

def king(F):
    F = F or Field((-1.3, -2.75, 4.95), (1.5, 2.9, 12.05), .025)
    horse(F, .22, [(-1.28, 7.74, .40, .34), (-1.0, 7.86, .70, .50), (-.6, 7.97, .97, .55), (0, 7.85, .90, .60), (.6, 7.88, .80, .60), (1.15, 7.98, .74, .60), (1.55, 7.92, .60, .50), (1.75, 7.86, .42, .36)],
          [(.2, -.75, 8.40, .70, .34), (.17, -1.12, 8.90, .60, .29), (.08, -1.42, 9.27, .47, .24), (-.05, -1.72, 9.52, .33, .20)], [(-.10, -1.90, 9.62, .27, .20), (-.16, -2.02, 9.25, .31, .20), (-.22, -2.12, 8.85, .23, .15), (-.27, -2.19, 8.50, .17, .125), (-.28, -2.22, 8.38, .14, .115)],
          [[(.50, -.95, 7.75, .33), (.55, -.85, 7.25, .23), (.53, -.68, 6.50, .125), (.53, -.68, 6.32, .115), (.53, -.70, 5.70, .08), (.53, -.76, 5.45, .10), (.53, -.80, 5.22, .15)], [(-.02, -1.1, 7.65, .33), (-.12, -1.35, 7.15, .22), (-.20, -1.76, 6.80, .13), (-.21, -1.74, 6.66, .115), (-.22, -1.42, 6.22, .08), (-.23, -1.25, 6.12, .10), (-.24, -1.05, 6.12, .13)],
           [(.58, 1.28, 7.95, .45), (.62, 1.10, 7.45, .34), (.62, 1.45, 6.85, .20), (.60, 1.64, 6.52, .135), (.60, 1.30, 6.05, .09), (.60, .98, 5.68, .10), (.60, .82, 5.30, .15)], [(-.12, 1.35, 7.95, .45), (-.18, 1.38, 7.45, .34), (-.27, 1.65, 6.85, .20), (-.32, 1.84, 6.45, .135), (-.35, 1.88, 5.90, .09), (-.36, 1.86, 5.55, .10), (-.36, 1.62, 5.26, .15)]],
          [(.25, 1.98, 8.02, .10), (.25, 2.20, 7.75, .13), (.24, 2.22, 7.1, .19), (.22, 2.26, 6.2, .24), (.20, 2.32, 5.55, .20)])
    F.add(tube([(-.02, -1.78, 9.86), (.12, -1.40, 9.80), (.20, -1.0, 9.50), (.22, -.62, 9.02)], [.05, .07, .07, .05]), .04)      # crest of the plaited mane
    for x in (-.32, .10): limb(F, (x * .7, -1.93, 9.80, .07), (x, -2.02, 9.98, .06), (x * 1.1, -2.05, 10.18, .015), k=.03)      # ears
    # rider
    F.add(tube([(.22, .20, 8.85), (.22, .26, 9.35), (.22, .34, 9.85), (.21, .36, 10.15)], [.42, .34, .44, .30], [.38, .32, .31, .22], (0, 1, 0)), .12); limb(F, (.20, .34, 10.2, .17), (.24, .27, 10.55, .15)); F.add(ell((.25, .20, 10.73), (.18, .23, .27)), .06)
    F.add(ell((.28, .30, 10.96), (.23, .33, .24)), .04); F.add(tube([(.32, .28, 11.12), (.33, .12, 11.42), (.33, .22, 11.62), (.35, .46, 11.62), (.38, .62, 11.28), (.40, .66, 10.92)], [.16, .10, .13, .16, .17, .08], [.10, .14, .20, .20, .16, .08], X), .05)
    limb(F, (.0, .12, 8.85, .28), (-.42, -.28, 8.62, .24), (-.55, -.42, 8.35, .17), (-.62, -.40, 7.80, .15), (-.63, -.38, 7.22, .11), (-.64, -.52, 7.05, .12), (-.66, -.86, 7.0, .08)); limb(F, (.45, .12, 8.85, .28), (.82, -.28, 8.62, .24), (.90, -.42, 8.35, .17), (.88, -.36, 7.80, .15), (.88, -.32, 7.22, .11), (.88, -.46, 7.07, .12), (.88, -.82, 7.02, .08))
    limb(F, (-.14, .38, 10.02, .18), (-.38, .52, 9.55, .15), (-.52, .50, 9.18, .14), (-.68, .20, 8.92, .12), (-.86, -.02, 8.78, .10), k=.06); limb(F, (.60, .38, 10.02, .18), (.90, .42, 9.60, .16), (1.0, .28, 9.28, .14), (.85, -.05, 9.18, .12), (.70, -.30, 9.12, .10), k=.06)
    limb(F, (-.93, .16, 8.25, .04), (-.96, -.55, 9.50, .035), k=.02); F.add(ell((-.97, -.60, 9.60), (.09, .09, .11)), .02); limb(F, (.98, -.32, 9.22, .05), (1.02, .40, 8.20, .045), (1.05, 1.13, 7.18, .035), k=.02)      # mace, sword
    # cloak: from the shoulders over the back, then in folds over the horse's rump
    F.add(tube([(.22, .50, 10.16), (.24, .72, 9.75), (.26, .88, 9.25), (.27, 1.02, 8.92)], [.50, .58, .62, .68], [.18, .20, .20, .18], (0, 1, .35)), .10); F.add(tube([(.75, .35, 10.0), (1.02, .55, 9.5), (.98, .80, 9.0)], [.22, .30, .30], [.10, .12, .12], (1, .3, 0)), .08)
    F.add(tube([(.35, 1.05, 8.90), (.75, 1.30, 8.72), (.93, 1.42, 8.25), (.92, 1.40, 7.62)], [.40, .45, .42, .30], [.13, .14, .13, .08], (.6, .1, .8)), .08); F.add(tube([(.15, .95, 8.92), (-.28, 1.0, 8.62), (-.45, 1.05, 8.2), (-.46, 1.05, 7.72)], [.42, .50, .48, .42], [.13, .13, .12, .07], (-.6, .1, .8)), .08)
    F.add(tube([(-.30, .45, 10.02), (.20, .10, 10.12), (.62, .30, 10.02)], [.16, .12, .18], [.10, .09, .10], (0, .5, 1)), .06)      # its gathered edge round the neck
    # snakes and stems on the rock
    for s in ([(-.35, -.9, 5.32, .06), (-.30, -.5, 5.25, .08), (-.1, -.1, 5.30, .09), (.15, .35, 5.24, .08), (-.2, .7, 5.42, .05)], [(.62, -1.05, 5.85, .05), (.60, -.85, 5.62, .06), (.45, -.55, 5.30, .09), (.62, -.15, 5.26, .09), (.70, .15, 5.42, .05)], [(1.0, -.9, 5.18, .06), (1.18, -.8, 5.48, .06), (1.35, -.85, 5.52, .06)], [(-.75, -1.4, 5.10, .06), (-1.0, -1.5, 5.18, .06), (-1.2, -1.55, 5.16, .05)], [(-.2, 1.9, 5.15, .06), (.1, 2.35, 5.02, .06), (.15, 2.68, 5.10, .05)]): limb(F, *s, k=.03)
    return F

def person(F, head, neck, chest, hip, arms, legs, size=1., k=.07):
    """Body from joint positions; size 1 = head 0.3 m high (statues here are about 1.35 times life)."""
    s = size; h, n, c, p = map(lambda v: np.array(v, float), (head, neck, chest, hip)); F.add(tube([p, (p + c) / 2, c, n + (c - n) * .25], [.25 * s, .21 * s, .27 * s, .14 * s], [.20 * s, .17 * s, .19 * s, .12 * s], np.cross(c - p, (arms[0][0][0] - arms[1][0][0], arms[0][0][1] - arms[1][0][1], arms[0][0][2] - arms[1][0][2]))), k)
    limb(F, (*(n - (n - c) * .2), .10 * s), (*h, .09 * s)); F.add(ell(h, (.15 * s, .165 * s, .20 * s)), .04)
    for a in arms: limb(F, *[(*q, w * s) for q, w in zip(a, (.11, .085, .055, .06))], k=k)
    for l in legs: limb(F, *[(*q, w * s) for q, w in zip(l, (.18, .125, .10, .06, .05))], k=k)

def chisel(F, edge, height, bottom, seed, cell=.22, rough=.05):
    """Hewn rock: edge(x, y) = distance to its outline (negative inside), height(x, y) = mean top; both broken into flat facets as a pointed chisel leaves them."""
    r = np.random.default_rng(seed); lo, hi = F.lo, F.lo + F.h * (F.n - 1); n = int((hi[0] - lo[0]) * (hi[1] - lo[1]) / cell ** 2); p = np.column_stack([r.uniform(lo[0], hi[0], n), r.uniform(lo[1], hi[1], n)])
    X, Y = np.meshgrid(F.ax[0], F.ax[1], indexing='ij'); near = np.full(X.shape, 9e9); top = np.zeros(X.shape); side = np.zeros(X.shape)
    for (px, py), h, (sx, sy), o in zip(p, r.uniform(-1, 1, n) * rough, r.normal(0, .22, (n, 2)), r.uniform(-1, .3, n) * rough * .7):
        d = (X - px) ** 2 + (Y - py) ** 2; k = d < near; near[k] = d[k]; top[k] = (h + sx * (X - px) + sy * (Y - py))[k]; side[k] = o
    q = 2 * max(1, round(.010 / F.h)) + 1; soft = lambda m: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, np.pad(m, q, 'edge'), np.ones(q) / q, 'same'), np.ones(q) / q, 'same')[q:-q, q:-q]; top, side = soft(soft(top)), soft(soft(side))      # worn seams
    e = edge(X, Y); Z = F.ax[2][None, None]; t = height(X, Y) + top; w = r.normal(size=(20, 3)); w *= (np.geomspace(5, 45, 20) / np.linalg.norm(w, axis=1))[:, None]; g = [np.float32(q) for q in F.ax]; lay = np.zeros(F.n, np.float32)      # many waves in all directions: broken stone, no pattern
    for k in w: A3 = [np.exp(1j * k[q] * g[q]).astype(np.complex64) for q in range(3)]; lay += np.float32(.17 / np.linalg.norm(k)) * np.einsum('i,j,k->ijk', A3[0] * np.complex64(np.exp(1j * r.uniform(0, 6.3))), A3[1], A3[2]).real
    fine = np.zeros(F.n, np.float32); w = r.normal(size=(12, 3)); w *= (np.geomspace(14, 90, 12) / np.linalg.norm(w, axis=1))[:, None] * (.8, .8, 1.5)
    for k in w: A3 = [np.exp(1j * k[q] * g[q]).astype(np.complex64) for q in range(3)]; fine += np.float32(.16 / np.linalg.norm(k)) * np.einsum('i,j,k->ijk', A3[0] * np.complex64(np.exp(1j * r.uniform(0, 6.3))), A3[1], A3[2]).real
    lay += np.abs(fine) * np.clip(.9 + 14 * lay, .15, 1.6) - .010      # broken edges: sharp ridges between small hollows
    d = np.maximum((e - side)[:, :, None] * .8 + lay, np.maximum((Z - t[:, :, None]) * .9 + lay * .5, bottom - Z)).astype(np.float32); h = np.maximum(.04 - np.abs(F.d - d), 0) / .04; F.d = np.minimum(F.d, d) - h * h * .01; return F

def crown(F):
    """Rough stone the horse stands on, over the pedestal's smooth collar."""
    F = F or Field((-1.65, -2.85, 4.35), (1.65, 2.75, 5.45), .025); e = lambda x, y: np.maximum(np.hypot(x, np.maximum(np.abs(y) - 1.21, 0)) - 1.41, np.abs(x) - 1.41) + .02 + .075 * np.sin(2.3 * x + 1.9 * y + .6) * np.cos(1.7 * y - 2.1 * x)      # spills over the smooth collar in places
    return chisel(F, e, lambda x, y: 4.86 + .36 * (1 - np.exp(e(x, y) / .35)), 4.42, 8)

def rock(F, sx):
    e = lambda x, y: np.maximum(np.maximum(np.abs(y) - 1.76, 1.5 - sx * x), sx * x - 3.80 - (sx > 0) * .22 * np.exp(-(y + 1.1) ** 2 / .3)); return chisel(F, e, lambda x, y: -1.62 + .05 * np.sin(3 * x + 2 * y) + (sx > 0) * .11 * np.exp(-((x - 3.9) ** 2 / .12 + (y + 1.15) ** 2 / .12)), -1.93, 5, .40, .038)

def east(F):
    F = F or Field((1.40, -2.25, -1.96), (4.25, 2.05, 2.55), .025); rock(F, 1)
    # elephant: rump near the pedestal, head turned out over the edge
    b = np.array([(3.02, -.45, .10, .68, .52), (2.92, 0, .05, .76, .62), (2.80, .6, .03, .76, .68), (2.70, 1.15, .02, .74, .66), (2.65, 1.55, -.15, .58, .52)]); F.add(tube(b[:, :3], b[:, 3], b[:, 4], X), .2)
    F.add(ell((3.18, -.72, .50), (.40, .52, .50)), .2); F.add(ell((3.22, -.92, .28), (.34, .36, .42)), .12); limb(F, (3.24, -1.02, .10, .26), (3.28, -1.32, -.10, .19), (3.33, -1.60, -.08, .14), (3.38, -1.90, -.02, .11), k=.1)
    for x, t in ((3.52, .13), (2.84, -.13)): F.add(tube([(x, -.50, .74), (x + t, -.24, .46), (x + t * .8, -.30, .12)], [.20, .36, .14], [.05, .05, .04], (1, .25 * np.sign(t), .1)), .05)
    for x, y in ((3.28, -.18), (2.72, -.05), (3.05, 1.35), (2.35, 1.42)): limb(F, (x, y, -.35, .36), (x, y, -1.0, .27), (x, y - .02, -1.62, .29), k=.15)
    limb(F, (2.62, 2.0, .15, .07), (2.55, 2.06, -.5, .05), (2.42, 1.95, -1.2, .04), k=.04)
    # Fame with her trumpet
    person(F, (2.52, -1.38, 1.18), (2.50, -1.30, .92), (2.52, -1.25, .55), (2.50, -1.28, -.12), [[(2.80, -1.22, .76), (3.22, -1.45, .72), (3.02, -1.72, 1.12), (2.98, -1.78, 1.18)], [(2.24, -1.24, .72), (2.02, -1.35, .30), (2.15, -1.55, -.08), (2.22, -1.58, -.15)]], [[(2.62, -1.30, -.25), (2.64, -1.42, -.85), (2.62, -1.32, -1.45), (2.62, -1.38, -1.62), (2.62, -1.55, -1.66)], [(2.38, -1.32, -.25), (2.34, -1.50, -.88), (2.22, -1.42, -1.5), (2.20, -1.48, -1.62), (2.18, -1.66, -1.66)]], 1.08)
    F.add(tube([(2.50, -1.24, .1), (2.52, -1.22, -.6), (2.56, -1.12, -1.1), (2.56, -1.10, -1.6)], [.30, .38, .46, .52], [.24, .25, .26, .28], (0, 1, 0)), .10); limb(F, (2.62, -1.55, 1.14, .02), (3.10, -1.85, 1.24, .05), k=.02)
    F.add(tube([(2.72, -1.0, .75), (2.95, -.82, 1.20), (3.08, -.68, 1.75), (3.16, -.55, 2.28)], [.18, .30, .30, .10], [.09, .09, .07, .04], (1, 0, -.2)), .06); F.add(tube([(2.25, -1.02, .75), (1.98, -.98, .55), (1.95, -1.05, 0), (2.02, -1.15, -.55)], [.16, .28, .27, .08], [.08, .09, .07, .04], (.5, -1, 0)), .06)
    # fallen man, shields, flags
    person(F, (3.78, -1.40, -.52), (3.68, -1.28, -.70), (3.50, -1.05, -.92), (3.42, -.58, -1.12), [[(3.72, -1.02, -.80), (3.78, -.78, -1.08), (3.76, -.98, -1.42), (3.76, -1.06, -1.46)], [(3.42, -1.42, -.90), (3.46, -1.58, -1.20), (3.50, -1.56, -1.48), (3.52, -1.62, -1.52)]], [[(3.48, -.45, -1.02), (3.62, -.28, -.74), (3.58, .22, -.76), (3.60, .52, -.66), (3.60, .62, -.55)], [(3.52, -.50, -1.20), (3.72, -.12, -1.04), (3.70, .30, -1.36), (3.70, .50, -1.46), (3.72, .68, -1.48)]], 1.08)
    n = V(1, .08, .35); n /= np.linalg.norm(n); e = np.cross(n, (0, 0, 1)); e /= np.linalg.norm(e); R = np.stack([n, e, np.cross(n, e)], 1); F.add(ell((3.42, 1.13, -1.16), (.12, .45, .45), R), .03); F.add(ell((3.36, .60, -1.28), (.14, .32, .30), R), .04)
    for x, y, t in ((1.95, 1.30, .02), (2.10, 1.62, .08)): F.add(tube([(x + t, y, 1.02), (x, y, .55), (x - .02, y, -.5), (x - .05, y + .05, -1.6)], [.04, .17, .22, .16], [.04, .10, .14, .12], (1, 0, 0)), .05)
    return F

def west(F):
    F = F or Field((-4.05, -2.15, -1.96), (-1.40, 2.05, 2.25), .025); rock(F, -1)
    # rearing horse
    b = np.array([(-3.08, -.72, .42, .36, .30), (-3.05, -.42, .30, .50, .38), (-3.0, 0, .02, .52, .42), (-2.97, .45, -.18, .48, .42), (-2.95, .80, -.30, .46, .40), (-2.95, 1.05, -.36, .30, .28)]); F.add(tube(b[:, :3], b[:, 3], b[:, 4], X), .12)
    F.add(tube([(-3.05, -.38, .72), (-3.10, -.50, 1.10), (-3.14, -.68, 1.45), (-3.17, -.82, 1.62)], [.44, .33, .25, .18], [.22, .17, .14, .12], X), .15); F.add(tube([(-3.18, -.86, 1.66), (-3.20, -1.0, 1.40), (-3.20, -1.14, 1.12), (-3.20, -1.20, 1.0)], [.16, .18, .11, .09], [.12, .12, .085, .08], X), .07)
    for x in (-3.30, -3.08): limb(F, (x, -.84, 1.76, .04), (x, -.88, 1.92, .012), k=.03)
    F.add(tube([(-3.14, -.68, 1.75), (-3.10, -.30, 1.55), (-3.06, -.12, 1.15), (-3.0, .02, .85)], [.06, .12, .12, .06], [.05, .07, .07, .05], X), .04)
    limb(F, (-3.22, -.55, .15, .24), (-3.34, -.98, .10, .13), (-3.42, -1.28, .12, .09), (-3.44, -1.25, -.20, .06), (-3.44, -1.12, -.42, .085), k=.1); limb(F, (-2.90, -.55, .15, .24), (-2.88, -.90, .12, .13), (-2.88, -1.15, .18, .09), (-2.88, -1.20, -.12, .06), (-2.88, -1.08, -.36, .085), k=.1)
    for x, d in ((-3.20, 0), (-2.72, .12)): limb(F, (x, .75 + d, -.40, .33), (x, .62 + d, -.72, .22), (x, .95 + d, -1.0, .10), (x, .86 + d, -1.35, .065), (x, .72 + d, -1.52, .09), k=.1)
    limb(F, (-2.95, 1.12, -.18, .08), (-2.90, 1.30, -.55, .13), (-2.85, 1.45, -1.1, .15), (-2.80, 1.50, -1.62, .10), k=.05); F.add(tube([(-3.0, .1, .60), (-3.42, .06, .15), (-3.40, .02, -.25)], [.20, .24, .10], [.05, .05, .04], (.6, 0, .8)), .03)
    # Triumph
    person(F, (-2.60, -1.62, 1.12), (-2.52, -1.52, .88), (-2.48, -1.48, .52), (-2.50, -1.45, -.15), [[(-2.76, -1.46, .72), (-3.05, -1.45, .40), (-3.42, -1.42, .38), (-3.52, -1.42, .40)], [(-2.22, -1.46, .72), (-2.08, -1.50, .28), (-2.25, -1.62, -.05), (-2.32, -1.66, -.12)]], [[(-2.50, -1.52, -.25), (-2.50, -1.70, -.85), (-2.46, -1.60, -1.42), (-2.46, -1.64, -1.60), (-2.46, -1.80, -1.64)], [(-2.36, -1.42, -.25), (-2.32, -1.36, -.90), (-2.28, -1.25, -1.45), (-2.28, -1.28, -1.6), (-2.28, -1.42, -1.64)]], 1.08)
    F.add(tube([(-2.46, -1.40, .1), (-2.44, -1.34, -.5), (-2.38, -1.24, -1.0), (-2.36, -1.20, -1.55)], [.28, .36, .42, .44], [.22, .22, .22, .22], (0, 1, 0)), .10); F.add(tube([(-2.38, -1.28, .80), (-2.15, -1.18, 1.15), (-1.95, -1.22, 1.55), (-1.80, -1.28, 1.88)], [.18, .28, .24, .09], [.09, .10, .07, .04], (.4, -1, .1)), .06)
    F.add(tube([(-2.02, -1.55, .95), (-2.02, -1.60, .55), (-2.18, -1.66, 0)], [.05, .13, .06], [.03, .05, .03], (0, 1, 0)), .03)
    # fallen man, cannon, flags
    person(F, (-3.72, -1.30, -.88), (-3.58, -1.12, -.86), (-3.38, -.80, -.92), (-3.32, -.25, -1.12), [[(-3.55, -.88, -.74), (-3.55, -.50, -.50), (-3.52, -.18, -.38), (-3.52, -.10, -.36)], [(-3.36, -1.08, -.95), (-3.50, -1.25, -1.25), (-3.68, -1.22, -1.48), (-3.74, -1.26, -1.5)]], [[(-3.42, -.12, -1.12), (-3.56, .25, -1.12), (-3.50, .75, -1.40), (-3.50, .98, -1.52), (-3.55, 1.06, -1.5)], [(-3.45, -.18, -1.25), (-3.68, -.05, -1.30), (-3.62, .15, -1.50), (-3.6, .4, -1.52), (-3.6, .5, -1.52)]], 1.08)
    F.add(tube([(-3.05, 1.18, -1.42), (-3.40, 1.36, -1.40), (-3.60, 1.46, -1.40)], [.17, .21, .24]), .03); F.add(ell((-3.78, 1.55, -1.40), (.16, .12, .12)), .03, sub=True)
    for x, y, t in ((-1.95, 1.45, -.02), (-2.35, 1.35, -.02)): F.add(tube([(x + t, y, .32), (x, y, 0), (x - .02, y, -.8), (x - .05, y + .05, -1.6)], [.04, .17, .24, .20], [.04, .10, .14, .12], (1, 0, 0)), .05)
    return F

def front(u, v, h=0.):
    """Point on the pedestal's round south end: u to the right for someone looking at it (east), v height, h out of the wall."""
    a = u / 1.41; return np.array([(1.41 + h) * np.sin(a), -1.21 - (1.41 + h) * np.cos(a), v])
def out(u): a = u / 1.41; return np.array([np.sin(a), -np.cos(a), 0.])
def band(F, pts, w, t, k=.012, tip=None):
    """Strap or leaf on the wall: (u, v, h) points, half width w, half thickness t."""
    F.add(tube([front(*p) for p in pts], w, t, [out(p[0]) for p in pts]), k)
def sprig(F, root, tip, w, bow=.04, k=.008):
    """One leaf: pointed at both ends, bowed out of the wall."""
    r, t = np.array(root, float), np.array(tip, float); q = [r + (t - r) * s + (0, 0, bow * np.sin(np.pi * s)) for s in (0, .3, .65, 1)]; band(F, q, [w * .35, w, w * .8, .004], [.012, .014, .012, .004], k)

def castle(F, u, v, h, s=1.):
    """Small castle of the arms: wall with a gate, three towers with battlements."""
    P = lambda x, y, z=0.: front(u + x * s, v + y * s, h + z * s); T = lambda x0, x1, y, w, z=0.: F.add(tube([P(x0, y, z), P(x1, y, z)], w * s, .030 * s, out(u)), .004)
    F.add(tube([P(0, -.075), P(0, .015)], .052 * s, .030 * s, out(u)), .004); F.add(tube([P(0, .0, .008), P(0, .070, .008)], .021 * s, .030 * s, out(u)), .004); T(-.030, .030, .080, .012, .008); T(-.060, .060, .020, .010)
    for d in (-1, 1): F.add(tube([P(d * .040, .01), P(d * .040, .045)], .016 * s, .028 * s, out(u)), .004); T(d * .040 - .018, d * .040 + .018, .052, .009)
    F.add(tube([P(0, -.085, .034), P(0, -.045, .034)], .016 * s, .022 * s, out(u)), .004, sub=True)
def coil(cu, cv, r0, r1, turns, a0, h0, h1, s=1, n=16):
    """Spiral on the wall from the outside in; s = -1 mirrors it."""
    t = np.linspace(0, 1, n); a = a0 + turns * 2 * np.pi * t; r = r0 + (r1 - r0) * t ** .8; return [(s * (cu + q * np.cos(w)), cv + q * np.sin(w), h) for q, w, h in zip(r, a, h0 + (h1 - h0) * t)]
def rose(F, u, v, h, r, seed=0):
    """Open flower with cupped petals."""
    g = np.random.default_rng(seed)
    for a in np.arange(5) * 2 * np.pi / 5 + g.random(): sprig(F, (u + .2 * r * np.cos(a), v + .2 * r * np.sin(a), h), (u + r * np.cos(a), v + r * np.sin(a), h + r * .45), r * .42, r * -.12, .01)
    F.add(ell(front(u, v, h + r * .28), r * .30), .01)
def arms(F=None, h=.009):
    """Royal arms of the south front, measured in photo 21: crown on a scrolled bracket, shield with castles, great scrolls, laurel, palms, the cross on its drapery, and the oval frame of the medallion."""
    F = F or Field((-1.22, -3.72, -.32), (1.22, -2.05, 4.30), h); c = np.array([0, -3.04, .07]); P = lambda r, a, z: c + (r * np.sin(a), -r * np.cos(a), z); S = lambda q, n=5: sdf.spline(np.array(q, float), n); r = np.random.default_rng(3)
    # crown
    ring = np.linspace(0, 2 * np.pi, 25); R = lambda q, z, w, t: F.add(tube([P(q, a, z - .02 * np.cos(a)) for a in ring], w, t, [P(1, a, 0) - c for a in ring]), .008)
    R(.30, 3.50, .050, .028); R(.335, 3.565, .018, .020); R(.315, 3.455, .016, .018); F.add(ell(c + (0, 0, 3.50), (.30, .30, .05)), .03)
    for a in np.arange(28) * np.pi / 14: F.add(ell(P(.332, a, 3.50 - .02 * np.cos(a)), .017), .006)
    for i in range(8):
        a = i * np.pi / 4; arch = [P(.33, a, 3.58), P(.42, a, 3.70), P(.405, a, 3.84), P(.27, a, 3.94), P(.05, a, 3.95)]; F.add(tube(arch, .040, .020, P(1, a, 0) - c), .008); q = S(arch, 4)
        for j in range(1, len(q) - 1): F.add(ell(q[j] + unit_(q[j] - (c + (0, 0, 3.72))) * .022, .021), .005)
        for d in (-1, 1): F.add(tube([p + np.array([np.cos(a), np.sin(a), 0]) * d * .036 for p in arch], .010), .004)
        for d, w, z in ((0, .036, .15), (-.045, .022, .10), (.045, .022, .10)): b = a + np.pi / 8 + d * 2.4; F.add(tube([P(.33, b, 3.56), P(.375, b, 3.56 + z * .6), P(.40, b, 3.56 + z)], [w * .7, w, .012], .016, P(1, b, 0) - c), .008)      # leaves standing on the ring
    F.add(ell(c + (0, 0, 3.70), (.25, .25, .19)), .02); F.add(tube([c + (0, 0, 3.94), c + (0, 0, 3.99)], [.075, .055]), .01); F.add(ell(c + (0, 0, 4.045), .070), .008); F.add(tube([c + (0, 0, 4.10), c + (0, 0, 4.15)], .014), .006)
    # bracket under the crown: two scrolls, a mask of leaves between them, a lace of small lobes below
    F.add(tube([front(0, 3.56, .16), front(0, 3.36, .12), front(0, 3.14, .10), front(0, 2.95, .08)], [.17, .24, .26, .30], [.20, .10, .08, .07], (0, -1, 0)), .04)
    for s in (-1, 1):
        band(F, S([(s * .15, 3.56, .30), (s * .27, 3.50, .30), (s * .285, 3.36, .25), (s * .28, 3.24, .22), (s * .33, 3.16, .20), (s * .40, 3.13, .19)], 4), .020, .055, .008); band(F, coil(.200, 3.40, .082, .018, 1.25, 2.6, .24, .32, s), .018, .040, .006); F.add(ell(front(s * .20, 3.40, .30), .014), .010); sprig(F, (s * .13, 3.44, .27), (s * .04, 3.36, .30), .035, .03); sprig(F, (s * .15, 3.36, .25), (s * .06, 3.24, .27), .035, .03)
        for i in range(5): f = i / 4; q = (s * (.02 + .24 * f), 3.10 + .10 * f * f, .20); F.add(ell(front(*q), (.034, .026, .034)), .010)
        rose(F, s * .19, 3.10, .19, .055, 4 + s); sprig(F, (s * .16, 3.04, .16), (s * .10, 2.95, .20), .03, .03); sprig(F, (s * .22, 3.05, .16), (s * .24, 2.95, .19), .03, .03)
    for i in range(-2, 3): F.add(tube([front(.012 * i, 3.26, .23), front(.050 * i, 3.38, .26 - .01 * abs(i)), front(.066 * i, 3.47 - .014 * i * i, .33)], [.012, .024, .020]), .012)
    F.add(ell(front(0, 3.27, .24), (.045, .035, .045)), .015)
    # shield: hollow field between raised edges, three castles down each side and one on top; in its middle an egg-shaped shield
    F.add(tube([front(0, 3.02, .07), front(0, 2.82, .12), front(0, 2.56, .15), front(0, 2.24, .14), front(0, 1.96, .10)], [.42, .50, .44, .30, .23], [.07, .11, .12, .11, .08], (0, -1, 0)), .03)
    F.add(tube([front(0, 2.96, .02), front(0, 2.78, .05), front(0, 2.50, .07), front(0, 2.20, .07), front(0, 1.95, .05)], [.46, .66, .56, .36, .24], [.07, .09, .10, .09, .07], (0, -1, 0)), .03)      # solid ground between the scrolls and the shield
    for s in (-1, 1):
        F.add(tube([front(s * .305, 3.01, -.05), front(s * .305, 3.01, .4)], .062), .02, sub=True)
        band(F, S([(s * .40, 2.94, .16), (s * .455, 2.82, .19), (s * .40, 2.58, .23), (s * .27, 2.26, .24), (s * .215, 2.06, .20), (s * .20, 1.92, .17)], 4), .017, .045, .006)
    for u, v, z in ((0, 2.985, .24), (-.335, 2.76, .235), (.335, 2.76, .235), (-.262, 2.44, .25), (.262, 2.44, .25), (-.150, 2.10, .24), (.150, 2.10, .24)): castle(F, u, v, z, .98)
    F.add(tube([front(0, 2.84, .19), front(0, 2.68, .24), front(0, 2.48, .25), front(0, 2.24, .20)], [.18, .205, .165, .08], [.09, .13, .12, .07], (0, -1, 0)), .015)
    rim = [(0, 2.905), (.10, 2.87), (.17, 2.80), (.24, 2.785), (.222, 2.66), (.185, 2.47), (.115, 2.27), (.05, 2.19), (0, 2.16)]; rim = rim + [(-u, v) for u, v in rim[-2:0:-1]] + rim[:1]; band(F, [(u, v, .27 if 2.2 < v < 2.85 else .25) for u, v in rim], .015, .035, .006)
    for du, dv in ((0, .20), (0, 0), (0, -.19), (-.105, .02), (.105, .02)):      # five small shields with five coins each
        q = (du, 2.555 + dv); d = .365 - .9 * du * du - .55 * (dv + .03) ** 2; F.add(tube([front(q[0], q[1] + .045, d), front(q[0], q[1], d + .004), front(q[0], q[1] - .055, d - .006)], [.050, .050, .012], .026, out(du)), .004); [F.add(ell(front(q[0] + a * .021, q[1] + b * .025 + .003, d + .028), .0115), .003) for a, b in ((0, 0), (-1, 1), (1, 1), (-1, -1), (1, -1))]
    for s in (-1, 1):
        # great scroll: a broad hollow strap that rolls up at the top and runs down to the knot
        line = coil(.525, 3.03, .165, .030, 1.30, np.pi, .22, .30, 1, 18)[::-1]; line = S([(s * u, v, z) for u, v, z in line[:-1]] + [(s * .695, 2.95, .22), (s * .680, 2.74, .24), (s * .595, 2.50, .26), (s * .465, 2.31, .27), (s * .345, 2.13, .26), (s * .280, 1.96, .24), (s * .285, 1.84, .22)], 2); n = len(line)
        w = np.interp(np.linspace(0, 1, n), [0, .25, .5, .75, 1], [.022, .034, .046, .044, .030]); F.add(tube([front(*p) for p in line], w, .080, [out(p[0]) for p in line], 1), .008)
        d = np.gradient(line[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; nn = np.column_stack([-d[:, 1], d[:, 0]])
        for e in (-1, 1): F.add(tube([front(p[0] + e * m[0] * k * .92, p[1] + e * m[1] * k * .92, p[2] + .075) for p, m, k in zip(line, nn, w)], .013, None, None, 1), .006)      # raised edges
        for i in range(9): f = i / 8; F.add(ell(front(s * (.62 - .30 * f), 2.86 - .50 * f, .22), (.030, .022, .030)), .012)      # ruffle along its inner side
        sprig(F, (s * .40, 2.18, .32), (s * .56, 2.36, .36), .050, .05); sprig(F, (s * .42, 2.24, .30), (s * .47, 2.40, .34), .038, .05); F.add(ell(front(s * .45, 2.29, .33), (.05, .035, .04)), .015)
        # laurel: fat leaves in bunches with buds, thick at the top
        stem = S([(s * .66, 2.42, .08), (s * .77, 2.60, .11), (s * .815, 2.84, .13), (s * .81, 3.06, .15), (s * .76, 3.26, .17), (s * .60, 3.38, .19), (s * .40, 3.45, .20)], 6); band(F, stem[::3], .018, .018)
        for i in range(2, len(stem) - 1, 2):
            d = stem[min(i + 1, len(stem) - 1)] - stem[i - 1]; d /= np.linalg.norm(d); m = np.array([-d[1], d[0], 0]); big = .75 + .45 * i / len(stem)
            for k in (-1.1, -.45, .3, 1.) if i % 4 else (-.8, 0, .8): e = d * r.uniform(.4, .9) + m * k; e /= np.linalg.norm(e[:2]); sprig(F, stem[i] + (0, 0, .02), stem[i] + e * r.uniform(.14, .19) * big + (0, 0, r.uniform(.02, .16)), .050 * big, r.uniform(.03, .07), .006)
            if i % 4 == 0: F.add(ell(front(*(stem[i] + m * r.uniform(-.06, .06) + (0, 0, .13))), (.030, .030, .034)), .006)
        # palms: long leaves that rise beside the scroll, arch far out and curl down at the tip, each hollowed along its lower side
        for w, h0, *q in ((.050, .13, (.40, 2.14), (.53, 2.40), (.74, 2.575), (.96, 2.61), (1.09, 2.56), (1.155, 2.47)), (.046, .15, (.37, 2.08), (.50, 2.30), (.67, 2.445), (.82, 2.465), (.915, 2.41), (.965, 2.33)), (.042, .17, (.35, 2.03), (.46, 2.19), (.60, 2.30), (.73, 2.315), (.82, 2.27), (.87, 2.20)), (.036, .18, (.33, 1.98), (.42, 2.10), (.54, 2.17), (.65, 2.17), (.725, 2.13), (.77, 2.075)), (.034, .11, (.44, 2.24), (.58, 2.50), (.72, 2.66), (.86, 2.72), (.95, 2.69), (1.0, 2.63))):
            q = S([(s * (u + .07 * (u - .33)), v, z) for (u, v), z in zip(q, h0 + np.array([-.02, .01, .03, .035, .02, -.02]))], 4); f = np.linspace(0, 1, len(q)); k = np.interp(f, [0, .3, .55, .78, .92, 1], [.5, .8, 1.25, 1.45, .95, .15]) * w; t = np.gradient(q[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; m = np.column_stack([t[:, 1], -t[:, 0], 0 * f]) * s      # m points to the lower side
            F.add(tube([front(*p) for p in q], k, k * .55, [out(p[0]) + (0, 0, .2) for p in q], 1), .005); F.add(tube([front(*(p - a * l * .35 + (0, 0, l * .35))) for p, a, l in zip(q, m, k)][1:], (k * .30)[1:], None, None, 1), .006); F.add(tube([front(*(p + a * l * .45 + (0, 0, l * .55))) for p, a, l in zip(q, m, k)][5:-1], (k * .40)[5:-1], None, None, 1), .005, sub=True)
        # below the shield: small scrolls, two loops, drapery that ends in tassels
        band(F, coil(.385, 1.83, .075, .015, 1.2, -.4, .16, .22, s), .020, .045, .006); rose(F, s * .515, 1.78, .12, .085, 8 + s); [sprig(F, (s * .44, 1.86, .12), (s * u, v, .15), .032, .04) for u, v in ((.50, 1.95), (.58, 1.90), (.60, 1.80))]
        loop = [(s * (.235 + .125 * np.cos(a)), 1.715 + .068 * np.sin(a), .22 + .03 * np.cos(a)) for a in np.linspace(-.6, 2 * np.pi - .9, 15)]; F.add(tube([front(*p) for p in loop], .020, .085, [out(p[0]) for p in loop]), .008); F.add(tube([front(s * .13, 1.72, .19), front(s * .23, 1.735, .235), front(s * .35, 1.70, .19)], [.030, .062, .040], .035, (0, -1, 0)), .015); [F.add(tube([front(s * .12, 1.72, .22), front(s * .22, 1.72 + q, .275), front(s * .34, 1.71 + 1.3 * q, .23)], [.006, .013, .008]), .010) for q in (-.03, .005, .04)]      # cloth fills the loop
        [sprig(F, (s * u, v, .20), (s * x, y, .24), w_, .05) for u, v, x, y, w_ in ((.36, 1.72, .47, 1.72, .040), (.30, 1.78, .38, 1.86, .034), (.33, 1.65, .43, 1.62, .034))]; band(F, coil(.365, 1.70, .055, .012, 1., 1.4, .22, .24, s), .014, .05, .006)
        band(F, S([(s * .10, 1.76, .22), (s * .16, 1.63, .22), (s * .26, 1.60, .20), (s * .34, 1.66, .19)], 4), [.018] * 13, .040, .008)
        for q, w in (([(s * .14, 1.66, .13), (s * .26, 1.53, .13), (s * .40, 1.46, .12), (s * .50, 1.46, .10)], [.05, .06, .05, .012]), ([(s * .20, 1.68, .10), (s * .36, 1.60, .11), (s * .50, 1.62, .11), (s * .60, 1.60, .11)], [.03, .055, .05, .035]), ([(s * .55, 1.66, .10), (s * .60, 1.60, .13), (s * .59, 1.52, .13)], [.03, .04, .035])): band(F, q, w, .020, .015)
        F.add(tube([front(s * .59, 1.54, .13), front(s * .60, 1.44, .14), front(s * .60, 1.36, .13)], [.042, .055, .050]), .012); [F.add(tube([front(s * .60 + d, 1.50, .17), front(s * .60 + d * 1.3, 1.36, .17)], .010), .006, sub=True) for d in (-.03, 0, .03)]
        # flowers along the top of the oval
        for u, v, q in ((.285, 1.335, .085), (.400, 1.225, .060), (.470, 1.250, .045), (.525, 1.085, .055), (.555, .960, .042), (.590, 1.180, .035)): rose(F, s * u, v, .10, q, int(u * 1000) + s)
        for u, v, x, y in ((.34, 1.29, .43, 1.33), (.45, 1.19, .56, 1.21), (.50, 1.12, .61, 1.09), (.55, 1.02, .62, .98), (.56, .93, .60, .85), (.36, 1.26, .34, 1.18)): sprig(F, (s * u, v, .09), (s * x, y, .12), .028, .035)
    # knot, cross of the Order of Christ on a scallop, fluted tongue over the frame
    F.add(ell(front(0, 1.89, .24), (.055, .05, .055)), .015); [sprig(F, (0, 1.90, .20), (.13 * np.cos(a), 1.88 + .085 * np.sin(a), .22), .040, .05) for a in (.2, 1.2, 1.94, 2.94, 3.9, 5.5)]; F.add(tube([front(0, 1.84, .24), front(0, 1.76, .27), front(0, 1.68, .24)], [.020, .034, .010]), .010); [sprig(F, (0, 1.82, .20), (s * .07, 1.71, .24), .026, .04) for s in (-1, 1)]
    F.add(tube([front(0, 1.70, .10), front(0, 1.55, .12), front(0, 1.40, .12)], [.14, .20, .16], [.07, .08, .07], (0, -1, 0)), .02); [F.add(tube([front(.03 * i, 1.38, .19), front(.062 * i, 1.47, .22), front(.070 * i, 1.58 + .012 * abs(i), .16)], [.016, .030, .012]), .010) for i in (-3, -2, 2, 3)]
    for q, w in ((((0, 1.655, .235), (0, 1.560, .235)), (.030, .016)), (((0, 1.560, .235), (0, 1.400, .235)), (.016, .030)), (((-.090, 1.560, .235), (0, 1.560, .235)), (.030, .015)), (((0, 1.560, .235), (.090, 1.560, .235)), (.015, .030))): band(F, q, w, .022, .004)
    F.add(tube([front(0, 1.40, .17), front(0, 1.28, .20), front(0, 1.14, .20)], [.075, .055, .060], [.07, .07, .05], (0, -1, 0)), .010); [F.add(tube([front(.022 * i, 1.39, .255), front(.018 * i, 1.26, .275), front(.022 * i, 1.13, .255)], .0095), .006) for i in (-2, -1, 0, 1, 2)]
    for s in (-1, 1): band(F, [(s * .08, 1.38, .19), (s * .10, 1.27, .19), (s * .085, 1.19, .19), (s * .125, 1.13, .18)], [.025, .030, .026, .012], .035, .008)
    # oval frame: rounded, laid with overlapping leaves
    A, B, z0 = .535, .615, .62; t = np.linspace(0, 2 * np.pi, 49); band(F, [(A * np.cos(a), z0 + B * np.sin(a), .06) for a in t], .055, .080, .01); band(F, [((A - .058) * np.cos(a), z0 + (B - .058) * np.sin(a), .09) for a in t], .013, .06, .006)
    for a in np.arange(56) * np.pi / 28 + np.pi / 2:      # from the bottom up on both sides, fine leaves slanting outwards, every row over the next one
        g = 1 if a < 1.5 * np.pi else -1; d = -g * np.array([A * np.sin(a), -B * np.cos(a)]) / np.hypot(A * np.sin(a), B * np.cos(a)); m = np.array([np.cos(a), np.sin(a)]); o = np.array([A * np.cos(a), z0 + B * np.sin(a)])
        for x, y, l in ((-.030, -.030, .085), (-.005, .008, .10), (.020, .044, .095)): b0 = o + m * x; sprig(F, (*b0, .120), (*(b0 + d * l + m * (y - x)), .130 - .012 * (x > 0)), .017, .024, .002)
    F.add(tube([front(0, .04, .08), front(0, -.10, .08), front(0, -.18, .06)], [.24, .17, .06], [.07, .07, .04], (0, -1, 0)), .02)
    for s in (-1, 1): band(F, coil(.17, -.02, .075, .015, 1.1, 1.2, .13, .16, s), .018, .035, .006); sprig(F, (s * .03, .02, .14), (s * .02, -.15, .14), .04, .03)
    return F
unit_ = lambda v: v / (np.linalg.norm(v) + 1e-9)

def wreath(F):
    """Bronze wreath on the ledge, measured in photo 21: a full ring of laurel, 0.5 m across, tied with a bow whose ends lie out to both sides."""
    F = F or Field((-.45, -3.14, -2.24), (.45, -2.82, -1.54), .007); r = np.random.default_rng(2); c = np.array([0, -2.965, -1.825]); ring = lambda t: c + (.180 * np.sin(t), 0, .172 * np.cos(t)); F.add(tube([ring(t) for t in np.linspace(0, 2 * np.pi, 33)], .013), .006)
    for t in np.linspace(.12, 2 * np.pi - .12, 22):      # broad leaves in bunches from the bow up to the top on both sides, standing off the ring
        g = np.sign(t - np.pi); d = g * np.array([np.cos(t), 0, -np.sin(t)]); m = np.array([np.sin(t), 0, np.cos(t)]); o = ring(t)
        for x, y in ((.75, -.10), (-.60, -.10), (.25, -.55), (-.20, -.45)): e = d * r.uniform(.7, 1.1) + m * x * r.uniform(.6, 1.1) + (0, y, 0); e /= np.linalg.norm(e); l = r.uniform(.085, .110); F.add(tube([o, o + e * l * .45 + (0, -.008, 0), o + e * l], [.010, .027, .002], [.006, .007, .002], np.cross(e, np.cross((0, -1, .2), e)) + m * x * .4), .004)
        if r.random() < .3: F.add(ell(o + m * .03 + (0, -.035, 0), .014), .004)
    k = np.array([0, -3.0, -2.045]); F.add(ell(k, (.036, .036, .042)), .008); F.add(tube([k, (0, -2.97, -2.12), (0, -2.96, -2.22)], [.03, .045, .06], .022, (0, -1, 0)), .01)      # knot and foot
    for s in (-1, 1):
        F.add(tube([k + (0, 0, .01), k + (s * .05, -.02, .055), k + (s * .105, -.015, .095), k + (s * .115, .005, .055), k + (s * .06, .01, .015), k], [.014, .030, .034, .030, .022, .012], .008, (0, -1, .3)), .005)
        F.add(tube([k, (s * .10, -2.985, -2.085), (s * .22, -2.97, -2.125), (s * .32, -2.95, -2.125), (s * .40, -2.92, -2.105)], [.016, .028, .036, .040, .042], .008, (0, -1, .15)), .005); F.add(tube([(s * .06, -3.005, -2.065), (s * .20, -2.985, -2.115), (s * .34, -2.96, -2.115)], .006), .008)
    return F

MAT = dict(king='bronze', crown='stone', east='stone', west='stone', arms='stone', wreath='bronze')
def bodies(name, near=True):
    v, q = globals()[name](None).mesh(); return [(name, MAT[name], v, q)]
