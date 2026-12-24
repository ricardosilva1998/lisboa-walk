# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo pixel -> metres with the cameras of cams.json. on(19, (px, py), 'x', 1.65) = the point where that pixel's ray meets the plane x = 1.65."""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).parent; CAMS = {int(k): np.array(v) for k, v in json.loads((HERE / 'cams.json').read_text()).items()}
SIZE = {19: (1920, 2560), 20: (1920, 2560), 21: (1920, 2400), 22: (1920, 1920), 70: (1920, 1920), 71: (1920, 2560)}
def axes(c):
    y, p, r = c[3:6]; fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw)
    return rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r), fw
def ray(n, px):
    c = CAMS[n]; W, H = SIZE[n]; f = np.exp(c[6]) * W; rt, up, fw = axes(c); return c[:3], fw + rt * (px[0] - W / 2 - c[7] * W) / f - up * (px[1] - H / 2 - c[8] * W) / f
def on(n, px, axis, val):
    o, d = ray(n, px); k = 'xyz'.index(axis); return o + d * (val - o[k]) / d[k]
def pix(n, P):
    c = CAMS[n]; W, H = SIZE[n]; f = np.exp(c[6]) * W; rt, up, fw = axes(c); d = np.atleast_2d(P) - c[:3]; z = d @ fw; return np.column_stack([W / 2 + c[7] * W + f * (d @ rt) / z, H / 2 + c[8] * W - f * (d @ up) / z])
def both(n1, p1, n2, p2):
    """Point nearest to two rays, and the gap between them."""
    (a, d), (b, e) = ray(n1, p1), ray(n2, p2); A = np.column_stack([d, -e]); s = np.linalg.lstsq(A, b - a, rcond=None)[0]; P, Q = a + d * s[0], b + e * s[1]; return (P + Q) / 2, np.linalg.norm(P - Q)
