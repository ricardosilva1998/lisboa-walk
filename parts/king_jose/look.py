# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick grey pictures of meshes without Blender (numpy + pillow, a second or two, no queue): photo(bodies, 19) sees them through the solved camera of a photo, side(bodies, 90) flat from the east.
bodies = [(name, material, vertices, faces)]; answers an (h, w, 4) uint8 picture, clear where nothing is. Points are scattered over every face and the nearest one per pixel wins."""
import numpy as np, sys, pathlib
sys.path.append(str(pathlib.Path(__file__).resolve().parent / 'measure')); import cam
COLOUR = dict(stone=(.74, .72, .68), iron=(.12, .18, .16), bronze=(.38, .54, .48)); SUN = np.array([-.766, -.025, .643])

def corners(B):
    T, C = [], []
    for _, m, v, f in B:
        v = np.asarray(v, float)
        if isinstance(f, np.ndarray): q = f if f.shape[1] == 3 else np.vstack([f[:, :3], f[:, [0, 2, 3]]])
        else: q = np.array([(p[0], p[i], p[i + 1]) for p in f for i in range(1, len(p) - 1)])
        T.append(v[q]); C.append(np.tile(COLOUR[m], (len(q), 1)))
    return np.vstack(T), np.vstack(C)

def draw(B, project, view, w, h, sun=SUN):
    """project(points) -> pixel x, y, depth; view(points) -> direction to the eye."""
    T, C = corners(B); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-12; T, C, n = T[ok], C[ok], n[ok] / ln[ok, None]
    p = project(T.reshape(-1, 3)).reshape(-1, 3, 3); e = p[:, :, :2]; area = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) / 2
    keep = (n * view(T.mean(1))).sum(1) > 0; T, C, n, p, area = T[keep], C[keep], n[keep], p[keep], area[keep]; per = np.linalg.norm(p[:, :, :2] - np.roll(p[:, :, :2], 1, 1), axis=2).sum(1)
    k = np.ceil(area * 5 + per * 1.5 + 2).astype(int); k = np.minimum(k, 4000000); z = np.full(w * h, np.inf); who = np.full(w * h, -1); r = np.random.default_rng(1); order = np.cumsum(k); at = 0
    while at < len(k):      # slices of about 4 million points
        end = max(at + 1, int(np.searchsorted(order, (order[at - 1] if at else 0) + 4e6))); i = np.repeat(np.arange(at, end), k[at:end]); a, b = r.random((2, len(i))); fl = a + b > 1; a[fl], b[fl] = 1 - a[fl], 1 - b[fl]
        q = p[i, 0] + (p[i, 1] - p[i, 0]) * a[:, None] + (p[i, 2] - p[i, 0]) * b[:, None]; x, y = q[:, 0].astype(int), q[:, 1].astype(int); g = (x >= 0) & (x < w) & (y >= 0) & (y < h) & (q[:, 2] > .1); x, y, d, i = x[g], y[g], q[g, 2], i[g]
        c = y * w + x; o = np.lexsort((d, c)); c, d, i = c[o], d[o], i[o]; f = np.r_[True, c[1:] != c[:-1]] if len(c) else np.zeros(0, bool); c, d, i = c[f], d[f], i[f]; m = d < z[c]; z[c[m]] = d[m]; who[c[m]] = i[m]; at = end
    im = np.zeros((h, w, 4), np.uint8); m = who >= 0; nn = n[who[m]]; lit = .30 + .16 * nn[:, 2] + .62 * np.clip(nn @ (sun / np.linalg.norm(sun)), 0, 1); Z = z.reshape(h, w)
    F = np.where(np.isfinite(Z), Z, np.nanmax(np.where(np.isfinite(Z), Z, np.nan))); hollow = np.zeros_like(F)
    for s in (2, 5): hollow += np.clip(F - sum(np.roll(F, (a * s, b * s), (0, 1)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4, -.02, .10)      # cheap dark in hollows
    im.reshape(-1, 4)[m, :3] = (np.clip(C[who[m]] * (lit * np.clip(1 - 5 * hollow.ravel()[m], .35, 1.1))[:, None], 0, 1) ** (1 / 1.6) * 255); im.reshape(-1, 4)[m, 3] = 255; return im

def photo(B, n, w=960):
    W, H = cam.SIZE[n]; k = w / W; o = cam.CAMS[n][:3]; fw = cam.axes(cam.CAMS[n])[2]
    return draw(B, lambda P: np.column_stack([cam.pix(n, P) * k, (P - o) @ fw]), lambda P: o - P, w, round(H * k))

def side(B, az, w=700, box=None, tip=0.):
    """Flat view; az 0 = standing in the south, 90 in the east; tip = degrees from above; box = (low corner, high corner) to look at."""
    t, e = np.radians(az), np.radians(tip); eye = np.array([np.sin(t) * np.cos(e), -np.cos(t) * np.cos(e), np.sin(e)]); rt = np.array([np.cos(t), np.sin(t), 0]); up = np.cross(eye, rt); lo, hi = box if box is not None else (np.min([np.min(b[2], 0) for b in B], 0), np.max([np.max(b[2], 0) for b in B], 0)); mid = (np.asarray(lo) + hi) / 2; s = w / (np.max(np.asarray(hi) - lo) * 1.05)
    return draw(B, lambda P: np.column_stack([w / 2 + (P - mid) @ rt * s, w / 2 - (P - mid) @ up * s, 50 - (P - mid) @ eye]), lambda P: np.broadcast_to(eye, P.shape), w, w, sun=eye * .5 + up * .6 - rt * .6)
