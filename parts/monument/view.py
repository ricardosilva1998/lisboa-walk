# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick grey look at sculpted pieces without Blender: a ray caster for anything that can answer "how far is this point from the surface" (numpy + pillow).
  img = render(sample, lo, hi, pos, look, f=1.2, res=(800, 600))      sample(P (n,3)) -> distance (negative inside); lo, hi = box that holds the piece
Helpers make `sample` from a distance field (field), from a relief on a wall (plane) or on a drum (drum), and join several (both).
Light comes from the project's sun (azimuth 250, 40 degrees up) plus sky with a cheap occlusion term, so hollows read dark as in the photos."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import numpy as np
SUN = np.array([-.72, -.262, .643])       # towards the sun: layout.json sun, azimuth 250 from north, 40 up
unit = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)

def field(F, fold=None):
    """Sample a sdf.Field; fold(P) -> P maps points into the part of space the field covers (mirror and turn symmetry)."""
    return lambda P: F.at(fold(P) if fold else P)

def fold4(P):
    """Capital symmetry (mirror in both upright planes): maps every point into the south-east quarter, x >= 0 and y <= 0."""
    return np.column_stack([np.abs(P[:, 0]), -np.abs(P[:, 1]), P[:, 2]])

def drum(h, r, z0, z1, a0=-135., a1=225.):
    """Relief h[j, i] (row 0 at the bottom) wrapped on an upright drum of radius r (number or one per row) between heights z0 and z1, angles a0..a1 degrees."""
    ny, nx = h.shape; r = np.broadcast_to(np.asarray(r, float), ny)
    def s(P):
        rad = np.hypot(P[:, 0], P[:, 1]); a = (np.degrees(np.arctan2(P[:, 1], P[:, 0])) - a0) % 360 / (a1 - a0) * (nx - 1); z = (P[:, 2] - z0) / (z1 - z0) * (ny - 1)
        i = np.clip(a.astype(int), 0, nx - 2); j = np.clip(z.astype(int), 0, ny - 2); fa = np.clip(a - i, 0, 1); fz = np.clip(z - j, 0, 1)
        hh = (h[j, i] * (1 - fa) + h[j, i + 1] * fa) * (1 - fz) + (h[j + 1, i] * (1 - fa) + h[j + 1, i + 1] * fa) * fz
        return np.maximum(rad - r[j] - hh, np.maximum(z0 - P[:, 2], P[:, 2] - z1))
    return s

def plane(h, w, ht, origin, x_axis, y_axis=(0, 0, 1.), back=.3):
    """Relief h on a flat face (as geo.grid_plane): w x ht rectangle centred on origin, heights along x cross y."""
    ny, nx = h.shape; ex, ey = unit(x_axis), unit(y_axis); ez = np.cross(ex, ey); o = np.asarray(origin, float)
    def s(P):
        q = P - o; u = (q @ ex / w + .5) * (nx - 1); v = (q @ ey / ht + .5) * (ny - 1); d = q @ ez
        i = np.clip(u.astype(int), 0, nx - 2); j = np.clip(v.astype(int), 0, ny - 2); fu = np.clip(u - i, 0, 1); fv = np.clip(v - j, 0, 1)
        hh = (h[j, i] * (1 - fu) + h[j, i + 1] * fu) * (1 - fv) + (h[j + 1, i] * (1 - fu) + h[j + 1, i + 1] * fu) * fv
        edge = np.maximum(np.abs(q @ ex) - w / 2, np.abs(q @ ey) - ht / 2); return np.maximum(np.maximum(d - hh, -d - back), edge)
    return s

def both(*ss): return lambda P: np.minimum.reduce([s(P) for s in ss])

def render(sample, lo, hi, pos, look, f=1.2, res=(800, 600), up=(0, 0, 1.), **kw):
    """f = focal length in picture widths (1.2 is about a 43 mm lens). Returns a PIL image."""
    W, H = res; pos = np.asarray(pos, float); fw = unit(np.asarray(look, float) - pos); rt = unit(np.cross(fw, up)); upv = np.cross(rt, fw)
    u, v = np.meshgrid((np.arange(W) + .5) / W - .5, (H / 2 - np.arange(H) - .5) / W); return cast(sample, lo, hi, pos, fw * f + u.reshape(-1, 1) * rt + v.reshape(-1, 1) * upv, (H, W), **kw)

def render_photo(sample, lo, hi, photo, box, k=1., **kw):
    """The view of a solved photo (measure/cams.json): box = (x0, y0, x1, y1) in photo pixels, k = zoom. Same crop of the photo: PIL crop(box) resized by k."""
    import json, pathlib, sys; M = pathlib.Path(__file__).resolve().parent / 'measure'; sys.path.insert(0, str(M)); from camfit import cam
    from PIL import Image
    n = f'{int(photo):03d}'; im = Image.open(M.parent.parent.parent / 'reference' / 'refs' / f'{n}.jpg'); C, rt, upv, fw, f, cx, cy, fy = cam(np.array(json.loads((M / 'cams.json').read_text())[str(int(photo))]), dict(W=im.width, H=im.height))
    x0, y0, x1, y1 = box; W, H = int((x1 - x0) * k), int((y1 - y0) * k); u, v = np.meshgrid(x0 + (np.arange(W) + .5) / k, y0 + (np.arange(H) + .5) / k)
    return cast(sample, lo, hi, C, fw + ((u.reshape(-1, 1) - cx) / f) * rt - ((v.reshape(-1, 1) - cy) / fy) * upv, (H, W), **kw)

def cast(sample, lo, hi, pos, D, shape, sun=SUN, step=.012, eps=.004):
    from PIL import Image
    H, W = shape; pos = np.asarray(pos, float); lo = np.asarray(lo, float); hi = np.asarray(hi, float); D = D / np.linalg.norm(D, axis=1, keepdims=True)
    with np.errstate(divide='ignore', invalid='ignore'): t0 = (lo - pos) / D; t1 = (hi - pos) / D
    tn = np.nanmax(np.minimum(t0, t1), 1).clip(0); tf = np.nanmin(np.maximum(t0, t1), 1); t = tn.copy(); live = np.flatnonzero(tn < tf); hit = np.zeros(len(D), bool); dp = np.full(len(D), 1.)
    for _ in range(1200):
        if not len(live): break
        d = sample(pos + D[live] * t[live, None]); h = d < 0; k = live[h]
        t[k] -= np.clip(d[h] / np.minimum(d[h] - dp[k], -1e-6), 0, 1) * np.clip(dp[k] * .8, eps, step)      # back to the surface between the last two samples
        hit[k] = True; live = live[~h]; d = d[~h]; dp[live] = d; t[live] += np.clip(d * .8, eps, step); live = live[t[live] < tf[live]]
    img = np.full(len(D), .30); k = np.flatnonzero(hit); P = pos + D[k] * t[k, None]; e = eps * 1.5
    n = np.stack([sample(P + e * a) - sample(P - e * a) for a in np.eye(3)], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    ao = np.clip(np.mean([sample(P + n * r) / r for r in (.015, .04, .10)], 0), 0, 1)
    sh = np.ones(len(k)); q = P + n * eps * 2; s = np.full(len(k), eps * 2)      # shadow: walk towards the sun
    for _ in range(90):
        d = sample(q + sun * s[:, None]); sh = np.minimum(sh, np.clip(8 * d / s, 0, 1)); s = s + np.clip(d, eps * 2, .04)
        if (s > 1.6).all(): break
    lam = np.clip(n @ sun, 0, 1); sky = .5 + .5 * n[:, 2]; img[k] = .62 * (1.15 * lam * sh + .42 * ao * (.6 + .4 * sky)); img = np.clip(img, 0, 1) ** (1 / 2.2)
    return Image.fromarray((img.reshape(H, W) * 255).astype(np.uint8))
