# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Smooth ground outside the blocks: laser heights, pulled to our own levels where a block can be walked on to, and to the agreed border heights in the south. No Blender.
uv run -q --with numpy --with scipy python parts/ccb/heights.py -> levels.json (2 m grid, centimetres)"""
import json, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import garden, plan
BORDER = ([-6204, -6172, -6140, -6116, -6092, -6052], [-6.69, -6.66, -6.80, -6.79, -6.69, -6.73])      # agreed with the Padrão session (parts/padrao/ground.py)
FLAT = ('slab', 'ramp', 'street', 'path', 'pat', 'stripe', 'stairs', 'lawn', 'calc')
if __name__ == '__main__':
    from scipy.ndimage import gaussian_filter, median_filter, distance_transform_edt, binary_dilation
    L = np.load(HERE / 'cache/laser.npz'); x0, x1, y0, y1 = garden.X0 - 6, garden.X1 + 6, -244, 42; i = (L['x'] >= x0) & (L['x'] <= x1); j = (L['y'] >= y0) & (L['y'] <= y1); X, Y = L['x'][i], L['y'][j]; g = L['ground'][np.ix_(j, i)]; gx, gy = np.meshgrid(X, Y)
    top = np.full(g.shape, np.nan)
    for a0, a1, b0, b1, a, kind, c, ax in plan.B:
        q = (gx >= a0) & (gx < a1) & (gy >= b0) & (gy < b1); t = (gx - a0) / (a1 - a0) if ax == 'x' else (gy - b0) / (b1 - b0); top[q] = (a + (c - a) * t)[q] if kind in FLAT else 99
    solid = np.isfinite(top); own = solid & (top > -7.05) & (top < -5.7); good = ~binary_dilation(solid, iterations=5) & np.isfinite(g) & (g < -5.4) & (g > -7.2); s = np.where(good, g, 0); w = gaussian_filter(good.astype(float), 3); base = gaussian_filter(s, 3) / np.maximum(w, 1e-6); idx = distance_transform_edt(w < .02, return_indices=True)[1]; base = base[tuple(idx)]
    z = np.where(own, top, base)
    for _ in range(400):      # settle: near our blocks their level, elsewhere the laser
        b = gaussian_filter(z, 1); z = np.where(own, top, np.where(good, .85 * b + .15 * base, b))
    u = (gx + 6240) / 100; edge = -9.5 * u + .3 * u * u + garden.S_SOUTH; k = np.clip((edge + 4 - gy) / 4, 0, 1) * ((gx > -6204) & (gx < -6040)); z = z * (1 - k) + np.interp(gx, *BORDER) * k
    a, b = z[::2, ::2], (X[0], Y[0]); (HERE / 'levels.json').write_text(json.dumps(dict(x0=float(b[0]), y0=float(b[1]), d=2, cm=np.round(a * 100).astype(int).tolist()), separators=(',', ':'))); print('levels', a.shape, 'from', round(float(a.min()), 2), 'to', round(float(a.max()), 2)); assert -7.6 < a.min() and a.max() < -5.4
_Z = None
def level(x, y):
    global _Z
    if _Z is None: _Z = json.loads((HERE / 'levels.json').read_text()); _Z['z'] = np.array(_Z['cm']) / 100
    z = _Z['z']; i, j = np.clip((np.asarray(x, float) - _Z['x0']) / 2, 0, z.shape[1] - 1.001), np.clip((np.asarray(y, float) - _Z['y0']) / 2, 0, z.shape[0] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
    return z[b, a] * (1 - u) * (1 - v) + z[b, a + 1] * u * (1 - v) + z[b + 1, a] * (1 - u) * v + z[b + 1, a + 1] * u * v
