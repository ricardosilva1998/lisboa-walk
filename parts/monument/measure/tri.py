# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Triangulate vertical edges in plan from two or more solved photos: tri.py "name,photo:u:v,photo:u:v" ..."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np, ov
def line(n, u, v):
    p = np.array(ov.CAMS[n], float); C, rt, up, fw, f, cx, cy, fy = ov.cam(p, ov.size(n))
    r = fw + (u - cx) / f * rt - (v - cy) / fy * up; return C, r
def solve(obs):
    A = []; b = []; rays = []
    for n, u, v in obs:
        C, r = line(n, u, v); d = r[:2] / np.hypot(*r[:2]); nrm = np.array([-d[1], d[0]]); A.append(nrm); b.append(nrm @ C[:2]); rays.append((C, r))
    xy = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0]
    zs = [C[2] + r[2] * np.hypot(*(xy - C[:2])) / np.hypot(*r[:2]) for C, r in rays]
    return xy, zs
if __name__ == '__main__':
    for a in sys.argv[1:]:
        name, *o = a.split(','); obs = [(x.split(':')[0], float(x.split(':')[1]), float(x.split(':')[2])) for x in o]
        xy, zs = solve(obs); print('%-28s x %.2f y %.2f | radius %.2f, along diagonal %.2f, across %.2f | z seen %s' % (name, xy[0], xy[1], np.hypot(*xy), (abs(xy[0]) + abs(xy[1])) / np.sqrt(2), abs(abs(xy[0]) - abs(xy[1])) / np.sqrt(2), np.round(zs, 2)))
