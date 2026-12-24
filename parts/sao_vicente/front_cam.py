# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of photo sao-vicente-343 (whole front, straight on), solved from laser points; on(px, py, u) gives v and z of a picture point on the plane u. Frame of shape.py.
uv run -q --with numpy --with scipy python parts/sao_vicente/front_cam.py"""
import math
import numpy as np
from scipy.optimize import least_squares
PTS = [((-42., 11.45, 105.3), 314, 30), ((-42., -10.45, 105.3), 971, 15), ((-46.1, 15.6, 93.8), 147, 196), ((-46.1, -14.6, 93.8), 1131, 187), ((-47.28, 16.78, 81.8), 52, 513), ((-47.28, -15.78, 81.8), 1216, 510),
       ((-46.5, 16., 84.), 104, None), ((-46.5, 6.9, 84.), 387, None), ((-46.5, -5.9, 84.), 882, None), ((-46.5, -15., 84.), 1174, None), ((-46.5, 5.65, 56.8), 435, 1403), ((-46.5, .4, 56.8), 624, 1403), ((-46.5, -4.85, 56.8), 817, 1403), ((-46.4, 5.65, 84.65), None, 457), ((-46.4, .4, 88.1), None, 357)]
def ray(q):
    u, v, z, yaw, pit, f, cy = q; F = np.array([math.cos(yaw) * math.cos(pit), math.sin(yaw) * math.cos(pit), math.sin(pit)]); R = np.array([math.sin(yaw), -math.cos(yaw), 0]); return np.array([u, v, z]), F, R, np.cross(R, F), f, cy
def see(q, p): e, F, R, U, f, cy = ray(q); d = np.array(p) - e; k = d @ F; return 640 + f * (d @ R) / k, cy - f * (d @ U) / k
def err(q): return [c for p, x, y in PTS for a, b in zip(see(q, p), (x, y)) if b is not None for c in [a - b]]
S = min((least_squares(err, [-46 - d, 0, 55, 0, .1, 1300 * d / 40, 900], loss='soft_l1', f_scale=4) for d in (25, 40, 60)), key=lambda s: s.cost); Q = S.x
def on(px, py, u=-46.5): e, F, R, U, f, cy = ray(Q); d = F + R * (px - 640) / f - U * (py - cy) / f; t = (u - e[0]) / d[0]; return round(float(e[1] + t * d[1]), 2), round(float(e[2] + t * d[2]), 2)
if __name__ == '__main__':
    print('camera', Q.round(2)); [print(p, 'off', *[round(a - b, 1) if b is not None else '-' for a, b in zip(see(Q, p), (x, y))]) for p, x, y in PTS]
