# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone pieces for the Palácio da Ajuda: trophies of the towers, pediment group, animals of the Fonte das Quarenta Bicas.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/ajuda_stone.py [look] [names]    -> cache/ajuda_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
trophy_corner, trophy_side: 2.8 m, origin under the middle, front +x (away from the tower). pediment_left, pediment_right: seated robed women, left and right as a visitor sees them, both with the origin on the ledge in the axis of the front, back at x 0. arms: `crest.py ajuda` first (v, f, uv; sheets tex/crest_ajuda*), 2.1 x 3.7 m, origin middle of the flat back.
fish, coil, knot (sea horse with two snakes), seahorse, duck, lion: origin under the middle, front +x. z up everywhere. Photos: ajuda-8, 18, 20, 259, 262."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, rid, stone
from sdf import Field, V, smooth, spline
import arch_out as O
F = np.float32
def done(f): f.d = np.maximum(f.d, -f.ax[2][None, None]).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def trophy(corner):
    f = Field((-1.25, -.75, -.03), (1.25, .75, 2.95), .012); t, e = tool(f); cl = lambda a, n, q=0.: lambda X, Y, Z, U: -F(a) * rid(U[1] * n + U[0] * 5 + q)
    e((0, 0, .14), (.62, .46, .26), .04, disp=lambda X, Y, Z, U: -F(.045) * rid(np.arctan2(Y, X) * 5 + 3 * Z))
    t([(0, .02, .25), (0, .02, .55), (0, .02, .80), (0, .0, 1.18), (0, .02, 1.48), (0, .03, 1.62)], [.47, .42, .32, .42, .36, .17], [.36, .32, .25, .31, .24, .15], .02, 14, fold=lambda X, Y, Z, U: np.where(Z < .72, -F(.035) * rid(U[1] * 7), 0) + F(.018) * np.exp(-(X / F(.02)) ** 2) * (Z > .8) * (Z < 1.45))      # cuirass with leather strips
    t([(-.33, .0, .78), (0, -.27, .76), (.33, .0, .78)], [.05] * 3, [.03] * 3, .01); [e((s * .40, .02, 1.42), (.17, .19, .17), .02, disp=lambda X, Y, Z, U: -F(.025) * rid(X * 26)) for s in (-1, 1)]
    t([(0, .03, 1.55), (0, .02, 1.95)], [.13, .15], k=.02); e((0, .0, 2.12), (.23, .29, .27), .02); t([(-.20, -.10, 2.06), (0, -.36, 2.10), (.20, -.10, 2.06)], [.06] * 3, [.035] * 3, .01); t([(0, .22, 2.05), (0, .36, 1.86)], [.18, .14], [.05, .04], .02, up=V(0, 1, 0)); [t([(s * .19, -.10, 2.05), (s * .16, -.16, 1.82)], [.09, .05], [.04, .03], .01) for s in (-1, 1)]
    t([(0, -.30, 2.36), (0, -.18, 2.56), (0, .06, 2.66), (0, .30, 2.56), (0, .46, 2.28), (0, .50, 2.00)], [.06, .09, .10, .10, .09, .05], [.08, .17, .20, .19, .15, .06], .02, 12, up=V(0, 0, 1), fold=lambda X, Y, Z, U: -F(.030) * rid(U[0] * 30))      # crest
    for s in (-1, 1):
        for x, y, z, w in ((.92, .16, 1.95, .22), (1.05, .05, 1.45, .20)) if corner else ((.80, .20, 1.85, .24),):
            t([(s * .22, y, .35), (s * x, y, z), (s * x * 1.07, y, z + .16)], [.030, .026, .008], k=.01); t([(s * x * .97, y, z - .05), (s * x * .92, y, z - .45), (s * x * .72, y - .02, z - .95), (s * x * .50, y - .04, max(z - 1.35, .15))], [.05, w, w * 1.05, .10], [.05, .085, .10, .06], .02, 12, fold=cl(.045, 2, s))      # flags
    e((-.40, -.42, .55), (.33, .10, .42), .01); e((-.40, -.50, .56), (.11, .09, .13), .01); t([(-.40 + .30 * math.cos(a), -.45, .55 + .39 * math.sin(a)) for a in np.linspace(0, 6.283, 13)], [.035] * 13, k=.006)
    if corner: e((.46, -.38, .48), (.36, .09, .36), .01); [t([(.46, -.46, .48), (.46 + .32 * math.cos(a), -.42, .48 + .32 * math.sin(a))], [.05, .03], [.03, .02], .006) for a in np.arange(0, 6.2, .785)]; [t([(q * .10, .22, .4), (q * .34, .30, 2.25), (q * .36, .30, 2.42)], [.028, .024, .006], k=.01) for q in (-1, 1)]
    else: t([(.26, -.42, .10), (.62, -.40, .86)], [.05, .04], k=.01); e((.63, -.40, .88), (.17, .05, .13), .01)
    return done(f)
def woman(side):
    left = side == 'left'; d = np.load(HERE / f"cache/clay_mon_{'temperance' if left else 'justice'}.npz"); f = Field((-1.0, -2.05, -.02), (1.0, .06, 3.0), .0095); f.solid(d['v'].astype(float), O.tris(d['q']), .004, .06); t, e = tool(f)
    if left: t([(-.43, -.64, 1.36), (-.20, -.80, 1.29), (.10, -.98, 1.24), (.26, -1.12, 1.19), (.44, -1.22, 1.12), (.52, -1.24, 1.00)], [.115, .105, .115, .135, .135, .110], k=.02, sub=True)      # her old right forearm, both hands and the bridle
    e((.02, -.42, 1.73), (.45, .32, .24), .03, disp=lambda X, Y, Z, U: -F(.028) * rid(np.sqrt(X ** 2 * 1.2 + (Z - F(2.02)) ** 2) * 26 + .8 * np.sin(X * 6)))      # cape over shoulders and breast
    hx, hy = (.0, -.44) if left else (-.02, -.42)
    if left:
        e((hx, hy + .08, 2.36), (.19, .23, .18), .01); t([(hx, hy - .22, 2.36), (hx, hy - .14, 2.60), (hx, hy + .10, 2.68), (hx, hy + .30, 2.50), (hx, hy + .34, 2.22)], [.03, .04, .045, .04, .03], [.05, .10, .12, .11, .05], .01, 12, up=V(0, 0, 1), fold=lambda X, Y, Z, U: -F(.016) * rid(U[0] * 24))      # helmet and crest
        t([(-.76, -.62, 0), (-.76, -.62, 1.10), (-.76, -.62, 2.02)], [.17, .15, .12], k=.006, n=4); t([(-.76, -.62, 1.98), (-.76, -.62, 2.10)], [.165, .165], k=.004, n=4); t([(-.76, -.62, 2.10), (-.76, -.62, 2.30), (-.76, -.62, 2.40)], [.10, .085, .03], k=.006); [t([(-.76, -.735, z), (-.76, -.735, z + .14)], [.030, .030], [.05, .05], k=.004, sub=True) for z in (1.25, 1.55, 1.82)]      # tower beside her on the block
        sl = lambda X, Y, Z, U: -F(.024) * rid(U[1] * 2 + U[0] * 8); t([(-.30, -.40, 1.76), (-.50, -.48, 1.58), (-.66, -.62, 1.66)], [.15, .15, .10], [.13, .13, .09], .03, 12, fold=sl); t([(-.64, -.64, 1.66), (-.72, -.74, 1.80), (-.72, -.78, 1.88)], [.07, .062, .045], k=.02); [t([(-.68 - .035 * q, -.79, 1.86 + .012 * q), (-.70 - .035 * q, -.79, 1.95 + .008 * q)], [.022, .017], k=.008) for q in range(4)]      # raised arm, hand on the tower
        t([(-.36, -.44, 1.62), (-.38, -.62, 1.34), (-.26, -.84, 1.12), (-.02, -1.02, 1.07), (.20, -1.20, 1.04), (.30, -1.36, .86), (.32, -1.42, .62)], [.12, .20, .30, .33, .30, .22, .10], [.08, .09, .085, .075, .07, .06, .04], .04, 16, up=V(0, -.4, .9), fold=lambda X, Y, Z, U: -F(.030) * rid(U[1] * 4 + U[0] * 3))      # mantle over the lap
        t([(.46, -.62, 1.28), (.53, -.80, 1.27), (.62, -.90, 1.27)], [.078, .068, .050], k=.03); e((.66, -.95, 1.265), (.058, .065, .036), .02); [t([(.61 + .033 * q, -.98, 1.27), (.605 + .035 * q, -1.055, 1.25), (.605 + .035 * q, -1.085, 1.18)], [.019, .017, .013], k=.006) for q in range(4)]      # left hand on top of the shield
        e((.70, -.95, .62), (.40, .12, .58), .01); t([(.70 + .36 * math.cos(a), -1.03, .62 + .53 * math.sin(a)) for a in np.linspace(0, 6.283, 15)], [.045] * 15, k=.008); e((.70, -1.05, .62), (.18, .06, .24), .02, disp=lambda X, Y, Z, U: -F(.03) * rid(X * 21) * rid(Z * 19))      # shield
    else:
        e((hx, hy + .05, 2.36), (.195, .225, .165), .01); t([(hx, hy - .15, 2.44), (hx, hy - .02, 2.55), (hx, hy + .16, 2.53), (hx, hy + .26, 2.38)], [.022, .03, .03, .022], [.03, .05, .05, .03], .01, up=V(0, 0, 1)); t([(hx - .18, hy - .06, 2.33), (hx, hy - .20, 2.36), (hx + .18, hy - .06, 2.33)], [.035] * 3, [.022] * 3, .008)      # low helmet
    v, tr = done(f); s = 1.33; a = math.radians(-38); v = v * s; x, y = v[:, 0], v[:, 1] + .9
    if not left: x = -x; tr = tr[:, ::-1]
    c, q = math.cos(a), math.sin(a) * (1 if left else -1); x, y = x * c - y * q, x * q + y * c; y = (y - y.max()) * .62; x = x + (-1.95 if left else 1.95) - (x.min() + x.max()) / 2; return np.stack([x, y, v[:, 2]], 1), tr
def snake(f, P, r, n=60, head=True, k=.006):
    t, e = tool(f); q = spline(np.asarray(P, float), n); w = np.interp(np.linspace(0, 1, len(q)), (0, .12, .5, .93, 1), (r * .25, r * .7, r, r * .8, r * .72)); f.add(__import__('sdf').tube(q, w, n=3), k); p, d = q[-1], q[-1] - q[-4]; d = d / np.linalg.norm(d)
    if head: t([p, p + d * r * 1.3, p + d * r * 3.0], [r * .80, r * 1.35, r * .55], [r * .7, r * .85, r * .40], .008, up=V(0, 0, 1) if abs(d[2]) < .8 else V(0, -1, 0))
def horse(f, at, s, body, r):
    """Sea horse: ringed body along the points, a horse's head at the upper end looking to -y."""
    t, e = tool(f); P = np.asarray(body, float); w = np.interp(np.linspace(0, 1, len(P)), (0, .3, .7, 1), (.25, .75, 1, .72)) * r; t([tuple(p) for p in P], w, w * 1.15, .01, 10, fold=lambda X, Y, Z, U: -F(r * .16) * rid(U[0] * 46)); x, y, z = P[-1]
    t([(x, y + .02 * s, z), (x, y - .10 * s, z + .10 * s), (x, y - .30 * s, z - .04 * s), (x, y - .42 * s, z - .13 * s)], [r * .8, r * .95, r * .55, r * .45], [r * .9, r * 1.05, r * .6, r * .45], .015); [t([(x + q * r * .5, y - .02 * s, z + .12 * s), (x + q * r * .75, y + .02 * s, z + .30 * s)], [r * .32, r * .08], k=.01) for q in (-1, 1)]; [e((x + q * r * .62, y - .17 * s, z + .08 * s), (r * .16,) * 3, .004) for q in (-1, 1)]
    t([(x, y + .05 * s, z + .16 * s), (x, y + .13 * s, z - .06 * s), (x, y + .12 * s, z - .35 * s)], [r * .25] * 3, [r * .55, r * .7, r * .3], .01, up=V(0, 1, 0), fold=lambda X, Y, Z, U: -F(r * .25) * rid(U[0] * 16))      # mane
def animal(name):
    if name == 'fish':
        f = Field((-1.0, -1.5, -.03), (1.0, .75, 2.55), .011); t, e = tool(f)
        t([(0, -1.20, .24), (0, -.92, .33), (0, -.55, .48), (0, -.15, .86), (0, .10, 1.30), (0, .14, 1.72), (0, .02, 2.02)], [.15, .27, .33, .29, .22, .14, .08], [.13, .25, .31, .28, .21, .13, .07], .02, 14, fold=lambda X, Y, Z, U: np.where(U[0] > .34, -F(.028) * rid(U[0] * 34), 0)); e((0, -1.24, .30), (.17, .13, .09), .03); e((0, -1.30, .17), (.13, .12, .05), .03); t([(-.17, -1.26, .235), (0, -1.40, .235), (.17, -1.26, .235)], [.016] * 3, k=.01, sub=True)
        for s in (-1, 1): e((s * .20, -1.02, .47), (.055, .065, .055), .006); t([(s * .24, -.62, .36), (s * .55, -.55, .20), (s * .86, -.42, .34)], [.10, .21, .05], [.05, .045, .02], .02, up=V(0, 0, 1), fold=lambda X, Y, Z, U: -F(.022) * rid(Y * 24 + X * 5)); t([(0, .03, 1.98), (s * .22, -.02, 2.22), (s * .40, -.12, 2.48)], [.07, .15, .03], [.05, .05, .02], .02, fold=lambda X, Y, Z, U: -F(.018) * rid(X * 30 - Z * 12)); t([(s * .20, -.86, .22), (s * .34, -.62, .16)], [.07, .03], [.04, .02], .02)
        t([(0, -.62, .78), (0, -.22, 1.18), (0, -.03, 1.52)], [.03] * 3, [.10, .13, .04], .02, up=V(0, -.7, .7), fold=lambda X, Y, Z, U: -F(.02) * rid(U[0] * 14)); return done(f)
    if name == 'coil':
        f = Field((-.80, -.80, -.02), (.80, .80, 1.10), .009); a = np.linspace(0, 6.283 * 2.35, 34); q = np.linspace(0, 1, 34); r = .60 - .27 * q; P = [(R * math.cos(b), R * math.sin(b), .10 + .24 * u) for R, b, u in zip(r, a, q)]; x, y, z = P[-1]; snake(f, P + [(x * .4, y * .4, z + .08), (0, .02, z + .22), (0, -.02, z + .34), (0, -.12, z + .38)], .115, 6); return done(f)
    if name == 'knot':
        f = Field((-1.15, -.50, -.02), (1.15, .50, 1.42), .009); horse(f, None, 1., [(0, .16, .05), (0, .10, .25), (0, .06, .50), (0, .06, .75), (0, .04, 1.00)], .115)
        for s in (-1, 1): snake(f, [(s * 1.02, .18, .06), (s * .92, .10, .16), (s * .78, .04, .36), (s * .62, .02, .42), (s * .47, .0, .24), (s * .30, -.10, .09), (s * .02, -.20, .12), (-s * .20, -.10, .24), (-s * .14, .16, .36), (s * .10, .18, .46), (s * .19, -.04, .58), (s * .02, -.15, .68), (-s * .17, .0, .80), (-s * .06, .17, .90), (s * .14, .10, .98), (s * .30, -.02, 1.03), (s * .46, -.08, 1.02)], .062, 6)
        return done(f)
    if name == 'seahorse':
        f = Field((-.35, -.70, -.02), (.35, .60, 1.35), .009); horse(f, None, .9, [(0, -.02, .16), (0, -.14, .10), (0, -.12, .24), (0, .06, .22), (0, .20, .34), (0, .20, .55), (0, .10, .76), (0, .06, .95)], .105); t, e = tool(f); e((0, .02, .05), (.26, .30, .08), .03); return done(f)
    if name == 'duck':
        f = Field((-.30, -.55, -.02), (.30, .60, .80), .007); t, e = tool(f); fe = lambda X, Y, Z, U: -F(.012) * rid(Y * 26 + 9 * np.abs(X)) * rid(Z * 30 + Y * 8); e((0, .05, .26), (.185, .33, .165), .02, disp=fe); [e((s * .13, .10, .30), (.075, .28, .12), .008, disp=fe) for s in (-1, 1)]; t([(0, .30, .30), (0, .54, .36)], [.11, .06], [.05, .02], .03); t([(0, -.17, .32), (0, -.26, .46), (0, -.23, .60), (0, -.26, .67)], [.12, .075, .062, .07], k=.03); e((0, -.28, .69), (.075, .095, .072), .015); t([(0, -.34, .675), (0, -.49, .650)], [.045, .050], [.026, .013], .01); [e((s * .062, -.32, .71), (.014,) * 3, .003) for s in (-1, 1)]; e((0, .04, .05), (.21, .25, .07), .02); return done(f)
if __name__ == '__main__':
    look = 'look' in sys.argv; want = [a for a in sys.argv[1:] if a != 'look']; go = lambda n: not want or n in want
    see = lambda h, w: ((V(.3 * w, -3.2 * w, .2 * h), V(0, 0, h / 2), 1.12 * w), (V(-2.6 * w, -1.9 * w, .5 * h), V(0, 0, h / 2), 1.12 * w))
    for n, m, mf in (('trophy_corner', 1900, 290), ('trophy_side', 1400, 240)):
        if go(n): finish('ajuda_' + n, [(*trophy('corner' in n), m, mf)], look, 1., stone, see(2.8, 2.9))
    for s in ('left', 'right'):
        if go('pediment'): finish(f'ajuda_pediment_{s}', [(*woman(s), 6500, 900)], look, 1., stone, ((V(0, -14, -3), V(-1.9 if s == 'left' else 1.9, 0, 1.75), 4.0), (V(-7, -9, -3), V(-1.9 if s == 'left' else 1.9, 0, 1.75), 4.0)))
    if go('pediment') and not look: __import__('shutil').copy(HERE / 'cache/crest_ajuda.npz', HERE / 'cache/ajuda_arms.npz')      # made by crest.py ajuda
    for n, m, mf, h, w in (('fish', 1700, 200, 2.3, 2.6), ('coil', 1500, 200, .9, 1.7), ('knot', 2200, 260, 1.3, 2.2), ('seahorse', 900, 140, 1.3, 1.4), ('duck', 700, 110, .8, 1.1)):
        if go(n): finish('ajuda_' + n, [(*animal(n), m, mf)], look, 1., stone, see(h, w))
    if go('lion'):
        z = np.load(HERE / 'cache/lion_bento.npz'); v = z['v'].astype(float) * .42; v = v - V((v[:, 0].min() + v[:, 0].max()) / 2, 0, v[:, 2].min()); finish('ajuda_lion', [(np.stack([v[:, 1], -v[:, 0], v[:, 2]], 1), z['f'], 1800, 220)], look, 1., stone, see(.8, 1.7))
