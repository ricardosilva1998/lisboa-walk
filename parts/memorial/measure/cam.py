# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo pixel <-> metres of the memorial's frame with the cameras of cams.json (fit.py): on(275, (px, py), 'z', 0), pix(263, points). Used by parts/king_jose/splat.py:
PART=parts/memorial python3 parts/monument/one.py zsh parts/pombal/bp.sh splat.py <refs/avenida> <out.jpg> 275 0,0,1280,2056 1400 body.body@.03"""
import json, pathlib
import numpy as np
HERE = pathlib.Path(__file__).parent; CAMS = {int(k): np.array(v) for k, v in json.loads((HERE / 'cams.json').read_text())['cams'].items()}; SIZE = {275: (1280, 2056), 263: (1920, 2880)}
def axes(c):
    y, p, r = c[3:6]; fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw); return rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r), fw
def ray(n, px): c = CAMS[n]; W, H = SIZE[n]; f = c[6] * 1000; rt, up, fw = axes(c); return c[:3], fw + rt * (px[0] - W / 2) / f - up * (px[1] - H / 2) / f
def on(n, px, axis, val): o, d = ray(n, px); k = 'xyz'.index(axis); return o + d * (val - o[k]) / d[k]
def pix(n, P): c = CAMS[n]; W, H = SIZE[n]; f = c[6] * 1000; rt, up, fw = axes(c); d = np.atleast_2d(P) - c[:3]; z = d @ fw; return np.column_stack([W / 2 + f * (d @ rt) / z, H / 2 - f * (d @ up) / z])
