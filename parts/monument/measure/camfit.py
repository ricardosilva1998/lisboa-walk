# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Joint fit of photo cameras and the round part of the monument (column foot to globe).
World: metres, Z up, column axis at (0,0), +Y to the theatre. Run: uv run --with numpy --with scipy python camfit.py"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import json, sys, numpy as np
try: from scipy.optimize import least_squares
except ImportError: pass      # Blender (grey.py) only needs cam()
np.set_printoptions(precision=3, suppress=True, linewidth=200)

# photo: W, H, focal length in px from EXIF (None = unknown), its trust (relative sigma), corrected = verticals straightened in software (principal point free)
PH = {
 '230': dict(W=1920, H=1348, f0=1561, fs=.15, corr=True,  az=-7.5, d=67.6),
 '219': dict(W=1920, H=1280, f0=1496, fs=.03, corr=False, az=5, d=38),
 '234': dict(W=1920, H=3171, f0=3793, fs=.15, corr=True,  az=15, d=60),
 '237': dict(W=1920, H=2880, f0=5424, fs=.03, corr=False, az=-10, d=70),
 '217': dict(W=1920, H=2560, f0=None, fs=1,   corr=False, az=10, d=40),
}
# landmarks. V: vertical line through (x, y), seen at pixel (u, v). P: point (x, y, z) at (u, v). H: height z on the wall plane y, seen at (u, v) (only v counts)
COLS = [-7.25, -4.03, -0.79, 2.45, 5.67, 8.97]
LM = {
 '230': [('V', COLS[0], 94.6, 388, 790), ('V', COLS[1], 94.6, 423.5, 790), ('V', COLS[2], 94.6, 456.5, 790), ('V', COLS[3], 94.6, 489, 790),
         ('P', -15.83, 99.6, 16.02, 299.5, 725.5), ('P', -12.64, 99.6, 16.02, 333, 725.5), ('P', -9.45, 99.6, 16.02, 366, 725.5),
         ('P', -12.64, 99.6, 15.07, 333, 735.5), ('H', 99.6, 18.43, 300, 700.5), ('V', 25.32, 99.45, 696, 790), ('V', 0.75, 93.6, 472.5, 714)],
 '219': [('V', COLS[3], 94.6, 1059, 1010), ('V', COLS[4], 94.6, 1098, 1010), ('V', COLS[5], 94.6, 1136, 1010),
         ('P', 11.13, 99.6, 16.02, 1157.5, 926), ('P', 14.27, 99.6, 16.02, 1193.5, 926), ('P', 17.43, 99.6, 16.02, 1229.5, 926), ('P', 25.32, 99.45, 16.02, 1319.5, 926),
         ('P', 14.27, 99.6, 15.07, 1193.5, 937), ('H', 99.6, 18.43, 1250, 892)],
 '234': [('V', c, 94.6, u, 2330) for c, u in zip(COLS, (930, 1010, 1090.5, 1171, 1252, 1334))] + [('H', 99.6, 18.43, 1000, 2060), ('H', 94.2, 12.57, 1130, 2205), ('V', 0.75, 93.6, 1129.3, 2078)],
 '237': [('V', c, 94.6, u, 2330) for c, u in zip(COLS, (195, 311, 426, 538.5, 651))] + [('P', -9.45, 99.6, 16.02, 122.5, 2138), ('P', -9.45, 99.6, 15.07, 122.5, 2172),
         ('H', 99.6, 18.43, 250, 2051), ('H', 94.2, 12.57, 430, 2252), ('V', 0.75, 93.6, 484, 2070)],
}
# south fountain basin, seen in 230: outer edge left and right, at the foot and at the rim: (u, v, which height)
# G: foot of the marble base at a corner pier (x, y on the diagonal, about 6.3 m out), z = ground at the monument; only the row counts
RHO = 4.45
G = {'230': [(-RHO, -RHO, 482, 879), (RHO, -RHO, 712, 878)], '219': [(-RHO, -RHO, 645, 1139), (RHO, -RHO, 1080, 1139)],
     '234': [(-RHO, -RHO, 78, 2534), (RHO, -RHO, 808, 2533)], '237': [(-RHO, -RHO, 480, 2716), (RHO, -RHO, 1450, 2716)]}
FOUNT = {'230': [(437, 988, 'foot', -1), (1869, 990, 'foot', 1), (437.5, 936, 'rim', -1), (1869, 937, 'rim', 1)]}
FC, FR = (0.1, -50.5), 7.8
# eye-level row read from people at different distances (heads of standing adults line up on it): row, sigma
HZ = {'230': (855, 8), '219': (1075, 8), '234': (2400, 20), '237': (2600, 20)}
NCAM = 10   # az, d, hc, yaw, pitch, roll, log f, cx off, cy off, log(fy/fx) (only for software-corrected photos)

def cam(p, ph):
    az, d, hc, yaw, pitch, roll, lf, ox, oy, la = p
    C = np.array([d * np.sin(az), -d * np.cos(az), hc]); th = az + yaw
    fh = np.array([-np.sin(th), np.cos(th), 0.]); rt = np.array([np.cos(th), np.sin(th), 0.]); zz = np.array([0, 0, 1.])
    fw = np.cos(pitch) * fh + np.sin(pitch) * zz; up = -np.sin(pitch) * fh + np.cos(pitch) * zz
    r2 = np.cos(roll) * rt + np.sin(roll) * up; u2 = -np.sin(roll) * rt + np.cos(roll) * up
    return C, r2, u2, fw, np.exp(lf), ph['W'] / 2 + ox, ph['H'] / 2 + oy, np.exp(lf + la)

def proj(c, P):
    C, rt, up, fw, f, cx, cy, fy = c; q = np.atleast_2d(P) - C; z = q @ fw
    return np.stack([cx + f * (q @ rt) / z, cy - fy * (q @ up) / z], 1)

def tangents(c, z, r, centre=(0., 0.)):
    """Left and right outline points of horizontal circles (heights z, radii r) round centre, as seen from the camera."""
    C = c[0]; e = C[:2] - np.array(centre); d = np.hypot(*e); e = e / d; pp = np.array([-e[1], e[0]])   # pp: to the camera's right
    ca = np.clip(r / d, 0, 1); sa = np.sqrt(1 - ca ** 2); z = np.broadcast_to(z, np.shape(r))
    out = []
    for s in (-1, 1):
        xy = np.array(centre) + (r * ca)[:, None] * e + s * (r * sa)[:, None] * pp
        out.append(proj(c, np.column_stack([xy, z])))
    return out

def outline(c, z, r, rows):
    """Predicted left and right u of the turned profile (rings z, r) at image rows."""
    res = []
    for s, t in zip((-1, 1), tangents(c, z, r)):
        u0, v0, u1, v1 = t[:-1, 0], t[:-1, 1], t[1:, 0], t[1:, 1]
        lo, hi = np.minimum(v0, v1)[None], np.maximum(v0, v1)[None]; vv = rows[:, None]
        inside = (vv >= lo) & (vv <= hi) & (hi - lo > 1e-9)
        tt = (vv - v0[None]) / np.where(np.abs(v1 - v0) < 1e-9, 1, v1 - v0)[None]; uu = u0[None] + tt * (u1 - u0)[None]
        uu = np.where(inside, uu * s, -np.inf).max(1) * s          # outermost of the covering segments
        res.append(np.where(np.isfinite(uu), uu, np.nan))
    return res

def rowz(c, rows, ucol):
    """Height on the axis plane (through the axis, square to the view) for pixel rows at column ucol."""
    C, rt, up, fw, f, cx, cy, fy = c
    ray = fw[None] + ((ucol - cx) / f)[:, None] * rt[None] - ((rows - cy) / fy)[:, None] * up[None]
    e = C[:2] / np.hypot(*C[:2]); t = -(C[:2] @ e) / (ray[:, :2] @ e)
    return C[2] + t * ray[:, 2]

def rdp(x, y, tol):
    keep = np.zeros(len(x), bool); keep[[0, -1]] = True; st = [(0, len(x) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        t = (x[a + 1:b] - x[a]) / (x[b] - x[a]); dd = np.abs(y[a + 1:b] - (y[a] + t * (y[b] - y[a]))); i = dd.argmax()
        if dd[i] > tol: keep[a + 1 + i] = True; st += [(a, a + 1 + i), (a + 1 + i, b)]
    return np.where(keep)[0]
