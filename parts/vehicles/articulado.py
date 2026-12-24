# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Line 15 tram, long yellow low-floor car (series 501-510, 1995), as in 2022. Shape, paint and inside in three levels, moving parts as own objects.
Built in the frame of the measurements: middle of the car at y 0, front to -Y, x > 0 is the tram's left, z 0 on top of the rail; doors only on the right (x < 0).
Both ends have the same shape: one end is built with y outwards and x > 0, then mirrored. finish() gives every face its place in the pictures of tex_articulado.py and turns the car into the frame of the files: nose +Y, x > 0 the right side with the doors, origin on top of the rail under the first bogie. Sizes: section "Line 15 tram" in NOTES.md, solve in cache/articulado/.
    uv run --with numpy --with pillow python parts/vehicles/tex_articulado.py      first, once
    blender -b --factory-startup -P parts/vehicles/articulado.py [-- --quick]      writes articulado_stage/part.blend and in cache/articulado/new/ levels.glb (three levels, for out/articulado.glb), articulado.glb (near) and articulado_light.glb (middle), prints the checks (--quick: only stage and checks). Moving it: "Running the line 15 tram" in NOTES.md"""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, tex_articulado as X
from kit import Mesh, lathe, quads, rbox, sweep, tube, unit
from surf import Curve, SIDE, fillet, normal, rmax, soft, step; import surf

HW, Y_MID, Y_END, Y_S, Y_C, LONG = 1.200, 1.797, 2.337, 10.393, 10.574, 12.010      # half width, end of the middle section, start of an end section, end of the white band, cab joint, half length
JOINT, BOGIE, AXLE, R_WHEEL, GAUGE = 2.067, 9.28, .95, .295, .900
Z_BOT, Z_GREY, Z_SILL, Z_WIN, Z_BELT, Z_TOP, Z_FOOT, Z_DECK = .210, .713, 1.191, 2.448, 2.451, 2.912, 2.930, 3.213
DOORS = [(2.833, 4.373), (6.082, 7.623)]; Z_DOOR = (.300, 2.448)
WINDOWS = {1: [(2.839, 4.359), (4.544, 5.905), (6.097, 7.622), (7.798, 10.175)], -1: [(4.546, 5.905), (7.798, 10.175)]}      # by side: left, right
ROOF_JOINTS = [Y_END, 4.335, 6.380, 8.360, 10.215]
FLIP = np.diag([-1., -1, 1, 1])
LOD = [0]      # 0 near, 1 middle (also the light running file), 2 far: windows are dark paint, nothing inside, no wheels
def Q(*v): return v[LOD[0]]
FINE = dict(tol=.0010, deg=3.0, longest=.22, gap=.004, bev=.0015, depth=.012, turn=9), dict(tol=.003, deg=7., longest=.45, gap=0, bev=0, depth=0, turn=14), dict(tol=.009, deg=16., longest=.9, gap=0, bev=0, depth=0, turn=30)

# ---------- surfaces of one end: x > 0, y outwards
W = Curve([(.17, 1.184), (.22, 1.186), (.47, 1.195), (.72, 1.2), (2.3, 1.2), (2.62, 1.192), (2.92, 1.176)], .03)      # half width over the height
def even(pts, step=.05, deg=3):
    """One cubic through measured points, in small steps: the points themselves leave a kink at each one in the stripes"""
    u, v = np.array(pts, float).T; q = np.linspace(u[0], u[-1], int((u[-1] - u[0]) / step) + 1); return list(zip(q, np.polyval(np.polyfit(u - u.mean(), v, deg), q - u.mean())))
Y_WIN = Curve([(.2, 11.72)] + even([(1.02, 11.713), (1.32, 11.679), (1.72, 11.598), (2.12, 11.48), (2.38, 11.37), (2.9, 11.12)]), .05)      # front edge of the cab window: there the side is .23 further in
# The yellow of the ends and the grey bumper are two surfaces with one real joint between them (z about .74): each is smooth in itself, the bumper stands out a little (photos 77, 85)
def ease(z, z0, z1, a, b): t = step(z0, z1, z); return a + (b - a) * t
_top = [(.98, 11.967), (1.42, 11.922), (1.82, 11.845), (2.22, 11.713), (2.52, 11.587), (2.72, 11.487), (2.92, 11.375)]
NOSE = Curve([(.50, 12.012)] + even([(.76, 11.988)] + _top), .03); NOSE_B = Curve([(.17, 11.93), (.37, 11.968), (.74, 12.004), (.95, 12.010)], .05); LESS_B = Curve([(.2, .80), (.52, .68), (.74, .60), (.95, .55)], .06)
def bow(x): return .097 * (np.abs(x) / .9) ** 2.2
def shell(p, nose, less, r):
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); x = np.abs(x); t = .23 * less(z) * soft(y - 10.35, .06) / (Y_WIN(z) - 10.35)
    f = rmax(x - W(z) + t, (y + bow(x) - nose(z)) * .95, r(z)); f = rmax(f, (z - 2.722 - (11.47 - y - bow(x)) * .416) * .923, .035); return rmax(f, z - Z_TOP, .025)
def wall(p): return shell(p, NOSE, lambda z: ease(z, .40, 1.50, .58, 1.), lambda z: ease(z, .50, 1.50, .26, .07))
def bumper(p): return shell(p, NOSE_B, LESS_B, lambda z: .27 + 0 * z)
CAP_X = Curve([(0, 1.150), (10.15, 1.150), (10.40, 1.138), (10.60, 1.110), (10.73, 1.071), (10.85, .995), (10.93, .90), (11.05, .70)], .02)
CAP_Z = Curve([(0, Z_DECK), (10.10, Z_DECK), (10.42, 3.195), (10.69, 3.118), (11.0, 2.905), (11.2, 2.76)], .05)
R_CAP = Curve([(0, .17), (10.2, .17), (10.42, .13), (10.6, .06), (10.75, .035), (12, .03)], .03)
LEAN = Curve([(0, 0), (10.18, 0), (10.42, .25), (10.60, .55), (10.75, .72), (10.9, .78), (12, .78)], .04)      # towards the nose the side of the cap leans in
def cap(p):
    x, y, z = np.moveaxis(np.asarray(p, float), -1, 0); x = np.abs(x); q = y + bow(x) * np.clip((y - 10.35) / .5, 0, 1); return rmax((x - CAP_X(y) + LEAN(y) * soft(z - Z_FOOT, .01)) * np.interp(y, [10.4, 10.9], [1, .75]), (z - CAP_Z(q)) * np.interp(q, [10.4, 11], [1, .80]), R_CAP(y))

# ---------- tools
OWN = {'glass', 'glass_screen', 'inner', 'lens', 'text', 'note', 'brand', 'sign_front', 'sign_rear'}      # materials of their own; everything else shares one picture
PAINT = {'yellow', 'white', 'grey', 'roof'}
def grain(v, n, mat):
    """Place 0 to 1 in the picture of a material for a piece that has none: along its longest side, across it from the top down"""
    v, n = np.asarray(v, float), np.asarray(n, float); w, h = np.array(X.REG[mat][2:]) / X.PX; lo, L = v.min(0), np.maximum(np.ptp(v, 0), 1e-6); a = np.abs(n).argmax(1); u = np.where(a == 1, v[:, 0] - lo[0], v[:, 1] - lo[1]); t = np.where(a == 2, v[:, 0] - lo[0], L[2] - (v[:, 2] - lo[2])); s = max(1, max(L[0], L[1]) / w); k = max(1, L[2] / h); return np.clip(np.c_[u / s / w, 1 - t / np.where(a == 2, max(1, L[0] / h), k) / h], 0, 1)
class Mesh(Mesh):
    def add(s, v, f, mat, n=None, uv=None, **k):
        if uv is None and mat.rstrip('+') in X.REG:
            if n is None: v, f, n, _ = kit.facet(np.asarray(v, float).reshape(-1, 3), f)
            uv = grain(v, n, mat.rstrip('+'))
        return super().add(v, f, mat, n, uv, **k)
def painted(M):
    """Give every face its place in the pictures, by where it is on the car"""
    V, N, U = (np.concatenate(q) for q in (M.v, M.n, M.uv)); O = kit.Mesh(); by = {}
    for f, m in zip(M.f, M.m):
        two = '+' * (m.endswith('+') or LOD[0] == 1 and m in ('seal', 'black', 'dash', 'fold', 'ceiling', 'roof')); m = m.rstrip('+'); k = ''      # level 1 has no linings behind these: seen from both sides through the windows
        if m in PAINT and m != 'roof':
            i = list(f); c, n = V[i].mean(0), np.abs(N[i].sum(0)); k = {'yellow': 'nose_', 'grey': 'bump_'}.get(m, '') + ('front' if c[1] < 0 else 'rear') if n[1] > n[0] and abs(c[1]) > 10.9 and m != 'white' else 'left' if c[0] > 0 else 'right'
        elif m == 'lamp_indicator': m += '_left' if V[f[0], 0] > 0 else '_right'
        by.setdefault((m, two, k), []).append(f)
    for (m, two, k), F in by.items():
        ix = np.unique(np.concatenate([np.array(f) for f in F])); at = np.full(len(V), -1); at[ix] = np.arange(len(ix)); v, n, u = V[ix], N[ix], U[ix]; p = np.abs(v); own = m in OWN or m[:4] == 'lamp'
        if not own:
            if m in X.CELL: u = np.tile(X.cell(m), (len(v), 1))
            else:
                x0, y0, w, h = X.REG[k or m]
                if k in ('left', 'right'): q = np.c_[p[:, 1], X.ZTOP - v[:, 2] + np.where(p[:, 1] > Y_C + .001, {'grey': .04, 'yellow': -.04}.get(m, 0) * (p[:, 2] < 1.), 0)] * X.PX
                elif k: q = np.c_[p[:, 0], (X.Z_NOSE if m == 'yellow' else X.Z_BUMP) - v[:, 2]] * X.PX
                elif m == 'roof': q = np.c_[p[:, 1] * X.PX, np.maximum(v[:, 2] - Z_FOOT, 0) * h / X.ROOF_ARC + (1.15 - p[:, 0]) * h / X.ROOF_ARC]
                else: q = np.c_[u[:, 0], 1 - u[:, 1]] * (w, h)
                q = np.clip(q, 2, (w - 2, h - 2)) + (x0, y0); u = np.c_[q[:, 0] / X.W, 1 - q[:, 1] / X.H]
        elif m == 'glass':      # panes are never quite flat: the picture in them wavers
            y, z = v[:, 1], v[:, 2]; n = unit(n + np.c_[0 * y, .0035 * np.sin(5.1 * y + 2.3 * z) + .0025 * np.sin(11.7 * y - 4.1 * z + 1), .0035 * np.sin(4.3 * z + 3.1 * y + 2) + .002 * np.sin(13 * z + 5 * y)])
        F = [tuple(at[list(f)]) for f in F]
        if two: F = [(f[0], f[i], f[i + 1]) for f in F for i in range(1, len(f) - 1)]      # both sheets of a twisted face need the same diagonal, or one comes through the other
        O.add(v, F, 'glass_inside' if m == 'inner' else 'l15_skin' if not own else m if m[:4] in ('lamp', 'sign') else 'l15_' + m, n, u)
        if two: O.add(v - n * .00015, F, 'l15_skin', -n, np.tile(((X.REG['under'][0] + 220) / X.W, 1 - (X.REG['under'][1] + 175) / X.H), (len(v), 1)) if m == 'grey' else u)      # open sheets: laid twice, so one material does for all; the bumper is dark inside
    return O
def finish(M, name, col, at=(0, 0, 0), up=None, base=None):
    """Object with its turning point at, both in the frame of the measurements, base: turning point of its parent"""
    at = np.array(at, float); O = kit.Mesh().join(painted(M), np.block([[np.diag([-1., -1, 1]), (-at * (-1, -1, 1))[:, None]], [np.zeros((1, 3)), 1]])); return O.obj(name, col, tuple((at - (0, -BOGIE, 0) if base is None else at - np.array(base, float)) * (-1, -1, 1)), up, ground=None)
def View(d): return surf.View(d, c=(0, 11, 0))      # rays of surf.py start 3.5 m from the middle of the view
REAR = View((0, 1, 0))
def place(M, o, sx=1, sy=1):
    """A piece built for x > 0, y > 0 at one of the four corners"""
    return M.join(o, None if sy > 0 else FLIP, mirror=sx * sy < 0)
def on(y, z, d=0.):
    """Points of the side at y, z, moved out by d"""
    y, z = np.broadcast_arrays(np.asarray(y, float), z); q = np.c_[y.ravel(), z.ravel()]; p = SIDE.lift(wall, q); return p + normal(wall, p) * d
def grid(M, ys, zs, mat, d=0., back=False, skip=lambda y, z: False, uv=None):
    """Skin of the side over a grid of lines; mat(y, z) names the material of a cell; uv: (left, bottom, right, top) of a picture spread over it"""
    ys, zs = np.asarray(ys, float), np.asarray(zs, float); Y, Z = np.meshgrid(ys, zs, indexing='ij'); p = on(Y, Z, d); n = normal(wall, p) * (-1 if back else 1); b = len(zs); by = {}; q = None if uv is None else np.c_[uv[0] + (uv[2] - uv[0]) * (Y.ravel() - ys[0]) / (ys[-1] - ys[0]), uv[1] + (uv[3] - uv[1]) * (Z.ravel() - zs[0]) / (zs[-1] - zs[0])]
    for i in range(len(ys) - 1):
        for j in range(b - 1):
            c = (ys[i] + ys[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if not skip(*c): by.setdefault(mat(*c), []).append((i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1))
    for m, f in by.items(): M.add(p, f, m, n, q)
ROWS = (.38, .47, .55, .63, Z_GREY, .95, Z_SILL, 1.34, 1.49, 1.645, 1.8, 1.96, 2.12, 2.24, 2.34, Z_WIN, 2.54, 2.62, 2.69, 2.76, 2.86), (Z_GREY, Z_SILL, 1.8, Z_WIN, 2.69), (Z_GREY, Z_SILL, 2.228, Z_WIN)      # by level: heights every sheet of the round side shares, or their chords leave slits
def rows(*z): return sorted({*z, *(r for r in Q(*ROWS) if z[0] < r < z[-1] and min(abs(r - q) for q in z) > .015)})
def frame(M, y0, y1, z0, z1, d0, d1, mat):
    """Reveal of an opening from depth d0 to d1, seen from the opening; none at y0 = 0, where the window goes on into its mirrored half"""
    z = rows(z0, z1); k = len(z)
    for y, s in ((y0, 1.), (y1, -1.))[y0 == 0:]: M.add(np.r_[on([y] * k, z, d0), on([y] * k, z, d1)], quads(2, k), mat, np.tile([0, s, 0], (2 * k, 1)))
    for q, s in ((z0, 1.), (z1, -1.)): M.add(np.r_[on([y0, y1], q, d0), on([y0, y1], q, d1)], quads(2, 2), mat, np.tile([0, 0, s], (4, 1)))
def window(M, y0, y1, z0=Z_SILL, z1=Z_WIN, bars=(), top=False):
    """Outer pane, black edge, reveal to the inside, inner pane"""
    a, b, c, d = y0 + .02, y1 - .02, z0 + .02, z1 - .02
    if LOD[0]:
        grid(M, [y0, a, b, y1], rows(z0, c, d, z1), lambda y, z: 'seal', skip=lambda y, z: a < y < b and c < z < d); grid(M, [a, b], rows(c, d), lambda *q: 'glass'); frame(M, a, b, c, d, 0, -.056, 'black')
        for y in bars: grid(M, [y - .022, y + .022], rows(c, d), lambda *a: 'seal', .003)
        if top: grid(M, [a, b], [2.185, 2.225], lambda *q: 'seal', .003)
        return
    frame(M, y0, y1, z0, z1, 0, -.006, 'seal'); grid(M, [y0, a, b, y1], rows(z0, c, d, z1), lambda y, z: 'seal', -.006, skip=lambda y, z: a < y < b and c < z < d); grid(M, np.linspace(a, b, max(2, int((b - a) / .16))), rows(c, d), lambda *q: 'glass', -.006)
    grid(M, [a, b], rows(c, d), lambda *q: 'inner', -.012, back=True); frame(M, a, b, c, d, -.006, -.056, 'black')
    for y in bars: grid(M, [y - .022, y + .022], rows(c, d), lambda *a: 'seal+', -.0045); box(M, (1.142, 1.187), (y - .02, y + .02), (c, d), 'black', 0)
    if top: grid(M, [a, b], [2.185, 2.225], lambda *q: 'seal+', -.0045); box(M, (1.150, 1.182), (a, b), (2.19, 2.22), 'black', 0)
def line(M, F, pts, w=.006, d=.0010, mat='gap'):
    """Joint drawn as a thin dark strip on the skin"""
    p = kit.resample(np.asarray(pts, float), Q(.08, .30, .8)); s = kit.Body(F); p = s.snap(p); n = normal(F, p); t = unit(np.gradient(p, axis=0)); a = np.cross(n, t) * w / 2; k = len(p); M.add(np.vstack([p - a + n * d, p + a + n * d]), [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], mat + '+' * (d < 0), np.vstack([n, n]))
def decal(M, name, y0, y1, z0, z1, rev, d=.0016, n=2, sheet='text'):
    """A piece of the text picture on the side; rev: this corner of the car will be mirrored, letters must still read right"""
    a, b, c, e = X.TEXT[name] if sheet != 'brand' else name; W_, H_ = (1024, 1024) if sheet != 'brand' else (512, 256); q = (c, a) if rev else (a, c); grid(M, np.linspace(y0, y1, n), np.linspace(z0, z1, 3), lambda *k: sheet, d, uv=(q[0] / W_, 1 - e / H_, q[1] / W_, 1 - b / H_))
def on_front(M, sy, name, x, w, z, h, F=None, d=.0016, n=9, sheet='text'):
    """The same on the round front of one end, x: its middle, as built"""
    a, b, c, e = X.TEXT[name] if sheet != 'brand' else name; W_, H_ = (1024, 1024) if sheet != 'brand' else (512, 256); xs = np.linspace(x + w / 2, x - w / 2, n); t = np.linspace(a, c, n) / W_; F = F or wall; p = np.vstack([REAR.lift(F, np.c_[-xs, np.full(n, q)]) for q in (z - h / 2, z + h / 2)]); m = normal(F, p); o = Mesh(); o.add(p + m * d, quads(2, n), sheet, m, np.r_[np.c_[t, np.full(n, 1 - e / H_)], np.c_[t, np.full(n, 1 - b / H_)]]); M.join(o, FLIP if sy < 0 else None)
def patch(M, x0, x1, z0, z1, mat, d, F=None, n=2):
    """Small plate on the front, x > 0, its picture from the outer edge inwards"""
    x = np.linspace(x1, x0, n); F = F or wall; p = np.vstack([REAR.lift(F, np.c_[-x, np.full(n, q)]) for q in (z0, z1)]); m = normal(F, p); t = np.linspace(0, 1, n); M.add(p + m * d, quads(2, n), mat, m, np.r_[np.c_[t, 0 * t], np.c_[t, 0 * t + 1]])
def plane(M, p, mat, n, uv=(0, 0, 1, 1)):
    """Flat plate: corners lower left, lower right, upper right, upper left as seen from its front"""
    M.add(p, [(0, 1, 2, 3)], mat, np.tile(np.array(n, float), (4, 1)), [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])
def back(M, T, mat, d):
    """The sheet of a panel once more, d behind its skin and seen from inside"""
    v, n = T.v[0], T.n[0]; M.add(v - n * d, [f for f in T.f if max(f) < len(v)], mat, -n)
def box(M, x, y, z, mat, r=.006): M.put(rbox((x[1] - x[0], y[1] - y[0], z[1] - z[0]), Q(r, 0, 0), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)), mat)
def rod(M, pts, r, mat, k=10): M.put(tube(pts, r, Q(k, 4, 3)), mat)
def section(y, k=None):
    """Outline of the roof at y, from the foot to the middle"""
    a = np.linspace(0, np.pi / 2, Q(k or 9, 4, 3)); q = np.r_[[(1.15, Z_FOOT)], np.c_[.98 + .17 * np.cos(a), 3.04 + .17 * np.sin(a)], [(.6, Z_DECK), (0, Z_DECK)]]; return kit.Body(cap).snap(np.c_[q[:, 0], np.full(len(q), y), q[:, 1]])

# ---------- parts
def side(o, y0, y1, right, wins, sign=None):
    """One side of a section between y0 and y1 (o: built for x > 0), skirt to gutter"""
    ys = {y0, y1, *(v for w in wins for v in w)} | ({v for d in DOORS for v in d} if right and y0 > 0 else set()) | ({10.25, 10.31, 10.36, Y_S, 10.46} if y1 > 10 else set()) | (set(sign[:2]) if sign else set()); doors = DOORS if right and y0 > 0 else []
    panes = [(a + u, a + v) for a, _ in doors for u, v in ((.104, .692), (.848, 1.436))] if LOD[0] == 2 else []; ys |= {v for w in panes for v in w}
    if LOD[0]: ys -= {10.25, 10.36, 10.46}
    if LOD[0] == 2: ys -= {v for d in doors for v in d} | {10.31}; far, wins = wins, []; doors = []; sign = None
    else: far = []
    ys = sorted(ys); zs = sorted({Z_BOT, Z_BELT, 2.887, *Q(*ROWS), *(sign[2:] if sign else ()), *(Z_DOOR[:1] if doors or not LOD[0] else ())}); dark = lambda y, z: any(a < y < b for a, b in far) and Z_SILL < z < Z_WIN or any(a < y < b for a, b in panes) and Z_SILL < z < 2.228
    hole = lambda y, z: any(a < y < b and Z_SILL < z < Z_WIN for a, b in wins) or any(a < y < b and Z_DOOR[0] < z < Z_DOOR[1] for a, b in doors) or bool(sign and sign[0] < y < sign[1] and sign[2] < z < sign[3])
    grid(o, ys, zs, lambda y, z: 'glass_far' if dark(y, z) else 'grey' if z < Z_GREY else 'yellow' if z < Z_BELT or y > Y_S else 'white', skip=hole)
    ends = [y for y in ys if not (doors and any(a < y < b for a, b in doors))]; t = [on(ends, 2.887), np.c_[on(ends, 2.887)[:, 0] - .007, ends, np.full(len(ends), 2.904)], np.c_[on(ends, 2.887)[:, 0] - .025, ends, np.full(len(ends), Z_TOP)], np.c_[np.full(len(ends), 1.06), ends, np.full(len(ends), Z_TOP)]]; k = len(ends)
    v = np.vstack(t); n = np.vstack([np.tile(q, (k, 1)) for q in ((1, 0, .1), (.8, 0, .6), (.1, 0, 1), (0, 0, 1))])
    for m, sel in (('white', lambda c: c <= Y_S), ('yellow', lambda c: c > Y_S))[:1 + (y1 > Y_S)]: o.add(v, [f for f in quads(4, k) if sel(v[list(f), 1].mean())], m, n)
    q = np.array([y0, 10.2, 10.4, Y_C] if y1 > 10 else [y0, y1]); x = CAP_X(q) - .035; k = len(q); o.add(np.vstack([np.c_[x, q, np.full(k, Z_TOP - .002)], np.c_[x, q, np.full(k, 2.950)]]), quads(2, k), 'gap', np.tile([1., 0, 0], (2 * k, 1)))      # dark bottom of the gutter
    if LOD[0] == 2: return
    if not LOD[0]: grid(o, sorted({y0, y1, *((10.31,) if y1 > 10 else ()), *(v for a, b in doors for v in (a - .03, b + .03))}), [Z_BOT, Z_DOOR[0] - .004, .40], lambda *a: 'under', -.02, back=True, skip=lambda y, z: z > Z_DOOR[0] - .004 and any(a - .03 < y < b + .03 for a, b in doors)); b = on([y0, y1], Z_BOT); c = on([y0, y1], Z_BOT, -.02); o.add(np.vstack([b, c]), [(0, 1, 3, 2)], 'under', np.tile([0, 0, -1.], (4, 1)))
    for a, b in wins: window(o, a, b, bars=[(a + b) / 2] if b - a > 2 else (), top=not right and a in (WINDOWS[1][0][0], WINDOWS[1][2][0]))
    if sign: window(o, *sign)
    wy = sorted({max(y0, .0), y1, *ys, *(q for a, b in wins for q in (a + .02, b - .02))} - ({v for w in wins for v in w} - {y0, y1})); grid(o, wy, rows(.36, Z_SILL + .02, Z_WIN - .02, 2.50), lambda *a: 'wall', -.055, back=True, skip=lambda y, z: any(a + .02 < y < b - .02 and Z_SILL + .02 < z < Z_WIN - .02 for a, b in wins) or any(a < y < b for a, b in doors), uv=(0, 0, 1, 1))
    if y1 > 10: z = rows(.36, Z_SILL + .02, Z_WIN - .02, 2.50); k = len(z); y = np.full(k, y1 - .001); o.add(np.r_[on(y, z, -.002), on(y, z, -.057)], quads(2, k), 'gap+', np.tile([0, 1., 0], (2 * k, 1)))      # closes the hollow of the wall towards the cab
    for a, b in doors:
        grid(o, [a, b], [Z_BOT, Z_DOOR[0]], lambda *q: 'sill', .004); frame(o, a, b, *Z_DOOR, 0, -.06, 'seal')
        if not LOD[0]: grid(o, [a, b], [Z_DOOR[0] - .010, Z_DOOR[0] + .001], lambda *q: 'gap', -.001); line(o, wall, [on(a, z)[0] for z in (Z_DOOR[0], Z_GREY)]); line(o, wall, [on(b, z)[0] for z in (Z_DOOR[0], Z_GREY)])
def flap(o, y0, y1, z=.540, upright=True):
    line(o, wall, [on(y, z)[0] for y in (y0, y1)], .012)
    for y in (y0, y1) if upright else (): line(o, wall, [on(y, q)[0] for q in (z, Z_BOT + .01)], .004)
def leaf(y0, y1, inner, rev=False):
    """One door leaf, 3 mm behind the skin; inner: +1 when its closing edge is at y1"""
    o = Mesh(); a, b = (y0 + .004, y1 - .0003) if inner > 0 else (y0 + .0003, y1 - .004); w0, w1 = (a + .100, b - .078) if inner > 0 else (a + .078, b - .100); z0, z1 = Z_DOOR[0] + .003, Z_DOOR[1] - .003; u0, u1 = 1.188, 2.228; D = -.003
    zz = rows(z0, u0, u1, z1); K = len(zz); grid(o, [a, w0, w1, b], zz, lambda *q: 'yellow', D, skip=lambda y, z: w0 < y < w1 and u0 < z < u1); p = lambda y, z, d: on(y, z, d)[0]
    for y, m in ((a, -1.), (b, 1.)): o.add(np.r_[on([y] * K, zz, D), on([y] * K, zz, -.045)], quads(2, K), 'seal', np.tile([0, m, 0], (2 * K, 1)))
    for z, m in ((z0, -1.), (z1, 1.)): o.add(np.r_[on([a, b], z, D), on([a, b], z, -.045)], quads(2, 2), 'seal', np.tile([0, 0, m], (4, 1)))
    grid(o, [a, w0, w1, b], zz, lambda *q: 'wall', -.045, back=True, skip=lambda y, z: w0 < y < w1 and u0 < z < u1, uv=(0, 0, 1, 1)); frame(o, w0, w1, u0, u1, D, -.045, 'black'); grid(o, np.linspace(w0, w1, Q(4, 2, 2)), rows(u0, u1), lambda *q: 'glass', -.008)
    if LOD[0]:
        grid(o, [w0, w1], [1.335, 1.462], lambda *q: 'white', -.0045)
        if (inner > 0) == rev: grid(o, [w0 + .03, w1 - .03], [1.205, 1.328], lambda *q: 'blue', -.0045)
        return o
    grid(o, [w0, w1], rows(u0, u1), lambda *q: 'inner', -.014, back=True)
    decal(o, 'note', w0 + .004, w1 - .004, 1.335, 1.462, rev, -.0065, sheet='note'); grid(o, [w0 + .004, w1 - .004], [1.335, 1.40, 1.462], lambda *q: 'blind', -.0135, back=True)      # white notice on every pane, a blue one under it on the leaf nearer the front (photo 100)
    if (inner > 0) == rev: decal(o, 'door', w0 + .03, w1 - .03, 1.205, 1.328, rev, -.0065, sheet='note'); grid(o, [w0 + .03, w1 - .03], [1.205, 1.265, 1.328], lambda *q: 'blind', -.0135, back=True)
    q = [b - .005, b] if inner > 0 else [a, a + .005]; grid(o, q, zz, lambda *q: 'seal', D + .0008)      # rubber closing edge
    e = (b - .030 if inner > 0 else a + .030); c = on(e, 1.435, D)[0]; v, f, n = lathe([(0, .014), (.020, .014), (.026, .010), (.026, -.004)], 14); o.add(v, f, 'red', at=c); return o
def nose(o, front):
    """Cab end, half of it (x > 0): yellow shell, glass, black band with its lamp unit, grey bumper. Both ends are the same but for the names of the lamps"""
    B, BB = (kit.Body(F, **Q(*FINE)) for F in (wall, bumper)); fine = not LOD[0]; glass = Q('glass', 'glass', 'glass_far'); e, g = (lambda *p: B.edge(None, p)), (lambda *p: BB.edge(None, p)); V = View((.8, .9, .35)); VW = View((.25, .95, .25)); VS = View((1, .25, 0))
    s = lambda z: tuple(on(Y_C, z)[0]); sb = lambda z: tuple(SIDE.lift(bumper, [(Y_C, z)])[0]); f = lambda x, z: tuple(REAR.lift(wall, [(-x, z)])[0])
    top = e(s(2.900), (1.150, 10.62, Z_TOP), (1.071, 10.73, 2.91), (.995, 10.85, 2.91), (.926, 10.90, 2.907), (.70, 10.949, 2.905), (.35, 10.99, 2.905), (0, 11.0, 2.905)); mid1 = e((0, 11.0, 2.905), (0, 11.25, 2.80), (0, 11.469, 2.710)); q = f(.9113, 1.190)
    gt = e((0, 11.469, 2.710), (.30, 11.464, 2.710), (.60, 11.44, 2.708), (.80, 11.409, 2.706), (.884, 11.392, 2.698)); ws = e((.884, 11.392, 2.698), (.891, 11.492, 2.52), (.896, 11.616, 2.22), (.905, 11.748, 1.82), (.910, 11.824, 1.42), q); wl = e(q, (.912, 11.862, 1.04), (.913, 11.868, .972))
    gb = e((.913, 11.868, .972), (.80, 11.89, .972), (.60, 11.927, .975), (.30, 11.959, .976), (0, 11.967, .977)); mid2 = e((0, 11.967, .977), (0, 12.0, .757))
    low = e((0, 12.0, .757), (.35, 11.99, .756), (.70, 11.95, .750), (.90, 11.88, .745), (1.0, 11.78, .742), (1.075, 11.614, .738), (1.122, 11.19, .722), s(Z_GREY + .002)); c1 = e(s(Z_GREY + .002), s(.95), s(Z_SILL)); wb = e(s(Z_SILL), (1.081, 11.0, 1.195)); wk = e((1.081, 11.0, 1.195), (.985, 11.690, .962)); cg = e((.985, 11.690, .962), (.976, 11.713, 1.02), (.970, 11.679, 1.32), (.965, 11.598, 1.72), (.971, 11.48, 2.12), (.976, 11.362, 2.390))
    wt = e((.976, 11.362, 2.390), (1.03, 11.18, 2.452), (1.10, 10.9, 2.468), s(2.466)); c2 = e(s(2.466), s(2.7), s(2.85), s(2.900))
    T = Mesh(); B.panel(T, 'yellow', V, B.loop(top, mid1, gt, ws, wl, gb, mid2, low, c1, wb, wk, cg, wt, c2), wall='gap+', turn=fine); o.join(T)
    if LOD[0] < 2: back(o, T, 'dash', .0125)
    div = e(q, f(.45, 1.190), f(0, 1.190)); G = B.loop(gt, ws, div, e(f(0, 1.190), (0, 11.71, 2.22), (0, 11.469, 2.710))); side_glass = B.loop(wb, wk, cg, wt, e(s(Z_SILL), s(1.8), s(2.466)))
    for L, v, m in ((G, VW, Q('glass_screen', 'glass_screen', 'glass_far_end')), (side_glass, VS, glass)):
        T = Mesh(); B.panel(T, m, v, L, wall='gap+', off=Q(-.005, 0, 0), turn=fine); o.join(T)
        if fine: back(o, T, 'inner', .008)
        if LOD[0] < 2: B.band(o, Q('seal+', 'seal', ''), L, v, Q(.003, 0, 0), .030, off=Q(-.0012, .003, 0))
    # black band under the windscreen; the lamp unit lies in it behind clear glass (photos 77, 85): outside a small square, amber over red, inside the head lamp
    x0, x1, z0, z1 = .492, .874, 1.012, 1.146; U = np.array([f(*c) for c in fillet([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], .016, 3)]); U = kit.resample(np.vstack([U, U[:1]]), .045)[:-1]; U = B.orient(U, VW); n = normal(wall, np.array([f(.68, 1.08)]))[0]; r = '_front' if front else ''; main = 'lamp_head' if front else 'lamp_reverse'
    if LOD[0]:
        B.panel(o, 'mask', VW, B.loop(div, e(f(0, 1.190), (0, 11.967, .977)), gb, wl), turn=False); D = Q(0, .004, .008); patch(o, x0, x1, z0, z1, 'bezel', D, n=5); patch(o, .516, .738, 1.026, 1.132, main, D + .003, n=3); patch(o, .764, .852, 1.026, 1.080, 'lamp_brake' + r, D + .003); patch(o, .786, .830, 1.031, 1.075, 'lamp_tail' + r, D + .006); patch(o, .764, .852, 1.088, 1.132, 'lamp_indicator', D + .003)
    else:
        B.panel(o, 'mask', VW, B.loop(div, e(f(0, 1.190), (0, 11.967, .977)), gb, wl), holes=[U]); B.panel(o, 'lens', VW, U, turn=False, gap=.006, off=-.003); kit.pocket(o, U - n * .004, -n, .052, 'bezel', 'bezel')
        patch(o, .764, .852, 1.088, 1.132, 'lamp_indicator', -.0535); patch(o, .764, .852, 1.026, 1.080, 'lamp_brake' + r, -.0535); patch(o, .762, .854, 1.0795, 1.0885, 'black', -.0515); patch(o, .516, .738, 1.026, 1.132, main, -.0535, n=4); v, q_, m = lathe([(0, .006), (.016, .005), (.0235, 0)], 14, axis=1); o.add(v, q_, 'lamp_tail' + r, m, at=np.array(f(.808, 1.050)) - n * .0525)
        line(o, wall, [f(.462, 1.178), f(.462, 1.000)], .004)
    # bumper: middle, corner, side
    bot = [(0, 11.95, .370), (.35, 11.935, .366), (.52, 11.915, .364)]; b2 = [(.52, 11.915, .364), (.714, 11.883, .361), (.90, 11.82, .352), (.994, 11.675, .336)]; b3 = [(.994, 11.675, .336), (1.038, 11.507, .314), (1.099, 11.017, .265), sb(.225)]
    J1, J2 = (.525, 11.97, .751), (1.030, 11.675, .738); up = [g((0, 12.0, .755), (.35, 11.99, .754), J1), g(J1, (.70, 11.95, .748), (.90, 11.88, .743), (1.0, 11.78, .740), J2), g(J2, (1.075, 11.5, .736), (1.122, 11.19, .720), sb(Z_GREY))]; dn = [g(*bot), g(*b2), g(*b3)]
    p = np.vstack(dn); p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-4]]; p = np.vstack([p[:-1:Q(1, 5, 9)], p[-1:]]); p[:, 0] = np.minimum(p[:, 0], 1.139); k = len(p);      # within 1.14: the wheels may swing through it, unseen o.add(np.vstack([p * (0, 1, 1), p]), quads(2, k), 'under+', np.tile([0, 0, -1.], (2 * k, 1)))
    jf, js, je = g(J1, (.52, 11.94, .55), (.52, 11.915, .364)), g(J2, (1.01, 11.675, .55), (.994, 11.675, .336)), g(sb(Z_GREY), sb(.45), sb(.225)); m0 = g((0, 12.0, .755), (0, 11.98, .5), (0, 11.95, .370))
    for L, v in ((BB.loop(up[0], jf, dn[0], m0), REAR), (BB.loop(up[1], js, dn[1], jf), View((.6, .8, 0))), (BB.loop(up[2], je, dn[2], js), View((1, .3, 0)))): BB.panel(o, Q('grey+', 'grey', 'grey'), v, L, depth=.03, wall='gap+', turn=fine)
    for F, L in ((bumper, (jf, js, je)), (wall, (low, gt, ws, wl, gb, div, wb, wk, cg, wt, c1, c2))) if fine else ((wall, (low,)),):      # dark strip behind an open joint
        for b in L: line(o, F, np.vstack([b[:-1:4], b[-1:]]) if len(b) > 12 else b, .034, -.0135)
    if LOD[0] == 2: return
    line(o, cap, [(x, y, z + .004) for x, y, z in ((0, 10.990, 2.911), (.35, 10.985, 2.911), (.70, 10.950, 2.912), (.926, 10.905, 2.914), (.990, 10.855, 2.918), (1.068, 10.735, 2.922), (1.105, 10.60, 2.926))], .030, -.0135)
    if LOD[0]: line(o, bumper, jf, .008, .002); line(o, bumper, js, .008, .002); return
    for x, z in ((.45, .570), (.59, .575)):      # bolts beside the joints
        c = REAR.lift(bumper, [(-x, z)])[0]; v, h, n = lathe([(0, .006), (.011, .006), (.017, .004), (.017, -.004)], 12, axis=1); o.add(v, h, 'seal', at=c)
    line(o, bumper, [SIDE.lift(bumper, [(y, .575 + (y - 10.6) * .016)])[0] for y in (10.62, 11.0, 11.55)])
def roof(o, last=True):
    """Roof of an end section: straight pieces and the cap over the cab, half of it"""
    for a, b in zip(ROOF_JOINTS, ROOF_JOINTS[1:]): bow_roof(o, a + (Q(.002, 0, 0) if a > Y_END else 0), b - Q(.002, 0, 0))
    B = kit.Body(cap, **{**Q(*FINE), **Q(dict(tol=.0012, deg=3.5, longest=.25), {}, {})}); e = lambda *p: B.edge(None, p); y = ROOF_JOINTS[-1]; S = section(y)
    foot = e((1.15, y, Z_FOOT), (1.138, 10.42, Z_FOOT), (1.105, 10.60, 2.926), (1.068, 10.735, 2.922), (.990, 10.855, 2.918), (.926, 10.905, 2.914), (.70, 10.950, 2.912), (.35, 10.985, 2.911), (0, 10.990, 2.911)); mid = e((0, 10.990, 2.911), (0, 10.69, 3.118), (0, 10.42, 3.195), (0, y, Z_DECK)); arch = e(*S[::-1])
    B.panel(o, 'roof', View((.55, .45, .70)), B.loop(foot, mid, arch), wall='gap', turn=not LOD[0])
def bow_roof(o, a, b):
    p, q = section(a), section(b); n = normal(cap, p); k = len(p); o.add(np.vstack([p, q]), quads(2, k), 'roof', np.vstack([n, n]))
    if LOD[0]: return
    for s, r, m in ((a, p, -1.), (b, q, 1.)): v = r.copy(); w = r - n * .012; o.add(np.vstack([v, w]), quads(2, k), 'gap', np.tile([0, m, 0], (2 * k, 1)))
    u = section((a + b) / 2) - n * .010; u0, u1 = u.copy(), u.copy(); u0[:, 1], u1[:, 1] = a - .003, b + .003; o.add(np.vstack([u0, u1]), quads(2, k), 'gap+', np.vstack([n, n]))
def bulkhead(M, y, s):
    """End wall of a section with the way through, looks along s; the bellows hide it from outside"""
    z = [Z_BOT, .47, Z_GREY, 1.8, 2.62, 2.887]; r = section(3., 6)[::-1]; z = z if not LOD[0] else [Z_BOT, Z_GREY, 1.8, 2.887]; p = np.r_[np.c_[on(np.full(len(z), 3.), z)[:, 0], z], [(1.115, Z_TOP), (1.115, Z_FOOT)], r[::-1][:, [0, 2]]]; a = np.r_[p, (p * (-1, 1))[::-1][1:]]; b = np.c_[np.clip(a[:, 0], -.80, .80), np.clip(a[:, 1], .36, 2.36)]; k = len(a); v = np.r_[np.c_[a[:, 0], np.full(k, y), a[:, 1]], np.c_[b[:, 0], np.full(k, y), b[:, 1]]]
    M.add(v, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], 'rubber+', np.tile([0, s, 0.], (2 * k, 1)))
def low_floor(M, y0, y1, z, x=1.12, mat='floor'):
    """Floor in pieces no longer than its picture"""
    for a, b in zip(*(lambda q: (q[:-1], q[1:]))(np.linspace(y0, y1, math.ceil((y1 - y0) / 1.25) + 1))):
        for s in (-1, 1): plane(M, [(min(0, s * x), a, z), (max(0, s * x), a, z), (max(0, s * x), b, z), (min(0, s * x), b, z)], mat, (0, 0, 1), (0, 0, x / 1.27, .9))
def ceiling(M, y0, y1):
    """Its edge follows the shell of the cab"""
    W = lambda y: min(1.162, on(y, 2.46)[0, 0] - (.03 if y > 10.4 else .022)) / 1.162; q = np.array([(1.162, 2.46), (1.10, 2.555), (.98, 2.60), (0, 2.60)]); n = unit([(-1, 0, 0), (-.8, 0, -.6), (-.2, 0, -1), (0, 0, -1)]); u = np.array([0, .07, .16, .84])
    for a, b in zip(*(lambda t: (t[:-1], t[1:]))(np.linspace(y0, y1, math.ceil((y1 - y0) / 1.40) + 1))):
        t = np.linspace(0, 1, 9); v = wall(np.c_[q[0, 0] * (W(a) + (W(b) - W(a)) * t), a + (b - a) * t, np.full(9, 2.46)]); assert (v < -.014).all(), f'ceiling comes through the shell between {a:.2f} and {b:.2f}: {v.max():.3f}'
        for s in (-1, 1): M.add(np.r_[np.c_[q[:, 0] * s * W(a), np.full(4, a), q[:, 1]], np.c_[q[:, 0] * s * W(b), np.full(4, b), q[:, 1]]], quads(2, 4), 'ceiling' + '+' * (y0 > 10), np.tile(n * (s, 1, 1), (2, 1)), np.r_[np.c_[np.zeros(4), u], np.c_[np.ones(4), u]]); box(M, sorted((s * .44, s * .58)), (a + .08, b - .08), (2.583, 2.602), 'lamp_inside', 0)
RND = np.random.default_rng(15)
def seat(M, x, y, z, s):
    """Seat on a floor at z, the passenger looks along s: pale shell, dark blue cloth, steel hoop on the back (photo 85)"""
    if LOD[0]:
        tilt = np.array([[1, 0, 0], [0, 1, -.13 * s], [0, .13 * s, 1]]); box(M, (x - .215, x + .215), sorted((y - s * .29, y + s * .21)), (z, z + .46), 'pod', 0); M.put(rbox((.43, .035, .64), 0), 'shell', R=tilt, at=(x, y - s * .235, z + .72)); v, f, n = rbox((.385, .03, .54), 0); M.add(v, f, 'cloth', n, R=tilt, at=(x, y - s * .210, z + .74)); return
    box(M, (x - .15, x + .15), (y - .17, y + .15), (z, z + .39), 'pod', 0); box(M, (x - .215, x + .215), sorted((y - s * .29, y + s * .21)), (z + .385, z + .425), 'shell', .015); Rx = np.array([[1, 0, 0], [0, 1, -.13 * s], [0, .13 * s, 1]]); c = np.array([x, y - s * .235, z + .72])
    def cloth(size, at, R=None): v, f, n = rbox(size, .02); uv = grain(v, n, 'cloth'); uv = uv + RND.uniform(0, 1, 2) * (1 - np.ptp(uv, 0)) - uv.min(0); M.add(v, f, 'cloth', n, uv, R=R, at=at)
    cloth((.405, .40, .05), (x, y, z + .445)); M.put(rbox((.43, .035, .64), .015), 'shell', R=Rx, at=c); cloth((.385, .04, .54), c + (0, s * .030, .02), Rx)
    rod(M, [c + (-.115, -s * .036, .26), c + (-.115, -s * .052, .40), c + (-.085, -s * .058, .475), c + (0, -s * .060, .50), c + (.085, -s * .058, .475), c + (.115, -s * .052, .40), c + (.115, -s * .036, .26)], .011, 'steel', 5)
def poles(M, ys, x, y0, y1, z=.36):
    [rod(M, [(x, y, z), (x, y, 2.60)], .017, 'pole', 7) for y in ys]; rod(M, [(x, y0, 1.98), (x, y1, 1.98)], .016, 'pole', 7); [rod(M, [(x, y, 1.98), (x, y, 2.60)], .012, 'pole', 6) for y in (y0 + .02, y1 - .02)]
def inside(M, front):
    """Passenger room and cab of one end, y outwards, d: side opposite the doors, before the front end is turned; low floor .36, over the end bogie .62"""
    d = -1 if front else 1; low_floor(M, Y_END, 7.72, .362); low_floor(M, 7.72, 10.36, .62); low_floor(M, 10.36, 11.55 if front else 11.62, .62, .93); plane(M, [(1.12, 7.72, .36), (-1.12, 7.72, .36), (-1.12, 7.72, .62), (1.12, 7.72, .62)], 'pod', (0, -1, 0)); ceiling(M, Y_END, 10.36); ceiling(M, 10.36, 10.58); ceiling(M, 10.58, 10.90); ceiling(M, 10.90, 11.36)
    for i, y in enumerate((2.95, 3.75, 4.62, 5.42, 6.35, 7.15)): [seat(M, d * x, y, .362, 1 if i % 2 == 0 else -1) for x in (.90, .45)]      # opposite the doors
    for y, s in ((4.85, 1), (5.62, -1)): seat(M, -d * .90, y, .362, s)
    for y, s in ((8.15, -1), (8.98, 1), (9.83, -1)): [seat(M, x, y, .62, s) for x in (-.90, -.45, .45, .90)]
    poles(M, (4.48, 5.98), -d * .62, 4.46, 6.00); [rod(M, [(-d * .62, y, .36), (-d * .62, y, 2.60)], .017, 'pole', 7) for y in (2.72, 7.68)]; poles(M, (8.56, 9.42), .24, 7.80, 10.1, .62); poles(M, (8.56, 9.42), -.24, 7.80, 10.1, .62)
    if LOD[0]:      # only what the windows show from 25 m
        if front: box(M, (-1.10, 1.10), (10.34, 10.37), (.62, .66), 'wall'); box(M, (-1.10, 1.10), (10.34, 10.37), (.66, 1.32), 'wall'); box(M, (-1.13, 1.13), (10.34, 10.37), (2.30, 2.50), 'wall'); box(M, (-.80, .80), (11.05, 11.62), (.62, 1.40), 'desk'); box(M, (.06, .54), (10.46, 10.56), (.95, 1.88), 'seat'); box(M, (.06, .54), (10.50, 10.98), (.62, 1.10), 'seat')
        else: box(M, (-.84, .84), (11.60, 11.70), (.62, 1.435), 'dash', 0); box(M, (-.80, .80), (11.64, 11.735), (1.435, 1.535), 'ledge', 0); box(M, (-.75, .75), (11.00, 11.56), (.61, .71), 'pod', 0); [seat(M, x, 11.24, .70, -1) for x in (-.52, 0, .50)]
        return
    if front:
        box(M, (-1.10, 1.10), (10.34, 10.37), (.62, .66), 'wall', 0); box(M, (-1.10, 1.10), (10.34, 10.37), (.66, 1.32), 'wall', 0); [box(M, (x - .025, x + .025), (10.335, 10.375), (1.32, 2.50), 'black', 0) for x in (-1.08, -.36, .36, 1.08)]; box(M, (-1.10, 1.10), (10.34, 10.37), (2.30, 2.50), 'wall', 0)
        q = np.array([(11.70, .90), (11.70, 1.10), (11.56, 1.17), (11.36, 1.40), (11.26, 1.50), (11.14, 1.55), (11.02, 1.54), (10.97, 1.46), (11.02, 1.20), (11.10, .90)])[::-1]; k = len(q); x = np.interp(q[:, 1], [1.1, 1.5], [.84, .74]); v = np.r_[np.c_[x, q], np.c_[-x, q]]; M.add(v, [(a, (a + 1) % k, k + (a + 1) % k, k + a) for a in range(k)] + [tuple(range(k - 1, -1, -1)), tuple(range(k, 2 * k))], 'desk')      # hood of the driver's desk (photos 38, 100)
        box(M, (-.78, .78), (11.12, 11.60), (.62, .95), 'desk', .02); box(M, (.10, .42), (11.36, 11.40), (1.30, 1.47), 'black', .01)
        box(M, (.62, 1.08), (10.335, 10.375), (1.32, 2.30), 'wall', 0); rod(M, [(.88, 10.45, 1.56), (.88, 10.45, 1.90), (.88, 10.45, 1.94)], [.055, .055, .025], 'red', 12); box(M, (.855, .905), (10.42, 10.48), (1.935, 1.99), 'black', .006); box(M, (.80, .96), (10.375, 10.40), (1.62, 1.66), 'black', 0)
        X0 = .30; box(M, (X0 - .16, X0 + .16), (10.60, 10.86), (.62, .98), 'pod', .02); M.put(kit.pillow((.50, .48, .12), 4, 3, (X0, 10.74, 1.04)), 'seat'); M.put(kit.pillow((.48, .12, .66), 4, 3, (X0, 10.50, 1.38)), 'seat'); M.put(kit.pillow((.28, .09, .18), 4, 3, (X0, 10.48, 1.775)), 'seat')      # x turns over with the front end
    else:
        box(M, (-.84, .84), (11.60, 11.68), (.62, 1.44), 'dash', 0); [box(M, q, (11.64, 11.735), (1.435, 1.535), 'ledge', .008) for q in ((-.80, -.012), (-.002, .80))]
        box(M, (-.75, .75), (11.05, 11.42), (.61, .70), 'pod', 0)
        for x in (-.52, 0, .50): seat(M, x, 11.24, .70, -1)
        for x in (-.70, .70): seat(M, x, 10.62, .62, 1)
def sign(M, front, strip):
    """Dot sign behind the top of the windscreen with a pale bar under it, x both ways. The strip changes with the offset of the picture (n / 8)"""
    y = lambda z, d: float(NOSE(z)) - d; n = unit([0, 1, .5]); name = 'sign_front' if front else 'sign_rear'
    if LOD[0] == 2: x = np.linspace(.66, -.66, 5); t = np.linspace(0, 1, 5); M.add(np.r_[[(a, y(2.452, -.012) - bow(a), 2.452) for a in x], [(a, y(2.600, -.012) - bow(a), 2.600) for a in x]], quads(2, 5), name, np.tile(n, (10, 1)), np.r_[np.c_[t, 0 * t + 1 - (strip + 1) / 8], np.c_[t, 0 * t + 1 - strip / 8]]); return
    p = lambda x, z0, z1, d: [(x, y(z0, d), z0), (-x, y(z0, d), z0), (-x, y(z1, d), z1), (x, y(z1, d), z1)]; plane(M, p(.872, 2.378, 2.625, .150), 'mask+', n); x = np.linspace(-.872, .872, 13); M.add(np.r_[np.c_[x, np.full(13, y(2.625, .150)), np.full(13, 2.625)], np.c_[x, [y(2.700, .030) - bow(a) for a in x], np.full(13, 2.700)]], quads(2, 13), 'mask+', np.tile(unit([0, .6, -.8]), (26, 1))); plane(M, p(.66, 2.452, 2.600, .1475), name, n, (0, 1 - (strip + 1) / 8, 1, 1 - strip / 8)); box(M, (-.80, .80), (y(2.365, .165), y(2.365, .135)), (2.345, 2.380), 'white', .004)
    x = np.linspace(-.88, .88, 13); M.add(np.r_[np.c_[x, np.full(13, 11.60), np.full(13, 1.180)], np.c_[x, [y(1.180, .024) - bow(a) for a in x], np.full(13, 1.180)]], quads(2, 13), 'dash', np.tile([0, 0, 1.], (26, 1)))      # ledge at the foot of the windscreen, hides the lamp boxes
    if front: x = np.linspace(-.80, .80, 9); z = 2.045 + .05 * (x / .8) ** 2; v = np.r_[np.c_[x, [y(q, .16) - bow(a) * .5 for q, a in zip(z, x)], z], np.c_[x, [y(2.36, .16) - bow(a) * .5 for a in x], np.full(9, 2.36)]]; M.add(v, quads(2, 9), 'blind+', np.tile(n, (18, 1)))      # sun blind, let down a little (photos 38, 100)
def boxes(o):
    """Roof equipment of one end, half widths estimated except the first: light boxes with dark lids that stand over, louvres, clasps (photos 82, 85). What lies on top (fans, hatches, cables) no photo shows: estimates"""
    z = Z_DECK - .02
    for x, y0, y1, h in ((.78, 8.100, 9.950, .195), (.70, 7.500, 8.020, .177), (.70, 5.650, 6.490, .132), (.74, 3.000, 5.600, .172)): box(o, (-x, x), (y0, y1), (z, z + .02 + h), 'kit', .008)
    box(o, (-.82, .82), (8.070, 9.985), (3.406, 3.430), 'lid', .004); box(o, (-.77, .77), (2.98, 5.330), (3.383, 3.408), 'lid', .004); box(o, (-.72, .72), (7.49, 8.03), (3.388, 3.398), 'lid', .003)
    if LOD[0] == 2: return
    flat = lambda x0, x1, y0, y1, h, m, uv=(0, 0, 1, 1): plane(o, [(x1, y0, h), (x1, y1, h), (x0, y1, h), (x0, y0, h)], m, (0, 0, 1), uv)
    plane(o, [(.34, 9.9525, 3.255), (-.34, 9.9525, 3.255), (-.34, 9.9525, 3.375), (.34, 9.9525, 3.375)], 'hatch', (0, 1, 0), (0, 0, 1, .36)); flat(-.55, .55, 5.74, 6.40, 3.3465, 'hatch', (0, 0, 1, .9)); [flat(x - .27, x + .27, y - .27, y + .27, 3.4315, 'fan') for x, y in ((0, 8.52), (0, 9.52))]; [flat(-.60, .60, a, b, 3.4095, 'hatch', (0, 0, 1, .9)) for a, b in ((3.22, 3.76), (4.52, 5.06))]
    for s in (-1, 1):
        for a, b, x, t in ((8.30, 9.05, .7825, 3.375), (9.15, 9.80, .7825, 3.375), (3.15, 4.05, .7425, 3.36), (4.25, 5.15, .7425, 3.36)): plane(o, [(s * x, (a, b)[s < 0], 3.255), (s * x, (b, a)[s < 0], 3.255), (s * x, (b, a)[s < 0], t), (s * x, (a, b)[s < 0], t)], 'hatch', (s, 0, 0), (0, 0, 1, .36))
    for a, b in ((2.40, 3.02), (5.58, 5.67), (6.47, 7.52), (8.00, 8.12)): [rod(o, [(x, a, 3.228), (x, b, 3.228)], .016, 'arm', 6) for x in (-.36, -.30, .33)]      # cables from box to box
    if LOD[0]: return
    box(o, (-.37, .37), (9.948, 9.956), (3.375, 3.385), 'seal', 0); box(o, (-.22, .22), (8.88, 9.16), (3.426, 3.4345), 'lid', .003); box(o, (-.62, .62), (3.86, 4.42), (3.404, 3.420), 'lid', .004); [box(o, (x - .05, x + .05), (y - .008, y + .008), (3.418, 3.428), 'seal', 0) for x in (-.4, .4) for y in (3.92, 4.36)]
    for y in (8.52, 9.52): v, f, n = lathe([(.262, -.003), (.268, .0045), (.284, .0045), (.290, -.003)], 28, axis=2); o.add(v, f, 'lid', at=(0, y, 3.4300))      # rims of the fans
    for x, y, h in ((.62, 7.62, 3.398), (-.62, 7.90, 3.398), (.55, 5.45, 3.3645)): v, f, n = lathe([(0, .030), (.045, .030), (.055, .020), (.030, .012), (.030, -.004)], 12, axis=2); o.add(v, f, 'kit', at=(x, y, h))      # small air caps
    for s in (-1, 1):
        for y in (8.16, 9.10, 9.88): box(o, (s * .785 - .012, s * .785 + .012), (y - .02, y + .02), (3.25, 3.40), 'seal', .003)
        for y in (3.4, 4.6, 5.9, 7.7): box(o, sorted((s * .70, s * .82)), (y - .03, y + .03), (z, 3.235), 'seal', 0)      # feet
def end_section(sy, brand):
    """Front (sy -1) or rear end section, without the doors; brand collects everything that names somebody: the operator's rings and the round stickers beside them"""
    M = Mesh(); F = sy < 0
    for sx in (1, -1):
        o = Mesh(); rev = sx * sy < 0; right = sx < 0; side(o, Y_END, Y_C, right, WINDOWS[sx]); D = lambda *a, **k: decal(o, *a, **k)
        if not LOD[0]:
            flap(o, 8.300, 10.270)
            for y in (8.62, 9.28, 9.95): grid(o, [y - .03, y + .03], [.528, .552], lambda *a: 'seal', .0012)      # hinges
            if right:
                for q in ((4.59, 4.75), (7.86, 8.01)): c = on(sum(q) / 2, 2.6125)[0]; box(o, (c[0] - .01, c[0] + .006), q, (2.545, 2.680), 'bezel', .003); [grid(o, (q[0] + .012, q[1] - .012), (z, z + .008), lambda *a: 'gap', .0068) for z in np.arange(2.56, 2.668, .017)]
                flap(o, 7.800, 7.970, .500); h = (10.28, 10.45, .760, .950)
            else: h = (8.190, 8.350, .850, 1.000)
            for a, b in (((h[0], h[2]), (h[1], h[2])), ((h[1], h[2]), (h[1], h[3])), ((h[1], h[3]), (h[0], h[3])), ((h[0], h[3]), (h[0], h[2]))): line(o, wall, [on(*a)[0], on(*b)[0]], .005)
            c = on(2.450, .330)[0]; box(o, (c[0] - .01, c[0] + .004), (2.41, 2.49), (.300, .360), 'seal', .003)      # latch near the joint
            for n, a, b, z0, z1 in {(1, -1): (('run', 4.0, 6.6, .40, .66), ('run2', 6.9, 9.2, .30, .52), ('drip', 2.6, 5.4, 2.46, 2.88), ('chips', 8.4, 10.2, .24, .50)), (1, 1): (('run2', 3.4, 6.1, .44, .66), ('run', 7.2, 10.1, .32, .60), ('drip', 6.0, 9.4, 2.46, 2.88), ('chips2', 2.4, 3.9, .24, .48)),
                    (-1, -1): (('run', 8.0, 10.4, .34, .64), ('drip', 4.8, 7.8, 2.46, 2.88), ('chips2', 8.3, 10.2, .24, .46)), (-1, 1): (('run2', 7.9, 10.3, .40, .66), ('run', 4.5, 6.0, .42, .64), ('drip', 8.05, 10.35, 2.46, 2.88), ('chips', 2.36, 2.8, .24, .60))}[sx, sy]: D(n, a, b, z0, z1, rev, .0022)
            if F and not right: D('number', 8.82, 8.98, .845, .915, rev)
        if F: b = Mesh(); y, z, w = (8.90, 1.000, .150) if not right else (10.68, .860, .125); decal(b, (24, 10, 276, 170), y - w / 2, y + w / 2, z - w * .317, z + w * .317, rev, Q(.0016, .003, .008), sheet='brand'); place(brand, b, sx, sy)
        if F and right and LOD[0] < 2: b = Mesh(); decal(b, 'seals', 10.61, 10.75, .940, 1.012, rev, Q(.0016, .003, 0)); place(brand, b, sx, sy)
        place(M, o, sx, sy)
    o = Mesh(); nose(o, F); roof(o); q = [on(Y_C, z)[0] for z in np.linspace(.24, 2.84, 14)]; line(o, wall, q, .006, Q(.001, .002, .004)); line(o, wall, q, .050, -.0135)
    if not LOD[0]: line(o, wall, [on(y, Z_GREY - .003)[0] for y in (Y_C - .15, Y_C)], .004)
    if LOD[0] < 2: c = on(10.414, 2.195)[0]; box(o, (c[0] - .008, c[0] + .004), (10.388, 10.440), (2.125, 2.265), 'seal', .004); o.put(rbox((.014, .036, .115), Q(.006, 0, 0), c + (.006, 0, 0)), 'lamp_indicator')      # side lamp
    for sx in (1, -1): place(M, o, sx, sy)
    o = Mesh(); boxes(o); sign(o, F, 1 if F else 5)
    if LOD[0] < 2: inside(o, F)
    box(o, (-1.13, 1.13), (Y_END, 10.60), (.30, .355), 'under', 0); box(o, (-.95, .95), (10.59, 11.62), (Q(.40, .40, .35), .62), 'under', 0); box(o, (-.42, .42), (10.62, 10.92), (.235, .41), 'under', .01); [box(o, sorted((s * .31, s * .56)), (10.76, 10.82), (.15, .36), 'under', .012) for s in (-1, 1)]; box(o, (-.16, .10), (10.90, 11.08), (.25, .41), 'arm', .015); box(o, (-.05, .05), (11.05, 11.80), (.29, .41), 'under', .01); box(o, (-.11, .11), (11.72, 11.84), (.27, .39), 'arm', .02)      # flaps before the wheels, coupling bar and its head (photo 77)
    for y in (3.1, 5.0, 7.0): box(o, (-.72, .72), (y - .55, y + .55), (.215, .32), 'under', .01)
    M.join(o, FLIP if F else None)
    bulkhead(M, sy * Y_END, -sy)
    if LOD[0] < 2: on_front(M, sy, 'number', -.687, .186, .855, .093, d=Q(.0016, .003, 0), n=Q(9, 3, 2)); on_front(brand, sy, 'seals', .305, .262, .866, .140, d=Q(.0016, .003, 0), n=Q(9, 4, 2))
    on_front(brand, sy, (24, 10, 276, 170), .630, .292, .866, .185, d=Q(.0016, .003, .010), n=Q(9, 5, 3), sheet='brand')
    if LOD[0]: return M
    for n, x, w, z, h in (('scuff', .10, .80, .53, .24),) if F else (('scuff2', .05, .90, .52, .24),): on_front(M, sy, n, x, w, z, h, bumper, .0022)
    if F:
        on_front(M, sy, 'card', -.05, .235, 1.545, .176, d=-.014, n=3, sheet='note'); on_front(M, sy, 'small', .62, .20, 1.27, .05, d=-.014, n=3, sheet='note'); on_front(M, sy, 'note', -.62, .20, 1.30, .10, d=-.014, n=3, sheet='note')
        v, f, n = lathe([(0, .010), (.02, .010), (.055, .004), (.055, -.02)], 16, axis=2); M.add(v, f, 'seal', at=(0, -10.69, 3.121)); rod(M, [(0, -10.69, 3.12), (.0, -10.62, 3.30)], .003, 'seal', 5)
    for x in (-1, 1): rod(M, [(F * .04 + x * a, sy * y, z) for a, y, z in ((.014, 11.11, 2.850), (.022, 11.12, 2.885), (.070, 11.13, 2.980))], .006, 'aerial', 6)      # the two short aerials
    return M
def middle():
    M = Mesh()
    for sx in (1, -1):
        for sy in (1, -1):
            o = Mesh(); rev = sx * sy < 0; up = (.045, 1.565, 2.500, 2.752) if (sx, sy) == (-1, -1) else None; side(o, 0, Y_MID, False, [(0, 1.565)], up)
            if LOD[0]:
                if up and LOD[0] == 1: grid(o, [.05, 1.56], [2.505, 2.747], lambda *a: 'mask', -.030)
                if LOD[0] == 1 and sy > 0: line(o, wall, [on(0, z)[0] for z in (Z_SILL, Z_WIN)], .044, .004, 'seal')
                place(M, o, sx, sy); continue
            grid(o, [0, .022], rows(Z_SILL + .02, Z_WIN - .02), lambda *a: 'seal+', -.0045); flap(o, .365, 1.220, .486, sy > 0); c = on(1.65, .33)[0]; box(o, (c[0] - .01, c[0] + .004), (1.61, 1.69), (.300, .360), 'seal', .003)
            if up: grid(o, [.05, 1.56], [2.505, 2.747], lambda *a: 'mask', -.050)
            if sx > 0 and sy < 0: decal(o, 'number', .02, .16, .965, 1.035, rev)
            decal(o, ('run', 'run2')[sy > 0], .2, 1.7, .34 + .05 * sx, .56 + .05 * sx, rev, .0022); decal(o, 'drip', .3, 1.75, 2.46, 2.86, rev, .0022) if not up else None; place(M, o, sx, sy)
    o = Mesh(); bow_roof(o, 0, .0 + Y_MID)
    for sx in (1, -1):
        for sy in (1, -1): place(M, o, sx, sy)
    box(M, (-1.13, 1.13), (-Y_MID, Y_MID), (.30, .355), 'under', 0); box(M, (-.45, .45), (-1.70, -.62), (Z_DECK - .02, 3.39), 'kit', .008); box(M, (-.48, .48), (-1.72, -.60), (3.385, 3.40), 'lid', .003)
    [bulkhead(M, s * Y_MID, s) for s in (1, -1)]
    if LOD[0] == 2: return M
    low_floor(M, -Y_MID, Y_MID, .362); ceiling(M, -Y_MID, Y_MID); box(M, (-.80, .80), (-Y_END - .05, Y_END + .05), (.335, .360), 'under', 0)      # the floor goes on through the bellows
    for s in (-1, 1): box(M, sorted((s * .37, s * 1.13)), (-1.40, 1.40), (.36, .64), 'pod', .01); [seat(M, s * .88, y, .64, f) for y, f in ((-1.12, 1), (-.40, -1), (.40, 1), (1.12, -1))]; poles(M, (-.76, .76), s * .42, -1.7, 1.7, .64)
    return M
def bellows(i):
    """One of three rings of three narrow upright folds between the sections, at 0, 18 cm long; the browser turns them by 1/4, 2/4 and 3/4 of the bend"""
    L = (Y_END - Y_MID) / 3
    if LOD[0] == 2:      # one ring stands for all three
        z = np.array([Z_BOT + .01, 1.6, 2.90]); s = section(3.)[1:, [0, 2]]; a = np.r_[np.c_[[1.17, 1.18, 1.135], z], s - .02]; a = np.r_[a, (a * (-1, 1))[::-1][1:]]; k = len(a); t = unit(np.gradient(a, axis=0)); n = np.c_[t[:, 1], 0 * a[:, 0], -t[:, 0]]; M = Mesh(); M.add(np.vstack([np.c_[a[:, 0], np.full(k, e * 1.52 * L), a[:, 1]] for e in (-1, 1)]), quads(2, k), 'fold', np.vstack([n, n]), np.tile([.5, .5], (2 * k, 1))); return M
    w = (L + .006) / 3; y, r = np.array([(k * w - 1.5 * w + a * w, d) for k in range(3) for a, d in Q(((0, .085), (.30, .032), (.42, .021), (.58, .021), (.70, .032)), ((0, .085), (.5, .021)), ())] + [(1.5 * w, .085)]).T; z = Q(np.r_[Z_BOT + .01, .47, Z_GREY, 1.6, 2.62, 2.90], np.r_[Z_BOT + .01, Z_GREY, 1.8, 2.90], 0); s = section(3., 5); a = np.r_[np.c_[np.interp(z, [.2, .7, 2.4, 2.9], [1.186, 1.2, 1.2, 1.165]), z], s[2:, [0, 2]]]; a = np.r_[a, (a * (-1, 1))[::-1][1:]]
    t = unit(np.gradient(a, axis=0)); out = np.stack([t[:, 1], -t[:, 0]], -1); m = len(a); P = np.array([np.c_[(a - out * d)[:, 0], np.full(m, v), (a - out * d)[:, 1]] for v, d in zip(y, r)]); dr = np.gradient(r) / np.gradient(y); N = unit(np.array([np.c_[out[:, 0], np.full(m, q), out[:, 1]] for q in dr])); u = np.array([np.c_[np.full(m, 1 - (d - .021) / .064), np.linspace(0, 1, m)] for d in r]); M = Mesh(); M.add(P.reshape(-1, 3), quads(*P.shape[:2]), 'fold+', N.reshape(-1, 3), u.reshape(-1, 2))
    if LOD[0]: return M      # near: the ring has two sides ('fold+'), or from 2.5 m sky shows through the far one above the way through
    c = np.array([(-.80, .355), (-.80, 2.36), (.80, 2.36), (.80, .355)])      # lining of the way through
    for p, q in zip(c, c[1:]): n = np.array([0, 0, 0.]); n[[0, 2]] = -unit([(p + q)[0] / 2, ((p + q)[1] / 2 - 1.36)]); k = np.linspace(-L / 2, L / 2, 7); v = np.array([(*(e - n[[0, 2]] * .03 * (j % 2))[:1], b, (e - n[[0, 2]] * .03 * (j % 2))[1]) for j, b in enumerate(k) for e in (p, q)]); M.add(v, quads(7, 2), 'fold', np.tile(n, (14, 1)), np.array([(.25 + .45 * (1 - j % 2), e) for j in range(7) for e in (0, 1)]))
    return M
def wheel():
    """Dark all over, only the running face shines"""
    M = Mesh(); v, f, _ = lathe(Q([(0, .050), (.09, .050), (.10, .034), (.215, .030), (.235, .052), (.288, .052), (R_WHEEL, .040), (R_WHEEL + .002, -.012), (R_WHEEL + .020, -.024), (R_WHEEL + .020, -.040), (.235, -.050), (0, -.050)], [(0, .045), (R_WHEEL, .040), (R_WHEEL + .002, -.012), (R_WHEEL + .020, -.024), (R_WHEEL + .020, -.040), (0, -.050)], 0), Q(28, 16, 0)); v, f, n, _ = kit.facet(v, f)
    if (n[np.abs(v[:, 0] - .05).argmin()] @ (1, 0, 0)) < 0: f = [q[::-1] for q in f]; n = -n
    run = [abs(np.hypot(*v[list(q)].mean(0)[1:]) - R_WHEEL) < .006 and -.02 < v[list(q)].mean(0)[0] < .045 for q in f]; [M.add(v, [q for q, r in zip(f, run) if r == k], m, n) for k, m in ((False, 'wheel'), (True, 'tread'))]; return M
def bogie():
    """Frame, axle boxes and magnetic brakes about the pivot, z over the rail. Hidden by the skirts: sizes are estimates"""
    M = Mesh()
    for x in (-.62, .62): box(M, (x - .06, x + .06), (-1.30, 1.30), (.24, .36), 'brake', .01); [box(M, (x - .08, x + .08), (y - .12, y + .12), (.20, .40), 'brake', .015) for y in (-AXLE, AXLE)]
    box(M, (-.62, .62), (-.16, .16), (.17, .33), 'brake', .01); [box(M, (x - .05, x + .05), (-.42, .42), (.075, .15), 'brake', .01) for x in (-.475, .475)]
    [box(M, (x - .012, x + .012), (y - .02, y + .02), (.14, .28), 'under', 0) for x in (-.475, .475) for y in (-.3, .3)]      # hangers of the brakes
    [box(M, sorted((np.sign(x) * .44, np.sign(x) * .64)), (y - .03, y + .03), (.24, .28), 'under', 0) for x in (-1, 1) for y in (-.3, .3)]
    return M
def axle():
    """Both wheels and what joins them, about the axle"""
    M, w = Mesh(), wheel(); [M.join(w, np.block([[np.diag([s, s, 1.]), np.array([[s * (GAUGE / 2 + .012)], [0], [0]])], [np.zeros((1, 3)), 1]])) for s in (1, -1)]; rod(M, [(-.62, 0, 0), (.62, 0, 0)], .055, 'under', 12); return M
PIVOT, ARM, FORK = np.array([0, .35, 3.453]), 1.814, 2.195; ROD, HOLD = np.array([0, .860, 3.500]), np.array([0, .1763, -.0607])      # foot of the thin rod; its upper end from the knee, at a wire of 5.80: so its length stays the same within 1.5 mm at every height
def pan_angles(wire):
    """Lower and upper arm over the level (radians) so that the strip touches a wire at this height, the head straight over the middle of the car; None: lowered"""
    if wire is None: return math.radians(2.5), math.radians(.5), 0.
    h = wire - .055 - PIVOT[2]; a = np.radians(np.linspace(2, 70, 6801)); s = (h - ARM * np.sin(a)) / FORK; ok = np.abs(s) < 1; a, b = a[ok], np.arcsin(s[ok]); y = PIVOT[1] + ARM * np.cos(a) - FORK * np.cos(b); i = np.abs(y).argmin(); return float(a[i]), float(b[i]), float(y[i])
def rod_angle(wire): a, b, _ = pan_angles(wire); d = pan_angles(5.80)[1] - b; c, s = math.cos(d), math.sin(d); q = PIVOT + ARM * np.array([0, math.cos(a), math.sin(a)]) + (0, c * HOLD[1] - s * HOLD[2], s * HOLD[1] + c * HOLD[2]) - ROD; return math.atan2(q[2], q[1])
def pan_turn(wire):
    """Rotation about x of pan_lower, pan_upper, pan_head, pan_rod in the running file, 0 at a wire of 5.80"""
    (a, b, _), (a0, b0, _) = pan_angles(wire), pan_angles(5.80); return a0 - a, b - b0 + a - a0, b0 - b, rod_angle(5.80) - rod_angle(wire)
def pantograph(col, up, name):
    move = lambda o, at: Mesh().join(o, np.block([[np.eye(3), np.array(at, float)[:, None]], [np.zeros((1, 3)), 1]])); own = lambda o, n, at, up, base=(0, 0, 0): finish(move(o, at), name(n), col, at, up, base)
    a, b, _ = pan_angles(5.80); M = Mesh(); z = PIVOT[2]; dx = .42; full = LOD[0] < 2
    for x in (-dx, dx): rod(M, [(x, .10, z - .06), (x, 1.30, z - .06)], .025, 'arm'); [box(M, (x - .05, x + .05), (y - .05, y + .05), (Z_DECK - .02, z - .08), 'insulator', .008) for y in (.18, 1.22)]
    [rod(M, [(-dx, y, z - .06), (dx, y, z - .06)], .025, 'arm') for y in (.18, .35, .86, 1.30)]
    if full: rod(M, [(-.20, .35, z), (.20, .35, z)], .035, 'arm'); [box(M, (x - .02, x + .02), (.30, .40), (z - .08, z + .02), 'arm', .004) for x in (-.17, .17)]; [box(M, sorted((s * .022, s * .045)), (.82, .90), (z - .08, z + .075), 'arm', .004) for s in (-1, 1)]
    finish(M, name('pan_base'), col, (0, 0, 0), up, (0, 0, 0)); K = PIVOT + ARM * np.array([0, math.cos(a), math.sin(a)]); low = Mesh(); d = np.array([0, math.cos(a), math.sin(a)]); rod(low, [d * 0, d * (ARM * .5), d * ARM], [.052, .048, .042], 'arm', 14)
    if full: rod(low, [d * ARM + (-.20, 0, 0), d * ARM + (.20, 0, 0)], .028, 'arm')
    low = own(low, 'pan_lower', PIVOT, up); u = np.array([0, -math.cos(b), math.sin(b)]); o = Mesh()
    for s in (-1, 1):
        rod(o, [(s * .13, 0, 0), u * FORK + (s * .54, 0, 0)], [.022, .016], 'arm')
        if not LOD[0]: rod(o, [(s * .13, 0, 0), u * FORK * .30 + (s * .04, 0, .0)], .008, 'arm', 6); rod(o, [u * FORK * .30 + (s * .04, 0, 0), u * FORK * .34 + (s * .13, 0, 0), u * FORK * .345 + (s * (.13 + .41 * .345), 0, 0)], .008, 'arm', 6)
    if not LOD[0]: rod(o, [u * FORK * .30 + (-.045, 0, 0), u * FORK * .30 + (.045, 0, 0)], .012, 'arm', 6)
    rod(o, [(-.16, 0, 0), (.16, 0, 0)], .022, 'arm')
    rod(o, [(0, 0, 0), HOLD], .022, 'arm')
    rod(o, [u * FORK + (-.60, 0, 0), u * FORK + (.60, 0, 0)], .014, 'arm'); o = own(o, 'pan_upper', K, low, PIVOT)
    H = K + u * FORK; h = Mesh(); q = [(-.86, -.150), (-.79, -.060), (-.70, .010), (-.60, .040), (.60, .040), (.70, .010), (.79, -.060), (.86, -.150)]
    for y in (-.13, .13):
        for e in (q[:4], q[4:]): c = np.array([(x, y, zz) for x, zz in e]); rod(h, kit.spline(c, 5) if not LOD[0] else c if full else c[[0, 1, 3]] if e[0][0] < 0 else c[[0, 2, 3]], .010, 'arm', 6)
        box(h, (-.61, .61), (y - .020, y + .020), (.028, .055), 'carbon', .004)
    for x in (-.54, .54): box(h, (x - .015, x + .015), (-.15, .15), (-.016, .032), 'arm', .003)
    own(h, 'pan_head', H, o, K); r = Mesh(); rod(r, [(0, 0, 0), K + HOLD - ROD], .014, 'arm'); own(r, 'pan_rod', ROD, up); assert abs(H[2] + .055 - 5.80) < 1e-3
def mirror():
    M = Mesh()
    if LOD[0]: rod(M, [(-1.032, -11.245, 2.42), (-1.10, -11.240, 2.385), (-1.32, -11.222, 2.375), (-1.375, -11.205, 2.16)], .016, 'yellow'); M.put(rbox((.150, .080, .350), 0, (-1.318, -11.150, 2.163)), 'black'); M.put(rbox((.075, .060, .165), 0, (-1.025, -11.255, 2.485)), 'yellow'); return M
    M.put(rbox((.075, .060, .165), .018, (-1.025, -11.255, 2.485)), 'yellow'); rod(M, kit.spline([(-1.032, -11.245, 2.42), (-1.032, -11.245, 2.390), (-1.10, -11.240, 2.385), (-1.32, -11.222, 2.375), (-1.375, -11.215, 2.330), (-1.375, -11.205, 2.16)], 5), .013, 'yellow'); M.put(kit.pillow((.155, .085, .365), 5, 4, (-1.318, -11.150, 2.163)), 'black'); plane(M, [(-1.383, -11.1065, 2.005), (-1.253, -11.1065, 2.005), (-1.253, -11.1065, 2.320), (-1.383, -11.1065, 2.320)], 'mirror', (0, 1, 0)); return M
def wiper(x0, x1, z1, top, foot):
    """Arms and blade lie 3 cm in front of the glass"""
    g = lambda x, z, d=.030: (lambda p: p + normal(wall, p) * d)(REAR.lift(wall, [(-abs(x), z)]))[0] * (np.sign(x) or 1, -1, 1); M = Mesh()
    for d in Q((-.012, .022), (.005,), ()): rod(M, [g(x0 + d, 1.10), g(x0 + (x1 - x0) * .5 + d, 1.10 + (z1 - 1.10) * .5), g(x1 + d, z1)], .007, 'seal', 6); rod(M, [g(x0 + d, 1.10, -.012), g(x0 + d, 1.10, .036)], .013, 'seal', 8)
    rod(M, [g(*q, .014) for q in (top, ((top[0] + foot[0]) / 2, (top[1] + foot[1]) / 2), foot)], .009, 'seal', 6); box_at = g(x1, z1, .022); M.put(rbox((.05, .03, .05), Q(.006, 0, 0), box_at), 'seal'); return M

def shade():
    """Red of the roughness picture is the occlusion of the glb (tex_articulado.INSIDE); Blender itself does not use it"""
    t = bpy.data.materials['l15_skin'].node_tree; g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])
def materials():
    m = kit.mat; m('l15_skin', tex='l15_c.webp', nrm='l15_n.webp', orm='l15_orm.webp', k=X.SLOPE); shade(); m('l15_glass', (.003, .004, .004), .015, alpha=.80); m('l15_glass_screen', (.003, .004, .004), .015, alpha=.62); m('glass_inside', (.003, .004, .004), .05, alpha=.16); m('l15_lens', (.10, .10, .102), .02, alpha=.12); m('l15_text', tex='l15_text_c.webp', rough=.45, clip=True); m('l15_note', tex='l15_text_c.webp', rough=.45); m('l15_brand', tex='l15_brand_c.webp', rough=.4, clip=True)
    for n, q in (('l15_glass', .2), ('l15_glass_screen', .2), ('glass_inside', .05)): bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = q      # less reflection: in the photos the panes are nearly black
    RED, AMBER, WARM = (1, .02, .012), (1, .22, .01), (1, .86, .62)
    for n, c, r, e, st in (('head', (.62, .63, .63), .14, WARM, 6), ('reverse', (.17, .175, .18), .30, WARM, 6), ('tail', (.10, .004, .004), .2, RED, 1.0), ('tail_front', (.10, .004, .004), .2, RED, 1.0), ('brake', (.09, .004, .004), .2, RED, 1.0), ('brake_front', (.09, .004, .004), .2, RED, 1.0), ('indicator_left', (.085, .028, .006), .2, AMBER, .6), ('indicator_right', (.085, .028, .006), .2, AMBER, .6), ('inside', (.36, .36, .34), .4, (1, .93, .80), .8)): m('lamp_' + n, c, r, emit=e)['lit_strength'] = float(st)
    for n in ('lamp_head', 'lamp_reverse'): t = bpy.data.materials[n].node_tree; g = t.nodes.new('ShaderNodeTexImage'); g.image = kit.image('l15_lamp_c.webp', 'sRGB'); t.links.new(g.outputs[0], t.nodes['Principled BSDF'].inputs['Emission Color'])
    for n in ('sign_front', 'sign_rear'): s = m(n, tex='l15_sign_c.webp', rough=.6); t = s.node_tree; i = t.nodes['Principled BSDF'].inputs; t.links.new(next(q for q in t.nodes if q.type == 'TEX_IMAGE').outputs[0], i['Emission Color']); i['Emission Strength'].default_value = s['lit_strength'] = .15
DOOR_TURN = 86.      # degrees; the leaves swing inwards about their outer edge. No photo shows an open door: estimate
def build(col, lod=0):
    """One level, all pieces as they move: articulado > middle > front, rear and the bellows (turn about z at their joint) > doors, bogies > axles; middle > bogie_2, pantograph. Names as in NOTES.md, in the walk's file with the level behind them"""
    global RND
    LOD[0] = lod; RND = np.random.default_rng(15); n_ = lambda n: f'{n}_{lod}' if n[:5] == 'brand' else f'articulado_{n}_{lod}'; Z0 = (0, 0, 0); root = kit.empty(f'articulado_LOD{lod}', col, Z0); O = lambda M, n, at=Z0, up=None, base=Z0: finish(M, n_(n), col, at, up, base); mid = O(middle(), 'middle', Z0, root, None); part = {0: (mid, Z0)}
    for sy, n in ((-1, 'front'), (1, 'rear')):
        b = Mesh(); at = (0, sy * JOINT, 0); sec = O(end_section(sy, b), n, at, mid); part[sy] = sec, at; O(b, 'brand_trams' + '_rear' * (sy > 0), at, sec, at)
        for i, (a, c) in enumerate(DOORS if lod < 2 else (), 1):
            m = (a + c) / 2
            for k, (u, v, inner) in enumerate(((a, m, 1), (m, c, -1)), 1): y = u + .024 if inner > 0 else v - .024; o = O(place(Mesh(), leaf(u, v, inner, sy > 0), -1, sy), f'door_{n}{i}_{k}', (-(HW - .032), sy * y, 0), sec, at); o['open_degrees'] = DOOR_TURN * inner * sy * -1.
        for i in range(3) if lod < 2 else (1,): y = sy * (Y_MID + (i + .5) * (Y_END - Y_MID) / 3); O(Mesh().join(bellows(i), np.block([[np.eye(3), np.array([[0], [y], [0]])], [np.zeros((1, 3)), 1]])), f'bellows_{n}{i + 1}', at, mid)
    if lod < 2:
        B, A = bogie(), axle(); move = lambda o, at: Mesh().join(o, np.block([[np.eye(3), np.array(at, float)[:, None]], [np.zeros((1, 3)), 1]]))
        for i, s in enumerate((-1, 0, 1), 1):
            y = s * BOGIE; g = O(move(B, (0, y, 0)), f'bogie_{i}', (0, y, 0), *part[s])
            for a, e in ((-1, 'front'), (1, 'rear')): at = (0, y + a * AXLE, R_WHEEL); w = O(move(A, at), f'wheel_{i}_{e}', at, g, (0, y, 0)); w['wheel_radius'] = R_WHEEL
    pantograph(col, mid, n_); at = (0, -JOINT, 0)
    if lod < 2: O(mirror(), 'mirror', at, part[-1][0], at); O(wiper(-.31, -.795, 1.70, (-.793, 2.054), (-.795, 1.277)), 'wiper_r', at, part[-1][0], at); O(wiper(.326, .706, 1.737, (.622, 2.105), (.774, 1.360)), 'wiper_l', at, part[-1][0], at)
    return root
def short(col):
    """The running files have the plain names: front, door_front1_1, brand_trams ..."""
    for o in col.objects: o.name = 'articulado' if o.type == 'EMPTY' else o.name.removeprefix('articulado_')[:-2]
def pose(col, front=0., rear=0., bogies=(0., 0., 0.), doors=0., wire=5.80, roll=0.):
    """Degrees, in both files the same numbers as rotation.y (sections, bellows, bogies, doors) and rotation.x (wheels, pantograph) of three.js"""
    import re; O = {o.name.removeprefix('articulado_'): o for o in col.objects}; O = {re.sub(r'_[012]$', '', n) if 'LOD' in ' '.join(x.name for x in col.objects if x.type == 'EMPTY') else n: o for n, o in O.items()}
    for n, o in O.items():
        if n in ('front', 'rear'): o.rotation_euler[2] = math.radians(front if n == 'front' else rear)
        elif n[:7] == 'bellows': o.rotation_euler[2] = math.radians((front if 'front' in n else rear) * int(n[-1]) / 4)
        elif n[:5] == 'bogie': o.rotation_euler[2] = math.radians(bogies[int(n[-1]) - 1])
        elif n[:5] == 'door_': o.rotation_euler[2] = math.radians(o['open_degrees'] * doors)
        elif n[:6] == 'wheel_': o.rotation_euler[0] = -math.radians(roll)
    for n, a in zip(('pan_lower', 'pan_upper', 'pan_head', 'pan_rod'), pan_turn(wire)): O[n].rotation_euler[0] = a
    bpy.context.view_layer.update(); return O
MOST, BEND, SWING = (120000, 25000, 6000), 24., 14.5      # triangles per level; largest turn of a joint and of an end bogie under its section, degrees
def check(col, lod):
    """Sizes against the data sheet [C]; then what moves: wheels, pantograph, doors, joints, bogies; loose pieces and faces that look the wrong way"""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree
    O = pose(col); me = {n: o for n, o in O.items() if o.type == 'MESH'}; at = lambda n: np.array([me[n].matrix_world @ v.co for v in me[n].data.vertices]); P = {n: at(n) for n in me}; V = np.concatenate([P[n] for n in ('front', 'middle', 'rear')]); s = np.ptp(V, 0); top = max(P[n][:, 2].max() for n in ('front', 'rear')); tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in me.items()}
    print(f'LEVEL {lod} SIZE long %.3f (24.020) wide %.3f (2.400) high %.3f (3.430)' % (s[1], s[0], top)); print('TRIANGLES', sum(tri.values()), tri); print('DRAW CALLS', sum(len(o.data.materials) for o in me.values())); assert sum(tri.values()) < MOST[lod], f'{sum(tri.values())} triangles'
    assert abs(s[1] - 24.02) < (.02, .04, .08)[lod] and abs(s[0] - 2.4) < .015 and abs(top - 3.43) < .012, s; assert abs(P['front'][:, 1].max() - (LONG - BOGIE)) < .05, 'nose +Y'; bad = []; ok = lambda c, t: c or bad.append(t)
    text = lambda m: m.name in ('l15_brand',); ok(not [n for n, o in me.items() if n[:5] != 'brand' and any(text(m) for m in o.data.materials)], 'brand picture outside brand_*')
    if lod < 2:
        polys = lambda n: [tuple(p.vertices) for p in me[n].data.polygons]; tree = lambda n: BVHTree.FromPolygons(at(n).tolist(), polys(n)); mid = lambda n, i, p: p[list(me[n].data.polygons[i].vertices)].mean(0); doors = [n for n in me if n[:5] == 'door_']; ok(P[doors[0]][:, 0].min() > 1.1 and P['mirror'][:, 0].min() > 0 and abs(P['bogie_1'][:, 1].mean()) < .01, 'frame: doors at x > 0, first bogie at 0')
        for n in me:
            if n[:6] == 'wheel_': p = np.array([v.co for v in me[n].data.vertices]); ok(abs(np.hypot(p[:, 1], p[:, 2]).max() - R_WHEEL - .02) < .001 and abs(at(n)[:, 2].min() + .02) < .004, f'{n} not round its axle')
        print('PANTOGRAPH wire, then degrees: pan_lower, pan_upper, pan_head, pan_rod; top of the strips')
        for wire in (*np.arange(5.4, 6.31, .1), None):
            pose(col, wire=wire); h = at('pan_head'); t = h[:, 2].max(); tip = me['pan_rod'].matrix_world @ Vector(tuple((PIVOT + ARM * np.array([0, math.cos(pan_angles(5.8)[0]), math.sin(pan_angles(5.8)[0])]) + HOLD - ROD) * (-1, -1, 1))); hold = me['pan_upper'].matrix_world @ Vector(tuple(HOLD * (-1, -1, 1))); print('  ', 'down' if wire is None else f'{wire:.1f}', *(f'{math.degrees(a):7.2f}' for a in pan_turn(wire)), f'{t:.3f}'); ok(wire is None or abs(t - wire) < .004, f'strip at {t:.3f}, wire {wire}'); ok((tip - hold).length < .003, f'rod off by {(tip - hold).length:.4f} at {wire}'); ok(np.ptp(h[h[:, 2] > t - .02][:, 1]) > .2, 'head not level')
        l = kit.loose(col, .012); ok(not l, f'loose, lowered: {l}'); pose(col)
        seen = {n: [f for f in polys(n) if not (np.abs(P[n][list(f), 0]).max() <= 1.14 and P[n][list(f), 2].max() <= .66)] for n in ('front', 'middle', 'rear')}      # floor and plates inside the walls, under 66 cm: hidden, wheels, bogie frames and door feet may go through them
        shell = lambda n: BVHTree.FromPolygons(at(n).tolist(), seen[n]); cm = lambda n, i, p: p[list(seen[n][i])].mean(0); body = {n: (shell(n), at(n)) for n in ('front', 'rear')}
        for k in (.15, .3, .5, .75, 1.):
            pose(col, doors=k); T = {n: tree(n) for n in doors}
            for n in doors:
                b, still = body[n.split('_')[1][:-1]]; own = at(n); h = np.array(me[n].matrix_world.translation); far = lambda p: np.hypot(*(p - h)[:2]) > .06; sec = n.split('_')[1][:-1]; hit = [cm(sec, i, still).round(2).tolist() for i, j in b.overlap(T[n]) if far(mid(n, j, own)) and far(cm(sec, i, still))]; ok(not hit, f'{n} at {k} cuts its section {len(hit)} times, {hit[:4]}'); ok(not [m for m in doors if m > n and T[m].overlap(T[n])], f'{n} meets another leaf at {k}')
        for a in (BEND, -BEND):
            for f, r in ((a, a), (a, -a)): pose(col, front=f, rear=r); m = shell('middle'); [ok(not (h := m.overlap(shell(n))), f'{n} cuts the middle section at {f}, {r}: {[cm("middle", i_, at("middle")).round(2).tolist() for i_, _ in h[:4]]}') for n in ('front', 'rear')]
        for a in (SWING, -SWING):
            pose(col, bogies=(a, a / 2, a))
            for i, n in ((1, 'front'), (2, 'middle'), (3, 'rear')): t = shell(n); [ok(not (h := t.overlap(tree(q))), f'{q} cuts {n} at {a}: {[cm(n, i_, at(n)).round(2).tolist() for i_, _ in h[:3]]}') for q in (f'bogie_{i}', f'wheel_{i}_front', f'wheel_{i}_rear')]
        pose(col)
    print('LOOSE', *(l := kit.loose(col, (.005, .005, .015)[lod])), sep='\n  ')      # far level: decals and signs stand 1 cm proud of the coarse skin, unseen from there; ok(not l, 'loose pieces')
    try: print('FACING', *kit.facing(col), sep='\n  ')
    except AssertionError as x: bad.append(str(x))
    assert not bad, f'level {lod}\n' + '\n'.join(bad)
def write(objs, name):
    """glb with every lamp dark: colour black, but the picture of the head lamp stays; how strong each one burns is in userData.lit_strength"""
    import json, struct
    for m in bpy.data.materials:
        if m.name[:5] == 'lamp_': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.
    for o in bpy.data.objects: o.select_set(o in objs)
    f = HERE / 'cache/articulado/new' / name; f.parent.mkdir(parents=True, exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n])
    for m in g['materials']:
        if m['name'][:5] == 'lamp_': m['emissiveFactor'] = [0, 0, 0]; m.get('extensions', {}).pop('KHR_materials_emissive_strength', 0)
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:]); kit.pack(f)
    for m in bpy.data.materials:
        if m.name[:5] == 'lamp_': m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.
    print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 8e6
if __name__ == '__main__':
    import os; os.environ.setdefault('CYCLES_CONCURRENT_STATES_MAX', '1048576'); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; quick = '--quick' in a
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    materials(); C = []; wrong = []
    for lod in range(3):
        c = bpy.data.collections.new(f'level{lod}'); bpy.context.scene.collection.children.link(c); build(c, lod); C.append(c)
        try: check(c, lod)
        except AssertionError as x: wrong.append(str(x)); print('WRONG', x)
    if not quick: write([o for c in C for o in c.objects], 'levels.glb')
    short(C[0]); f = HERE / 'articulado_stage'; f.mkdir(exist_ok=True)
    if not quick: write(list(C[0].objects), 'articulado.glb')
    bpy.ops.wm.save_as_mainfile(filepath=str(f / 'part.blend'), compress=True); print('WROTE', f / 'part.blend')
    if not quick:
        for o in C[0].objects: o.name = 'near ' + o.name
        short(C[1]); write(list(C[1].objects), 'articulado_light.glb')
    assert not wrong, '\n'.join(wrong)
