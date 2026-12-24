# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A finished woman of the monument (light mesh with her sheets) from any camera of the monument, without Blender; invented side sun, so the shaded sides can be judged. No other figure, no cast shadow of the column.
    python3.13 parts/statues/women_show.py mon_temperance out.png px,py,pz lx,ly,lz width_m [folder with cache files]"""
import sys, math, pathlib; H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import numpy as np, OpenImageIO as oi, arch_out as O, women
un = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
def show(name, eye, at, width, px=1000, src=None):
    npz, tex = (pathlib.Path(src) / f'{name}.npz', pathlib.Path(src)) if src else (H / f'cache/{name}.npz', H / 'tex'); d = np.load(npz); (org, yaw) = women.ORIGIN[name]; a = math.radians(yaw); M = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]])
    v, f, uv = d['v'].astype(float) @ M.T + org, d['f'], d['uv'].astype(float); n = O.normals(v, f); C, N, R = (np.asarray(oi.ImageInput.open(str(tex / f'{name}{s}.webp')).read_image('float'))[..., :3] for s in ('', '_n', '_orm')); S = len(C)
    eye, at = np.array(eye, float), np.array(at, float); fw = un(at - eye); rt = un(np.cross(fw, (0, 0, 1))); up = np.cross(rt, fw); q = v - eye; z = q @ fw; k = px / width * np.linalg.norm(at - eye)
    p = np.stack([px / 2 + k * (q @ rt) / z, px / 2 - k * (q @ up) / z, z], 1); _, who, ab = O._splat(p[f].astype('f4'), px, px, 8); g = np.flatnonzero(who >= 0); t = who[g]; W = np.stack([1 - ab[g].sum(1), ab[g, 0], ab[g, 1]], 1)[..., None]; nn = un((n[f[t]] * W).sum(1)); u = (uv[t] * W).sum(1)
    i, j = np.clip(((1 - u[:, 1]) * S).astype(int), 0, S - 1), np.clip((u[:, 0] * S).astype(int), 0, S - 1); ts = N[i, j] * 2 - 1; e1, e2 = v[f[t, 1]] - v[f[t, 0]], v[f[t, 2]] - v[f[t, 0]]; a1, a2 = uv[t, 1] - uv[t, 0], uv[t, 2] - uv[t, 0]; det = (a1[:, 0] * a2[:, 1] - a2[:, 0] * a1[:, 1])[:, None]; det = np.where(abs(det) < 1e-12, 1e-12, det)
    T, B = (e1 * a2[:, 1:] - e2 * a1[:, 1:]) / det, (e2 * a1[:, :1] - e1 * a2[:, :1]) / det; T, B = (un(x - nn * (nn * x).sum(1, keepdims=True)) for x in (T, B)); nn = un(T * ts[:, :1] + B * ts[:, 1:2] + nn * ts[:, 2:])
    sun = un(np.array(SUN)); ao = R[i, j][:, :1]; L = np.clip(nn @ sun, 0, 1)[:, None] * 1.0 * np.array([1, .95, .86]) + ao * (.30 + .14 * nn[:, 2:]) * np.array([.92, 1, 1.12]); im = np.full((px * px, 3), .42); im[g] = C[i, j] ** 2.2 * L * 1.5; return (np.clip(im, 0, 1).reshape(px, px, 3) ** (1 / 2.2) * 255).astype('u1')
SUN = (-.45, -.60, .66)
if __name__ == '__main__':
    name, out, eye, at, w = sys.argv[1:6]; b = np.ascontiguousarray(show(name, *([*map(float, x.split(','))] for x in (eye, at)), float(w), src=sys.argv[6] if len(sys.argv) > 6 else None)); o = oi.ImageOutput.create(out); o.open(out, oi.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8')); o.write_image(b); o.close()
