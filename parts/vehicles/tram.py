# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lisbon tram of line 28E, "Remodelado" (series 541-585, rebuilt 1995-96), as in 2022: paint, inside, moving parts, three levels.
Origin on top of the rail under the middle of the wheelbase, front to -Y, x > 0 is the tram's left; doors in use and steps are on the right (x < 0).
The two ends have the same shape, so every end is built once and turned by 180 degrees. Sizes: section "Tram 28E" in NOTES.md, points in cache/tram/cams.json.
    blender -b --factory-startup -P parts/vehicles/tram.py -- [--draft] [--lod N] [--stage=x,y,heading]
Writes cache/tram/new/tram_parked.glb (not with --draft); after a look in the browser (cache/tram/tools/close.mjs) copy it to out/tram.glb. Also writes tram_stage/part.blend (other levels: lod1.blend, lod2.blend). Pictures first: tex_tram.py. Each surface has a name (yellow, white, oak ...); finish() gives it its place in the one big picture."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import bpy, kit, tex_tram as X
from mathutils import Matrix
from kit import Mesh, lathe, quads, rbox, spline, sweep, tube, unit
LOD = [0]; LODS = 3

GAUGE, AXLE, R_WHEEL, WIRE = .900, .9905, .355, 5.80      # wire: height used for the raised pole, estimate
HW, YS, Y0, R_END, XS = 1.189, 2.64, 4.080, 1.28, .975    # half width, end of the flat side, foremost point of the wall, radius of the end, its seam to the door post
Z_BOT, Z_BEAD, Z_SILL, Z_RAIL, Z_SOFF, Z_EDGE, Z_TOP = .620, 1.081, 1.480, 1.540, 2.587, 2.810, 3.208
Z_APR, Z_CREASE, Z_BELT, Z_LET = .605, .850, 1.585, 2.646    # end: apron bottom, crease, dark strip, letterboard
PITCH, POLE, FLOOR = .808, 3.85, .75
TURN = np.diag([-1., -1, 1, 1])

# ---------- surfaces: every name has its place in the picture tram_c / tram_n / tram_orm; only glass, lamps, signs and letters are materials of their own
GRAIN = {'wood', 'oak', 'slats', 'gear', 'under', 'cream', 'seat'}; WITHIN = dict(wood='oak', white='white_in', yellow='yellow_in'); OWN = {'glass', 'lamp_head', 'lamp_side', 'lamp_tail', 'lamp_turn', 'lamp_inside', 'lens', 'sign', 'text', 'brand'}
class Mesh(Mesh):
    """Collector of kit.py; surfaces with a grain get (along, across) in metres when they are added: along is the longest side of the piece"""
    count_pieces = 0
    def add(s, v, f, mat, n=None, uv=None, **k):
        if mat in GRAIN and uv is None:
            p = np.asarray(v, float).reshape(-1, 3); a = int(np.argmax(np.ptp(p, 0))) if mat != 'slats' else 1; Mesh.count_pieces += 1; o = p.sum(1) - p[:, a]; q = np.c_[p[:, a] + 1.37 * Mesh.count_pieces, o]
            if n is None: v, f, n, _ = kit.facet(v, f); p = np.asarray(v); q = np.c_[p[:, a] + 1.37 * Mesh.count_pieces, p.sum(1) - p[:, a]]
            uv = q
        return super().add(v, f, mat, n, uv, **k)
def placed(M, piv=(0, 0, 0)):
    """Give every face its place in the picture, by where it is on the tram (paint, roof, dark red) or by its grain. Returns a collector with its turning point piv at 0"""
    V, U, N = np.concatenate(M.v), np.concatenate(M.uv), np.concatenate(M.n); O = Mesh(); by = {}
    for q, m in zip(M.f, M.m):
        m = kit.SWAP.get(m, m)
        if m is None: continue
        if m == 'gear' and N[list(q), 2].mean() > .85: m = 'gear_top'
        if m in WITHIN:      # what looks into the car gets its place among the surfaces that stand in the shade of the roof
            a = V[list(q)].mean(0); a[1] = np.sign(a[1]) * max(abs(a[1]) - 2.5, 0); m = WITHIN[m] if unit(a[:2]) @ N[list(q), :2].mean(0) < -.45 else m
        c = V[list(q)].mean(0) if m in ('yellow', 'white', 'maroon', 'roof') else None; k = 0
        if m == 'roof': pass
        elif m == 'wood': k = int(V[list(q)][:, 2].mean() < 1.70)      # bottom rails: the worn half of the strip
        elif c is not None: e = abs(c[1]) > 3.63 or (abs(c[0]) < .93 and abs(c[1]) > 3.4); k = 2 * e + int(c[1] > 0 if e else c[0] < 0)
        by.setdefault((m, k), []).append(q)
    g = np.clip(np.c_[(V[:, 0] + V[:, 1] + 5.6) / 11.2, (V[:, 2] - .5) / 3], 0, 1)      # panes: one picture of smears laid over the whole car
    tri = lambda t, L: np.abs((t / L + 1) % 2 - 1) * L      # folded, so a strip never ends
    for (m, k), F in by.items():
        ix = np.unique(np.concatenate([np.array(q) for q in F])); at = np.full(len(V), -1); at[ix] = np.arange(len(ix)); v, u, f = V[ix], U[ix], [tuple(at[list(q)]) for q in F]; p = v * (-1, -1, 1) if k & 1 else v
        if m == 'glass': u = g[ix]
        if m not in OWN:
            if m in X.CELL: u = np.tile(X.cell(m), (len(v), 1))
            else:
                x0, y0, w, h = X.REG[m + '2' * (m in ('yellow', 'white') and k & 1)]
                if m[:4] == 'pic_': q = np.c_[u[:, 0] * w, (1 - u[:, 1]) * h]
                elif m == 'roof': q = np.c_[(p[:, 1] + 4.16) * 350, (1.24 - p[:, 0]) * 350]
                elif m in X.Z: a = X.PX * (R_END * (np.arctan2(p[:, 0], -(p[:, 1] + Y0 - R_END)) + T_SEAM) if k & 2 else 5.85 + p[:, 1]); q = np.c_[a if m != 'maroon' else tri(a, w), (X.Z[m] - p[:, 2]) * X.PX]
                else: h = h // 2 if m == 'wood' else h; y0 += h * k if m == 'wood' else 0; s = dict(wood=760, oak=760, slats=427).get(m, X.PX); q = np.c_[tri(u[:, 0] * s, w), np.clip(u[:, 1], 0, 1) * h if m == 'slats' else tri(u[:, 1] * s, h)]
                q = np.clip(q, 1, (w - 1, h - 1)) + (x0, y0); u = np.c_[q[:, 0] / X.W, 1 - q[:, 1] / X.H]
        super(Mesh, O).add(v - np.asarray(piv), f, 'tram_' + (m if m in OWN else 'skin'), N[ix], u)
    return O
def finish(M, name, col, piv=(0, 0, 0), parent=None):
    O = placed(M, piv); kit.SWAP.clear(); o = O.obj(f'tram_{name}_{LOD[0]}', col, tuple(piv), parent, ground=None); kit.SWAP.update(SWAPS[LOD[0]]); return o
SWAPS = {0: {}, 1: {'lens': None}, 2: {'lens': None, 'glass': 'glass_far', 'lamp_inside': 'white_far'}}

# ---------- where things are: each function takes (along, height, outwards) and gives points
def end_at(s, z, d=0., low=0.):
    """On the round end: s = angle from the middle, low: 1 at the crease, where the sides are 34 mm further in"""
    s = np.asarray(s, float); x = (R_END + d) * np.sin(s); return np.stack(np.broadcast_arrays(x * (1 - .035 * low), -(Y0 - R_END + (R_END + d) * np.cos(s)), z), -1)
def side_at(y, z, d=0.): return np.stack(np.broadcast_arrays(HW + np.asarray(d), y, z), -1)
def lean(z): return np.interp(z, [Z_BOT, Z_BEAD, Z_SILL, 9], [-.046, -.028, 0, 0])      # the panels under the windows go in towards the bottom
A, B = np.array([1.082, -2.734]), np.array([.966, -3.522]); DL = np.linalg.norm(B - A); DU = (B - A) / DL; DN = np.array([-DU[1], DU[0]])      # line of the door, from the saloon to the end
def door_at(t, z, d=0.): t, z, d = np.broadcast_arrays(np.asarray(t, float), z, d); return np.concatenate([A + t[..., None] * DU + d[..., None] * DN, z[..., None]], -1)
T_SEAM = np.arcsin(XS / R_END)
def flat_at(a, b):
    """Plane between two angles of the end: along runs from 0 to 1"""
    p, q = end_at(a, 0)[:2], end_at(b, 0)[:2]; u = (q - p) / np.linalg.norm(q - p); n = np.array([u[1], -u[0]]); L = np.linalg.norm(q - p)
    return (lambda t, z, d=0.: (lambda t, z, d: np.concatenate([p + t[..., None] * u + d[..., None] * n, z[..., None]], -1))(*np.broadcast_arrays(np.asarray(t, float), z, d))), L
def fascia(n=30):
    """Plan of the letterboard and the roof edge, from the middle of the side to the middle of the end"""
    c = spline([(HW, -2.3), (HW, -YS), (1.166, -3.0), (1.108, -3.32), (XS, -(Y0 - R_END + R_END * np.cos(T_SEAM)))], 10); c = c[c[:, 1] < -YS + 1e-6]
    e = end_at(np.linspace(T_SEAM, 0, n), 0)[1:, :2]; return np.vstack([[(HW, 0.), (HW, -1.4), (HW, -YS)], c[1:], e])
def apron():
    c = np.array([(0, 4.1925), (.30, 4.150), (.55, 4.065), (.75, 3.950), (.88, 3.805), (.935, 3.700), (.940, 3.628)]); p = spline(c, 8); return p[::-1] * (1, -1)

# ---------- shapes
def sheet(M, P, mat, ref, wrap=0, uv=None):
    """Grid of points (a, b, 3) as a skin that looks away from ref"""
    P = np.asarray(P, float); a, b = P.shape[:2]; v = P.reshape(-1, 3); f = quads(a, b, wrap); q = v[np.array(f)]; n = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); s = (n * (q.mean(1) - ref)).sum()
    return M.add(v, f if s > 0 else [k[::-1] for k in f], mat, uv=uv)
def poly(M, P, mat, ref, uv=None):
    """Flat polygon with a centre point, looks away from ref"""
    P = np.asarray(P, float); c = P.mean(0); n = len(P); v = np.vstack([P, c]); f = [(i, (i + 1) % n, n) for i in range(n)]; k = sum(np.cross(P[i] - c, P[(i + 1) % n] - c) for i in range(n))
    return M.add(v, f if k @ (c - ref) > 0 else [q[::-1] for q in f], mat)
def arch(a, b, z0, z1, rise=0., k=None):
    """Closed outline: along the bottom from a to b, back along the arched top"""
    k = k or (1 if not rise and LOD[0] else (8, 5, 2)[LOD[0]]); t = np.linspace(0, 1, k + 1); return np.vstack([np.c_[a + (b - a) * t, np.full(k + 1, z0)], np.c_[b + (a - b) * t, z1 + rise * 4 * t * (1 - t)]])
def ring(M, at, outer, inner, d0, d1, mat, back=False, flush=False):
    """Frame between two outlines of arch(), from depth d1 (inside) to d0 (outside). flush: its outer edge lies in another piece. The grain follows the frame"""
    outer, inner = (np.vstack([p, p[:1]]) for p in (outer, inner)); F = lambda p, d: at(p[:, 0], p[:, 1], d); o0, i0, o1, i1 = F(outer, d0), F(inner, d0), F(outer, d1), F(inner, d1); c = o1.mean(0); deep = 2 * c - o0.mean(0); n = len(outer)
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o0, axis=0), axis=1))]; Mesh.count_pieces += 1; l = l + 1.37 * Mesh.count_pieces; wd = np.linalg.norm(o0 - i0, axis=1); U = lambda a, b: np.r_[np.c_[l, np.broadcast_to(a, n)], np.c_[l, np.broadcast_to(b, n)]]; D = abs(d1 - d0)
    sheet(M, [o0, i0], mat, deep, uv=U(0, wd))
    if LOD[0] == 2: return
    if not (flush or LOD[0]): sheet(M, [o0, o1], mat, c, uv=U(0, D))
    P = np.array([i0, i1]); v = P.reshape(-1, 3); f = quads(2, n); q = v[np.array(f)]; m = np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 1]); s = (m * (c - q.mean(1))).sum(); M.add(v, f if s > 0 else [k[::-1] for k in f], mat, uv=U(wd, wd + D))
    if back and not LOD[0]: sheet(M, [o1, i1], mat, o0.mean(0), uv=U(0, wd))
def pane(M, at, p, d): poly(M, at(p[:, 0], p[:, 1], d), 'glass', at(p[:, 0], p[:, 1], d - .1).mean(0))
def box(M, x0, x1, y0, y1, z0, z1, mat, r=.004): M.put(rbox((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)), r if abs(r) and not LOD[0] else 0, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)), mat)
def rod(M, pts, r, mat, k=8): M.put(tube(pts, r, k), mat)
def bar(M, pts, w, h, mat, up=(0, 0, 1)): M.put(sweep(pts, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], up), mat)
def studs(M, P, n, mat, r=.0075, h=.004):
    """Rivet and screw heads at points P that look along n"""
    if LOD[0]: return
    P = np.asarray(P, float).reshape(-1, 3); n = np.broadcast_to(unit(np.asarray(n, float)), P.shape)
    for p, d in zip(P, n):
        a = unit(np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0))); b = np.cross(d, a); w = np.arange(6) * np.pi / 3; e = np.cos(w)[:, None] * a + np.sin(w)[:, None] * b; v = np.vstack([p + e * r - d * .001, p + e * r * .6 + d * h * .75, p + d * h]); nn = np.vstack([unit(e + d * .3), unit(e * .6 + d), d])
        M.add(v, [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)] + [(6 + i, 6 + (i + 1) % 6, 12) for i in range(6)], mat, nn)
def roof_z(r, p=2.7): return Z_EDGE + (Z_TOP - Z_EDGE) * np.sqrt(np.maximum(1 - np.abs(r) ** p, 0))
TAPER = {0: [.008, .015, .018, .018, .018, .018, .018, .015, .008], 1: [.010, .018, .018, .018, .010]}
YC = 3.08      # the roof is a barrel up to here, then every line of the dome runs to this point
def roof_pt(p, r, off=0.):
    """Point of the roof on the line from the plan point p (r = 1) to the spine (r = 0)"""
    p = np.asarray(p, float); s = np.array([0., max(p[1], -YC)]); q = s + (p - s) * r; return np.array([*q, roof_z(r, 2.7 - .4 * np.clip((-YC - p[1]) / .5, 0, 1)) + off])      # the domes are a little flatter at the shoulder than the barrel
def roof_over(x, y):
    """Height of the roof over a point of the barrel"""
    return float(roof_z(x / (HW + .02)))

# ---------- parts of the body
def half_side(M, opened={}):
    """One half of the left side, y < 0: panels, windows 1 to 3, corner post, letterboard, roof. The other three quarters are the same. opened: {window: how far its lower pane is let down, 0 to 1}"""
    lod = LOD[0]; zz = np.array([Z_BOT, .70, .85, .97, Z_BEAD - .012, Z_BEAD, Z_BEAD + .012, 1.2, 1.35, Z_SILL] if not lod else [Z_BOT, Z_BEAD - .012, Z_BEAD, Z_BEAD + .012, Z_SILL] if lod == 1 else [Z_BOT, Z_BEAD, Z_SILL]); ref = np.array([0, -1.3, 1.5])
    bead = np.interp(zz, [Z_BEAD - .0121, Z_BEAD - .006, Z_BEAD + .006, Z_BEAD + .0121], [0, .008, .008, 0])
    P = np.array([[(HW + l + b, y, z) for y in (0, -PITCH, -2 * PITCH, -YS)] + [(1.081, -(2.734 - .028 * (z < 1) * (1.0 - z) / .38), z)] for z, l, b in zip(zz, lean(zz), bead)]); sheet(M, P, 'yellow', ref)
    v = -PITCH
    if lod < 2:
        box(M, HW - .06, HW - .034, 0, -YS, Z_BOT, Z_BOT + .03, 'yellow')
        for y in (v, -2.60) if not lod else (v,): bar(M, [(HW + lean(z) + .002, y, z) for z in (Z_BOT + .005, Z_BEAD, Z_SILL)], .022, .011, 'yellow', (1, 0, 0))      # raised strips: upright ones
        for z, d in ((Z_BOT + .012, .002), (Z_BEAD, .008), (Z_SILL - .014, .002)) if not lod else (): bar(M, [(HW + lean(z) + d, y, z) for y in (0, -PITCH, -2 * PITCH, -2.60)], .020, .010, 'yellow', (1, 0, 0))      # and lengthwise: foot, middle, under the sill
        for y in (-2.412, -2.622): bar(M, [(HW + .001, y, z) for z in (Z_RAIL, Z_SOFF)], .024, .005, 'white', (1, 0, 0))      # iron strips of the corner post
    zs = np.arange(Z_BOT + .05, Z_SILL - .02, .095); studs(M, [(HW + lean(z) + .0078, v, z) for z in zs], (1, 0, 0), 'yellow', .0055, .003); studs(M, [(HW + lean(z) + .001, y, z) for z in zs for y in (-.012, -2.625)], (1, 0, 0), 'yellow', .0055, .003)
    studs(M, [(HW + .0035, y, z) for z in np.arange(Z_RAIL + .05, Z_SOFF, .098) for y in (-2.412, -2.622)], (1, 0, 0), 'white', .006, .0035); studs(M, [(HW + .001, y, Z_SOFF + .028) for y in np.arange(-.05, -YS, -.135)], (1, 0, 0), 'white', .006, .0035); studs(M, [(HW + .0145, y, 1.510) for y in (-.03, -PITCH, -2 * PITCH, -2.36, -2.60)], (1, 0, 0), 'white', .009, .005)
    p = [(HW + .004, 0), (HW + .004, -YS - .003), (1.086, -2.737)]; bar(M, [(*q, (Z_SILL + Z_RAIL) / 2) for q in p], .022, Z_RAIL - Z_SILL, 'white')     # sill rail
    for i in range(3):
        a, b = -i * PITCH - .034, -(i + 1) * PITCH + .034; last = i == 2
        if last: b = -2.394
        o = arch(a + .034, b - (.034 if not last else YS - 2.394), Z_RAIL, Z_SOFF, k=len(arch(0, 1, 0, 1, .1)) // 2 - 1); w = arch(a, b, Z_RAIL + .004, 2.505, .040); ring(M, side_at, o, w, 0., -.07, 'white', flush=True)
        up = arch(a - .045, b + .045, 2.227, 2.455, .035); lo = arch(a - .045, b + .045, 1.635, 2.167, k=len(up) // 2 - 1); g = arch(a - .045, b + .045, 1.635, 2.455, .035)
        if i in opened and lod < 2:
            ring(M, side_at, arch(a, b, 2.167, 2.505, .040), up, -.016, -.055, 'wood', True, True)
            for s, y in ((-1, a), (1, b)): box(M, HW - .055, HW - .016, y, y + s * .020, Z_RAIL, 2.170, 'wood')
            z = 1.592 + (1 - opened[i]) * .50; box(M, HW - .088, HW - .050, a - .024, b + .024, z - .072, z, 'wood'); pane(M, side_at, up, -.036)      # upper edge of the pane that stands in its pocket
            if opened[i] < 1: pane(M, side_at, arch(a - .024, b + .024, Z_RAIL + .004, z - .07), -.069)
        else:
            ring(M, side_at, w, g, -.016, -.055, 'wood', True, True); box(M, HW - .060, HW - .012, a, b, 2.167, 2.227, 'wood')
            if lod < 2: pane(M, side_at, up, -.036); pane(M, side_at, lo, -.048)
            else: pane(M, side_at, g, -.020)
    sheet(M, [[(HW, -YS, z), (1.082, -2.734, z), (1.030, -2.742, z)] for z in (Z_SILL, Z_SOFF)], 'white', ref)      # corner post of the saloon
    sheet(M, [[(1.081, q[1], q[2]), (1.030, -2.742, q[2])] for q in P[:, -1]], 'yellow', np.array([1, 0, 1.]))
    f = fascia()
    if lod: j = int(np.argmin(np.linalg.norm(f - SEAM, axis=1))); st = 2 * lod; keep = sorted({0, 1, 2, j, len(f) - 1, *range(2, j, st + lod), *range(j, len(f), st + 2)}); f = f[keep]
    k = int(np.argmin(np.linalg.norm(f - SEAM, axis=1))); lo = np.where(f[:, 1] > -YS - 1e-6, Z_SOFF, np.where(f[:, 1] > SEAM[1] - 1e-6, np.interp(-f[:, 1], [YS, 3.63], [Z_SOFF, 2.553]), Z_LET))
    for a, b, zl in ((0, k + 1, lo[:k + 1]), (k, len(f), np.full(len(f) - k, Z_LET))):
        sheet(M, [np.c_[f[a:b], zl], np.c_[f[a:b], np.full(b - a, Z_EDGE)]], 'white', ref)
        if lod < 2: sheet(M, [np.c_[f[a:b], zl], np.c_[f[a:b] * (.93, .985), zl]], 'white', np.array([0, -2, 9.]))
    nrm = unit(np.c_[-np.gradient(f[:, 1]), np.gradient(f[:, 0])]); nrm *= np.sign((nrm * (f - (0, -2))).sum(1, keepdims=True)); nrm[-1] = 0, -1; g = f + nrm * .022
    r = [np.r_[1., .995, .98, .95, .9, .82, .72, .6, .45, .3, .15, 0.], np.r_[1., .98, .92, .8, .62, .35, 0.], np.r_[1., .97, .8, .45, 0.]][lod]; P = np.array([[roof_pt(p, t) for p in g] for t in r]); assert np.abs(P[:, -1, 0]).max() < 1e-6, 'the two halves of the roof do not meet'; sheet(M, P, 'roof', np.array([0, -2, 2.])); sheet(M, [np.c_[g, np.full(len(g), Z_EDGE)], np.c_[f, np.full(len(f), Z_EDGE)]], 'roof', np.array([0, -2, 9.]))
    if lod == 2: return
    q = f[:k + 1]; bar(M, np.c_[q * (1.003, 1.001), lo[:k + 1] + .008], .016, .016, 'white')                                          # moulding under the letterboard
    q = f[k:]; bar(M, np.c_[q * 1.001, np.full(len(q), Z_LET + .006)], .008, .012, 'white'); rod(M, np.c_[g, np.full(len(g), Z_EDGE + .004)], .010, 'maroon', 6)
    a = k - 2; rod(M, np.c_[(f + nrm * .042)[a:], np.full(len(f) - a, Z_EDGE - .030)], .011, 'maroon', 6)                             # rain tube round the end
    j = list(range(a + 1, len(f), 7)); [rod(M, [(*(f - nrm * .01)[i], Z_EDGE - .012), (*(f + nrm * .044)[i], Z_EDGE - .030)], .006, 'maroon', 5) for i in j]
    for a, b, c in ((0, .257, 0), (.285, .800, .54)):      # drip ribs on the dome, the middle one goes on over the centre line
        rod(M, [roof_pt(end_at(x, 0, .022)[:2], .983 - .021 * np.cos((x - c) / .27 * np.pi / 2), .008) for x in np.linspace(a, b, 9 - 4 * lod)], TAPER[lod], 'rib', 8 - 2 * lod)
    y = np.linspace(-2.72, -3.56, 9 - 4 * lod); rod(M, [roof_pt((np.interp(-v, -g[::-1, 1][::-1], g[:, 0]), v), np.interp(-v, [2.72, 3.56], [.914, .986]), .008) for v in y], TAPER[lod], 'rib', 8 - 2 * lod)

def vents(M):
    p = [(.232, 0.), (.225, .055), (.195, .115), (.150, .155), (.105, .172), (.100, .180), (.055, .186), (.0001, .187)]; p = p if LOD[0] < 1 else p[::2] + p[-1:] if LOD[0] == 1 else [p[0], p[2], p[-1]]; n = (20, 12, 7)[LOD[0]]; c = lathe(p, n, 2)
    for x in (-1, 1):
        for y in (-1.89, -.634, .634, 1.89): z = roof_over(.77, y); R = kit.rot('Y', x * 13); sheet(M, (np.asarray(c[0]) @ R.T + (x * .775, y, z - .02)).reshape(len(p), n, 3), 'roof', np.array([x * .775, y, z - .1]), 2)

HINGE = {1: (DL - .040, -.070), 2: (.027, -.070)}      # door leaves: 1 the wide one beside the end, 2 the narrow one beside the saloon: place of the hinge on the door line, depth
def leaf(M, which, right):
    """One leaf of the left front door: white and glass above, body colour below. right: the side in use, its leaves reach 20 cm further down"""
    low = .20 if right else 0.; lod = LOD[0]; lo, hi, e = (.345, DL - .040, .058) if which == 1 else (.027, .285, .055); m0, m1 = lo + e, hi - e; k = (4, 2, 1)[lod]; n = len(arch(0, 1, 0, 1, .02)) // 2 - 1; up, w, g = arch(lo, hi, 1.600, 2.480, k=n), arch(m0 - .018, m1 + .018, 1.690, 2.425, .020), arch(m0 + .018, m1 - .018, 1.745, 2.375, .020)
    ring(M, door_at, up, w, -.052, -.088, 'white', True); ring(M, door_at, w, g, -.060, -.085, 'wood', True); pane(M, door_at, g, -.072 if lod < 2 else -.062)
    a, b = arch(lo, hi, .757 - low, 1.598, k=k), arch(m0, m1, .912 - low, 1.551, k=k); ring(M, door_at, a, b, -.052, -.088, 'yellow', True); pane(M, door_at, b, -.072 if lod < 2 else -.054)
    if lod == 2: return
    bar(M, [door_at(t, 1.594, -.048) for t in (lo, hi)], .012, .014, 'maroon'); s = .3135 if which == 2 else .3165; t = sorted((lo if which == 1 else hi, s)); box_on(M, t[0], t[1], .760 - low, 2.478, -.060, -.082, 'rubber')      # half of the rubber where the leaves meet
    if not lod:
        ring(M, door_at, arch(m0 - .010, m1 + .010, .902 - low, 1.561, k=k), arch(m0 + .004, m1 - .004, .916 - low, 1.547, k=k), -.048, -.056, 'yellow')      # bead round the lower glass
    for z in (.86 - low, 1.62, 2.44): box_on(M, *( (hi - .004, hi + .014) if which == 1 else (lo - .014, lo + .004)), z - .035, z + .035, -.050, -.066, 'black')      # hinges
def box_on(M, t0, t1, z0, z1, d0, d1, mat):
    """Block on the line of the door"""
    p = np.array([door_at(t, z, d) for d in (d0, d1) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))]); M.add(p, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)] if np.cross(p[1] - p[0], p[3] - p[0]) @ (p[0] - p[4]) > 0 else [(3, 2, 1, 0), (4, 5, 6, 7), (1, 5, 4, 0), (2, 6, 5, 1), (3, 7, 6, 2), (0, 4, 7, 3)], mat)

def bay(M, right):
    """Door bay of the left front corner without its leaves: posts, black frame, sill, step on the side in use"""
    low = .20 if right else 0.; lod = LOD[0]; ref = np.array([0, -3, 1.6]); top = 2.554; ring(M, door_at, arch(0, DL, .70 - low, top, k=1), arch(.030, DL - .030, .735 - low, 2.500, k=1), -.040, -.095, 'rubber')
    if lod == 2: poly(M, [door_at(t, z, -.075) for t, z in ((0, .72 - low), (DL, .72 - low), (DL, top), (0, top))], 'rubber', ref)
    f = fascia(); f = f[(f[:, 1] <= -YS + 1e-6) & (f[:, 1] >= -3.64)][::1 + 2 * lod]; q = [door_at(DL + .1, 0, -.1)[:2], door_at(0, 0, -.1)[:2]]; P = np.vstack([f, q]); z = np.r_[np.interp(-f[:, 1], [YS, 3.63], [Z_SOFF, 2.553]) - .001, top, top]; poly(M, np.c_[P, z], 'white', np.array([1, -3, 9.]))
    for m, zs in (('white', ((1.605, 1), (2.60, 1))), ('yellow', ((.640, .965), (Z_CREASE, .965), (Z_BELT, 1)))):      # corner post of the end, beside the door
        sheet(M, [[(SEAM[0] * k, SEAM[1], z), (B[0] * k, B[1], z), (*door_at(DL - .005, 0, -.07)[:2], z)] for z, k in zs], m, ref)
    y1 = -2.70 if right else -3.60; L = np.array([(y1, .490), (-1.62, .490), (-1.50, .505), (-1.42, .545), (-1.40, .612), (y1, .612)]); v, f = slab_x(L, 1.000, 1.030); v[:, 0] -= np.clip(-2.70 - v[:, 1], 0, 9) * .075; M.add(v, f, 'maroon')      # board under the sill
    v, f = slab_x(np.array([(-2.735, .690 - low), (-3.60, .690 - low), (-3.60, .738 - low), (-2.735, .738 - low)]), .85, 1.035); v[:, 0] -= np.clip(-2.735 - v[:, 1], 0, 9) * .147; M.add(v, f, 'maroon')      # sill
    if not right: v, f = slab_x(np.array([(-2.70, .60), (-3.60, .60), (-3.60, .705), (-2.70, .705)]), .92, 1.030); v[:, 0] -= np.clip(-2.70 - v[:, 1], 0, 9) * .075; M.add(v, f, 'maroon')      # the board goes up to the door
    if lod < 2: bar(M, [(*SEAM, 1.595), (*B, 1.595)], .018, .020, 'maroon')
    studs(M, [(*(SEAM * (1 - t) + B * t + np.array([.002, 0])), z) for t in (.25,) for z in (*np.arange(1.70, 2.6, .1),)], (1, 0, 0), 'white', .0055, .003)
    if right:       # step, only on the side in use; built on the left here, the caller mirrors it
        box(M, .915, .935, -2.735, -3.545, .285, .550, 'maroon'); box(M, 1.115, 1.171, -2.80, -3.48, .276, .297, 'tread', .003) if lod < 2 else None
        if not lod: [box(M, 1.118, 1.166, y - .004, y + .004, .296, .301, 'steel', 0) for y in np.arange(-3.46, -2.81, .026)]
        r = .075; w = np.linspace(0, np.pi / 2, (6, 3, 2)[lod]); c = [(-2.72 - r + r * np.cos(a), .275 + r - r * np.sin(a)) for a in w]; U = [(-2.72, z) for z in (.62, .57, .52, .47, .42, .38)] + c; U = np.array(U + [(-6.28 - y, z) for y, z in U[::-1]]); side = lambda z: np.interp(z, [.275, .31, .345, .38, .42, .47, .52, .57, .62], [1.172, 1.170, 1.152, 1.110, 1.072, 1.055, 1.052, 1.048, 1.040]); xo = side(U[:, 1])
        P = np.array([[(x, y, z) for x in (.92, o)] for (y, z), o in zip(U, xo)]); sheet(M, P, 'maroon', np.array([1.0, -3.14, .60])); sheet(M, P + (0, 0, .001), 'maroon', np.array([1.0, -3.14, -9.])) if not lod else None      # one bent plate, round at its lower corners
        if lod < 2: rod(M, P[:, 1], .012, 'maroon')
        zc_ = (.478, .52, .57, .645); sheet(M, [[(float(side(z)) - .004, -3.555, z), (.944 + (z - .478) * .2, -3.634, z)] for z in zc_], 'maroon', np.array([0, -3, .56]))      # plate that closes the corner between step and bumper (699)
        studs(M, [(.988 + .02 * k, -3.597 + .011 * k, z) for k in (-1, 1) for z in (.525, .585)], (.55, -.83, 0), 'maroon', .010, .008)
SEAM = np.array([XS, -(Y0 - R_END + R_END * np.cos(T_SEAM))])

def slab_x(p, x0, x1):
    """Outline in (y, z) as a plate between two x"""
    p = np.vstack([p, p.mean(0)]); n = len(p) - 1; v = np.vstack([np.c_[np.full(n + 1, x), p] for x in (x0, x1)]); f = [q for i in range(n) for j in [(i + 1) % n] for q in ((i, j, n + 1 + j, n + 1 + i), (j, i, n), (n + 1 + i, n + 1 + j, 2 * n + 1))]; p = p[:n]
    return v, (f if kit.area(p) > 0 else [q[::-1] for q in f])
def slab_y(p, y0, y1):
    """Outline in (x, z) as a plate between two y"""
    v, f = slab_x(p[:, ::-1], y0, y1); return np.c_[v[:, 2], v[:, 0], v[:, 1]], f
def slab_holes(p, holes, x0, x1):
    """Outline in (y, z) with holes as a plate between two x"""
    from mathutils.geometry import delaunay_2d_cdt; R = [np.asarray(q, float) for q in (p, *holes)]; R = [q if (kit.area(q) > 0) == (i == 0) else q[::-1] for i, q in enumerate(R)]; U = np.vstack(R); n = len(U); E, k = [], 0
    for q in R: E += [(k + i, k + (i + 1) % len(q)) for i in range(len(q))]; k += len(q)
    r = delaunay_2d_cdt([tuple(q) for q in U], E, [], 0, 1e-7); T = [tuple(r[3][i][0] for i in t) for t in r[2]]; c = np.array([U[list(t)].mean(0) for t in T]); ok = kit.inside(R[0], c) & ~np.any([kit.inside(h, c) for h in R[1:]], axis=0); T = [t for t, o in zip(T, ok) if o]
    return np.vstack([np.c_[np.full(n, x), U] for x in (x0, x1)]), [t[::-1] for t in T] + [tuple(n + i for i in t) for t in T] + [(a, b, n + b, n + a) for a, b in E]

def on_end(M, s0, s1, z0, z1, d, mat, uv=(0, 0, 1, 1), n=8):
    """Thin patch on the round end between two angles, for letters"""
    s = np.linspace(s0, s1, n); u = np.linspace(uv[0], uv[2], n); low = lambda z: np.clip((Z_BELT - z) / (Z_BELT - Z_CREASE), 0, 1); sheet(M, [end_at(s, z, d, low(z)) for z in (z0, z1)], mat, np.array([0, -3, 1.5]), uv=np.r_[np.c_[u, np.full(n, uv[1])], np.c_[u, np.full(n, uv[3])]])
def flat(M, P, mat, uv, n):
    """Four corners from lower left, seen from the front"""
    M.add(P, [(0, 1, 2, 3)], mat, np.tile(unit(np.asarray(n, float)), (4, 1)), [(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])])
def pic(M, name, c, w, h, right, up):
    """Small drawing (pic_* of tex_tram.py) round the point c; right and up as its reader sees them"""
    c, r, t = np.asarray(c, float), unit(np.asarray(right, float)) * w / 2, unit(np.asarray(up, float)) * h / 2; flat(M, [c - r - t, c + r - t, c + r + t, c - r + t], 'pic_' + name, (0, 0, 1, 1), np.cross(r, t))

def end(M, front):
    """The whole end at -y: panel, apron, bumper, three windows, lamps, lifeguard"""
    lod = LOD[0]; ref = np.array([0, -3, 1.5]); s = np.linspace(-T_SEAM, T_SEAM, (41, 19, 9)[lod]); z = np.array([Z_CREASE, 1.1, 1.35, Z_BELT])[::1 + 2 * (lod > 0)]; sheet(M, [end_at(s, h, 0, (Z_BELT - h) / (Z_BELT - Z_CREASE)) for h in z], 'yellow', ref)
    if lod < 2:      # the sheet above laps over the skirt: a step of 7 mm with a hard edge
        lap = lambda z, d: end_at(s, z, d, (Z_BELT - z) / (Z_BELT - Z_CREASE) if z > Z_CREASE else 1.)
        sheet(M, [lap(Z_CREASE - .008, .008), lap(Z_CREASE + .030, .0035)], 'yellow', ref); sheet(M, [lap(Z_CREASE - .008, -.001), lap(Z_CREASE - .008, .008)], 'yellow', np.array([0, -4., 3.]))
    a = apron(); a = np.vstack([a, a[::-1][1:] * (-1, 1)])[::-1]
    if lod: a = a[sorted({*range(0, len(a), 4 * lod), len(a) - 1})]
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; L = L / L[-1] * 2 - 1; up = end_at(L * T_SEAM, Z_CREASE, 0, 1.)
    dn = np.c_[a, np.full(len(a), Z_APR)]; sheet(M, [dn, dn * (1, 1, 0) * .56 + up * (1, 1, 0) * .44 + (0, 0, (Z_CREASE + Z_APR) / 2), up], 'yellow', ref)
    b = a * 1.003; prof = ((.985, .478), (.998, .484), (1, .500), (1, .600), (.997, .606), (.97, .606))[::1 if lod < 2 else 2]; sheet(M, [np.c_[b * k, np.full(len(b), h)] for k, h in prof], 'maroon', ref); bk = np.array([(b[0][0] * .985, -3.60), (b[-1][0] * .985, -3.60)])
    poly(M, np.vstack([np.c_[b * .985, np.full(len(b), .478)], np.c_[bk[::-1], np.full(2, .478)]]), 'maroon', np.array([0, -3, 9.]))
    on = lambda x: -np.interp(abs(x), a[a[:, 0] >= -1e-6][:, 0][np.argsort(a[a[:, 0] >= -1e-6][:, 0])], -a[a[:, 0] >= -1e-6][:, 1][np.argsort(a[a[:, 0] >= -1e-6][:, 0])])
    box(M, -.15, .15, -4.215, -4.10, .485, .620, 'maroon', .015); box(M, -.095, .095, -4.2165, -4.2, .512, .556, 'gap', 0)          # coupler pocket
    if not lod:
        bar(M, spline([(-.095, -4.214, .562), (-.05, -4.234, .572), (.0, -4.240, .575), (.05, -4.234, .572), (.095, -4.214, .562)], 4), .030, .026, 'maroon'); rod(M, [(0, -4.222, .54), (0, -4.222, .604)], .016, 'maroon', 10)
        studs(M, [(x, -4.214, h) for x in (-.125, .125) for h in (.510, .595)], (0, -1, 0), 'maroon', .013, .010); studs(M, [(x, on(x) * 1.003 - .002, h) for x in (-.520, -.445, .445, .520) for h in (.520, .580)], (0, -1, 0), 'rib_red', .017, .014)
        q = up * (1, 1, 0); studs(M, [q[i] * .97 + dn[i] * (.03, .03, 0) + (0, 0, .842) + unit(np.r_[a[i], 0]) * .004 for i in range(3, len(a) - 3, 7)], (0, -1, .3), 'yellow', .006, .003); studs(M, [dn[i] * (.90, .90, 0) + q[i] * .10 + (0, 0, .632) + unit(np.r_[a[i], 0]) * .002 for i in range(3, len(a) - 3, 7)], (0, -1, .1), 'yellow', .006, .003)
    if lod < 2: [bar(M, end_at(s, (z0 + z1) / 2, d - .009), .018, z1 - z0, m) for z0, z1, d, m in ((Z_BELT, 1.605, .010, 'maroon'), (1.605, 1.650, .004, 'white'))]
    else: sheet(M, [end_at(s, h, .001) for h in (Z_BELT, 1.650)], 'white', ref)
    p1 = np.arcsin(.358 / R_END); hp = .035 / R_END; bays = ((-T_SEAM, -p1, .095 / R_END, hp), (-p1, p1, hp, hp), (p1, T_SEAM, hp, .095 / R_END)); W = np.zeros(2)
    for i, (u, v, l, r) in enumerate(bays):
        o = arch(u + l, v - r, 1.650, 2.585, .037); ring(M, end_at, arch(u, v, 1.605, Z_LET, k=len(o) // 2 - 1), o, 0., -.05, 'white', flush=True)
        fl, W = flat_at(u + l, v - r); drop = .10 if i == 2 and lod < 2 else 0.; o = arch(.0, W, 1.650, 2.585 - drop, .037 if not drop else .0, k=len(o) // 2 - 1); n = arch(.052, W - .052, 1.725, 2.535 - drop, .030); ring(M, fl, o, n, -.012, -.050, 'wood', True); pane(M, fl, n, -.030 if lod < 2 else -.014)
    if not lod:
        for sg in (-1, 1):      # riveted plates where the posts meet the letterboard and the sill
            for z0, z1, w, q in ((2.592, 2.676, .052, 1), (1.600, 1.660, .046, -1)):
                c = sg * p1; e = w / R_END; sheet(M, [end_at(np.linspace(c - e * k, c + e * k, 5), h, .0045) for h, k in (((z0, .62), (z0 + .025, 1), (z1, 1)) if q > 0 else ((z0, 1), (z1 - .018, 1), (z1, .62)))], 'white', ref); studs(M, [end_at(c + e * x, h, .0045) for x in (-.72, 0, .72) for h in ((z0 + .036, z1 - .014) if q > 0 else (z0 + .012, z1 - .026))], (np.sin(c), -np.cos(c), 0), 'white', .008, .006)
        t = np.linspace(-T_SEAM + .03, T_SEAM - .03, 20); [studs(M, end_at(x, 2.664, .001), (np.sin(x), -np.cos(x), 0), 'white', .0055, .003) for x in t if abs(abs(x) - p1) > .06]
        q = p1 if front else -p1      # white grab handle on one post
        if front: rod(M, spline([end_at(q, 1.95, .0), end_at(q, 1.96, .035), end_at(q, 2.05, .040), end_at(q, 2.06, .0)], 4), .006, 'white', 6)
    if front: headlamp(M); rod(M, [(-.14, -4.02, .925), (-.14, -4.085, .925)], .013, 'rubber') if lod < 2 else None
    for x, zc in ([(.560, .739)] if front else [(.560, .744), (.386, .748)]):
        for sg in (-1, 1): y = np.interp(x, [0, .3, .55, .75], [4.1925, 4.15, 4.065, 3.95]) * .455 + (Y0 - R_END + np.sqrt(R_END ** 2 - x * x)) * .545; tilt = np.array([sg * x / R_END * .8, -.9, .42]); smalllamp(M, 'lamp_side' if front else 'lamp_turn' if x > .5 else 'lamp_tail', place((sg * x, -y, zc), tilt))
    if lod < 2:
        for i, h in enumerate((.425, .335, .245, .155)): y = -(4.050 + .020 * i); w = .515 + .110 * (.420 - h) / .25; bar(M, [(-w, y, h), (w, y, h)], .018, .062, 'maroon'); studs(M, [(sx * (w - .03 - k), y - .009, h) for sx in (-1, 1) for k in (0, .115)], (0, -1, 0), 'maroon', .010, .006)      # lifeguard, four slats on two arms
        for x in (-1, 1): bar(M, [(x * .480, -4.032, .47), (x * .625, -4.095, .125)], .022, .040, 'maroon', (0, 1, 0)); bar(M, [(x * .40, -4.030, .47), (x * .485, -4.085, .125)], .016, .030, 'maroon', (0, 1, 0)); bar(M, [(x * .50, -4.04, .40), (x * .45, -3.35, .44)], .03, .05, 'maroon')
    else: [sheet(M, [[(sx * (.515 + .110 * (.420 - h) / .25), -4.05 - (.425 - h) * .2, h) for sx in (-1, 1)] for h in (c + .031, c - .031)], 'maroon', ref) for c in (.425, .335, .245, .155)]
def turned(M, T, p, k, mat, inner=False):
    """Turned part along +z, moved by T. inner: seen from inside, as a bowl"""
    v = np.asarray(lathe(p, k, 2)[0]).reshape(len(p), k, 3); O = Mesh(); sheet(O, v, mat, np.array([0, 0, -9.]) if inner else np.array([0, 0, -.5]), 2); O.uv = [.5 + np.asarray(a)[:, :2] / .2 for a in O.v] if mat == 'lamp_head' else O.uv; M.join(O, T)
def headlamp(M):
    """Dark red ring with screws, a real bowl with its bulb, glass in front. The bowl lights up with the lamp"""
    T = place((0, -Y0, 1.016), (0, -1, 0)); k = (32, 16, 10)[LOD[0]]
    turned(M, T, [(.130, -.02), (.130, .030), (.124, .043), (.112, .047), (.100, .043), (.094, .034)], k, 'maroon'); turned(M, T, [(.095, .036), (.078, .024), (.048, .016), (.0001, .014)][:: 1 if not LOD[0] else 3], k, 'lamp_head', True)
    if LOD[0] == 0: turned(M, T, [(.018, .012), (.020, .020), (.013, .030), (.0001, .033)], 14, 'lamp_head'); turned(M, T, [(.097, .034), (.080, .043), (.05, .050), (.0001, .053)], k, 'lens'); O = Mesh(); studs(O, [(.113 * np.cos(w), .113 * np.sin(w), .0455) for w in np.arange(6) * np.pi / 3 + .3], (0, 0, 1), 'maroon', .007, .004); M.join(O, T)
def smalllamp(M, kind, T):
    """Round lamp of the apron. Front: clear with a bowl; rear outside: amber; rear inside: red with 19 diodes"""
    lod = LOD[0]; k = (20, 10, 6)[lod]; turned(M, T, [(.066, -.03), (.066, .018), (.063, .027), (.054, .029), (.050, .024)][::1 + lod], k, 'lens_ring')
    if lod: turned(M, T, [(.052, .020), (.0001, .026)], k, kind); return
    if kind == 'lamp_tail':
        turned(M, T, [(.051, .024), (.049, .010), (.0001, .010)], k, kind, True); O = Mesh()
        for x, y in [(0, 0)] + [(.0165 * np.cos(w), .0165 * np.sin(w)) for w in np.arange(6) * np.pi / 3] + [(.034 * np.cos(w), .034 * np.sin(w)) for w in np.arange(12) * np.pi / 6]: v, f, _ = lathe([(.0066, 0), (.0056, .005), (.0001, .008)], 7, 2); sheet(O, np.asarray(v).reshape(3, 7, 3) + (x, y, .010), kind, np.array([x, y, -.1]), 2)
        M.join(O, T); turned(M, T, [(.051, .023), (.03, .029), (.0001, .031)], k, 'lens')
    elif kind == 'lamp_turn': turned(M, T, [(.050, .023), (.047, .030), (.036, .036), (.034, .034), (.018, .040), (.016, .038), (.0001, .042)], k, kind)
    else: turned(M, T, [(.051, .025), (.038, .012), (.016, .006), (.0001, .005)], k, kind, True); turned(M, T, [(.010, .004), (.010, .014), (.0001, .019)], 8, kind); turned(M, T, [(.051, .023), (.03, .030), (.0001, .033)], k, 'lens')
def place(p, d):
    d = unit(np.asarray(d, float)); x = unit(np.cross((0, 0, 1.), d)); T = np.eye(4); T[:3, :3] = np.stack([x, np.cross(d, x), d], 1); T[:3, 3] = p; return T

def sign_box(M):
    """Destination box on two side feet across the dome, with the sloping cover behind it"""
    lod = LOD[0]; side = np.array([(-3.572, 3.030), (-3.572, 3.440), (-3.550, 3.488), (-3.505, 3.505), (-3.460, 3.490), (-3.235, 3.375), (-3.212, 3.130), (-3.30, 3.105), (-3.45, 3.070)]); holes = [kit.rrect(b - a, d - c, .018, 2) + ((a + b) / 2, (c + d) / 2) for a, b, c, d in ((-3.54, -3.43, 3.120, 3.198), (-3.385, -3.275, 3.150, 3.225))]
    for s in (-1, 1): M.add(*(slab_holes(side, holes, s * .785 - .006, s * .785 + .006) if not lod else slab_x(side, s * .785 - .006, s * .785 + .006)), 'gear')
    top = np.array([(-3.566, 3.440), (-3.548, 3.486), (-3.505, 3.503), (-3.460, 3.488), (-3.235, 3.373), (-2.95, 3.200)])[::1 if lod < 2 else 5]; xs = (-.787, .787); sheet(M, [np.c_[np.full(len(top), x), top] for x in xs], 'gear', np.array([0, -3.3, 3.0]))
    for s in (-1, 1): poly(M, [(s * .785, -3.235, 3.373), (s * .785, -2.95, 3.200), (s * .785, -3.215, 3.200)], 'gear', np.zeros(3))
    if lod == 2: return
    sheet(M, [np.c_[np.full(2, x), [(-3.24, 3.204), (-2.95, 3.200)]] for x in xs], 'gear', np.array([0, -3.3, 9.]))
    box(M, -.785, .785, -3.560, -3.515, 3.400, 3.445, 'gear'); box(M, -.785, .785, -3.560, -3.515, 3.205, 3.245, 'gear'); box(M, -.785, .785, -3.55, -3.24, 3.200, 3.212, 'gear', 0)
    for a, b in ((-.785, -.685), (.185, .245), (.680, .785)): box(M, a, b, -3.558, -3.515, 3.24, 3.405, 'gear')
    box(M, .19, .30, -3.545, -3.50, roof_z(.33) - .10, 3.21, 'gear'); studs(M, [(x, -3.560, z) for x in (-.76, -.71, .705, .76) for z in np.arange(3.06, 3.44, .065) if z > 3.22] + [(x, -3.560, z) for x in np.arange(-.60, .66, .14) for z in (3.225, 3.422)], (0, -1, 0), 'gear', .006, .0035); studs(M, [(s * .791, y, z) for s in (-1, 1) for y, z in ((-3.55, 3.10), (-3.55, 3.25), (-3.55, 3.40), (-3.42, 3.25), (-3.30, 3.25), (-3.42, 3.42), (-3.28, 3.36))], (0, 0, 1), 'gear', .006, .003)
def sign_faces(M, row):
    """Two roller blinds behind glass; row 1: front, 0: rear. Own object, so the text can change"""
    for a, b, u0, u1 in ((-.690, .190, 0, 1364 / 2048), (.240, .685, 1364 / 2048, 1)): flat(M, [(a, -3.532, 3.240), (b, -3.532, 3.240), (b, -3.532, 3.405), (a, -3.532, 3.405)], 'sign', (u0, .5 * row + .003, u1, .5 * row + .497), (0, -1, 0))
    if LOD[0] == 2: return
    for a, b in ((-.690, .190), (.240, .685)): flat(M, [(a, -3.546, 3.240), (b, -3.546, 3.240), (b, -3.546, 3.405), (a, -3.546, 3.405)], 'glass', (0, 0, 1, 1), (0, -1, 0))

def roof_things(M):
    lod = LOD[0]; box(M, -.36, .36, -2.65, 2.98, Z_TOP - .02, Z_TOP + .035, 'gear'); b = Z_TOP + .035
    box(M, -.68, .68, -2.242, -1.680, 3.272, 3.565, 'gear', .012)                     # contactor box
    if lod < 2:
        box(M, -.70, .70, -2.250, -1.672, 3.540, 3.570, 'gear', .010)
        for y in (-2.5, -1.5, 1.2, 2.2, 2.9): box(M, -.42, .42, y - .02, y + .02, Z_TOP - .05, Z_TOP + .012, 'gear')
        for y in (-2.1, -1.8, -1.3, -1.1, 1.7, 2.25): box(M, -.62, .62, y - .025, y + .025, b - .03, b + .05, 'gear')
        for y in (1.7, 2.25): [box(M, x - .03, x + .03, y - .025, y + .025, b + .04, 3.372, 'under') for x in (-.5, .5)]      # feet of the raised resistors
        studs(M, [(s * .681, y, z) for s in (-1, 1) for y in (-2.20, -1.96, -1.72) for z in (3.30, 3.51)], (1, 0, 0), 'gear', .008, .005)
    def resistor(y0, y1, z0, z1, rows):
        if lod == 2: box(M, -.68, .68, y0, y1, z0, z1, 'under'); return
        for s in (-1, 1): box(M, s * .68 - .012, s * .68 + .012, y0, y1, z0, z1, 'under')
        box(M, -.68, .68, y0, y1, z0, z0 + .012, 'wire'); [box(M, -.67, .67, y - .008, y + .008, z0, z1 - .01, 'wire', 0) for y in (y0 + .01, (y0 + y1) / 2, y1 - .01)]
        for y in rows:
            for d in (-.155, .155): box(M, -.675, .675, y + d - .006, y + d + .006, z1 - .045, z1 - .025, 'wire', 0)
            for x in np.linspace(-.58, .58, 9): rod(M, [(x, y - .17, z1 - .035), (x, y + .17, z1 - .035)], .034, 'wire' if not lod else 'under', 7)
    resistor(-1.405, -1.000, 3.300, 3.430, (-1.20,)); resistor(1.530, 2.420, 3.365, 3.495, (1.755, 2.195))
    for s in (-1, 1): box(M, s * .68 - .02, s * .68 + .02, -.905, .360, 3.185, 3.325, 'gear')                    # frame of the pantograph
    box(M, -.13, .13, .60, .82, 3.21, 3.36, 'gear', .02)
    if lod == 2: box(M, -.68, .68, -.905, .36, 3.225, 3.30, 'gear'); box(M, -.45, .45, -.75, .2, 3.30, 3.62, 'gear'); return
    rod(M, [(.03, 2.44, 3.20), (.03, 2.44, 3.655)], .018, 'gear'); rod(M, [(-.055, 2.44, 3.725), (-.055, 2.44, 3.655), (.055, 2.44, 3.655), (.055, 2.44, 3.725)], .010, 'gear', 6)     # post with a fork: the lowered pole lies in it
    rod(M, spline([(.10, 2.46, 3.28), (.10, 2.52, 3.50), (.10, 2.56, 3.575), (.10, 2.60, 3.55), (.10, 2.615, 3.42)], 4), .010, 'gear'); box(M, -.12, .12, 2.55, 2.74, 3.25, 3.43, 'gear'); box(M, -.14, .14, 2.42, 2.78, 3.23, 3.265, 'gear')
    for y in (-.885, -.72, .16, .34): box(M, -.68, .68, y - .02, y + .02, 3.225, 3.30, 'gear')
    box(M, -.62, -.36, -.62, -.34, 3.30, 3.60, 'gear', .008)
    for x in (-.42, .42):
        for y in (-.72, .16):
            p = [(.055, 3.28), (.050, 3.40), (.040, 3.41), (.055, 3.45), (.040, 3.48), (.055, 3.52), (.040, 3.55), (.045, 3.60), (.0001, 3.60)][::1 if not lod else 4]; n = 12 if not lod else 6; v, f, _ = lathe(p, n, 2); sheet(M, np.asarray(v).reshape(len(p), n, 3) + (x, y, 0), 'insulator', np.array([x, y, 3.0]), 2)
        bar(M, [(x, -.80, 3.615), (x, .24, 3.615)], .05, .045, 'maroon')
    for y in (-.72, .16): bar(M, [(-.45, y, 3.63), (.45, y, 3.63)], .05, .05, 'maroon')
    rod(M, [(0, .71, 3.33), (0, .71, 3.44)], .05, 'gear', 12)
    for x in (-.075, .075): rod(M, [(x, .62, 3.40), (x, .16, 3.42)], .028, 'gear')         # springs of the pole
    box(M, -.12, .12, .10, .20, 3.24, 3.46, 'gear'); box(M, -.10, .10, .58, .66, 3.34, 3.44, 'gear'); box(M, -.2, .2, .08, .90, 3.205, 3.25, 'gear')
    if not lod:      # cables between the boxes
        for x, y0, y1, d in ((.25, -1.68, -.80, .02), (-.28, -1.70, -.62, .05), (.18, .30, 1.56, .03), (.55, .34, 1.55, .02)): rod(M, spline([(x, y0, 3.36), (x + d, y0 * .75 + y1 * .25, 3.262), (x - d, y0 * .25 + y1 * .75, 3.262), (x, y1, 3.38)], 5), .012, 'wire', 6)

FOOT, KNEE, HEAD = np.array([0, .10, 3.66]), np.array([0, -1.90, 3.78]), np.array([0, .03, 3.86])      # turning points of the pantograph, lowered
def panto(M, U, H):
    """Single arm, lowered, knee to the front: lower arm, upper arm, head"""
    P = lambda x, y, z: np.array([x, y, z + .06 * (z > 3.67)]); rod(M, [P(-.42, .10, 3.66), P(.42, .10, 3.66)], .030, 'maroon', 10); rod(M, [P(0, .10, 3.66), P(0, -1.90, 3.70)], [.045, .032], 'maroon', 10); rod(M, [P(.10, .075, 3.65), P(.10, -1.72, 3.62), P(.02, -1.87, 3.69)], .012, 'maroon', 6)
    rod(U, [P(-.17, -1.90, 3.72), P(.17, -1.90, 3.72)], .030, 'maroon', 10)
    for s in (-1, 1): rod(U, [P(s * .10, -1.90, 3.73), P(s * .36, .03, 3.80)], .018, 'maroon')
    rod(U, [P(-.23, -.85, 3.77), P(.23, -.85, 3.77)], .012, 'maroon', 6); rod(U, [P(-.40, .03, 3.80), P(.40, .03, 3.80)], .016, 'maroon')
    for y in (-.14, .20):
        bar(H, [P(-.50, y, 3.85), P(.50, y, 3.85)], .045, .030, 'black')
        for s in (-1, 1): rod(H, spline([P(s * .48, y, 3.85), P(s * .66, y, 3.84), P(s * .80, y, 3.75), P(s * .86, y, 3.60)], 6 - 4 * (LOD[0] > 0)), .014, 'gear'); rod(H, [P(s * .36, .03, 3.80), P(s * .40, y, 3.84)], .012, 'maroon', 6)

def underframe(M):
    lod = LOD[0]
    def deck(x, y, z0, z1):
        """Plate with openings for the wheels"""
        if lod == 2: box(M, -x, x, -y, y, z0, z1, 'under', 0); return
        for a, b in ((-y, -1.40), (-.58, .58), (1.40, y)): box(M, -x, x, a, b, z0, z1, 'under', 0)
        for a, b in ((-1.40, -.58), (.58, 1.40)): [box(M, u, v, a, b, z0, z1, 'under', 0) for u, v in ((-x, -.57), (-.405, .405), (.57, x))]
    for s in (-1, 1):
        X_ = lambda a, b: sorted((s * a, s * b))
        box(M, *X_(.655, .720), -1.62, 1.62, .195, .262, 'under'); box(M, *X_(.62, .70), -.62, .62, .25, .60, 'under'); box(M, *X_(.60, .73), -.36, .36, .075, .160, 'under', .01); box(M, *X_(.64, .70), -.60, .60, .155, .200, 'under')
        if lod == 2: continue
        for y in (-AXLE, AXLE):
            box(M, *X_(.63, .77), y - .085, y + .085, .255, .455, 'under', .02); v = np.asarray(lathe([(.075, 0), (.075, .03), (.05, .045), (.0001, .045)], 14, 0)[0]).reshape(4, 14, 3) * (s, 1, 1) + (s * .77, y, .355); sheet(M, v, 'under', np.array([0, y, .355]), 2)
            for d in (-1, 1): bar(M, [(s * .69, y + d * .13, .57), (s * .69, y + d * .20, .25)], .05, .06, 'under', (1, 0, 0)); [rod(M, [(s * .70, y + d * (.135 + .02 * k), .57 - .05 * k), (s * .70, y + d * (.165 + .02 * k), .25)], .012, 'under', 6) for k in range(3) if not lod]
        for y in (-1, 1): bar(M, spline([(s * .60, y * 1.35, .60), (s * .60, y * 1.95, .40), (s * .60, y * 2.55, .60)], 5 - 3 * lod), .07, .07, 'under'); bar(M, [(s * .66, y * 1.55, .23), (s * .60, y * 1.95, .40)], .05, .06, 'under')
        if not lod:      # hoses and boxes seen between the wheels and the step
            box(M, *X_(.66, .86), 1.60 if s > 0 else -2.10, 2.10 if s > 0 else -1.60, .36, .58, 'under', .015); rod(M, spline([(s * .70, -.55, .30), (s * .80, -1.45, .40), (s * .78, -2.2, .47), (s * .55, -2.62, .55)], 6), .016, 'wire', 6); rod(M, spline([(s * .70, .55, .33), (s * .79, 1.45, .46), (s * .70, 2.3, .44), (s * .50, 2.62, .56)], 6), .014, 'wire', 6)
    box(M, -.62, .62, -.60, .60, .24, .62, 'under'); box(M, -.35, .35, -2.5, 2.5, .47, .64, 'under'); deck(.75, 1.75, .56, .64); box(M, -.62, .62, 1.95, 2.45, .34, .62, 'under'); box(M, -.62, .62, -2.45, -1.95, .34, .62, 'under'); deck(1.05, 2.62, .606, .66)
    if not lod:      # air tank, valves, pipes and hanging hoses between the lifeguard and the truck (28, 701, 698)
        for y in (-1, 1):
            r = lambda pts, *a: rod(M, [(x * y, v * y, z) for x, v, z in pts], *a)
            r([(.62, 2.72, .43), (.62, 2.75, .43), (.62, 3.30, .43), (.62, 3.33, .43)], [.05, .080, .080, .05], 'under', 14); [(r([(.62, v, .43), (.62, v + .02, .43)], .086, 'gear', 14), r([(.40, v + .01, .50), (.60, v + .01, .47)], .016, 'gear', 6)) for v in (2.86, 3.17)]
            r([(-.62, 2.80, .50), (-.62, 2.80, .36)], .045, 'under', 10); r([(-.62, 3.02, .50), (-.62, 3.02, .40), (-.62, 3.02, .33)], [.055, .055, .02], 'gear', 10); box(M, *sorted((-.75 * y, -.50 * y)), *sorted((3.18 * y, 3.42 * y)), .34, .52, 'under', .01); [r([(-.40, v, .48), (-.62, v, .48)], .016, 'gear', 6) for v in (2.80, 3.02, 3.30)]
            r(spline([(.62, 3.33, .43), (.45, 3.60, .40), (.15, 3.72, .45), (-.30, 3.70, .40), (-.62, 3.42, .44)], 6), .014, 'wire', 6); r(spline([(-.62, 2.80, .38), (-.40, 2.62, .30), (.10, 2.70, .33), (.60, 2.68, .42)], 6), .012, 'wire', 6); r([(-.70, 2.55, .56), (.70, 2.55, .56)], .017, 'under', 8)
            for x in (-.47, .47): r(spline([(x, 1.98, .50), (x, 1.62, .30), (x, 1.45, .10)], 5), .018, 'under', 8)      # sand pipes in front of the wheels
            for x in (-.22, .24): r(spline([(x, 3.86, .52), (x, 3.98, .36), (x + .05, 4.02, .28), (x + .02, 4.00, .40)], 5), .016, 'wire', 8)
    if lod < 2:
        for y in (-1, 1):      # boxes between truck and lifeguard, so no light runs through (28, 701)
            for x0, x1, a, b, z0 in ((-.70, -.30, 2.15, 2.62, .25), (.28, .70, 3.05, 3.55, .27)): box(M, x0, x1, *sorted((y * a, y * b)), z0, .50, 'under', .02); box(M, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, *sorted((y * (a + .1), y * (b - .1))), .49, .62, 'under', 0)
    for y in (-1, 1): box(M, -.45, .45, min(y * 2.45, y * 3.95), max(y * 2.45, y * 3.95), .46, .64, 'under'); box(M, -.40, .40, min(y * AXLE - .22, y * AXLE + .22), max(y * AXLE - .22, y * AXLE + .22), .23, .58, 'under', .03)

def wheelset(M):
    k = (40, 20, 12)[LOD[0]]
    for s in (-1, 1):
        for p, m in (([(R_WHEEL - .004, .530), (R_WHEEL, .520), (R_WHEEL + .002, .462), (R_WHEEL + .014, .452), (R_WHEEL + .020, .440), (R_WHEEL + .012, .428)], 'tread'), ([(R_WHEEL + .012, .428), (.290, .425), (.270, .470), (.085, .455), (.0001, .455)], 'wheel_face'), ([(.0001, .555), (.075, .555), (.085, .520), (.120, .512), (.270, .500), (.290, .530), (R_WHEEL - .004, .530)], 'wheel_face')):
            if LOD[0] == 2: p = p[::3] if m == 'tread' else [p[0], p[-1]]
            v = (np.asarray(lathe(p, k, 0)[0]).reshape(len(p), k, 3) - (.010, 0, 0)) * (s, 1, 1)      # flanges run 4 mm inside the rails
            M.add(v.reshape(-1, 3), quads(len(p), k, 2) if s > 0 else [q[::-1] for q in quads(len(p), k, 2)], m)
    rod(M, [(-.72, 0, 0), (.72, 0, 0)], .060, 'wheel_face', 14)

def inside(M):
    """As car 577 in 2022 (photo 703): dark padded seats with steel hoops, oak, cream ceiling, lit panels, steel poles, slatted floor, red corner seat, driver's stand"""
    lod = LOD[0]; W_ = 1.105
    for i in range(7): x = -1.10 + i * 2.2 / 7; M.put(rbox((2.2 / 7, 2 * YS, .016), 0, (x + 1.1 / 7, 0, FLOOR - .008)), 'slats', uv=None) if lod else slat(M, x, x + 2.2 / 7, -YS, YS)
    for y in (-1, 1):
        lo, hi = sorted((y * YS, y * 3.72)); x = -.44      # platform; the well of the step lies on the right
        for a, b in ((x, .16), (.16, .80)): slat(M, a, b, lo, hi)
        w = sorted((y * 2.70, y * 3.56)); slat(M, -.90, -.44, *w, .535); box(M, -.45, -.43, lo, hi, .52, FLOOR - .003, 'oak', 0); [box(M, -.90, -.44, v - .01, v + .01, .52, FLOOR, 'oak', 0) for v in (w[0] - .01, w[1] + .01)]
    for s in (-1, 1):
        sheet(M, [[(s * W_, y, z) for y in (-YS, YS)] for z in (FLOOR - .02, Z_RAIL)], 'oak', np.array([s * 9., 0, 1])); box(M, *sorted((s * 1.075, s * 1.12)), -YS, YS, 2.50, 2.72, 'oak'); box(M, *sorted((s * 1.05, s * 1.115)), -YS, YS, Z_RAIL - .03, Z_RAIL + .012, 'oak')
        if lod: box(M, *sorted((s * .74, s * 1.10)), -YS, YS, 2.72, 2.75, 'lamp_inside', 0)
        else:
            p, q = np.array([s * 1.085, 2.735]), np.array([s * .775, 2.985]); n = 2 * YS / 7; up = np.array([-s * .25, 0, -.31])
            for i in range(7): a, b = -YS + i * n + .018, -YS + (i + 1) * n - .018; sheet(M, [[(*(v[:1]), y, v[1]) for y in (a, b)] for v in (p, q)], 'lamp_inside', np.array([s * 1.3, 0, 3.2]))
            for i in range(8): y = -YS + i * n; bar(M, [(p[0], y, p[1]), (q[0], y, q[1])], .036, .030, 'oak', (0, 1, 0))
            for v in (p, q): bar(M, [(v[0], -YS, v[1]), (v[0], YS, v[1])], .040, .040, 'oak')
        for y in (*(i * PITCH for i in range(-2, 3)), -2.44, 2.44): box(M, *sorted((s * 1.075, s * 1.13)), y - .036, y + .036, Z_RAIL, 2.52, 'oak')      # posts between the windows
    k = 21 if not lod else 7; P = np.array([[(1.06 * r, y, Z_EDGE - .045 + (Z_TOP - Z_EDGE) * np.sqrt(1 - abs(r) ** 2.7)) for r in np.linspace(-1, 1, k)] for y in (-YC, YC)]); sheet(M, P, 'cream', np.array([0, 0, 9.]))
    out = np.array([(1.06, -YC), (1.06, -3.20), *((1.215 * np.sin(q), Y0 * -1 + R_END - 1.215 * np.cos(q)) for q in np.linspace(.80, -.80, 13 if not lod else 5)), (-1.06, -3.20), (-1.06, -YC)])
    for sy in (1, -1): sheet(M, np.array([[roof_pt(p, r, -.045) * (1, sy, 1) for p in out] for r in (1, .93, .8, .6, .35, 0)[::1 + lod]]), 'cream', np.array([0, 0, 9.])); T = np.diag([1., -1, -1, 1]); T[:3, 3] = 0, sy * 3.30, Z_TOP - .075; turned(M, T, [(.13, -.02), (.13, .01), (.115, .035), (.07, .052), (.0001, .057)], 16, 'lamp_inside')
    for sy, m in ((1, 'redpanel'), (-1, 'oak')):
        w = np.linspace(-.80, .80, 11 if not lod else 5) * T_SEAM; sheet(M, [end_at(w, z, -.052) * (1, sy, 1) for z in (FLOOR - .004, 1.607)], m, np.array([0, sy * -9., 1.2])); bar(M, end_at(w, 1.628, -.061) * (1, sy, 1), .020, .070, 'oak')      # rail under the windows, holds the lining to their frames
    for s in (-1, 1):
        for i in range(6):
            y = (i - 2.5) * PITCH * .985; low = {(1, 4): .16, (-1, 1): .10}.get((s, i), .03); box(M, *sorted((s * 1.070, s * 1.078)), y - .335, y + .335, 2.44 - low, 2.506, 'cloth', 0)
            if not lod: rod(M, [(s * 1.058, y - .345, 2.472), (s * 1.058, y + .345, 2.472)], .024, 'cloth', 8); rod(M, [(s * 1.070, y - .335, 2.44 - low), (s * 1.070, y + .335, 2.44 - low)], .007, 'oak', 6)
    box(M, -.29, .29, -3.990, -3.967, 2.30, 2.55, 'cloth', 0)
    zc = lambda x: Z_EDGE - .05 + (Z_TOP - Z_EDGE) * np.sqrt(1 - abs(x / 1.10) ** 2.7)
    for y in (-YS + .02, YS - .02):
        for s in (-1, 1):
            box(M, *sorted((s * .42, s * 1.10)), y - .02, y + .02, FLOOR, 1.50, 'oak'); box(M, *sorted((s * .42, s * .50)), y - .025, y + .025, 1.48, 2.60, 'oak'); box(M, *sorted((s * 1.00, s * 1.10)), y - .025, y + .025, 1.48, 2.60, 'oak')
            if not lod: at = lambda t, z, d, y=y, s=s: np.stack(np.broadcast_arrays(s * (.50 + np.asarray(t, float)), y + np.asarray(d), z), -1); ring(M, at, arch(0, .50, 1.50, 2.42), arch(.045, .455, 1.55, 2.33, .05), -.018, .018, 'oak', True); pane(M, at, arch(.045, .455, 1.55, 2.33, .05), 0.)
        box(M, -1.10, 1.10, y - .02, y + .02, 2.40, 2.74, 'oak'); poly(M, [(x, y + np.sign(y) * -.0, zc(x)) for x in np.linspace(-1.05, 1.05, 9)] + [(1.05, y, 2.70), (-1.05, y, 2.70)], 'oak', np.array([0, y * 9, 2.8])); poly(M, [(x, y + .001 * np.sign(y), zc(x)) for x in np.linspace(-1.05, 1.05, 9)] + [(1.05, y, 2.70), (-1.05, y, 2.70)], 'oak', np.array([0, 0, 2.8]))
    for y in np.arange(6) * .787 - 1.70:
        for a, b, sg in ((.22, 1.04, -1), (-1.04, -.62, 1)): seat(M, a, b, y, sg)      # sg: which edge is the aisle
    for x, y in ((1.108, -2.03), (1.108, -.41), (1.108, 2.0), (-1.108, -1.2), (-1.108, 2.03)): box(M, x - .002, x + .002, y - .105, y + .105, 2.265, 2.510, 'paper', 0)
    if lod: box(M, -.10, .50, -3.76, -3.45, FLOOR, 1.60, 'redpanel'); [bar(M, [(x, -YS, zc(x) + .005), (x, YS, zc(x) + .005)], .085, .045, 'oak') for x in (-.45, .45)]; return
    rod(M, [(-.31, -3.97, 2.552), (.31, -3.97, 2.552)], .020, 'cloth', 8); rod(M, [(-.29, -3.97, 2.30), (.29, -3.97, 2.30)], .007, 'oak', 6)
    for s in (-1, 1):      # posters under the ceiling, notices along the cornice, pulls on the window rails
        for k, y in enumerate((-1.99, -1.12, -.27, .58, 1.43)): a, b = np.array([s * .70, 0, zc(.70) - .008]), np.array([s * .51, 0, zc(.51) - .008]); n_ = unit(b - a); pic(M, ('poster', 'poster2')[(k + (s > 0)) % 2], (a + b) / 2 + (0, y, 0), .30, .205, (0, -s, 0), n_); [bar(M, [q + (0, y - .155, .001), q + (0, y + .155, .001)], .012, .008, 'steel') for q in (a, b)]
        for y in (-2.25, .20): pic(M, 'exit', (s * 1.0740, y, 2.612), .115, .086, (0, -s, 0), (0, 0, 1))
        pic(M, 'plate', (s * 1.0740, -.62, 2.605), .080, .060, (0, -s, 0), (0, 0, 1))
        for i in range(-2, 4): [box(M, *sorted((s * 1.128, s * 1.108)), y - .012, y + .012, 2.185, 2.208, 'chrome', .003) for y in (i * PITCH - .09, i * PITCH - PITCH + .09) if abs(y) < 2.35]
    for s in (-1, 1): pic(M, 'grille', (s * .17, -YS + .0415, 2.675), .17, .075, (-1, 0, 0), (0, 0, 1)); pic(M, 'grille', (s * .17, YS - .0415, 2.675), .17, .075, (1, 0, 0), (0, 0, 1))
    pic(M, 'plate', (-.30, -YS + .0415, 2.565), .100, .070, (-1, 0, 0), (0, 0, 1)); rod(M, [(.32, -YS + .035, 2.66), (.32, -YS + .062, 2.655)], .017, 'black', 10)
    for x in (-.45, .45): bar(M, [(x, -YS, zc(x) + .005), (x, YS, zc(x) + .005)], .085, .045, 'oak')
    for y in (-1.76, -.88, 0, .88, 1.76): bar(M, [(x, y, zc(x) + .012) for x in np.linspace(-.76, .76, 9)], .022, .022, 'oak')
    bar(M, [(0, -YS, zc(0) - .005), (0, YS, zc(0) - .005)], .040, .050, 'oak')
    for y in (-1.95, -1.1, -.25, .6, 1.45):      # straps: leather, grey triangular loop
        zt = zc(0) - .02; bar(M, [(0, y, zt), (0, y, zt - .24)], .028, .006, 'ochre', (0, 1, 0)); rod(M, spline([(0, y, zt - .235), (.03, y, zt - .26), (.085, y, zt - .385), (.07, y, zt - .41), (-.07, y, zt - .41), (-.085, y, zt - .385), (-.03, y, zt - .26), (0, y, zt - .235)], 3), .0095, 'grey', 6)
        for s in (-1, 1):      # round vents in the ceiling
            x, r = s * .60, .125; n = unit(np.array([-(zc(x + .01) - zc(x - .01)) / .02, 0, 1.])); T = place((x, y + .4, zc(x) - .001), -n); O = Mesh(); turned(O, np.eye(4), [(r, 0), (r * .96, .008), (.0001, .010)], 18, 'steel'); [O.add([(np.cos(w) * .035, np.sin(w) * .035, .0125), (np.cos(w - .11) * .105, np.sin(w - .11) * .105, .0125), (np.cos(w + .11) * .105, np.sin(w + .11) * .105, .0125)], [(0, 1, 2)], 'gap', np.tile([0, 0, 1.], (3, 1))) for w in np.arange(12) * np.pi / 6]; M.join(O, T)
    for x, y in ((-.53, -2.05), (-.53, -.48), (-.53, 1.10), (.16, -2.30)): rod(M, [(x, y, FLOOR), (x, y, zc(x) + .01)], .017, 'steel', 10); rod(M, [(x, y, FLOOR), (x, y, FLOOR + .02)], .035, 'steel', 10)
    rod(M, [(-.53, -2.05, 2.56), (-.53, 1.10, 2.56)], .016, 'steel'); rod(M, [(-.53, -2.05, 1.52), (-1.0, -2.05, 1.52)], .014, 'steel'); rod(M, [(.16, -2.30, 1.56), (.45, -2.60, 1.56)], .014, 'steel')
    box(M, -1.06, -.56, -2.56, -2.20, 1.10, 1.19, 'red_seat', .025); box(M, -1.06, -.60, -2.585, -2.52, 1.20, 1.62, 'red_seat', .025); box(M, -1.05, -.60, -2.55, -2.22, FLOOR, 1.10, 'oak')      # corner seat by the front wall
    box(M, .43, .55, -2.60, -2.46, 1.62, 1.90, 'validator', .015); box(M, .45, .53, -2.461, -2.452, 1.74, 1.86, 'black', .003); box(M, -.16, .16, -2.603, -2.590, 2.52, 2.61, 'lamp_inside', 0)
    # driver's stand: dark red desk with a sloping top (two dials, a row of switches), controller with a brass crown, air brake valve, handbrake wheel on its column, stool
    box(M, -.05, .60, -3.78, -3.66, FLOOR, 1.56, 'redpanel', .02); v, f = slab_x(np.array([(-3.80, 1.54), (-3.60, 1.54), (-3.60, 1.60), (-3.76, 1.765), (-3.80, 1.765)]), -.08, .60); M.add(v, f, 'redpanel'); up = unit(np.array([0, -.16, .165])); nn = np.array([0, up[2], -up[1]])
    pic(M, 'keys', np.array([.27, -3.68, 1.6825]) + nn * .003, .27, .135, (-1, 0, 0), up); [(pic(M, d, np.array([x, -3.68, 1.6825]) + nn * .010, .118, .118, (-1, 0, 0), up), rod(M, [np.array([x, -3.68, 1.6825]) - nn * .01, np.array([x, -3.68, 1.6825]) + nn * .0085], .072, 'chrome', 18)) for x, d in ((.055, 'dial'), (.505, 'dial2'))]
    up_ = lambda z: np.array(Matrix.Translation((.27, -3.42, z))); turned(M, up_(FLOOR), [(.150, 0), (.150, .03), (.125, .05), (.125, .60), (.150, .62), (.150, .66), (.120, .69), (.045, .71), (.045, .735), (.0001, .735)], 20, 'black'); turned(M, up_(FLOOR + .66), [(.152, 0), (.152, .012), (.118, .034), (.050, .054), (.050, .070), (.0001, .072)], 20, 'brass')
    rod(M, [(.27, -3.42, 1.488), (.20, -3.35, 1.500), (.13, -3.28, 1.500)], [.016, .010, .012], 'brass', 8); rod(M, [(.13, -3.28, 1.495), (.13, -3.28, 1.52), (.13, -3.28, 1.565), (.13, -3.28, 1.580)], [.011, .019, .021, .010], 'oak', 10)
    rod(M, [(.43, -3.57, FLOOR), (.43, -3.57, 1.42)], .022, 'steel', 10); rod(M, [(.43, -3.57, 1.40), (.43, -3.57, 1.42), (.43, -3.57, 1.47), (.43, -3.57, 1.49)], [.03, .048, .048, .02], 'brass', 12); rod(M, [(.43, -3.57, 1.485), (.45, -3.50, 1.50), (.47, -3.45, 1.50)], [.012, .009, .013], 'steel', 8)
    w = np.linspace(0, 2 * np.pi, 33); c = np.array([-.24, -3.26, 1.42]); rod(M, c + np.c_[np.cos(w) * .20, 0 * w, np.sin(w) * .20], .015, 'black', 8); [rod(M, [c, c + (np.cos(q) * .10, .012, np.sin(q) * .10), c + (np.cos(q) * .20, 0, np.sin(q) * .20)], [.014, .010, .010], 'black', 6) for q in (.5, 2.6, 4.7)]; rod(M, [c + (0, .045, 0), c + (0, .03, 0), c + (0, -.05, 0)], [.02, .038, .038], 'steel', 12); rod(M, [c + (0, .03, 0), c + (0, -.30, 0)], .018, 'steel', 8); box(M, -.31, -.17, -3.62, -3.46, 1.33, 1.51, 'black', .02); rod(M, [(-.24, -3.54, FLOOR), (-.24, -3.54, FLOOR + .03), (-.24, -3.54, FLOOR + .05), (-.24, -3.54, 1.40)], [.09, .09, .045, .035], 'black', 12); rod(M, [c + (.20, 0, 0), c + (.20, .085, 0)], .014, 'oak', 8)
    # what a working day leaves there: papers behind the windscreen, notices on the wall behind the driver, extinguisher, bag, switch box and lamp over the driver
    put = lambda c, sx, sz, rx, rz, m, t=.004: M.put(rbox((sx, t, sz), 0), m, R=kit.rot('Z', rz) @ kit.rot('X', rx), at=c)
    box(M, -.40, .24, -3.94, -3.74, 1.60, 1.638, 'oak', .006); put((-.17, -3.86, 1.695), .21, .15, -28, 4, 'paper'); put((.10, -3.86, 1.712), .15, .21, -40, -9, 'ochre')
    box(M, .56, .90, -2.646, -2.634, 2.08, 2.40, 'validator', 0); box(M, .60, .86, -2.650, -2.644, 2.12, 2.34, 'screen', 0); box(M, -.90, -.74, -2.644, -2.634, 1.50, 1.74, 'paper', 0); box(M, .43, 1.06, -2.654, -2.632, FLOOR, 1.49, 'redpanel', 0)
    rod(M, [(.62, -2.72, FLOOR), (.62, -2.72, FLOOR + .42), (.62, -2.72, FLOOR + .47), (.62, -2.72, FLOOR + .52)], [.065, .065, .03, .02], 'red_seat', 12); M.put(kit.pillow((.26, .13, .30), 5, 4, (.55, -2.71, 1.50)), 'black'); bar(M, [(.47, -2.70, 1.60), (.55, -2.645, 1.75), (.63, -2.70, 1.60)], .03, .008, 'black', (0, 1, 0))
    box(M, -.62, -.12, -3.52, -3.36, 2.88, 3.08, 'grey', .015); [rod(M, [(x, -3.515, 2.96), (x, -3.545, 2.96)], .016, c, 8) for x, c in ((-.54, 'red_seat'), (-.45, 'validator'), (-.36, 'chrome'), (-.27, 'black'), (-.19, 'black'))]
    rod(M, [(.32, -2.98, FLOOR), (.32, -2.98, FLOOR + .02), (.32, -2.98, FLOOR + .045), (.32, -2.98, 1.36)], [.17, .17, .032, .025], 'steel', 14); M.put(kit.pillow((.36, .34, .085), 3.2, 4, (.32, -2.98, 1.39)), 'seat'); M.put(kit.pillow((.34, .055, .20), 4, 4), 'seat', R=kit.rot('X', -6), at=(.32, -2.80, 1.68)); bar(M, [(.32, -2.90, 1.355), (.32, -2.785, 1.40), (.32, -2.772, 1.66)], .045, .010, 'steel', (1, 0, 0)); q = np.linspace(0, 2 * np.pi, 17); rod(M, np.c_[.32 + .15 * np.cos(q), -2.98 + .15 * np.sin(q), np.full(17, FLOOR + .24)], .009, 'steel', 6); [rod(M, [(.32, -2.98, FLOOR + .24), (.32 + .15 * np.cos(a), -2.98 + .15 * np.sin(a), FLOOR + .24)], .007, 'steel', 6) for a in (0, 2.1, 4.2)]
    # rear platform: shunting switch, handbrake, panel
    box(M, -.45, .15, 3.60, 3.66, FLOOR, 1.50, 'oak'); box(M, .18, .40, 3.42, 3.62, FLOOR, 1.50, 'black', .03); rod(M, [(.29, 3.52, 1.49), (.29, 3.52, 1.56)], .018, 'brass')
def slat(M, x0, x1, y0, y1, z=None):
    """Ribbed floor: one strip of the picture is eight slats wide"""
    z = FLOOR if z is None else z; n = max(1, round((x1 - x0) / .32)); e = np.linspace(x0, x1, n + 1)
    for a, b in zip(e, e[1:]): M.add([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], [(0, 1, 2, 3)], 'slats', np.tile([0, 0, 1.], (4, 1)), [(y0, 0), (y0, 1), (y1, 1), (y1, 0)])
def seat(M, a, b, y, sg):
    """Bench for one or two, looking forward: back with a steel edge and a hoop at the aisle, cushion, cast frame. sg -1: aisle at a, 1: at b"""
    c = (a + b) / 2; R = kit.rot('X', -8); w = (b - a) / 2
    if LOD[0]: box(M, a - .06 * (sg > 0), b + .06 * (sg < 0), y - .43, y - .03, FLOOR + .38, FLOOR + .46, 'seat', 0); M.put(rbox((b - a, .05, .56), 0), 'seat', R=R, at=(c, y + .005, FLOOR + .72)); return
    P = np.array([(-w, -.27), (w, -.27), (w, .245), (w - .035, .28), (-w + .16, .28), (-w + .10, .24), (-w + .05, .16), (-w, .13)]) * ((1, 1) if sg < 0 else (-1, 1)); P = P if sg < 0 else P[::-1]; at = np.array([c, y + .005, FLOOR + .72]); F = lambda p, d=0.: np.array([(x, d, z) for x, z in p]) @ R.T + at
    v, f, n = kit.prism(P, -.022, .022, .008); Q = np.array([[1, 0, 0], [0, 0, 1.], [0, 1, 0]]); M.add(v @ Q.T, [q[::-1] for q in f], 'seat', n @ Q.T, R=R, at=at); v = v * (1, 1, -1); M.add(v @ Q.T, f, 'seat', (n * (1, 1, -1)) @ Q.T, R=R, at=at)
    q = [p for p in P.tolist() if p[1] > .1]; q = sorted(q, key=lambda p: p[0] * -sg); rod(M, F(q, .0), .012, 'chrome', 7)
    x0 = a if sg < 0 else b; d = 1 if sg < 0 else -1; rod(M, spline(F([(x0 - c + d * .004, .13), (x0 - c + d * .004, .30), (x0 - c + d * .035, .365), (x0 - c + d * .085, .365), (x0 - c + d * .115, .32), (x0 - c + d * .12, .26)]), 5), .0095, 'chrome', 7)
    M.put(kit.pillow((2 * w, .42, .095), 5, 4, (c, y - .245, FLOOR + .425)), 'seat')
    x = x0 + d * .05; bar(M, [(x, y - .44, FLOOR + .355), (x, y + .02, FLOOR + .355), (x, y + .03, FLOOR + .50)], .05, .045, 'ochre', (1, 0, 0)); rod(M, [(x, y - .20, FLOOR), (x, y - .20, FLOOR + .03), (x, y - .20, FLOOR + .08), (x, y - .20, FLOOR + .34)], [.062, .055, .028, .036], 'ochre', 10); x = x0 + d * (2 * w - .03); box(M, x - .02, x + .02, y - .44, y - .02, FLOOR + .33, FLOOR + .38, 'ochre'); rod(M, [(x, y - .22, FLOOR), (x, y - .22, FLOOR + .35)], .024, 'ochre', 8)

def mirror(M):
    """On the door post at the right front corner"""
    if LOD[0] == 2:
        box(M, -1.25, -1.08, -3.835, -3.80, 2.10, 2.44, 'black'); [bar(M, [(-.94, -3.61, z), (-1.15, -3.81, z)], .022, .022, 'grey') for z in (2.05, 2.46)]; return
    rod(M, spline([(-.960, -3.63, 2.455), (-1.10, -3.80, 2.500), (-1.215, -3.885, 2.490), (-1.225, -3.90, 2.25), (-1.215, -3.885, 2.05), (-1.10, -3.80, 2.015), (-.960, -3.63, 2.015)], 5 - 3 * LOD[0]), .011, 'grey')
    M.put(kit.pillow((.185, .060, .35), 6, 4) if not LOD[0] else rbox((.175, .035, .34), 0), 'black', R=kit.rot('Z', 24), at=(-1.155, -3.835, 2.27)); M.put(rbox((.150, .004, .31), .0), 'mirror', R=kit.rot('Z', 24), at=np.array([-1.155, -3.835, 2.27]) + kit.rot('Z', 24) @ (0, .030, 0))
    for z in (2.18, 2.36): rod(M, [(-1.222, -3.895, z), (-1.17, -3.845, z)], .010, 'black', 6)
WIPER = (0., -(Y0 + .004), 2.605)
def wiper(M):
    """Two arms and an upright blade in front of the middle window; the object turns about its own y axis at the top"""
    y = WIPER[1] - .008; box(M, -.045, .045, y - .012, y + .03, 2.585, 2.625, 'rubber')
    for x in (-.028, .028): rod(M, [(x, y - .012, 2.605), (x - .165, y - .018, 2.29)], .0055, 'rubber', 6)
    rod(M, [(-.225, y - .018, 2.29), (-.125, y - .018, 2.29)], .006, 'rubber', 6); bar(M, [(-.180, y - .012, 2.47), (-.180, y - .012, 2.07)], .016, .014, 'rubber', (0, 1, 0))

# ---------- letters
def along(M, P, z0, z1, mat, px, off=.0025, top=0.):
    """Letters on the wall along plan points P, from left to right for who reads them. px: left, top, right, bottom in the picture. top: how much further out the upper edge is"""
    w, h = dict(text=(1024, 512), brand=(1024, 256))[mat]; P = np.asarray(P, float); t = unit(np.gradient(P, axis=0)); n = np.c_[t[:, 1], -t[:, 0]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = (px[0] + (px[2] - px[0]) * L / L[-1]) / w; k = len(P); p = P + n * off; z0, z1 = np.broadcast_to(z0, k), np.broadcast_to(z1, k)
    M.add(np.r_[np.c_[p, z0], np.c_[p + n * top, z1]], [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], mat, np.tile(np.c_[n, np.zeros(k)], (2, 1)), np.r_[np.c_[u, np.full(k, 1 - px[3] / h)], np.c_[u, np.full(k, 1 - px[1] / h)]])
def spot(c, w, d, n=2): c, d = np.asarray(c, float), np.asarray(d, float); return c + d * np.linspace(-w / 2, w / 2, n)[:, None]
def letters(M):
    num = (14, 6, 240, 114); arc = lambda c, w, s: (end_at(np.linspace(c - w / 2, c + w / 2, 7) / R_END, 0)[:, :2]) * s
    off = .008 if LOD[0] == 2 else .0025
    for s in (1, -1): along(M, arc(0, .175, s), 2.690, 2.7736, 'text', num, off)
    along(M, spot((HW, 0), .20, (0, 1)), 2.650, 2.746, 'text', num, off); along(M, spot((-HW, 0), .20, (0, -1)), 2.650, 2.746, 'text', num, off)
    if LOD[0] == 2: return
    f = fascia(); f = f[(f[:, 1] < -2.6) & (f[:, 1] > -3.62)]; X_ = lambda y: np.interp(-y, -f[:, 1], f[:, 0])
    for a, b, px, s in ((-2.84, -3.38, (248, 14, 628, 106), 1), (3.24, 2.873, (686, 14, 944, 106), -1)): y = np.linspace(a, b, 13); along(M, np.c_[-X_(-np.abs(y)), y], 2.645, 2.775, 'text', px)      # ENTRADA in front, SAIDA behind, both on the right
    e = flat_at(-T_SEAM + .095 / R_END, -np.arcsin(.358 / R_END) - .035 / R_END)[0]; q = e(np.array([.055, .275]), 0, -.034)[:, :2]; along(M, q, 1.700, 1.920, 'text', (20, 150, 190, 340), 0)      # paper card behind the windscreen
    if not LOD[0]: b = np.array([0, .002]); poly(M, [(*(q[0] + b), 1.700), (*(q[-1] + b), 1.700), (*(q[-1] + b), 1.920), (*(q[0] + b), 1.920)], 'paper', np.array([0, 0, 1.8]))      # its blank back, for who sits inside
    if LOD[0]: return
    for s in (-1, 1):
        for y in (-1.62, .81): along(M, spot((s * 1.0745, y), .19, (0, -s)), 2.565, 2.655, 'text', (230, 150, 440, 250), .002)
    y = -YS + .02 + .021; along(M, spot((-.76, y), .30, (-1, 0)), 2.44, 2.60, 'text', (700, 150, 1000, 310), .002); along(M, spot((.76, y), .11, (-1, 0)), 2.49, 2.54, 'text', (796, 336, 906, 396), .002); along(M, spot((-.75, y), .22, (-1, 0)), 1.72, 1.96, 'text', (470, 150, 670, 370), -.018); box(M, -.859, -.641, y - .0230, y - .0195, 1.722, 1.958, 'paper', 0)
def brand(M):
    """Name and rings of the operator: one object of its own, nothing depends on it"""
    T_, R_ = (14, 24, 680, 216), (745, 30, 1015, 226)      # places solved from photos 28 (left side) and 699 (right side, front)
    for sx, y, w in ((1, 2.02, 1.085), (-1, -1.83, .90)): h = w * 192 / 666; a, b = 1.285 - h / 2, 1.285 + h / 2; along(M, spot((sx * (HW + lean(a)), y), w, (0, sx)), a, b, 'brand', T_, .016 if LOD[0] == 2 else .003, lean(b) - lean(a))
    for sg in (1, -1): z = 1.43; P = end_at(-.71 + np.linspace(-.5, .5, 7) * .2576 / R_END, z, 0, (Z_BELT - z) / (Z_BELT - Z_CREASE))[:, :2] * sg; along(M, P, z - .0935, z + .0935, 'brand', R_, .003)

# ---------- the car
PIV = np.array([0, .71, 3.46]); TIE = POLE - .2; EYE_ROPE, BEND = np.array([.365, 4.022, 2.12]), np.array([.365, 4.110, 2.785])      # foot of the pole, place of the rope on it, hook of the rope at the rear window, where the rope passes the rain tube at the roof edge
def shoe(M, lod):
    """Head of the pole: collar, fork with round ends, and the grooved wheel that runs on the wire (car 554, photo 1126)"""
    at = lambda y, x=0, z=0: PIV + (x, y, z); c = at(POLE - .03); n = (24, 12, 8)[lod]
    p = [(.0001, -.017), (.030, -.017), (.055, -.015), (.055, -.011), (.045, -.004), (.045, .004), (.055, .011), (.055, .015), (.030, .017), (.0001, .017)][:: 1 if lod < 2 else 3]; v = np.asarray(lathe(p, n, 0)[0]).reshape(len(p), n, 3) + c; sheet(M, v[::-1], 'tread' if lod < 2 else 'gear', c, 2)
    if lod: bar(M, [at(POLE - .16), at(POLE - .02)], .055, .04, 'gear'); return
    rod(M, [at(POLE - .21), at(POLE - .20), at(POLE - .13), at(POLE - .11)], [.019, .026, .026, .020], 'gear', 12); rod(M, [c - (.036, 0, 0), c + (.036, 0, 0)], .010, 'steel', 8)
    for s in (-1, 1): bar(M, [at(POLE - .15, s * .012), at(POLE - .11, s * .026), at(POLE - .03, s * .026)], .007, .036, 'gear'); rod(M, [c + (s * .0225, 0, 0), c + (s * .0295, 0, 0)], .024, 'gear', 14)
def pole_angle(wire): return float(np.arcsin((wire - .055 - PIV[2]) / (POLE - .03)))
def rope(lod):
    """The part that hangs still: from the roof edge down to the hook, then its spare length in a loop that ends there"""
    M = Mesh(); h = EYE_ROPE; rod(M, spline([BEND, (BEND + h + (0, .045, .08)) / 2, h + (0, .045, .08), h + (0, .03, .02), h + (-.07, .055, .03), h + (-.13, .07, -.5), h + (-.10, .08, -.92), h + (-.03, .08, -.92), h + (0, .05, -.5), h + (0, .03, .0), h + (0, -.03, 0)], 6 - 3 * lod), .006, 'wire', 6); return M
def pieces(lod, leaves=(), apart=False):
    """Everything as collectors: {name: (collector, turning point)}. Doors named in leaves become pieces of their own, the others belong to the body; apart: so does the inside, near.js hides it for who rides"""
    LOD[0] = lod; kit.COARSE[0] = lod > 0; kit.SWAP.clear(); kit.SWAP.update(SWAPS[lod]); Mesh.count_pieces = 0; O = {}; no = np.zeros(3); S, T = Mesh(), Mesh()
    for H_, opened, mir in ((S, {1: 1}, False), (S, {0: 1, 2: .45}, True), (T, {0: 1, 2: .3}, False), (T, {0: 1, 1: .6, 2: 1}, True)): q = Mesh(); half_side(q, opened); H_.join(q, mirror=mir)      # front left, front right, rear right, rear left
    end(S, True); sign_box(S); end(T, False); sign_box(T); L, R = Mesh(), Mesh(); bay(L, False); bay(R, True); S.join(L).join(R, mirror=True); T.join(R).join(L, mirror=True)      # T is turned: its left is the tram's right
    D = Mesh()
    for n, right, turn, mir in (('fl', False, False, False), ('fr', True, False, True), ('rr', True, True, False), ('rl', False, True, True)):
        for w in (1, 2):
            q = Mesh(); leaf(q, w, right); q = Mesh().join(q, mirror=mir); q = Mesh().join(q, TURN if turn else None)
            if n not in leaves: D.join(q); continue
            p = np.array([*door_at(HINGE[w][0], 0, HINGE[w][1])[:2], .75]) * (-1 if mir else 1, 1, 1); p = p * (-1, -1, 1) if turn else p; e = -DU if w == 1 else DU; O[f'door_{n}_{w}'] = q, p, float(np.sign(np.cross([*e, 0], [*(-DN), 0])[2])) * (-1 if mir else 1) * 86.
    B = Mesh().join(S).join(T, TURN); vents(B); mirror(B); roof_things(B); underframe(B)
    if lod < 2: M = Mesh() if apart else B; inside(M)
    if apart: O['inside'] = M, no
    if D.v: B.join(D)
    if lod == 2: panto(B, B, B); box(B, -.08, .08, .63, .79, Z_TOP, PIV[2], 'gear')      # foot of the pole
    O['body'] = B, no; M = Mesh(); letters(M)
    O['letters'] = M, no
    M = Mesh(); brand(M); O['brand'] = M, no
    for n, r, t in (('front', 1, None), ('rear', 0, TURN)): M = Mesh(); sign_faces(M, r); O[f'sign_{n}'] = Mesh().join(M, t), no
    M = Mesh(); wheelset(M); O['wheel'] = M, no
    if lod < 2: P = [Mesh(), Mesh(), Mesh()]; panto(*P); O.update(zip(('panto_low', 'panto_up', 'panto_head'), zip(P, (FOOT, KNEE, HEAD)))); M = Mesh(); wiper(M); O['wiper'] = M, np.array(WIPER)
    M = Mesh(); at = lambda y, x=0, z=0: PIV + (x, y, z); rod(M, [at(0), at(.35), at(POLE - .12)], [.034, .028, .018], 'gear', 10); shoe(M, lod)
    if lod < 2: rod(M, [at(TIE - .035), at(TIE - .02), at(TIE + .02), at(TIE + .035)], [.019, .028, .028, .019], 'wire', 8); rod(M, [at(TIE, 0, -.012), at(TIE, 0, -.05)], .009, 'wire', 6)      # clamp and eye of the rope
    O['pole'] = M, PIV; return O
def build(col, lod):
    O = pieces(lod, ('fl', 'fr', 'rr', 'rl') if not lod else ()); root = kit.empty(f'tram_LOD{lod}', col, (0, 0, 0)); an = pole_angle(WIRE); tip = PIV + np.array([0, TIE * np.cos(an) + .04 * np.sin(an), TIE * np.sin(an) - .04 * np.cos(an)])
    if lod < 2: P = Mesh(); [P.join(O.pop(k)[0]) for k in ('panto_low', 'panto_up', 'panto_head')]; O['pantograph'] = P, FOOT; M = rope(lod); rod(M, [BEND, tip], .006, 'wire', 6); O['rope'] = M, np.zeros(3)
    else: M = Mesh(); rod(M, [EYE_ROPE, BEND, tip], .008, 'wire', 3); O['rope'] = M, np.zeros(3)
    for n, (M, piv, *deg) in O.items():
        o = finish(M, 'wheel_F' if n == 'wheel' else n, col, piv, root)
        if deg: o['open_degrees'] = deg[0]
        if n == 'brand': o.name = f'brand_trams_{lod}'
        if n == 'pole': o.rotation_euler = (an, 0, 0); o['wire_height'] = WIRE; o['length'] = POLE; o['on_wire_degrees'] = math.degrees(an); o['on_hook_degrees'] = HOOK
        if n == 'wheel': o.location = (0, -AXLE, R_WHEEL); r = bpy.data.objects.new(f'tram_wheel_R_{lod}', o.data); col.objects.link(r); r.parent = root; r.location = (0, AXLE, R_WHEEL); o['wheel_radius'] = r['wheel_radius'] = R_WHEEL
    return root
HOOK = 8.3      # degrees at which the lowered pole lies in the fork behind the resistors

# tint of a pane (.50) and its smears are in tram_glass_c.webp (tex_tram.glass): the browser shows seats through it, but not a bright saloon
def materials():
    m = kit.mat; m('tram_skin', tex='tram_c.webp', nrm='tram_n.webp', orm='tram_orm.webp', k=1 / X.NK, two=True); m('tram_glass', rough=.015, tex='tram_glass_c.webp', clip=True, two=True); kit.MATS['tram_glass'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .22; m('tram_lens', (.10, .10, .102), .02, alpha=.12); m('tram_text', tex='tram_text_c.webp', rough=.45, clip=True); m('tram_brand', tex='tram_brand_c.webp', rough=.4, clip=True); s = m('tram_sign', tex='tram_sign_c.webp', rough=.6)
    for n, c, r, k, e, st in (('lamp_head', (.80, .79, .74), .14, 1, (1, .86, .62), 6.), ('lamp_side', (.78, .79, .80), .14, 1, (.9, .95, 1), 0), ('lamp_tail', (.30, .010, .010), .25, 0, (1, .02, .012), .8), ('lamp_turn', (.36, .075, .008), .12, 0, (1, .34, .02), 0), ('lamp_inside', (.30, .29, .25), .35, 0, (1, .80, .52), 1.0)): x = m('tram_' + n, c, r, k, emit=e); x.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = st; x['lit_strength'] = st or dict(lamp_side=2., lamp_turn=.55)[n]
    bpy.data.materials['tram_lamp_tail']['brake_strength'] = 2.
    h = bpy.data.materials['tram_lamp_head'].node_tree; g = h.nodes.new('ShaderNodeTexImage'); g.image = kit.image('tram_lamp_c.webp', 'sRGB'); h.links.new(g.outputs[0], h.nodes['Principled BSDF'].inputs['Emission Color'])
    t = s.node_tree; i = t.nodes['Principled BSDF'].inputs; t.links.new(next(n for n in t.nodes if n.type == 'TEX_IMAGE').outputs[0], i['Emission Color']); i['Emission Strength'].default_value = .10; s['lit_strength'] = .45
    t = bpy.data.materials['tram_skin'].node_tree; g = bpy.data.node_groups.get('glTF Material Output')      # red of tram_orm is the occlusion of the glb (tex_tram.INSIDE); Blender itself does not use it
    if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    n = t.nodes.new('ShaderNodeGroup'); n.node_tree = g; t.links.new(next(q for q in t.nodes if q.type == 'SEPARATE_COLOR').outputs[0], n.inputs[0])
    for x in bpy.data.materials:      # no picture repeats: in the browser the smaller versions would mix its left edge into its right one
        for q in x.node_tree.nodes if x.node_tree else ():
            if q.type == 'TEX_IMAGE': q.extension = 'EXTEND'

def cycles_glass():
    """Only for our own pictures, after the glb is written: the browser adds the mirror image of a pane at full strength, Cycles would fade it with the tint"""
    t = bpy.data.materials['tram_glass'].node_tree; N = t.nodes; f, a, g, m = (N.new('ShaderNode' + k) for k in ('Fresnel', 'BsdfTransparent', 'BsdfGlossy', 'MixShader')); f.inputs['IOR'].default_value = 1.9; bpy.data.materials['tram_lens'].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 4.; a.inputs[0].default_value = .86, .90, .885, 1; g.inputs['Roughness'].default_value = .012
    for k, x in enumerate((f, a, g)): t.links.new(x.outputs[0], m.inputs[k])
    t.links.new(m.outputs[0], next(n for n in N if n.type == 'OUTPUT_MATERIAL').inputs[0])

def points(o): return np.array([o.matrix_world @ v.co for v in o.data.vertices])
def check(col):
    """Main sizes against the maker's data sheet, nothing under the rail, nothing loose, nothing of the inside through the skin, every leaf can open"""
    P = {o.name: points(o) for o in col.objects if o.type == 'MESH'}; b = P['tram_body_0']; wall = b[(b[:, 2] > 2.504) & (b[:, 2] < 2.506) & (np.abs(b[:, 1]) < YS)]; ap = b[(b[:, 2] > .604) & (b[:, 2] < .6051) & (np.abs(b[:, 1]) < 4.2)]
    got = dict(length=np.ptp(ap[:, 1]), width=np.ptp(wall[:, 0]), height=Z_TOP, wheelbase=2 * AXLE, rail=min(p[:, 2].min() for p in P.values())); print('CHECK', {k: round(float(v), 3) for k, v in got.items()}, 'tip of the pole', P['tram_pole_0'][:, 2].max().round(3))
    w = np.array([v.co for v in col.objects['tram_wheel_F_0'].data.vertices]); assert np.abs(w[np.hypot(w[:, 1], w[:, 2]) > R_WHEEL + .010][:, 0]).max() < GAUGE / 2, 'flanges do not fit between the rails'
    assert abs(got['length'] - 8.385) < .03 and abs(got['width'] - 2.378) < .02 and abs(got['height'] - 3.19) < .03 and -.03 < got['rail'] < .01, got
    M = Mesh(); LOD[0] = 0; kit.COARSE[0] = False; inside(M); p = np.abs(np.concatenate(M.v)); f = fascia(); lim = np.interp(p[:, 1], -f[:, 1], f[:, 0]); r = np.hypot(p[:, 0], np.maximum(p[:, 1] - (Y0 - R_END), 0)); bad = (p[:, 0] > lim - .045) | ((p[:, 1] > 3.52) & (r > R_END - .05)) | (p[:, 2] > np.array([roof_z(min(x / (HW + .02), 1)) for x in p[:, 0]]) - .02) | ((p[:, 1] > 2.75) & (p[:, 1] < 3.52) & (p[:, 2] < 2.5) & ((p[:, :2] * (1, -1) - A) @ DN > -.09)); assert not bad.any(), ('inside comes through the skin', np.unique(np.concatenate(M.v)[bad].round(3), axis=0).tolist())
    for q in kit.loose(col, .012): print('LOOSE', q)

def rope_clear(col, lod):
    from mathutils.bvhtree import BVHTree; tree = lambda o: BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); b, r = (col.objects[f'tram_{n}_{lod}'] for n in ('body', 'rope'))
    hit = [(r.matrix_world @ r.data.polygons[j].center).to_tuple(2) for _, j in tree(b).overlap(tree(r))]; hit = [h for h in hit if h[2] > 2.25]; assert not hit, f'the rope cuts the body at {hit[:5]}'

def main():
    import argparse; a = argparse.ArgumentParser(); a.add_argument('--lod', type=int, default=0); a.add_argument('--draft', action='store_true', help='one level, no glb'); a.add_argument('--stage', action='append', help='x,y,heading: put it on the road there; without it, on a free place on the road of the square'); o = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []); o.stage = o.stage or ['-8,-81.5,-128']
    bpy.ops.wm.read_factory_settings(use_empty=True); materials(); S = bpy.context.scene.collection; made = {}
    for lod in [o.lod] if o.draft else range(LODS):
        c = bpy.data.collections.new(f'tram_LOD{lod}'); S.children.link(c); build(c, lod); bpy.context.view_layer.update(); made[lod] = c; me = [x for x in c.objects if x.type == 'MESH']; print('BUILT', c.name, sum(sum(len(p.vertices) - 2 for p in x.data.polygons) for x in me), 'triangles,', sum(len(x.data.materials) for x in me), 'draw calls', {x.name: sum(len(p.vertices) - 2 for p in x.data.polygons) for x in me})
        if lod == 0: check(c)
        if lod < 2: rope_clear(c, lod)
        print('FACING', c.name, 'faces missing in the browser:', kit.facing(c))
    if not o.draft:
        for x in bpy.data.objects: x.select_set(True)
        f = HERE / 'cache/tram/new/tram_parked.glb'; f.parent.mkdir(parents=True, exist_ok=True); bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False, export_cameras=False, export_lights=False); kit.pack(f); print('WROTE', f, round(f.stat().st_size / 1e6, 2), 'MB'); assert f.stat().st_size < 8e6
    cycles_glass()
    for l, c in made.items():
        if l != o.lod: [bpy.data.objects.remove(x) for x in list(c.objects)]; bpy.data.collections.remove(c)
    if o.stage:
        z = kit.ground(); c = made[o.lod]; root = next(x for x in c.objects if x.name == f'tram_LOD{o.lod}')
        for i, spec in enumerate(o.stage):
            x, y, h = map(float, spec.split(',')); R = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(h), 4, 'Z'); g = max(z(*(R @ Matrix.Translation((sx * .48, sy * AXLE, 0))).translation[:2]) for sx in (-1, 1) for sy in (-1, 1)); T = Matrix.Translation((0, 0, g)) @ R; print('STAGE', spec, 'road', round(g, 3))
            if i == len(o.stage) - 1: root.matrix_world = T; break
            new = {q: q.copy() for q in c.objects if q.name in {root.name, *(k.name for k in root.children)}}
            for q, n in new.items(): c.objects.link(n); n.parent = new.get(q.parent); n.matrix_basis = T if q == root else q.matrix_basis
    bpy.data.orphans_purge(do_recursive=True); (HERE / 'tram_stage').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'tram_stage' / (f'lod{o.lod}.blend' if o.lod else 'part.blend')), compress=True)
if __name__ == '__main__': main()
