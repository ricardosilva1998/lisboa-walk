# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small software picture of the palace in plain numpy: triangles with their paint, sun and shadow. For the tests without Blender and for the light version's picture."""
import math, numpy as np
import palace_shape as S

def corner_normals(v, tri, limit=.76):
    """Smooth normals per corner, broken at edges sharper than about 40 degrees, as the build sets them."""
    p = v[tri]; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); ln = np.linalg.norm(fn, axis=1); u = fn / np.maximum(ln, 1e-12)[:, None]
    _, w = np.unique(np.round(v * 2000).astype(np.int64), axis=0, return_inverse=True); c = w.reshape(-1)[tri.reshape(-1)]; o = np.argsort(c, kind='stable'); start = np.flatnonzero(np.r_[True, np.diff(c[o]) > 0]); n = np.diff(np.r_[start, len(o)])
    i = np.repeat(np.arange(len(o)), np.repeat(n, n)); first = np.repeat(start, n); size = np.repeat(n, n); j = np.arange(len(i)) - np.repeat(np.r_[0, np.cumsum(size)[:-1]], size) + np.repeat(first, size); a, b = o[i], o[j]; k = (u[a // 3] * u[b // 3]).sum(1) > limit
    out = np.zeros((len(o), 3)); np.add.at(out, a[k], fn[b[k] // 3]); return (out / np.maximum(np.linalg.norm(out, axis=1), 1e-12)[:, None]).reshape(-1, 3, 3)
def soup(pieces, stone=2.4):
    """Every triangle of all copies: corners, uv, tint, material, normals, in the plan frame."""
    P, U, T, M, N, W = [], [], [], [], [], []
    for name, m, at in pieces:
        v = np.array(m.v, float); t = np.array(m.t, float); tri, own, uv = [], [], []
        for i, f in enumerate(m.f):
            for k in range(1, len(f) - 1): tri.append((f[0], f[k], f[k + 1])); own.append(i); q = m.uv.get(i); uv.append([q[0], q[k], q[k + 1]] if q is not None else [(np.nan,) * 2] * 3)
        tri, uv = np.array(tri), np.array(uv, float); mat = np.array(m.m, object)[own]; nr = corner_normals(v, tri); fn = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); no = np.isnan(uv[:, 0, 0]); ax = np.abs(fn).argmax(1); q = v[tri]
        for a, keep in ((0, (1, 2)), (1, (0, 2)), (2, (1, 0))): k = no & (ax == a); uv[k] = q[k][:, :, keep] / stone
        for X, Y, z, a in at: c, s = math.cos(a), math.sin(a); R = np.array(((c, s, 0), (-s, c, 0), (0, 0, 1))); P.append(q @ R + (X, Y, z)); N.append(nr @ R); U.append(uv); T.append(t[tri]); M.append(mat); W += [name] * len(tri)
    return dict(p=np.concatenate(P), uv=np.concatenate(U), t=np.concatenate(T), m=np.concatenate(M), n=np.concatenate(N), name=np.array(W, object))
def raster(xy, w, W, H, skip=None):
    """xy: corners in the picture, w: 1 / depth (bigger is nearer) -> (triangle per pixel or -1, weights). The weights are true to depth."""
    best = np.zeros((H, W), np.float32); who = np.full((H, W), -1, np.int32); bar = np.zeros((H, W, 2), np.float32); d = (xy[:, 1, 0] - xy[:, 0, 0]) * (xy[:, 2, 1] - xy[:, 0, 1]) - (xy[:, 1, 1] - xy[:, 0, 1]) * (xy[:, 2, 0] - xy[:, 0, 0])
    lo = np.ceil(np.nan_to_num(xy.min(1), nan=1e9) - .5).clip(0, 1e6).astype(int); hi = np.floor(np.nan_to_num(xy.max(1), nan=-1e9) - .5).clip(-1, 1e6).astype(int); hi = np.minimum(hi, (W - 1, H - 1)); ok = (hi >= lo).all(1) & (np.abs(d) > 1e-9) & (w > 0).all(1)
    if skip is not None: ok &= ~skip
    for i in np.flatnonzero(ok):
        (x0, y0), (x1, y1) = lo[i], hi[i]; X = np.arange(x0, x1 + 1) + .5; Y = (np.arange(y0, y1 + 1) + .5)[:, None]; a, b, c = xy[i]
        l1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d[i]; l2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d[i]; l0 = 1 - l1 - l2; z = l0 * w[i, 0] + l1 * w[i, 1] + l2 * w[i, 2]
        k = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (z > best[y0:y1 + 1, x0:x1 + 1])
        if k.any(): best[y0:y1 + 1, x0:x1 + 1][k] = z[k]; who[y0:y1 + 1, x0:x1 + 1][k] = i; bar[y0:y1 + 1, x0:x1 + 1][k] = np.stack(((l1 * w[i, 1] / z)[k], (l2 * w[i, 2] / z)[k]), 1)
    return who, bar, best
def sample(im, uv):
    h, w = im.shape[:2]; x = (uv[:, 0] % 1) * w - .5; y = (uv[:, 1] % 1) * h - .5; x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int); a, b = (x - x0)[:, None], (y - y0)[:, None]
    return (im[y0 % h, x0 % w] * (1 - a) + im[y0 % h, (x0 + 1) % w] * a) * (1 - b) + (im[(y0 + 1) % h, x0 % w] * (1 - a) + im[(y0 + 1) % h, (x0 + 1) % w] * a) * b      # row 0 is the bottom, as in uv space
lin = lambda a: np.where(a < .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4)
srgb = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055)
PLAIN = dict(walls=(.60, .59, .55), stone=(.56, .53, .46), crust=(.60, .575, .525), dome=(.56, .55, .51), wood=(1, 1, 1), glass=(.05, .06, .07), rooms=(.05, .05, .055), roof=(.30, .14, .09), ground=(.30, .29, .27))
def axes(cam):
    """The fitted cameras of the photos (world), turned into the plan frame: eye, rows right, down, forward."""
    x, y, z, yaw, pit, rol, f, sh, cx = cam; fw = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); r = np.array([math.cos(yaw), -math.sin(yaw), 0]); dn = np.cross(fw, r)
    R = np.stack([math.cos(rol) * r - math.sin(rol) * dn, math.cos(rol) * dn + math.sin(rol) * r, fw]); A = np.array(((*S.EX, 0), (*S.EY, 0), (0, 0, 1))); return A @ (np.array([x, y, z]) - (*S.ORIGIN, 0)), R @ A.T
def picture(so, cam, size, scale=1., maps={}, sun=(-.5815, .4992, .643), sky=.42, back=(.42, .60, .86), normals={}):
    """cam: eye, axes, focal length, shift of the middle down and right (pixels at full size)."""
    eye, R, f, sh, cx = cam; W, H = int(size[0] * scale), int(size[1] * scale); q = (so['p'] - eye) @ R.T; near = (q[..., 2] < .3).any(1); z = np.maximum(q[..., 2:], .3); xy = np.stack([W / 2 + scale * (cx + f * q[..., 0] / z[..., 0]), H / 2 + scale * (sh + f * q[..., 1] / z[..., 0])], -1)
    p = so['p']; fn = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); away = ((p[:, 0] - eye) * fn).sum(1) > 0; wire = so['m'] == 'glass'; who, bar, _ = raster(xy, 1 / z[..., 0], W, H, near | away | wire); hit = who >= 0; t = who[hit]; b = bar[hit]; b = np.c_[1 - b.sum(1), b]
    g_, _, gz = raster(xy[wire], 1 / z[wire][..., 0], W, H, (near | away)[wire]); _, _, front = raster(xy[~wire], 1 / z[~wire][..., 0], W, H, (near | away)[~wire]); pane = (g_ >= 0) & (gz > front)
    mix = lambda a: np.einsum('nk,nkc->nc', b, a[t]); n = mix(so['n']); n /= np.linalg.norm(n, axis=1)[:, None]; pos = mix(p); uv = mix(so['uv']); m = so['m'][t]; tint = mix(so['t'])
    s = np.array(sun) / np.linalg.norm(sun); e1 = np.cross(s, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(s, e1); D = 2400; box_ = np.stack([p @ e1, p @ e2], -1); lo = box_.reshape(-1, 2).min(0); k = D / np.ptp(box_.reshape(-1, 2), axis=0).max(); far = (p @ s).min() - 1
    _, _, depth = raster((box_ - lo) * k, p @ s - far, D, D, wire | (fn @ s < 0)); sx, sy = ((pos @ e1 - lo[0]) * k).astype(int).clip(0, D - 1), ((pos @ e2 - lo[1]) * k).astype(int).clip(0, D - 1); bias = .05 + .06 * (1 - np.abs(n @ s)); lit = np.mean([pos @ s - far + bias >= depth[(sy + j).clip(0, D - 1), (sx + i).clip(0, D - 1)] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0)
    c = np.zeros((len(t), 3))
    for k_ in set(m):
        q_ = m == k_; c[q_] = (lin(sample(maps[k_], uv[q_])) if k_ in maps else np.array(PLAIN[k_])) * tint[q_]
        if k_ in normals:      # relief of a picture, in the frame of the surface: right along u, up along v
            nn = sample(normals[k_], uv[q_]) * 2 - 1; side = np.cross((0, 0, 1.), n[q_]); side /= np.maximum(np.linalg.norm(side, axis=1), 1e-6)[:, None]; up = np.cross(n[q_], side); w_ = nn[:, :1] * side + nn[:, 1:2] * up + nn[:, 2:] * n[q_]; n[q_] = w_ / np.linalg.norm(w_, axis=1)[:, None]
    light = np.maximum(n @ s, 0) * lit * 1.45; out = c * (light[:, None] * np.array((1.04, 1, .93)) + sky * (.62 + .38 * n[:, 2:]) * np.array((.94, .99, 1.1)))
    im = np.ones((H, W, 3)) * np.array(back) ; im[hit] = out; im[pane] = im[pane] * .72 + np.array((.10, .13, .17)); return (srgb(im / (1 + .18 * im)).clip(0, 1) * 255).astype(np.uint8), who
