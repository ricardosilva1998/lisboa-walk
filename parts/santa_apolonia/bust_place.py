# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where the marble bust west of the Museu Militar stands: camera of photo santa-apolonia-230 from the museum's west front, then the bust by its height (2.94 m) and its foot on our floor.
uv run -q --with numpy --with scipy --with shapely --with pillow python parts/santa_apolonia/bust_place.py      pixels read by eye in the 1280 px photo, +- 2"""
import math
import numpy as np
from scipy.optimize import least_squares
from floors import height
D, A = np.array((1167.92, -492.46)), np.array((1193.73, -534.25)); d = (A - D) / np.hypot(*(A - D)); n = np.array((d[1], -d[0])); TW = 24.65; O = 3.3
W = lambda t, o, z: np.array((*(D + d * t + n * o), z))
OBS = [(18.85, O, .5, 511, None), (30.45, O, .5, 865, None), (18.85, O, 5.05, None, 333), (30.45, O, 5.05, None, 333), (TW, O, 1.05, 699, 458), (49.12, 0, 0, 1257, None),
       (32, 0, 3.97, None, 385), (46, 0, 3.97, None, 387), (4, 0, 3.97, None, 395), (33.4, 0, -4.11, 880, 601), (10, 0, -4.11, None, 616)]      # block, middle window, south corner; parapet and tops of the low windows of both wings
near = lambda p: (height(*p) or (-6.4,))[0]      # eye 1.6 m over the road; pocket camera of 2008: about 38 mm
def shoot(v, X):
    a, b, r, f = v[3:]; fw = np.array((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b))); rt = np.array((math.sin(a), -math.cos(a), 0)); up = np.cross(rt, fw); rt, up = math.cos(r) * rt + math.sin(r) * up, math.cos(r) * up - math.sin(r) * rt; q = np.asarray(X) - v[:3]; k = 1000 * f / (q @ fw); return np.array((640 + k * (q @ rt), 480 - k * (q @ up)))
def res(v): return [(v[2] - (near(v[:2]) + 1.6)) / .15 * 3, (v[6] - 1.35) / .25 * 3] + [e for t, o, z, x, y in OBS for e, w in zip(shoot(v, W(t, o, z)) - (x or 0, y or 0), (x, y)) if w]
best = min((least_squares(res, [*W(TW + s, o, -4.8)[:2], -4.8, math.atan2(*(-n)[::-1]), .05, 0, o / 33], x_scale=[10, 10, 1, .1, .1, .02, .3], loss='soft_l1', f_scale=4) for s in (-10, 0, 10) for o in (30, 45, 60)), key=lambda r: r.cost); v = best.x
print('camera', v.round(3).tolist(), 'floor there', height(*v[:2]), 'errors px', np.abs(best.fun).round(1).tolist())
def bust(q): z = near(q); return [*(shoot(v, (*q, z)) - (166, 698)), shoot(v, (*q, z + 2.94))[1] - 571]
b = min((least_squares(bust, W(t, o, 0)[:2], diff_step=1e-4) for t in (0, 5, 10) for o in (10, 20)), key=lambda r: r.cost); q = b.x; print('bust', q.round(2).tolist(), 'floor', height(*q), 'errors', np.round(b.fun, 1).tolist(), 'metres out', round(float((q - D) @ n), 1), 'along', round(float((q - D) @ d), 1)); print('guess of Statues', [round(float(e), 1) for e in bust(np.array((1161.6, -510.9)))])
