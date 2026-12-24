# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone figures from traced layers. On a photo with a solved camera every piece one sees (cloth panel, arm, finger, face) is an outline in photo pixels with a depth and rounded edges, folds are lines cut into it;
the nearest layer wins, so steps, shadows and outlines fall exactly where they are in the photo. The result is one carved surface with a plain round back.
Heads and free things (cross, flag, pillar) come from the kit sculpt.py: they are seen from all sides.
uv run -q --with numpy --with scipy --with pillow --with matplotlib --with fast-simplification python parts/padrao/relief.py <file with FIGS> [name]      -> cache/fig_<name>.npz (same form as sculpt.py)
Photos are only looked at: no pixel value goes into the shape."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import importlib, pathlib
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator, RBFInterpolator
from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE / 'measure')]
import curves
STEP = .4      # photo pixels between two points of the surface: about 1 cm
def smooth(p, n=2, closed=True):
    """Corners cut twice: a soft outline."""
    p = np.asarray(p, float)
    for _ in range(n):
        q = np.roll(p, -1, 0) if closed else p[1:]; a = p if closed else p[:-1]; r = np.stack([.8 * a + .2 * q, .2 * a + .8 * q], 1).reshape(-1, 2); p = r if closed else np.vstack([p[:1], r, p[-1:]])
    return p
def L(poly, u, r=.14, h=None, folds=(), hole=None, soft=2, thick=None):
    """One layer. poly = outline in photo pixels. u = metres towards the viewer from the figure's own depth: a number, or [(x, y, u), ...] (2 = slope along the line, 3 = plane, more = curved surface).
    r = metres from the edge over which it rounds off, h = how much lower the edge lies (h = r is a round limb; default .7 r). folds = [(points, width m, depth m), ...]: a valley with sharp bottom, dying out at both ends; negative depth = ridge. hole = outline cut out. soft = 0 keeps corners. thick = a free piece (raised hand, staff, brush, sword blade): it gets its own body, so many metres thick, instead of the deep one."""
    return dict(poly=poly, u=u, r=r, h=.7 * r if h is None else h, folds=folds, hole=hole, soft=soft, thick=thick)
def K(poly, u, lines, rim=-.04, folds=(), hole=None, soft=1, thick=None, blur=1.6):
    """Carved cloth: flat faces between ridges and valleys, as this sculptor cut it. lines = [(points, height), ...]: along each line the cloth lies `height` metres above (+, ridge) or below (-, valley) the layer's own depth u;
    one height, or one per point. rim = the same for the outline (one number, or one per corner of poly). Between the lines the faces are plane; blur = softness of the ridges in steps of the surface."""
    return dict(L(poly, u, 1, 0, folds, hole, soft, thick), lines=lines, rim=rim, blur=blur)
def tubeline(p, w, u, r=None, folds=(), thick=None):
    """A limb, finger, cord or staff along a line: w = width in pixels, one number or one per point."""
    p = np.asarray(p, float); w = np.broadcast_to(np.asarray(w, float), len(p)); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = d[:, ::-1] * [1, -1]; e0, e1 = p[0] - d[0] * w[0] * .35, p[-1] + d[-1] * w[-1] * .35
    return L(np.vstack([p + n * w[:, None] / 2, e1, (p - n * w[:, None] / 2)[::-1], e0]), u, r or float(w.mean()) * .0135, float(w.mean()) * .0135 if r is None else None, folds, thick=thick)
def swell(m, d):
    """0 at the edge to 1 in the middle of a layer, smooth without a ridge along the middle."""
    g = nd.gaussian_filter(np.where(m, d, 0), 6); return np.sqrt(np.clip(g / max(g.max(), 1e-6), 0, 1))
def field(layers, box, px):
    """Depth of the surface over the box; -inf where nothing is. px = metres per photo pixel."""
    nx, ny = (int((box[2] - box[0]) / STEP), int((box[3] - box[1]) / STEP)); X, Y = np.meshgrid(box[0] + (np.arange(nx) + .5) * STEP, box[1] + (np.arange(ny) + .5) * STEP); U = np.full((ny, nx), -np.inf); who = np.full((ny, nx), -1)
    def mask(p): im = Image.new('L', (nx * 3, ny * 3)); ImageDraw.Draw(im).polygon([((x - box[0]) / STEP * 3, (y - box[1]) / STEP * 3) for x, y in p], fill=255); return np.asarray(im.resize((nx, ny), Image.BOX)) > 127
    for i, l in enumerate(layers):
        m = mask(smooth(l['poly'], l['soft'])); m &= ~mask(smooth(l['hole'], 2)) if l['hole'] is not None else True
        if not m.any(): print('  layer', i, 'is empty'); continue
        u = l['u']
        if np.isscalar(u): D = np.full(m.shape, float(u))
        else:
            a = np.asarray(u, float); P = np.stack([X[m], Y[m]], 1); D = np.zeros(m.shape)
            if len(a) == 2: d = a[1, :2] - a[0, :2]; D[m] = a[0, 2] + (a[1, 2] - a[0, 2]) * np.clip((P - a[0, :2]) @ d / (d @ d), -.3, 1.3)
            else: D[m] = RBFInterpolator(a[:, :2], a[:, 2], kernel='thin_plate_spline', degree=1)(P)
        if 'lines' in l:
            c, k = [], []
            for line, up, close in [(l['poly'], l['rim'], True)] + [(a, b, False) for a, b in l['lines']]:
                p = np.asarray(line, float); up = np.broadcast_to(np.asarray(up, float), len(p)); q = np.column_stack([p, up]); q = np.vstack([q, q[:1]]) if close else q; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]; g = np.linspace(0, t[-1], max(2, int(t[-1] / 2.5) + 1)); c.append(np.column_stack([np.interp(g, t, q[:, a]) for a in (0, 1)])); k.append(np.interp(g, t, q[:, 2]))
            c, k = np.vstack(c), np.concatenate(k); P = np.stack([X[m], Y[m]], 1); c, i0 = np.unique(c.round(2), axis=0, return_index=True); k = k[i0]; f = LinearNDInterpolator(c, k)(P); bad = ~np.isfinite(f); f[bad] = NearestNDInterpolator(c, k)(P[bad]); F = np.zeros(m.shape); F[m] = f; w = nd.gaussian_filter(m.astype(float), l['blur']); D = D + nd.gaussian_filter(F, l['blur']) / np.maximum(w, 1e-6)
        else:
            d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * STEP * px; e = np.clip(d / l['r'], 0, 1); D = D - (l['h'] * (1 - np.sqrt(1 - (1 - e) ** 2)) if l['h'] >= .95 * l['r'] else l['h'] * (.35 * (1 - e) ** 2 + .65 * (1 - swell(m, d))))      # a limb is round; cloth is one broad dome with a small crisp rim, a plate with a round rim looks like a cushion
        for line, w, dp in l['folds']:
            q = smooth(line, 2, False); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(8, int(s[-1] / STEP) * 2)); c = np.column_stack([np.interp(t, s, q[:, k]) for k in (0, 1)]); d, j = cKDTree(c).query(np.stack([X[m], Y[m]], 1), distance_upper_bound=w / px); ok = np.isfinite(d); k = np.zeros(len(d)); end = np.clip(np.minimum(t, s[-1] - t) / max(s[-1] * .22, 1e-6), 0, 1); k[ok] = (1 - d[ok] * px / w) ** 1.5 * np.sqrt(end[j[ok]]); D[m] -= dp * k
        w = m & (D > U); U[w] = D[w]; who[w] = i
    return X, Y, U, who
def corners(v, f, limit=.55):
    """Normals per corner: soft over the cloth, hard at steps. Corners with their own normal become their own point."""
    c = v[f]; n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); area = np.linalg.norm(n, axis=1); keep = area > 1e-10; f, n, area = f[keep], n[keep], area[keep]; un = n / area[:, None]; k = f.ravel(); face = np.repeat(np.arange(len(f)), 3); o = np.argsort(k, kind='stable'); k, face = k[o], face[o]; first = np.searchsorted(k, k); count = np.bincount(k)[k]; out = np.zeros((len(k), 3))
    for j in range(count.max()): a = np.nonzero(j < count)[0]; g = face[first[a] + j]; near = (un[g] * un[face[a]]).sum(1) > limit; out[a[near]] += n[g[near]]
    out /= np.linalg.norm(out, axis=1, keepdims=True); N = np.empty_like(out); N[o] = out; key = np.column_stack([f.ravel(), np.round(N * 40)]).astype(int); _, i, b = np.unique(key, axis=0, return_index=True, return_inverse=True); return v[f.ravel()[i]], b.reshape(-1, 3), N[i], f.ravel()[i]
def build(name, F):
    global STEP; STEP = F.get('step', .4)
    """F = dict(photo, u0 = own depth of the figure as |u| in metres, back = how thick the body is behind the surface, tris, layers, keep = outlines in the photo inside which the kit figure cache/fig_<name>.npz stays)."""
    import fast_simplification
    n, u0, side = F['photo'], F['u0'], -1 if F['photo'] == 33 else 1; allp = np.vstack([np.asarray(l['poly'], float) for l in F['layers']]); box = [*(allp.min(0) - 2), *(allp.max(0) + 2)]; mid = allp.mean(0); a, b = (curves.on(n, (mid[0] + d, mid[1]), 'u', side * u0) for d in (0, 1)); px = float(np.linalg.norm(b - a))
    def solid(layers, deep, want):
        X, Y, U, who = field(layers, box, px); m = np.isfinite(U); U = np.where(m, nd.gaussian_filter(np.where(m, U, 0), .7) / np.maximum(nd.gaussian_filter(m.astype(float), .7), 1e-6), -np.inf); edt = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] * STEP * px; U = np.where(m, U - .1 * (1 - np.sqrt(1 - (1 - np.clip(edt / .16, 0, 1)) ** 2)), np.nan)      # the whole figure turns away at its outline
        w = m.astype(float); low = nd.gaussian_filter(np.where(m, U, 0), .3 / px / STEP) / np.maximum(nd.gaussian_filter(w, .3 / px / STEP), 1e-6); low = np.where(m, np.minimum(U, low), 0)
        o, d0 = curves.ray(n, (0, 0)); dx, dy = curves.ray(n, (1, 0))[1] - d0, curves.ray(n, (0, 1))[1] - d0
        def world(x, y, u): d = d0 + x[..., None] * dx + y[..., None] * dy; return o + d * ((side * (u0 + u) - o[0]) / d[..., 0])[..., None]
        W = np.where(m, U, -deep); dark = np.zeros(U.shape)
        for rad, w in ((.05, .25), (.13, .35), (.32, .4)): dark += w * np.clip((nd.gaussian_filter(W, rad / px / STEP) - W) / rad * 1.5, 0, 1)
        idx = np.full(m.shape, -1); idx[m] = np.arange(m.sum()); V = world(X[m], Y[m], U[m]); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1); tri = []
        for t in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
            s = q[..., t].reshape(-1, 3); full = (q >= 0).all(-1).ravel(); ok = (s >= 0).all(1) & (full if t in ((0, 1, 2), (0, 2, 3)) else ~full); tri.append(s[ok])
        f = np.vstack(tri); f = f if side < 0 else f[:, ::-1]
        c = V[f]; f = f if np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])[:, 0].sum() * side > 0 else f[:, ::-1]
        e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); key = e[:, 0].astype(np.int64) * len(V) + e[:, 1]; rev = e[:, 1].astype(np.int64) * len(V) + e[:, 0]; new = np.arange(len(V)) + len(V); rim = np.unique(e[~np.isin(key, rev)]); new[rim] = rim      # the round back shares the outline with the front
        V2 = np.vstack([V, world(X[m], Y[m], np.minimum(U - deep * np.sqrt(1 - (1 - np.clip(edt / min(.45, deep), 0, 1)) ** 2), low)[m])]); f = np.vstack([f, new[f[:, ::-1]]])
        v2, f2 = V2.astype(np.float32), f.astype(np.int32)
        for hard in (4, 5, 7, 8):      # one call often stops far above its aim where the surface has steps
            if len(f2) > want * 1.1: v2, f2 = fast_simplification.simplify(v2, f2, target_count=int(want), agg=hard)
        v3, f3, nr, _ = corners(v2.astype(float), f2); return v3, f3, nr, np.r_[1 - np.clip(dark[m], 0, 1), np.full(len(V), .35)][cKDTree(V2).query(v3)[1]]
    free = {}; main = []
    for l in F['layers']: free.setdefault(l['thick'], []).append(l) if l['thick'] else main.append(l)
    all_ = F.get('tris', 14000); part = [solid(main, F.get('back', .9), all_ - min(all_ * .3, 700 * sum(map(len, free.values()))))] + [solid(q, t, 700 * len(q)) for t, q in free.items()]
    v3, nr, ao = (np.concatenate([p[k] for p in part]) for k in (0, 2, 3)); f3 = np.vstack([p[1] + sum(len(q[0]) for q in part[:i]) for i, p in enumerate(part)])
    if F.get('keep'):      # heads and free things of the kit figure: every triangle whose middle lies in one of these outlines of the photo
        from matplotlib.path import Path
        from fit import SIZE, project
        d = np.load(HERE / f'cache/{F.get("kit", "fig_" + name)}.npz'); g = d['f'].astype(int); mid = project(curves.C[n], d['v'][g].mean(1).astype(float), SIZE[n]); g = g[np.any([Path(p).contains_points(mid) for p in F['keep']], axis=0)]; assert len(g), f'{name}: nothing of the kit figure lies in the keep outlines'
        i, g = np.unique(g, return_inverse=True); v3, f3, nr, ao = np.vstack([v3, d['v'][i]]), np.vstack([f3, g.reshape(-1, 3) + len(v3)]), np.vstack([nr, d['n'][i]]), np.r_[ao, d['ao'][i]]
    print(f'{name}: {len(F["layers"])} layers, {len(f3)} triangles, {px * 100:.1f} cm a pixel, light {ao.min():.2f} to {ao.max():.2f}, mean {ao.mean():.2f}')
    np.savez_compressed(HERE / f'cache/rel_{name}.npz', v=v3.astype(np.float32), f=f3.astype(np.uint32), n=nr.astype(np.float32), ao=ao.astype(np.float32))
if __name__ == '__main__':
    M = importlib.import_module(pathlib.Path(sys.argv[1]).stem)
    for k, F in M.FIGS.items():
        if len(sys.argv) < 3 or k in sys.argv[2:]: build(k, F)
