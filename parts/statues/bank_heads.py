# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lion's head and woman's head for the green former bank, corner Rua do Crucifixo and Rua da Conceição (photos baixa-grid-569, 565). Bold forms only: 1,200 triangles near, 200 far, colour in the points.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/bank_heads.py [look] [lion|woman]    (0.7 GB, may run outside the queue)    -> cache/bank_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the back on the wall (x 0), front towards +x, +y to the viewer's right, z up. Lion .75 x .85, .40 out; woman .55 x .75, .35 out. No triangles on the wall. Faces invented."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O
from albuquerque import tool, rid
from republic import cloud
from sdf import Field, V
F = np.float32
def curl(e, x, y, z, r, q, a0, far=False):
    """One solid round lock with a swirl pressed into it (thin loose bands do not survive 1,200 triangles)."""
    e((x, y, z), (r, r * .85, r), .030 if far else .008, disp=None if far else lambda X, Y, Z, U: (lambda R, A: F(r * .34) * np.clip(1 - np.abs(np.sin(R / F(r) * F(2.6) + q * A * .5 + a0)) * 2.6, 0, 1) * np.clip(R / F(r) * 3 - .3, 0, 1))(np.hypot(X - F(x), Z - F(z)), np.arctan2(Z - F(z), X - F(x))))
def lion(far, vox=.0045):
    f = Field((-.42, -.46, -.47), (.42, .02, .47), vox); t, e = tool(f)
    e((0, -.02, .0), (.325, .15, .375), .03); e((0, -.12, .02), (.220, .17, .26), .04)      # mane, skull
    for s in (-1, 1):
        for i, (x, z, r, y) in enumerate(((.075, .335, .098, .14), (.220, .275, .105, .13), (.290, .120, .100, .12), (.300, -.050, .100, .12), (.260, -.210, .105, .13), (.115, -.335, .105, .14))): curl(e, s * x, -y, z, r, s * (-1) ** i, .9 * i, far)
        e((s * .082, -.290, -.075), (.098, .095, .066), .020); not far and e((s * .046, -.378, -.004), (.017, .016, .013), .005, True); e((s * .150, -.200, -.010), (.065, .075, .080), .03)      # pads, cheeks
        if not far: e((s * .122, -.262, .080), (.046, .046, .028), .008, True); e((s * .124, -.226, .076), (.030, .030, .022), .003)      # eye in its hollow
        t([(s * .045, -.275, .110), (s * .105, -.280, .140), (s * .180, -.225, .125)], [.026, .030, .018], k=.015)      # brow
    t([(0, -.200, .20), (0, -.265, .10), (0, -.330, .015)], [.090, .078, .070], [.045, .050, .045], .03); e((0, -.350, .000), (.082, .034, .034), .008)      # forehead, bridge, nose
    if not far: t([(0, -.360, -.040), (0, -.350, -.095)], [.008, .006], k=.010, sub=True); t([(-.120, -.250, -.150), (-.060, -.330, -.118), (0, -.350, -.108), (.060, -.330, -.118), (.120, -.250, -.150)], [.016, .020, .020, .020, .016], [.05] * 5, .006, sub=True)      # mouth line, half open
    e((0, -.240, -.185), (.100, .085, .042), .02); e((0, -.205, -.245), (.105, .075, .060), .02, disp=None if far else lambda X, Y, Z, U: -F(.016) * rid(X * 48))      # lower jaw, beard
    return f, (.752, .85, .40), (((.122, -.25, .078), (.044, .07, .026)), ((-.122, -.25, .078), (.044, .07, .026)), ((0, -.30, -.135), (.100, .10, .020)))
def woman(far, vox=.0042):
    f = Field((-.33, -.42, -.46), (.33, .02, .46), vox); t, e = tool(f); d = np.load(HERE / 'cache/clay_mon_temperance.npz'); v, q = d['v'].astype(float), O.tris(d['q']); top = v[:, 2].max(); m = v[v[:, 2] > top - .30].mean(0); g = Field(m + V(-.26, -.30, -.60), m + V(.26, .30, .36), .0048); g.solid(v, q, .002, .04); X, Y, Z = g.box(g.lo, g.lo + g.h * (g.n - 1), 0)[1]
    x, y = X - F(m[0]), Y - F(m[1]); r = np.where(Z < F(top - .445), np.hypot(x, y - F(.02)) - F(.088), np.maximum(np.hypot(x, y * F(.9)) - F(.215), np.abs(x) - F(.128) - np.clip(Z - F(top - .22), 0, 1))); g.d = np.maximum(g.d, np.maximum(r, F(top - .60) - Z)).astype(F); hv, hq = g.mesh(); hv, hq = O.main_pieces(hv, O.tris(hq), .002)[:2]
    hv = (hv - V(m[0], m[1], top - .43)) * 1.08; c, s = math.cos(.16), math.sin(.16); hv = hv @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) + V(0, -.135, -.135); face = f if far else f.like(); face.solid(hv, hq, .002, .05)      # face bent down a little; near it is a piece of its own with half of the triangles
    e((0, -.04, .03), (.205, .12, .29), .03); t([(-.13, -.06, -.29), (0, -.13, -.325), (.13, -.06, -.29)], [.055, .065, .055], [.045, .050, .045], .02, fold=lambda X, Y, Z, U: -F(.014) * rid(X * 24))      # hair behind, cloth at the neck: the head ends in it
    for s in (-1, 1):
        for i, (x, z, r, y) in enumerate(((.165, .175, .078, .13), (.200, .045, .080, .12), (.195, -.095, .080, .12), (.165, -.230, .080, .12))): curl(e, s * x, -y, z, r, s * (-1) ** i, 1.1 * i, far)
    if far: e((0, -.12, .27), (.170, .13, .095), .03); return f, (.55, .75, .35), ()
    ft, fe = tool(face)
    for s in (-1, 1): fe((s * .056, -.340, .078), (.032, .018, .018), .010, True); fe((s * .057, -.312, .074), (.027, .022, .016), .002); ft([(s * .026, -.338, .086), (s * .056, -.342, .097), (s * .088, -.326, .088)], [.006, .008, .006], k=.004)      # eye: soft hollow, ball, upper lid
    fe((0, -.345, -.050), (.040, .024, .012), .006); fe((0, -.343, -.077), (.034, .026, .014), .006); ft([(-.046, -.352, -.063), (0, -.372, -.062), (.046, -.352, -.063)], [.0055] * 3, [.014] * 3, .003, sub=True)      # lips
    face.d = np.maximum(face.d, np.maximum(F(-.36) - f.ax[2][None, None], f.ax[1][None, :, None] + F(.13))).astype(F)      # no hidden back of the head
    for i in range(5):      # crown of upright leaves over a band
        a = (i - 2) * .56; b = V(.165 * math.sin(a), -.085 - .150 * math.cos(a), .200); h = .165 - .016 * abs(i - 2); t([tuple(b), tuple(b + V(math.sin(a) * .020, -.022, h * .55)), tuple(b + V(math.sin(a) * .045, .0, h))], [.040, .056, .012], [.020, .024, .010], .008, 8, up=V(math.sin(a), -math.cos(a), .1))
    return f, (.55, .75, .35), (((.056, -.33, .080), (.030, .06, .009)), ((-.056, -.33, .080), (.030, .06, .009)), ((0, -.35, -.063), (.044, .05, .007))), face
def build(name, look):
    turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); LK = HERE / 'cache/albu_look'; views = ((V(0, -5, -1.4), .98), (V(-3.0, -3.6, -2.4), .98)); box = None
    for j, (far, m) in enumerate((('', 1200), ('_far', 200))):
        f, size, holes, *more = dict(lion=lion, woman=woman)[name](bool(far)); P = []
        for g in (f, *more): g.d = np.maximum(g.d, f.ax[1][None, :, None]).astype(F); w, q = g.mesh(); P.append(O.main_pieces(w, O.tris(q), .002)[:2])
        cutv = len(P[0][0]); cutt = len(P[0][1]); v = np.concatenate([a for a, _ in P]); t = np.concatenate([b + o for (_, b), o in zip(P, (0, cutv))]); lo, hi = v.min(0), v.max(0); mid, S = V((lo[0] + hi[0]) / 2, hi[1], (lo[2] + hi[2]) / 2), V(size[0], size[2], size[1]) / (hi - lo); print(name, far, 'closed', O.closed(t), 'made', (hi - lo).round(3))
        n = O.normals(v, t); a = np.clip(O.shade(v, t, n, .010), 0, 1); c = V(206, 202, 192) * (1 + .05 * cloud(v, .15, 1))[:, None]; dirt = np.clip(cloud(v * (1, 1, .2), .06, 4) * .6 + .5 * np.clip(n[:, 2], 0, 1) - .15, 0, 1)[:, None] * .45; c = c + (V(118, 114, 106) - c) * dirt; dark = np.zeros(len(v))
        for at, r in holes: dark = np.maximum(dark, np.clip(1.6 - (((v - V(*at)) / V(*r)) ** 2).sum(1), 0, 1))
        col = np.clip(c * (1 - .78 * a ** .9)[:, None] * (1 - .42 * dark)[:, None], 6, 255); v = (v - mid) * S; k = m
        while True:      # the wall side is dropped afterwards, so thin a little less until the visible part fills the budget
            if more: A, C = O.reduce(v[:cutv], t[:cutt], int(k * .50)), O.reduce(v[cutv:], t[cutt:] - cutv, int(k * .50)); lv, lf, i = np.concatenate([A[0], C[0]]), np.concatenate([A[1], C[1] + len(A[0])]), np.concatenate([A[2], C[2] + cutv])
            else: lv, lf, i = O.reduce(v, t, k)
            keep = lf[~(lv[lf][..., 1] > -.006).all(1)]
            if len(keep) > m or k > m * 1.6: break
            best = lv, keep, i; k = int(k * 1.03) + 1
        lv, lf, i = best; nn = O.normals(lv, lf) if far else n[i]; print(name, far or 'near', len(lf), lv.min(0).round(3), lv.max(0).round(3))
        if not look: np.savez_compressed(HERE / f'cache/bank_{name}{far}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(nn).astype('f4'), col=((col[i] / 255) ** 2.2).astype('f4'))
        for w, (eye, h) in enumerate(views): O.picture(LK / f'bank_{name}{2 * j + w}.png', lv, lf, eye, V(0, -.12, 0), h, 700, 1.1, nn, col[i])
if __name__ == '__main__':
    for n in [a for a in sys.argv[1:] if a in ('lion', 'woman')] or ('lion', 'woman'): build(n, 'look' in sys.argv)
