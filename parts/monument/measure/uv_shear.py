# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How far the unrolled uv of the built pieces is sheared: per piece the share of its area whose texels are stretched more than 4 : 1 (a browser picks its mip level by the long side, so such faces melt). uv run --with numpy python uv_shear.py [kind]"""
import sys; sys.path.insert(0, 'tools'); import guard
import numpy as np, pathlib
def stretch(v, t, uv):
    e = v[t[:, 1:]] - v[t[:, :1]]; d = uv[t[:, 1:]] - uv[t[:, :1]]; g = np.einsum('nik,njk->nij', e, e); det = d[:, 0, 0] * d[:, 1, 1] - d[:, 0, 1] * d[:, 1, 0]
    inv = np.stack([np.stack([d[:, 1, 1], -d[:, 0, 1]], -1), np.stack([-d[:, 1, 0], d[:, 0, 0]], -1)], -2) / np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None, None]
    s = np.linalg.eigvalsh(inv @ g @ inv.transpose(0, 2, 1)).clip(1e-12); return np.sqrt(s[:, 1] / s[:, 0]), np.linalg.norm(np.cross(e[:, 0], e[:, 1]), axis=1) / 2
if __name__ == '__main__':
    z = np.load(pathlib.Path(__file__).parent.parent / 'cache/low_relief.npz')
    for k in z.files:
        if not k.endswith('|t') or (len(sys.argv) > 1 and sys.argv[1] not in k): continue
        v, t = z[k[:-1] + 'v'].astype(float), np.array(z[k[:-1] + 'f'].tolist()); s, a = stretch(v, t, z[k].astype(float)); print(k, len(t), 'over 4:1', round(float(a[s > 4].sum() / a.sum()), 2), 'over 10:1', round(float(a[s > 10].sum() / a.sum()), 2), v.min(0).round(2), v.max(0).round(2))
