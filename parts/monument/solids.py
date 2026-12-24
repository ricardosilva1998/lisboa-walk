# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carving from single solid pieces that overlap, sharp where they meet (step C4, part O; the way of capital.py for flat faces and drums). numpy only.
Every piece is a grid of points (x to the right, y up, h out of the wall, metres) built twice from the same formula: closely for the bake, coarsely for part.glb, so both surfaces lie on each other.
A light piece brings its own unrolled uv in metres: its sides get their own picture (they were stretched to slices before). Test: python solids.py"""
import numpy as np
from sdf import spline
import relief as R

A = lambda *x: np.array(x, float)
# cross-sections of a strip: (across -1..1, height 0..1), close and coarse
_t = np.linspace(0, np.pi, 13); _f = [-1, -1, -.90, -.86, -.5, 0, .5, .86, .90, 1, 1]
SEC = dict(round=(np.array([-np.cos(_t), np.sin(_t)]).T, A((-1, 0), (-.6, .85), (.6, .85), (1, 0))), ridge=(np.array([-np.cos(_t), np.sin(_t)]).T, A((-1, 0), (0, 1.05), (1, 0))),
    leaf=(A((-1, 0), (-1, .35), (-.8, .72), (-.5, 1), (-.22, .88), (-.07, .62), (0, .42), (.07, .62), (.22, .88), (.5, 1), (.8, .72), (1, .35), (1, 0)), A((-1, .1), (0, .95), (1, .1))),
    flat=(np.column_stack([_f, [0, .82, 1, 1, 1, 1, 1, 1, 1, .82, 0]]), A((-1, 0), (-.93, 1), (.93, 1), (1, 0))),
    ribbon=(A((-1, 0), (-1, .8), (-.92, 1), (-.72, 1), (-.66, .72), (-.3, .8), (0, .84), (.3, .8), (.66, .72), (.72, 1), (.92, 1), (1, .8), (1, 0)), A((-1, 0), (-.93, 1), (.93, 1), (1, 0))),
    fold=(A((-1, 0), (-1, .5), (-.6, .95), (-.3, .6), (0, 1), (.35, .55), (.7, .95), (1, .5), (1, 0)), A((-1, 0), (-.6, .9), (.7, .9), (1, 0))),
    band=(A((-1, 0), (-1, .80), (-.95, 1), (-.62, 1), (-.55, .92), (-.5, .55), (-.3, .36), (0, .30), (.25, .38), (.42, .60), (.45, .72), (.9, .72), (1, .62), (1, 0)), A((-1, 0), (-1, .95), (-.58, 1), (-.4, .4), (.15, .33), (.45, .72), (1, .66), (1, 0))))

def smooth(pts, n=8): P = np.asarray(pts, float); return spline(P, n) if len(P) > 2 else P

class Solids:
    def __init__(s, ground=None): s.F, s.L, s.ground = [], [], ground
    def put(s, P, light=False, fan=None):
        """P (rows, columns, 3): one piece. The side that shows is turned outwards."""
        m, n = P.shape[:2]; i = np.arange(m * n).reshape(m, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); v = P.reshape(-1, 3); a = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])[:, 2].sum()
        if a < 0: q = q[:, ::-1]
        if not light: s.F.append((v, q)); return
        au = np.linalg.norm(np.diff(P, axis=1), axis=-1); mid = np.concatenate([np.zeros((m, 1)), np.cumsum(au, 1)], 1); mid -= mid[:, -1:] / 2; along = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))])
        uv = np.stack([mid, np.broadcast_to(along[:, None], (m, n))], -1).reshape(-1, 2); t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
        if fan is not None:      # a piece that closes in one point: from row `fan` on it is laid out as it is seen. Unrolled, its far side was sheared 10 : 1 and the browser's mip levels wiped the picture out
            back = np.linalg.norm(np.diff(P, axis=0), axis=-1); arc = np.vstack([np.cumsum(back[::-1], 0)[::-1], np.zeros((1, n))]); d = P[..., :2] - P[-1, :, :2]; flat = d / np.maximum(np.linalg.norm(d, axis=-1, keepdims=True), 1e-9) * arc[..., None]; face = t.min(1) >= fan * n
            v = np.vstack([v, v]); uv = np.vstack([uv, flat.reshape(-1, 2)]); t[face] += m * n; used, t = np.unique(t, return_inverse=True); v, uv, t = v[used], uv[used], t.reshape(-1, 3)
        t = t[np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1) > 1e-9]; s.L.append((v, t, uv))
    def both(s, fn, fine, light, fan=None):
        s.put(fn(*fine)); light and s.put(fn(*light), True, fan)
    def strip(s, pts, w, h, base=0., sec='round', nf=24, nl=4, n=8, k=1.):
        """A strip along a curve: w half width, h height, base = height it lies on, each a number or a list spread along it; k = how much of the ground it follows. nl=0: fine only."""
        C = smooth(pts, n); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]); L /= L[-1]; at = lambda x, u: np.interp(u, np.linspace(0, 1, np.size(x)), np.atleast_1d(x))
        def fn(m, tab):
            u = np.linspace(0, 1, m); c = np.column_stack([np.interp(u, L, C[:, 0]), np.interp(u, L, C[:, 1])]); e = .02; d = np.column_stack([np.interp(np.minimum(u + e, 1), L, C[:, j]) - np.interp(np.maximum(u - e, 0), L, C[:, j]) for j in (0, 1)]); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-12
            W = at(w, u)[:, None]; x = c[:, :1] - d[:, 1:] * W * tab[:, 0]; y = c[:, 1:] + d[:, :1] * W * tab[:, 0]; g = 0 if s.ground is None else s.ground(c[:, 0], c[:, 1])[:, None] * k
            return np.stack([x, y, g + at(base, u)[:, None] + at(h, u)[:, None] * tab[:, 1]], -1)
        s.both(fn, (nf, SEC[sec][0]), nl and (nl, SEC[sec][1]))
    def leaf(s, pts, w, h, base=0., nl=3, k=1., tip=.06, sec='leaf'): s.strip(pts, w * A(.30, .72, 1, .96, .70, tip), h * A(.7, 1, 1, .9, .8, .5), base, sec, 16, nl, k=k)
    def plate(s, out, h0, h1, bev=.004, light=True, top=None):
        """Flat body with the outline `out` (round its middle), standing from h0 to h1; top(x, y) adds to its face."""
        O = np.asarray(out, float); mid = (O.max(0) + O.min(0)) / 2
        def fn(P, rows):
            nr = mid - P; nr /= np.linalg.norm(nr, axis=1, keepdims=True); r = []      # inwards = towards the middle, so rings never cross at a point of the outline
            for inset, c, h in rows: q = P + nr * inset; q = mid + (q - mid) * c; r.append(np.column_stack([q, np.full(len(q), h) + (top(q[:, 0], q[:, 1]) if top is not None and h >= h1 - 1e-9 else 0)]))
            r = np.array(r); return np.concatenate([r, r[:, :1]], 1)
        n = max(1, 160 // len(O)); D = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b in zip(O, np.roll(O, -1, 0))])
        s.both(fn, (D, [(0, 1, h0), (0, 1, h1 - bev), (bev * .3, 1, h1 - bev * .3), (bev, 1, h1), (bev + .003, 1, h1)] + [(bev + .003, c, h1) for c in ((.9, .75, .6, .45, .3, .15, .01) if top is not None else (.5, .01))]), light and (O, [(0, 1, h0), (bev * .4, 1, h1)] + ([(bev, .7, h1), (bev, .35, h1)] if top is not None else []) + [(bev, 0, h1)]), 1)
    def dome(s, x, y, a, b, h, base=0., rot=0., nl=6):
        c, d = np.cos(rot), np.sin(rot); g = 0 if s.ground is None else float(s.ground(A(x), A(y))[0])
        def fn(m, n): f, t = np.meshgrid(np.linspace(0, np.pi / 2, m), np.linspace(0, 2 * np.pi, n), indexing='ij'); X, Y = a * np.cos(f) * np.cos(t), b * np.cos(f) * np.sin(t); return np.stack([x + X * c - Y * d, y + X * d + Y * c, g + base + h * np.sin(f)], -1)
        s.both(fn, (8, 21), nl and (3, nl + 1), 0)
    def volute(s, x, y, r, way, a0, turns=1.6, base=0., h=.006, w=.16):      # clean spiral rim that ends at a round button; fine only, it lies on a plate
        t = np.linspace(0, 1, 40); q = a0 + way * t * turns * 2 * np.pi; rr = r * (1 - w) * (1 - .72 * t); s.strip(np.column_stack([x + rr * np.cos(q), y + rr * np.sin(q)]), r * w * (1 - .4 * t), h, base, 'round', 90, 0, n=1); s.dome(x, y, r * .20, r * .20, h * 1.7, base, nl=0)
    def patch(s, X, Y, h, base):      # a height field as one more fine piece, only where it stands up
        ny, nx = h.shape; i = np.arange(ny * nx).reshape(ny, nx); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); q = q[h.ravel()[q].max(1) > .0002]; use = np.unique(q); m = np.zeros(ny * nx, int); m[use] = np.arange(len(use)); s.F.append((np.column_stack([X.ravel(), Y.ravel(), base + h.ravel()])[use], m[q]))
    def mesh(s, light=False):
        n = 0; V, Q, U = [], [], []
        for p in s.L if light else s.F: V.append(p[0]); Q.append(p[1] + n); n += len(p[0]); light and U.append(p[2])
        return (np.vstack(V), np.vstack(Q).astype(np.int32)) + ((np.vstack(U),) if light else ())

circle = lambda x, y, a, n, b=None: np.column_stack([x + a * np.cos(np.arange(n) * 2 * np.pi / n), y + (b or a) * np.sin(np.arange(n) * 2 * np.pi / n)])
box = lambda x, y, w, h: A((x - w, y - h), (x + w, y - h), (x + w, y + h), (x - w, y + h))

# ---------------------------------------------------------------- coats of arms (204, 203, 206, 205), read at 196 px per metre
CY, SW, SH, DISC, FACE = -.06, .130, .182, .030, .068
def device(X, Y, spec):
    """What stands on the shield, crisp and low (up to 12 mm): heights over its face; coordinates from the shield's middle."""
    e = .0028; b = lambda sd, h=.008: R.bump(sd, e, h); box_ = lambda x, y, w, h, z=.008: b(R.rect(X, Y, x, y, w, h), z); ln = lambda pts, r, z=.006: b(R.line(X, Y, pts, r), z); el = lambda x, y, a, c, z=.010, rot=0.: R.bump(R.ell(X, Y, x, y, a, c, rot), min(a, c) * .7, z); T = R.top; cut = lambda h, sd: np.where(sd < 0, .0005, h)
    gate = lambda x, y, w, h: np.minimum(R.rect(X, Y, x, y + h / 2, w, h / 2), np.hypot(X - x, Y - y - h) - w)
    small = lambda x, y, r=.011: T(box_(x, y - r * .5, r, r * .45, .009), box_(x, y + r * .35, r * .55, r * .6, .009))      # small castle of the borders: a step and a tower
    shield5 = lambda x, y, r=.011: b(np.maximum(np.abs(X - x) - r, np.maximum(Y - y - r, np.hypot((X - x), np.minimum(Y - y, 0)) - r * 1.25)), .009)
    bird = lambda x, y, q: T(el(x, y, .026, .011, .010, -q * .7), el(x - q * .014, y + .020, .007, .007, .009), ln([(x - q * .020, y + .020), (x - q * .028, y + .017)], .002), ln([(x + q * .016, y - .012), (x + q * .034, y - .028)], .005, .008), ln([(x - q * .002, y - .010), (x - q * .006, y - .030), (x - q * .014, y - .031)], .002), ln([(x + q * .006, y - .012), (x + q * .003, y - .030), (x - q * .005, y - .032)], .002))
    man = lambda x, y, k=1.: T(b(np.maximum(np.abs(X - x) - k * (.014 + .16 * np.clip(y + .035 * k - Y, 0, .12)), np.abs(Y - y + .012 * k) - .072 * k), .010) * (.86 + .14 * np.cos((X - x) * 420)), el(x, y + .076 * k, .012 * k, .014 * k), el(x - .018 * k, y + .028 * k, .008, .026 * k, .010, -.35), el(x + .018 * k, y + .028 * k, .008, .026 * k, .010, .35))
    def column(x): return T(box_(x, -.012, .017, .098, .005), *[T(box_(x, y, .013, .024, .009), R.on(.008, el(x, y, .006, .012, .004))) for y in (.048, -.012, -.072)], *[small(x + dx, .118, .010) for dx in (-.030, 0, .030)], *[small(x + dx, y, .009) for dx in (-.032, .032) for y in (.018, -.105)])      # tall plate of three fields between small castles
    def tower(x, y, w, h, z=.010): return cut(T(b(np.maximum(np.abs(X - x) - w * (.62 + .38 * np.abs((Y - y) / h) ** 2.2), np.abs(Y - y) - h), z), *[box_(x + i * w * .72, y + h + w * .14, w * .22, w * .20, z) for i in (-1, 0, 1)], box_(x, y + h * .92, w * 1.02, w * .10, z + .002), box_(x, y - h, w * 1.15, w * .12, z + .002)), np.minimum(gate(x, y - h * .92, w * .24, h * .36), gate(x, y + h * .15, w * .12, h * .16)))
    k = spec['dev']; z = np.zeros(X.shape); mid = b(np.abs(X) - .0012, .004) * (np.abs(Y) < SH - .02)
    if k == 'S0': return T(*[small(x, .112, .010) for x in (-.085, -.030, .030, .085)], *[shield5(-.062 + dx, y) for dx, y in ((0, .040), (-.033, -.028), (0, -.028), (.033, -.028), (0, -.090))], cut(b(np.maximum(np.abs(X - .058) - (.017 + .020 * np.clip(np.abs(Y + .012) / .088, 0, 1) ** 3), np.abs(Y + .012) - .088), .010), R.rect(X, Y, .058, .030, .006, .020)), box_(.058, -.105, .038, .006, .011))
    if k == 'S1': return T(bird(.045, .100, 1), bird(-.062, -.085, 1), ln([(-.105, .140), (-.012, .165)], .003), ln([(-.110, .150), (-.050, .088)], .003), el(-.052, .092, .010, .006, .008, .8), ln([(.105, .032), (.035, -.040)], .003), ln([(.020, -.090), (.075, -.125)], .003), el(.030, -.086, .010, .006, .008, .4), *[shield5(dx, .018, .009) for dx in (-.020, 0, .020)], shield5(0, .056, .010), shield5(0, -.012, .012))
    if k == 'S2':
        q = lambda x, y: T(*[small(x + dx, y + dy, .0085) for dx, dy in ((-.042, .062), (0, .062), (.042, .062), (-.042, 0), (.042, 0), (-.042, -.062), (.042, -.062))], box_(x, y - .012, .020, .013, .010), box_(x, y + .028, .010, .010, .009), box_(x, y - .032, .026, .004, .011)); t = lambda x, y: T(np.where(np.abs(R.rect(X, Y, x, y, .049, .076)) < .0018, .006, 0), tower(x, y - .006, .030, .042), *[small(x + dx, y + dy, .007) for dx in (-.038, .038) for dy in (.045, -.02)])
        return T(mid, b(np.abs(Y - .004) - .0012, .004) * (np.abs(X) < SW - .012), q(-.064, .088), t(.064, .088), t(-.064, -.078), q(.064, -.072))
    if k == 'S3':
        deck = -.052 + 2.2 * X ** 2; hull = b(np.maximum(np.maximum(R.ell(X, Y, 0, -.045, .106, .046), Y - deck), -.2 - Y), .012)
        return T(hull, b(np.maximum(np.abs(Y - deck) - .003, np.abs(X) - .098), .014), *[ln([(x, -.05), (x, y)], .0028, .008) for x, y in ((-.050, .030), (0, .066), (.058, .030))], *[box_(x, y - .012, .010, .003) for x, y in ((-.050, .030), (0, .066), (.058, .030))], ln([(.002, .096), (.030, .088), (.052, .100), (.080, .092)], .003), *[ln([(-.092 + .012 * i, -.040 + .004 * i), (-.075 + .012 * i, -.024 + .004 * i)], .0018) for i in range(3)], *[ln([(.062 + .011 * i, -.036 + .005 * i), (.072 + .011 * i, -.022 + .005 * i)], .0025) for i in range(4)],
            b(np.maximum(np.abs(Y + .118 - .0035 * np.sin(X * 150)) - .0022, np.abs(X) - .118), .006), b(np.maximum(np.abs(Y + .098 - .003 * np.sin(X * 130 + 1)) - .0018, np.abs(X) - .110), .004))
    if k == 'E0':
        rows = [box_(s_ * .104, y, .018, .0055, .006) for s_ in (-1, 1) for y in np.arange(-.125, .13, .0175)]; worn = [ln([(x, .148), (x, .166)], .0018, .003) for x in (-.050, -.036, -.022, .018, .034, .050)] + [ln([(x, y), (x + .010, y)], .0016, .003) for x, y in ((-.050, .166), (-.022, .157), (.018, .166), (.036, .148))]      # the letters cannot be read: worn strokes only
        grid = [cut(box_(x, y, .013, .016, .009), gate(x, y - .010, .005, .009)) for x in (-.032, 0, .032) for y in (.040, -.002, -.044)]; return T(*rows, *worn, np.where(np.abs(R.rect(X, Y, 0, 0, .056, .066)) < .002, .007, 0), *grid, box_(0, .086, .046, .006, .010), *[el(x, .102, .007, .010) for x in (-.040, -.020, 0, .020, .040)])
    if k == 'E1':
        back = T(*[T(box_(x, .025, .027, .055, .007), *[box_(x + d, .088, .006, .007, .009) for d in (-.021, 0, .021)], *[box_(x + d, y, .0045, .005, .009) for d in (-.012, .012) for y in (.05, .02, -.01)]) for x in (-.072, .072)], box_(0, .012, .044, .034, .005), box_(0, .050, .044, .004, .009), ln([(0, .06), (0, .10)], .0018), el(0, .100, .007, .007)); front = T(*[T(R.bump(np.maximum(np.abs(X - x) - .036, np.abs(Y + .085) - .040), .030, .013), box_(x, -.047, .039, .005, .014), *[box_(x + d, -.030, .006, .010, .011) for d in (-.026, 0, .026)]) for x in (-.076, .076)], b(np.abs(gate(0, -.122, .030, .062)) - .006, .012))
        return T(cut(back, gate(0, -.122, .026, .062)), front, box_(0, -.130, .118, .006, .010))
    if k == 'E2':
        beast = lambda q: T(el(q * .080, -.052, .016, .044, .011, q * .25), el(q * .066, -.002, .014, .011, .011), ln([(q * .066, -.030), (q * .036, -.022)], .005, .009), ln([(q * .070, -.050), (q * .040, -.052)], .005, .009), ln([(q * .088, -.086), (q * .070, -.128)], .008, .010), ln([(q * .098, -.060), (q * .112, -.020), (q * .100, .000)], .0035, .007))
        return T(R.on(.001, man(0, .045)) * (Y > -.055), el(0, .150, .009, .008), b(np.maximum(np.abs(X) - (.010 + .9 * np.abs(Y + .085) ** 1.3), np.abs(Y + .085) - .030), .011), box_(0, -.118, .036, .006, .012), beast(-1), beast(1), box_(0, -.132, .110, .003, .006))
    if k == 'E3':
        rays = [ln([(.020 * np.cos(a), .055 + .020 * np.sin(a)), (r * np.cos(a), .055 + r * np.sin(a))], .0017, .006) for i, a in enumerate(np.arange(24) * np.pi / 12) for r in (.078 if i % 2 else .064,)]
        br = [T(ln([(-q * .055, -.118), (q * .02, -.085), (q * .098, -.012)], .0028, .008), *[el(q * (.010 + .021 * i) + d * .010, -.092 + .0165 * i + (.012 if d * q < 0 else -.008), .023, .0048, .008, q * (.62 + (.45 if d * q < 0 else -.45))) for i in range(5) for d in (-1, 1)]) for q in (-1, 1)]; return T(el(0, .055, .022, .022, .010), *rays, *br)
    if k == 'W0': return T(man(-.056, .010, 1.05), man(.058, .020, .95), el(.082, .040, .011, .013), el(.084, .012, .013, .022), ln([(.030, .05), (.030, -.09)], .0022), box_(-.02, -.095, .10, .003, .005))
    if k in ('W1', 'W2', 'N0'):
        s_ = -1 if k == 'W2' else 1; col = column(.066 * s_)
        if k == 'W1': o = T(ln([(-.110, -.095), (-.066, .060), (-.022, -.095)], .0036, .009), b(np.abs(gate(-.066, -.098, .021, .034)) - .003, .009), ln([(-.098, -.050), (-.034, -.050)], .0028), *[ln([(-.066 + d - .008, .085), (-.066 + d + .008, .118)], .0022) for d in (-.028, 0, .028)], *[ln([(-.112, y), (-.020, y - .003)], .0022, .005) for y in (-.115, -.130)])      # tall pointed tower over a gate, water below
        elif k == 'W2': o = T(man(.066, .020, .9), box_(.066, -.085, .030, .010), el(.066, .100, .015, .016))
        else: o = T(*[ln([(-.066 - d, -.118), (-.066 + d * .2, -.03), (-.066 + d, .108)], .0034, .008) for d in (-.036, .036)], ln([(-.066, -.125), (-.066, .060)], .004, .009), *[el(-.066 + q * .017, -.110 + .016 * i, .014, .004, .007, q * .7) for i in range(4) for q in (-1, 1)])      # crossed upright stems
        return T(mid, col, o)
    if k == 'W3': return T(*[T(shield5(x, y, .013), el(x, y + .010, .011, .012, .009)) for x, y in ((0, .078), (-.040, .010), (0, .010), (.040, .010), (0, -.058))])
    if k == 'N1': return T(tower(-.074, -.012, .036, .070), tower(.074, -.012, .036, .070), man(0, .045, .72), el(0, .118, .012, .018, .009), shield5(0, .012, .018), box_(0, -.106, .112, .004), box_(0, -.128, .112, .003, .006))
    if k == 'N2': return T(el(.004, -.010, .054, .023, .013, .45), el(.056, .042, .014, .030, .012, -.7), el(.080, .058, .017, .008, .011, -.5), ln([(.046, .008), (.082, .012), (.078, -.012)], .0055, .010), ln([(.036, .000), (.070, -.020), (.060, -.040)], .0055, .010), ln([(-.036, -.034), (-.052, -.072), (-.040, -.112)], .0075, .011), ln([(-.018, -.030), (-.012, -.074), (-.024, -.112)], .0065, .010), ln([(-.052, -.028), (-.090, -.010), (-.098, -.050)], .006, .008), el(-.008, .046, .013, .034, .014, .15), el(-.004, .092, .010, .012, .012), ln([(-.02, .055), (.030, .050), (.050, .100)], .0045, .011), box_(0, -.120, .095, .004, .006))
    return T(tower(0, -.050, .044, .068, .012), el(0, .068, .025, .025, .012), box_(0, .062, .032, .004, .014), ln([(-.018, .112), (.018, .112)], .003), ln([(0, .092), (0, .130)], .003))      # N3: tower, a ball and a finial over it

def fitted(X, Y, dev):
    """The device stretched to 85 % of the shield's height and width (204, 203) and 1 to 2 cm proud."""
    h = device(X, Y, dict(dev=dev)); on = h > .002; k = []
    for C, room in ((X, 2 * SW * .84), (Y, 2 * SH * .85)): lo, hi = C[on].min(), C[on].max(); k.append((max(1., room / (hi - lo)), (lo + hi) / 2 if room > hi - lo else 0.))
    (kx, x0), (ky, y0) = k; kx, ky = min(kx, ky * 1.2), min(ky, kx * 1.2); return np.minimum(device(X / kx + x0, Y / ky + y0, dict(dev=dev)) * 1.55, .019)

def _shield(kind):
    x = lambda *p: np.vstack([A(*p), (A(*p) * [-1, 1])[::-1][1 if p[-1][0] == 0 else 0:len(p) - (1 if p[0][0] == 0 else 0)]])
    if kind == 'plain': return x((0, -SH - .020), (.030, -SH - .002), (.085, -SH), (.118, -SH + .010), (SW, -SH + .034), (SW, 0), (SW, SH))
    if kind == 'ogee': return x((0, -SH - .024), (.045, -SH + .018), (.098, -SH + .040), (.124, -SH + .078), (.118, -.02), (.122, .06), (.138, .118), (.112, .140), (.070, .150), (.030, .146), (0, SH - .014))      # 204 left
    if kind == 'long': return x((0, -SH - .030), (.040, -SH + .012), (.100, -SH + .040), (.122, -SH + .085), (.112, 0), (.128, .085), (.150, .118), (.098, .145), (.045, SH - .010), (0, SH + .022))      # 206 left, 205 right
def crown(s, y0, kind, w=.106):
    """A round crown seen from below, its hollow underside dark; h up to 10 cm."""
    H, g, d = (.090, 1.34, .082) if kind == 'mural' else (.042, 1.24, .078)
    prof = A((.55, .012, .45), (.96, 0, .90), (1., .004, 1), (1., .012, 1.02), (1.01, .015, .96), (1 + (g - 1) * .8, H * .80, 1.10), (g, H * .84, 1.2), (g, H, 1.2), (g * .86, H - .004, .9), (g * .6, H - .022, .5)) if kind != 'mural' else A((.55, .014, .45), (.98, 0, .92), (1.03, .003, 1), (1.03, .012, 1.0), (1.0, .016, .95), (1.18, .058, 1.1), (1.30, .062, 1.2), (1.30, .071, 1.2), (1.34, .072, 1.16), (1.34, H, 1.16), (1.2, H, 1.0), (1.1, H - .02, .8))
    def fn(n, rows): t = np.radians(np.linspace(-86, 86, n)); p = prof[rows]; return np.stack([w * p[:, :1] * np.sin(t), y0 + p[:, 1:2] - .016 * np.cos(t) * np.ones((len(p), 1)), DISC - .012 + d * p[:, 2:] * np.cos(t)], -1)
    s.both(fn, (60, list(range(len(prof)))), (9, [0, 1, 6, 7, 9] if kind != 'mural' else [0, 1, 5, 6, 9, 11])); at = lambda a, r, y, k=1.2: (w * r * np.sin(np.radians(a)), y0 + y - .016 * np.cos(np.radians(a)), DISC - .012 + d * k * np.cos(np.radians(a)))
    if kind == 'mural':
        for a in (-66, -33, 0, 33, 66):
            x, y, h = at(a, 1.30, 0); c = np.cos(np.radians(a)); s.strip([(x * .80, y + .010), (x, y + .102)], .016 * (.4 + .6 * c), .012, [h - .030, h - .002], 'flat', 6, 2, n=1); s.strip([(x * .87, y + .034), (x * .91, y + .052)], .0045 * c, .003, [h - .010, h - .006], 'flat', 4, 0, n=1)      # little towers with a slit
            for q in (-.6, .6): s.strip([(x + q * .013 * c, y + .100), (x + q * .013 * c, y + .111)], .0045 * c, .012, h - .002, 'flat', 4, 0, n=1)
        for a in range(-80, 81, 8): x, y, h = at(a, 1.34, H, 1.16); s.strip([(x, y - .002), (x, y + .008)], .0045 * np.cos(np.radians(a)) + .001, .008, h - .008, 'flat', 4, 0, n=1)
        return y0 + H
    for a in range(-78, 79, 13): x, y, h = at(a, 1.14, .024, 1.10); s.dome(x, y, .0095 * np.cos(np.radians(a)) + .002, .0075, .006, h - .003, nl=0)      # stones of the ring
    if kind == 'open':
        for i, a in enumerate((-72, -38, 0, 38, 72)):
            x, y, h = at(a, 1.26, H - .004, 1.12); L = (.054, .036, .068, .036, .054)[i]; q = np.sign(a) * .010; c = .55 + .45 * np.cos(np.radians(a)); s.strip([(x, y), (x + q * .5, y + L * .55), (x + q, y + L)], .018 * c * A(.35, .5, 1.15, 1.2, .7, .8, .25), .015, h - .012, 'ridge', 14, 7); s.dome(x + q * .8, y + L * .84, .0095, .0095, .013, h - .006, nl=0)
            for e in (-1, 1): s.dome(x + q * .5 + e * .013 * c, y + L * .52, .0095 * c, .008, .013, h - .008, e * .6, nl=0)
        for a in (-55, -19, 19, 55): x, y, h = at(a, 1.24, H + .008, 1.15); s.dome(x, y, .008, .008, .010, h - .008, nl=4)
        return y0 + H + .05
    for a in (-80, -42, 0, 42, 80):
        x, y, h = at(a, 1.20, H - .004, 1.12); s.strip([(x, y), (x * 1.22, y + .030), (x * .85, y + .055), (0, y0 + .100)], A(.011, .010, .008, .006), .013, [h - .010, h, h - .014, DISC + .040], 'round', 24, 4)
        x and s.dome(x * 1.16, y + .022, .012, .012, .013, h - .004, nl=0)
    s.dome(0, y0 + .112, .017, .017, .024, DISC + .036); [s.strip(p, r, .010, DISC + .034, 'flat', 4, 2, n=1) for p, r in (([(0, y0 + .124), (0, y0 + .166)], A(.005, .004, .007)), ([(-.017, y0 + .148), (.017, y0 + .148)], A(.007, .004, .007)))]; return y0 + .166

# the sixteen arms, left to right as seen from outside. crown: open, royal, mural, none; side: palm, bands, collar, laurel, branches
ARMS = dict(S=[('S0', 'ogee', 'open', 'palm'), ('S1', 'plain', 'mural', 'bands'), ('S2', 'plain', 'open', 'collar'), ('S3', 'plain', 'open', 'palm')], E=[('E0', 'plain', 'none', 'palm'), ('E1', 'plain', 'open', 'palm'), ('E2', 'plain', 'open', 'palm'), ('E3', 'plain', 'open', 'palm')],
            N=[('N0', 'long', 'royal', 'palm'), ('N1', 'plain', 'open', 'palm'), ('N2', 'plain', 'open', 'palm'), ('N3', 'plain', 'open', 'palm')], W=[('W0', 'plain', 'open', 'palm'), ('W1', 'plain', 'royal', 'palm'), ('W2', 'plain', 'royal', 'laurel'), ('W3', 'long', 'open', 'branches')])
# palm leaves of one side, read off 204 (first shield): an upper sheaf that swings up, bends level and ends blunt past the ring, a hollow, a lower sheaf that ends on the ring
PALM = [[(.112, .062), (.140, .112), (.205, .156)], [(.112, .034), (.146, .092), (.200, .130), (.270, .130)], [(.112, .018), (.158, .072), (.210, .100), (.264, .098)],
        [(.112, .020), (.160, .048), (.232, .056)], [(.112, .010), (.165, .030), (.248, .014)], [(.112, -.004), (.170, .002), (.240, -.014)], [(.112, -.018), (.150, -.022), (.196, -.030)]]
def arms(dev, shape, top, side):
    s = Solids(); s.plate(circle(0, CY, .252, 32), -.02, DISC, .005); rng = np.random.RandomState(sum(map(ord, dev)))
    for r in (.236, .205): s.strip(np.vstack([c := circle(0, CY, r, 60), c[:1]]), .0022, .003, DISC - .001, 'round', 121, 0, n=1)      # turned lines
    s.plate(_shield(shape) + [0, CY], DISC - .004, FACE, .004); X, Y = R.grid(2 * SW + .03, 2 * SH + .06, .0015); s.patch(X, Y + CY, fitted(X, Y, dev), FACE - .0005); O = _shield(shape); s.strip(np.vstack([O, O[:1]]) * (1 - .009 / .15) + [0, CY], .0012, .0022, FACE - .0006, 'round', 200, 0, n=1)
    if side == 'palm':
        for q in (-1, 1):
            for i, L in enumerate(PALM):
                up = .010 * (i % 2); P = A(*L) + rng.uniform(-.004, .004, (len(L), 2)); s.leaf(np.column_stack([q * P[:, 0], CY + P[:, 1]]), .0135 if i < 6 else .010, .020, [DISC - .002 + up, DISC + .006 + up, DISC + .010 + up, DISC + .006 + up], tip=.42, nl=5)
            for o in (0, .017): s.strip([(q * (.030 + o), CY - SH + .005), (q * (.104 + o), CY - .270 - o * .5)], A(.0075, .0068, .0085), .014, [DISC, DISC - .012], 'round', 10, 2, n=1)      # cut stems
    elif side == 'bands':
        for q in (-1, 1): s.strip([(q * .150, CY + .165), (q * .188, CY + .05), (q * .176, CY - .08), (q * .118, CY - .195), (0, CY - .232)], .0085, .010, DISC - .002, 'flat', 40, 7); s.strip([(0, CY - .205), (q * .045, CY - .198), (q * .085, CY - .214)], A(.004, .010, .002), .010, DISC, 'leaf', 14, 3)
    elif side == 'collar':
        c = circle(0, CY, .222, 48); s.strip(np.vstack([c, c[:1]]), .024, .016, DISC - .002, 'round', 97, 21, n=1)
        for i in range(30):
            a = i * 2 * np.pi / 30; e = 1 if i % 2 else -1; p = lambda da, r: (r * np.cos(a + da), CY + r * np.sin(a + da)); s.leaf([p(-.08, .222 - e * .016), p(0, .222), p(.09, .222 + e * .014), p(.11, .222 + e * .003)], .0075, .009, DISC + .010, nl=0); s.dome(*p(.05, .222 - e * .012), .006, .006, .008, DISC + .010, nl=0)
    elif side == 'laurel':
        for q in (-1, 1):
            s.strip([(q * .222 * np.sin(t), CY - .222 * np.cos(t)) for t in np.linspace(0, 2.5, 9)], .004, .008, DISC, 'round', 40, 0)
            for i in range(13):
                for e in (-1, 1): t = .10 + i * .185; p = lambda dt, r: (q * r * np.sin(t + dt), CY - r * np.cos(t + dt)); s.leaf([p(0, .221), p(.11, .221 + e * .016), p(.24, .221 + e * .022)], .0125, .009, [DISC, DISC + .006 + .004 * (i % 2), DISC], nl=3)
    else:
        s.strip([(-.214 * np.sin(t), CY - .214 * np.cos(t)) for t in np.linspace(.1, 2.3, 9)], .005, .010, DISC, 'round', 40, 6)      # palm branch left: a stem along the ring, narrow leaves on both sides; oak with flowers right (205)
        for i in range(12):
            for e in (-1, 1): t = .25 + i * .165; p = lambda dt, r: (-r * np.sin(t + dt), CY - r * np.cos(t + dt)); s.leaf([p(0, .214), p(.14, .214 + e * .018), p(.30, .214 + e * .030)], .0085, .010, [DISC, DISC + .006 + .003 * (i % 2), DISC], nl=3)
        for i in range(9): t = i / 8; x, y = .055 + .150 * t ** .7, CY - .190 + .33 * t ** 1.25; [s.leaf([(x, y), (x + .030 * np.cos(a), y + .030 * np.sin(a)), (x + .055 * np.cos(a + .3), y + .055 * np.sin(a + .3))], .0135, .011, DISC + .004 * (i % 2)) for a in (.2 + t, 1.9 + t * .3)]; i % 2 and s.dome(x, y, .014, .014, .014, DISC + .002, nl=5)
        s.strip([(-.070, CY - .240), (.0, CY - .214), (.075, CY - .165)], .006, .012, DISC, 'round', 12, 3); s.strip([(.070, CY - .238), (.0, CY - .212), (-.075, CY - .165)], .006, .010, DISC, 'round', 12, 3)
    if side in ('bands', 'collar'):      # pendant: two drops, an anchor with a cross
        y = CY - .262; [s.strip([(q * .010, y + .012), (q * .024, y - .022)], A(.005, .010, .003), .014, 0, 'ridge', 10, 3) for q in (-1, 1)]; t = np.radians(np.linspace(200, 340, 9)); s.strip(np.column_stack([.045 * np.cos(t), y - .040 + .036 * np.sin(t)]), .006, .014, 0, 'round', 20, 5, n=1); s.strip([(0, y - .008), (0, y - .078)], .005, .016, 0, 'flat', 6, 2, n=1); s.strip([(-.050, y - .052), (.050, y - .052)], .0055, .012, 0, 'flat', 6, 2, n=1)
    if top != 'none':
        y = crown(s, CY + (SH + .024 if shape != 'ogee' else SH), top)
        if side == 'bands':      # a beast sitting on the wall crown, looking right
            s.dome(-.010, y + .024, .026, .034, .052, DISC, .35); s.strip([(-.002, y + .030), (.010, y + .058), (.010, y + .086)], A(.022, .016, .012), .036, DISC + .010, 'round', 14, 3); s.dome(.020, y + .092, .021, .012, .036, DISC + .012, -.25); s.strip([(.030, y + .002), (.044, y + .022), (.036, y + .046)], A(.010, .007, .012), .030, DISC, 'round', 12, 3); s.strip([(-.030, y + .004), (-.052, y + .020), (-.044, y + .042)], .006, .020, DISC, 'round', 12, 3)
        if side == 'collar':
            y -= .052; s.dome(0, y + .040, .026, .042, .060, DISC); s.dome(0, y + .088, .017, .019, .050, DISC + .006)
            for q in (-1, 1): s.strip([(q * .018, y + .064), (q * .044, y + .046), (q * .040, y + .012)], A(.012, .010, .008), .036, DISC, 'round', 14, 3); s.leaf([(q * .030, y + .02), (q * .060, y + .062), (q * .052, y + .098)], .016, .026, DISC + .004); s.dome(q * .058, y + .098, .014, .014, .028, DISC, nl=5)
    return s

def pilaster_cap():
    """Capital of the octagon's pilasters (240, 246), .50 x .182, middle at 0, 0: from a big volute under each top corner a broad smooth band runs down and in to a small volute beside the
    middle, a fluted shell hangs under each corner; a cup-shaped flower of eight petals under the slab, two curled sprays below it."""
    s = Solids(); [s.strip([(-.19, y), (.19, y)], w, h, -.01, 'flat', 8, l, n=1) for y, w, h, l in ((.082, .009, .020, 2), (.066, .0035, .014, 0), (.057, .0025, .013, 0))]
    for q in (-1, 1):
        def shell(u, c):      # hollow fan: from the narrow foot out to a scalloped rim that stands forward and hangs over
            U, C = np.meshgrid(u, c, indexing='ij'); rib = np.abs(np.cos(C * np.pi * 3.5)); a = .5 * C; x = .148 + .046 * C * (.55 + .45 * U) + .022 * U; y = -.090 + (.092 - .042 * C ** 2 * (C < 0)) * U + .004 * rib * U ** 4; return np.stack([q * x, y, .002 + .030 * U ** 2.4 + .005 * rib * np.clip(U * 1.5, 0, 1)], -1)
        s.both(shell, (np.linspace(0, 1, 24), np.linspace(-1, 1, 57)), (A(0, .55, .85, 1), np.linspace(-1, 1, 5))); s.strip([(q * (.170 + .046 * c), .002 - .042 * c * c * (c < 0)) for c in np.linspace(-1, 1, 7)], .0045, .008, .026, 'round', 40, 0)
        s.strip([(q * x, y) for x, y in ((.205, .070), (.160, .042), (.115, -.004), (.080, -.044), (.052, -.076), (.030, -.082))], A(.022, .024, .024, .021, .015, .010), .012, A(.026, .024, .018, .014, .012, .012), 'flat', 40, 6)
        s.plate(circle(q * .212, .040, .040, 12), -.01, .040, .003); s.volute(q * .212, .040, .040, -q, np.pi / 2, 1.5, .039, .007); s.plate(circle(q * .033, -.052, .026, 9), -.01, .026, .003); s.volute(q * .033, -.052, .026, q, np.pi / 2, 1.3, .025, .006)
        s.strip([(q * .004, -.022), (q * .040, -.012), (q * .080, .002), (q * .102, .022), (q * .094, .044), (q * .078, .040), (q * .082, .026)], A(.004, .007, .010, .012, .010, .007, .005), .014, .004, 'ribbon', 50, 6)
        for i in range(8): t = i / 7; s.dome(q * (.030 + .066 * t), -.021 + .022 * t ** 1.4, .0062, .0062, .012, .003, nl=0)      # wavy lower edge
    s.plate(circle(0, .046, .040, 12), 0, .020, .003)
    for i in range(8): a = (i + .5) * np.pi / 4; c, d = np.cos(a), np.sin(a); s.strip([(.020 * c, .046 + .020 * d), (.040 * c, .046 + .040 * d), (.056 * c, .046 + .056 * d)], A(.008, .017, .021, .015), A(.010, .020, .020, .006), .014, 'round', 12, 3)
    s.dome(0, .046, .010, .010, .014, .019, nl=5); return s

# ---------------------------------------------------------------- column foot: garland with wreaths, laurel ring
BANDS = np.pi * A(.25, .75, 1.25, 1.75)      # ribbons round a wreath
SWAG = A((.10, 9.490, .046, .034), (.20, 9.462, .062, .042), (.32, 9.415, .084, .048), (.45, 9.365, .104, .052), (.60, 9.325, .120, .055), (.72, 9.312, .126, .056), (.83, 9.310, .128, .056))      # middle line of a swag: place beside the wreath, height, half thickness, depth
def garland(w):
    """One quarter of the band under the victories (246): wreath of scales with ribbon bands and a block at its top, half a swag of thick overlapping leaves on each side, broad crossing ribbons, flat folded ribbon ends."""
    at = lambda x, k: np.interp(np.abs(x), SWAG[:, 0], SWAG[:, k])
    def body(x, y): v = (y - at(x, 1)) / at(x, 2); return at(x, 3) * np.sqrt(np.clip(1 - v * v, .04, 1))
    s = Solids(body); rng = np.random.RandomState(3); W, zc, R, r = w / 2, 9.300, .168, .062
    for q in (-1, 1):
        L = SWAG.copy(); L[-1, 0] = W; s.strip(L[:, :2] * [q, 1], L[:, 2] * .96, L[:, 3] * .93, -.004, 'round', 40, 7, k=0)
        for c in range(13):
            for j in range(4):      # four rows, tips towards the middle of the swag and splayed outwards
                v = (j - 1.5) / 1.6 + (.12 if c % 2 else -.12); x = .135 + (c + .5 * (j % 2)) * .0535 + rng.uniform(-.008, .008); y = at(x, 1) + v * at(x, 2) * .80; a = v * .50 + rng.uniform(-.14, .14); ln = .128 * rng.uniform(.85, 1.15); a += np.arctan(-.35 * (x < .6) * (W - x)); x1 = lambda t: x + t * ln * np.cos(a)
                if x + ln * .5 > W: continue
                y1 = lambda t: y + t * ln * np.sin(a) + v * .008 * t * t; s.strip([(q * x1(t), y1(t)) for t in (0, .5, 1)], .0385 * A(.45, .85, 1, 1, .85, .40), .018 * A(.7, 1, 1, .9, .8, .5), [-.010, .006 + .009 * rng.rand(), .012 + .016 * rng.rand()], 'leaf', 16, 4)      # round-ended scales (246)
            c % 3 == 1 and s.dome(q * (.16 + c * .053), at(.16 + c * .053, 1) + rng.uniform(-.06, .06), .011, .011, .013, .006, nl=0)
        for x, d in ((.36, .075), (.60, -.075)): t = np.linspace(-1, 1, 7); s.strip(np.column_stack([q * (x + d * t), at(x, 1) + t * at(x, 2) * 1.02]), .040, .009, .015, 'flat', 30, 6, n=2)      # ribbon laid across
        s.ground = None; s.strip([(q * .185, 9.500), (q * .225, 9.400), (q * .232, 9.310), (q * .275, 9.215), (q * .262, 9.130), (q * .315, 9.085)], A(.020, .034, .040, .044, .046, .050), .010, A(.030, .012, .020, .010, .022, .006), 'fold', 50, 9); s.strip([(q * .300, 9.105), (q * .318, 9.060)], A(.040, .046), .008, .002, 'fold', 8, 2, n=1); s.ground = body
    s.ground = None; c = circle(0, zc, R, 24); s.strip(np.vstack([c, c[:1]]), r * .97, .052, -.004, 'round', 121, 25, n=1)
    for j in range(5):      # round scales in rows round the ring, each lying over the next; between them ribbon bands
        v = (j - 2) / 2.4; rr = R + v * r; n = 22
        for i in range(n):
            a = (i + .5 * (j % 2)) * 2 * np.pi / n
            if min(abs((a - b + np.pi) % (2 * np.pi) - np.pi) for b in BANDS) < .20: continue
            h = .050 * np.sqrt(1 - .92 * v * v); p = lambda t: (rr * np.cos(a + t), zc + rr * np.sin(a + t)); s.strip([p(-.15), p(0), p(.17)], .0165 * (.8 + .2 * rr / R) * A(.8, 1, 1, .92, .45), A(.004, .010, .012, .010), [h - .014, h - .002, h + .008], 'round', 14, 2, n=2)
    for a in BANDS:      # four flat ribbons 8 cm wide round the ring
        t = np.linspace(-1, 1, 9); s.strip(np.column_stack([(R + t * r * 1.03) * np.cos(a + .10 * t), zc + (R + t * r * 1.03) * np.sin(a + .10 * t)]), .040, .008, .054 * np.sqrt(np.clip(1 - t * t, .02, 1)), 'flat', 24, 6, n=1)
    s.plate(box(0, zc + R - .030, .024, .042), .02, .078, .004); return s

def laurel(w):
    """A sixteenth of the ring under the shaft (246): fat pointed leaves in bunches, tips splayed out of the roll, between the bunches a broad ribbon laid slanting round it."""
    zm, hh = 12.255, .150; g = lambda x, y: .046 * np.sqrt(np.clip(1 - ((y - zm) / hh) ** 2, .03, 1)); s = Solids(); s.strip([(-w / 2, zm), (0, zm), (w / 2, zm)], hh, .046, -.002, 'round', 24, 5, n=1); s.ground = g; rng = np.random.RandomState(6)
    for c, x0 in enumerate((-.150, -.075, .005, .080)):
        for j in range(4):
            v = (j - 1.5) / 1.5 * (1 if c % 2 else .82) + (.12 if c % 2 else -.1); y = zm + v * hh * .52; a = v * .75 + rng.uniform(-.28, .28); ln = .150 * rng.uniform(.88, 1.12); x = x0 + rng.uniform(-.010, .010); s.leaf([(x, y), (x + ln * .5 * np.cos(a), y + ln * .5 * np.sin(a)), (x + ln * np.cos(a * .8), y + ln * np.sin(a) * .95)], .0310, .017, [-.008, .010 + .008 * rng.rand(), .014 + .018 * rng.rand()], tip=.08, nl=4)
        s.dome(x0 + .055, zm + rng.uniform(-.05, .05), .012, .012, .014, .010, nl=0)
    t = np.linspace(-1, 1, 9); s.strip(np.column_stack([.168 + .045 * t, zm + hh * 1.0 * t]), .030, .010, .014, 'flat', 30, 7, n=1); return s

# ---------------------------------------------------------------- gables
FAN_X = 1.165; _O = A((0, .335), (.016, .296), (.044, .268), (.084, .242), (.120, .204), (.146, .154), (.154, .108), (.149, .062), (.124, .026), (.085, .006), (.04, .0)); FAN = np.vstack([_O, (_O * [-1, 1])[:0:-1]])      # rounded heart with a small tip (246)
def gable_z(x):
    """Upper outline of a gable above the cornice: carve.GABLE with the rounded hearts on it."""
    import carve
    x = np.abs(np.asarray(x, float)); u = np.abs(x - FAN_X); return np.maximum(np.interp(x, *carve.GABLE.T), np.where(u < .154, np.interp(u, _O[:7, 0], _O[:7, 1]), 0))
def gable(outline, oval, heart):
    """Front of one gable (246, 204), x from its middle, y above the cornice, h before the slab. outline(x) = its upper edge, oval = half width, half height, height of the middle of the medal,
    heart = middle and outline of the fans near its ends."""
    s = Solids(); a, b, z0 = oval; X = np.linspace(0, .985, 60); T = outline(np.minimum(X, .985)); T = np.where(X > .95, .16, T); d = np.gradient(T, X); n = np.column_stack([d, -np.ones_like(d)]) / np.sqrt(1 + d * d)[:, None]; bw = .040; C = np.column_stack([X, T]) + n * bw; C = C[(C[:, 0] >= 0) & (np.concatenate([[1], np.diff(C[:, 0])]) > 0)]
    full = np.vstack([(C * [-1, 1])[::-1], [(0, C[0, 1])], C]); s.strip(full, bw * .97, .060, -.004, 'band', 220, 34, n=1)      # moulded band: round rim outside, hollow, fillet
    for q in (-1, 1): s.strip([(q * 1.345, .100), (q * 1.42, .062), (q * 1.50, .040), (q * 1.605, .034)], A(.052, .036, .032, .032), .050, -.004, 'flat', 30, 5)
    E = lambda k, m=24: circle(0, z0, a * k, m, b * k); s.plate(E(1.), -.01, .064, .008); r = np.vstack([e := E(.93, 48), e[:1]]); s.strip(r, .0045, .006, .062, 'round', 97, 0, n=1)
    f = lambda x, y: .040 * np.sqrt(np.clip(1 - (x / (a * .87)) ** 2 - ((y - z0) / (b * .87)) ** 2, 0, 1)); dome = lambda x, y: .062 + f(x, y); s.plate(E(.87), .055, .062, .003, top=f)
    z = z0 - .235; h = .100; H = .030      # letter P, slim, standing well off the medal
    s.strip([(-.012, z + .008), (-.012, z + .385)], .023, H, h, 'flat', 12, 2, n=1); s.strip([(-.078, z + .008), (.054, z + .008)], .0095, H, h, 'flat', 12, 2, n=1); s.strip([(-.070, z + .384), (.03, z + .384)], .009, H, h, 'flat', 12, 2, n=1)
    t = np.radians(np.linspace(92, -92, 13)); s.strip(np.column_stack([.012 + .080 * np.cos(t), z + .288 + .096 * np.sin(t)]), .008 + .015 * np.clip(np.cos(t), 0, 1), H, h, 'flat', 60, 9, n=1)
    s.ground = lambda x, y: dome(np.asarray(x), np.asarray(y))
    for q, x0, y0, m in ((-1, -.045, z + .150, 1), (1, .012, z + .035, 1)):      # laurel sprigs behind the stem: left higher, right low (246)
        P = lambda t: (x0 + q * (.018 + .080 * t), y0 + .115 * t + .02 * np.sin(3 * t)); s.strip([P(0), P(.5), P(1)], .0045, .008, 0, 'round', 14, 2)
        for i in range(9):
            t = .06 + i * .115; e = 1 if i % 2 else -1; an = np.pi / 2 - q * .75 + e * .85; x, y = P(t); s.leaf([(x, y), (x + .034 * np.cos(an), y + .034 * np.sin(an)), (x + .066 * np.cos(an - e * .25), y + .066 * np.sin(an - e * .25))], .0190, .014, [.002, .014, .010], tip=.1)
        s.dome(*P(1.05), .010, .010, .014, .004, nl=4)
    s.ground = None; y0 = z + .400; pr = A((.6, .010, .4), (1, 0, .95), (1, .010, 1.), (1.0, .016, .94), (1.16, .040, 1.05), (1.18, .050, 1.05), (.9, .046, .7))      # crown on the letter
    def ring(m, rows): t = np.radians(np.linspace(-86, 86, m)); p = pr[rows]; return np.stack([.092 * p[:, :1] * np.sin(t), y0 + p[:, 1:2] - .010 * np.cos(t), .085 + .060 * p[:, 2:] * np.cos(t)], -1)
    s.both(ring, (50, list(range(7))), (9, [0, 1, 4, 5, 6]))
    for i, an in enumerate((-75, -38, 0, 38, 75)):
        c, d = np.sin(np.radians(an)), np.cos(np.radians(an)); x, y, hh = .108 * c, y0 + .044 - .01 * d, .088 + .060 * d; s.leaf([(x, y), (x + .012 * c, y + .032), (x + .034 * c, y + .054)], .024, .020, [hh - .010, hh, hh - .012], sec='leaf'); s.dome(x + .030 * c, y + .056, .015, .015, .018, hh - .010, nl=5)
        an and s.dome(.104 * np.sin(np.radians(an * .5)), y0 + .060, .015, .015, .018, .135, nl=4)
    s.dome(0, y0 + .062, .052, .040, .044, .085, nl=7); s.dome(0, y0 + .108, .014, .014, .020, .095, nl=5)
    for q in (-1, 1):      # corners: a scroll against the medal, a shell of leaves over it, a second scroll outwards, a long leaf running out along the band (246)
        P = lambda *p: [(q * x, y) for x, y in p]; s.strip(P((.560, .022), (.480, .020), (.400, .026), (.335, .070), (.300, .150)), A(.010, .014, .015, .013, .008), .034, -.002, 'ribbon', 40, 6)
        for x, y, r, way in ((.262, .066, .050, 1), (.385, .088, .042, -1), (.482, .056, .028, 1)): s.plate(circle(q * x, y, r, 10), -.01, .034, .004); s.volute(q * x, y, r, q * way, np.pi / 2, 1.5, .033, .013, .20)
        for i in range(6): an = np.radians(150 - 27 * i); L = (.085, .100, .105, .095, .075, .060)[i]; bx, by = .305 + .010 * i, .132 - .003 * i; s.leaf(P((bx, by), (bx + L * .55 * np.cos(an), by + L * .55 * np.sin(an)), (bx + L * np.cos(an - .35), by + L * np.sin(an - .35))), .0145, .022, [.014, .026, .016], tip=.40)
        for i in range(7): x = .500 + .032 * i; k = 1 - .10 * i; [s.leaf(P((x, .026), (x + .026, .026 + e * .012 * k), (x + .052, .026 + e * .022 * k)), .0110 * k, .016, [.002, .010, .004], tip=.3) for e in (-1, 1)]
        hx, HP = heart; c = HP.mean(0); O = HP + [hx, 0]; mid = O.mean(0); rim = mid + (O - mid) * .90; s.strip(np.vstack([rim, rim[:1]]) * [q, 1], .0165, .040, -.004, 'round', 120, 20, n=1)      # fan in a rounded heart
        for i in range(7): an = np.radians(90 + (i - 3) * 24); L = (.150, .134, .112, .096)[abs(i - 3)]; s.strip([(q * (hx + .018 * np.cos(an)), .105 + .018 * np.sin(an)), (q * (hx + L * np.cos(an)), .105 + L * np.sin(an))], A(.004, .011, .016, .012), A(.010, .020, .022, .008), 0, 'round', 14, 3, n=1)
        for e in (-1, 1): x = q * (hx + e * .060); s.dome(x, .062, .030, .030, .040, 0, nl=8); s.strip([(q * hx, .125), (x, .112), (x + e * q * .040, .070), (x, .030)], A(.004, .009, .009, .005), .020, 0, 'round', 24, 5)      # two balls at its foot, each in a rolled rim
    return s

def drum(v, w, n, r, a0):
    """n repeats of a tile w wide round a drum of radius r."""
    R_ = r + v[:, 2]; t = [np.radians(a0) + 2 * np.pi / n * (v[:, 0] / w + .5 + i) for i in range(n)]; return np.vstack([np.column_stack([R_ * np.cos(q), R_ * np.sin(q), v[:, 1]]) for q in t])
def rep(f, m, n): return np.vstack([f + m * i for i in range(n)]).astype(np.int32)

if __name__ == '__main__':      # both surfaces of every coat of arms lie on each other, stay in their patch and within the budget
    n = 0
    for side in ARMS.values():
        for a in side: s = arms(*a); v, q = s.mesh(); w, t, u = s.mesh(True); n += len(t); assert np.isfinite(v).all() and len(u) == len(w) and t.max() < len(w) and np.abs(w).max() < .56 and (np.abs(w.max(0) - v.max(0)) < .02).all(), (a, w.max(0), v.max(0)); print(a[0], len(q) * 2, len(t), end='; ')
    print('light triangles', n)
    import carve
    for nm, k, s in (('pilaster', 8, pilaster_cap()), ('garland', 4, garland(1.65)), ('laurel', 16, laurel(.379)), ('gable', 4, gable(gable_z, carve.OVAL, (FAN_X, FAN)))): v, q = s.mesh(); w, t, u = s.mesh(True); print(nm, len(q) * 2, len(t), 'x', k, '=', k * len(t), 'low', v.min(0).round(3), 'high', v.max(0).round(3)); assert np.isfinite(v).all() and np.isfinite(w).all()
