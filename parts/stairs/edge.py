# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The upright edge of a terrace from the laser: a rough line is pulled onto the steepest place, with the height above and below. -> data/<name>.json: [{ line: [[x, y]...], top: [...], foot: [...] }], for edge() in shapes.js. Seconds, small.
uv run -q --with numpy --with rasterio --with pyproj python parts/stairs/edge.py <name> "x,y x,y ..." ["x,y ..." ...]      rough lines, up to 2.5 m off, high side on the left or right"""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / 'tools'))
import guard      # noqa: F401
from height import height
def smooth(v, m, f): return np.array([f(v[max(0, i - m):i + m + 1]) for i in range(len(v))])
def trace(P, reach=2.5, step=1.):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = max(2, round(s[-1] / step)); D = np.linspace(0, s[-1], n + 1); at = lambda d: np.c_[np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])]
    c = at(D); u = at(np.minimum(D + 1, s[-1])) - at(np.maximum(D - 1, 0)); u /= np.hypot(*u.T)[:, None]; nrm = np.c_[-u[:, 1], u[:, 0]]; T = np.arange(-reach - 1.5, reach + 1.51, .25); Q = c[:, None] + T[None, :, None] * nrm[:, None]
    Z = height(*Q.reshape(-1, 2).T)[0].reshape(Q.shape[:2]); assert np.isfinite(Z).all(), 'a hole in the laser'
    k = 3; rise = Z[:, 2 * k:] - Z[:, :-2 * k]; t = T[k:-k]; s_ = np.sign(np.median(rise[np.arange(len(rise)), np.abs(rise).argmax(1)])); best = (rise * s_).argmax(1); off = smooth(t[best], 3, np.median); off = smooth(off, 2, np.mean)      # change of height over 1.5 m
    pick = lambda d: np.array([np.interp(v, T, z) for v, z in zip(off + d, Z)]); hi, lo = smooth(pick(1.25 * s_), 2, np.median), smooth(pick(-1.25 * s_), 2, np.median); L = c + off[:, None] * nrm
    return dict(line=L.round(2).tolist(), top=hi.round(2).tolist(), foot=lo.round(2).tolist(), high='l' if s_ > 0 else 'r')
if __name__ == '__main__':
    out = [trace(np.array([[float(v) for v in p.split(',')] for p in a.split()])) for a in sys.argv[2:]]; (pathlib.Path(__file__).parent / 'data' / f'{sys.argv[1]}.json').write_text(json.dumps(out))
    for e in out: h = np.subtract(e['top'], e['foot']); print(f"{sys.argv[1]}: {len(h) - 1} m, high side {e['high']}, wall {h.min():.1f} to {h.max():.1f} m, mean {h.mean():.1f};", ' '.join(f'{v:.1f}' for v in h[::3]))
