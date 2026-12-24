# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo point to place: at(photo, x, y, 'u'|'v'|'z', value) cuts the sight line with a plane of the tower frame. The points are full-size picture pixels."""
import json, math, pathlib
import numpy as np
C = json.loads((pathlib.Path(__file__).resolve().parent/'cameras.json').read_text()); m = C['measures']
def frame(n):
    x, y, z, yaw, pit, roll, f, cx, cy, asp = C['cameras'][str(n)]['cam']; fw = np.array([math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit)]); rt = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(rt, fw)
    return np.array([x, y, z]), rt*math.cos(roll) + up*math.sin(roll), -rt*math.sin(roll) + up*math.cos(roll), fw, f, cx, cy, asp, *C['cameras'][str(n)]['size']
def at(n, px, py, axis, val):
    o, r, u, fw, f, cx, cy, asp, w, h = frame(n); d = fw + r*((px/w - .5 - cx)/f) + u*(((h/2 - py)/w - cy)/f/asp); i = 'uvz'.index(axis); return (o + d*(val - o[i])/d[i]).round(2)
def px(n, X):
    o, r, u, fw, f, cx, cy, asp, w, h = frame(n); d = np.asarray(X, float) - o; D = d @ fw; return np.stack([(.5 + cx + f*(d @ r)/D)*w, h/2 - (cy + f*asp*(d @ u)/D)*w], -1)
