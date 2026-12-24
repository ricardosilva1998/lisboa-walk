# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo point to place: at(photo, x, y, 'u'|'v'|'z', value) cuts the sight line with a plane of the building frame; px(photo, points) is the way back. Pixels of the 1920 wide pictures."""
import json, math, pathlib
import numpy as np
C = json.loads((pathlib.Path(__file__).resolve().parent/'cameras.json').read_text()); m = C['measures']
def frame(n):
    x, y, z, yaw, pit, roll, f, k = C['cameras'][str(n)]['cam']; fw = np.array([math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit)]); rt = np.array([math.cos(yaw), -math.sin(yaw), 0]); up = np.cross(rt, fw)
    return np.array([x, y, z]), rt*math.cos(roll) + up*math.sin(roll), -rt*math.sin(roll) + up*math.cos(roll), fw, f, k
def at(n, x, y, axis, val):
    o, r, u, fw, f, k = frame(n); a, b = (x/1920 - .5)/f, (640 - y)/1920/f; s = 1
    for _ in range(9): s = 1 + k*(a*a + b*b)/s/s
    d = fw + r*a/s + u*b/s; i = 'uvz'.index(axis); return (o + d*(val - o[i])/d[i]).round(2)
def px(n, X):
    o, r, u, fw, f, k = frame(n); d = np.asarray(X, float) - o; Z = d @ fw; a, b = (d @ r)/Z, (d @ u)/Z; s = 1 + k*(a*a + b*b); return np.stack([960 + f*1920*a*s, 640 - f*1920*b*s], -1)
