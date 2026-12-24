# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where can one walk? Floods all floors of the near version from the promenade with the rules of near.js and far/main.js (up 1.1 m, down 1.2 m, 45 cm free round the body), without Blender or a browser, and names what must be reached.
uv run -q --with numpy --with pillow --offline --with moderngl --with mapbox-earcut --with triangle python parts/maat/walk.py [map.png]      ends with OK or the places it did not reach"""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import quick, maat, station, quay
from common import Mesh
S, U0, V0, NU, NV = .5, -118., -62., 849, 389      # must reach past the bank on every side: beyond the grid counts as no floor and gives an invisible wall
MUST = {'promenade, west': (-100, -34, -6.4), 'promenade, east': (285, 24, -6.6), 'river steps': (180, -3, -7.5), 'under the front': (172, 9, -6), 'roof, middle': (165, 25, 3), 'roof, west end': (100, 12, -2), 'roof, east end': (246, 41, -4.7), 'footbridge': (95, 53, -1), 'square of the station': (-40, 5, -6.4), 'behind the station': (0, 45, -6.4), 'station, east side': (72, 0, -6.4), 'sunken entrance': (140, 14, -2), 'footbridge, north end': (46, 126, -.5)}
def tris():
    m = Mesh(); [f.all_(m) for f in (maat, station, quay)]; return np.concatenate([a[:, :3].reshape(-1, 3, 3) for a in quick.corners(m).values()]).astype(float)
def main():
    t = tris(); a, b, c = t[:, 0], t[:, 1], t[:, 2]; n = np.cross(b - a, c - a); L = np.linalg.norm(n, axis=1); t, n = t[L > 1e-10], n[L > 1e-10] / L[L > 1e-10, None]; flat = np.abs(n[:, 2]) > .1; F, up = t[flat], n[flat, 2]
    lo, hi = (np.ceil((F.min(1)[:, :2] - (U0, V0)) / S).astype(int), np.floor((F.max(1)[:, :2] - (U0, V0)) / S).astype(int)); lo = np.maximum(lo, 0); hi = np.minimum(hi, (NU - 1, NV - 1)); w = np.maximum(hi - lo + 1, 0); k = w[:, 0] * w[:, 1]; own = np.repeat(np.arange(len(F)), k); j = np.arange(len(own)) - np.repeat(np.r_[0, np.cumsum(k)[:-1]], k); i = lo[own, 0] + j % np.maximum(w[own, 0], 1); j = lo[own, 1] + j // np.maximum(w[own, 0], 1)
    p, q, r = F[own, 0], F[own, 1], F[own, 2]; x, y = U0 + i * S, V0 + j * S; d = (q[:, 0] - p[:, 0]) * (r[:, 1] - p[:, 1]) - (q[:, 1] - p[:, 1]) * (r[:, 0] - p[:, 0]); s1 = ((x - p[:, 0]) * (r[:, 1] - p[:, 1]) - (y - p[:, 1]) * (r[:, 0] - p[:, 0])) / d; s2 = ((q[:, 0] - p[:, 0]) * (y - p[:, 1]) - (q[:, 1] - p[:, 1]) * (x - p[:, 0])) / d
    g = (s1 > -1e-4) & (s2 > -1e-4) & (s1 + s2 < 1.0001); z = p[g, 2] + s1[g] * (q[g, 2] - p[g, 2]) + s2[g] * (r[g, 2] - p[g, 2]); faces = {}
    for key, h, e in zip((i[g] * 1000 + j[g]).tolist(), z.tolist(), up[own[g]].tolist()): faces.setdefault(key, []).append((h, e))
    W = t[np.abs(n[:, 2]) <= .6]; W = W[np.ptp(W[:, :, 2], axis=1) > .02]; e = np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]); k = np.ceil(np.linalg.norm(e[:, 1, :2] - e[:, 0, :2], axis=1) / .1).astype(int) + 1; own = np.repeat(np.arange(len(e)), k); f = (np.arange(len(own)) - np.repeat(np.r_[0, np.cumsum(k)[:-1]], k)) / np.maximum(k[own] - 1, 1); P = e[own, 0] + (e[own, 1] - e[own, 0]) * f[:, None]; tri = own % len(W); C = np.floor(P[:, :2] / .2).astype(int); key = (C[:, 0] + 2000) * 10000 + C[:, 1] + 2000
    o = np.lexsort((key, tri)); cut = np.flatnonzero(np.r_[True, (np.diff(tri[o]) != 0) | (np.diff(key[o]) != 0)]); wall = {}
    for q_, a_, b_ in zip(key[o][cut].tolist(), np.minimum.reduceat(P[o, 2], cut).tolist(), np.maximum.reduceat(P[o, 2], cut).tolist()): wall.setdefault(q_, set()).add((round(a_, 1), round(b_, 1)))
    ring = [(0, 0)] + [(.45 * np.cos(a), .45 * np.sin(a)) for a in np.arange(12) * np.pi / 6]
    def free(i, j, h):
        x, y = U0 + i * S, V0 + j * S
        for a, b in ring:
            if any(p < h + 1.7 and q > h + .6 for p, q in wall.get((int((x + a) // .2) + 2000) * 10000 + int((y + b) // .2) + 2000, ())): return False
        over = [f for f in faces.get(i * 1000 + j, ()) if f[0] > h + .6]; return not over or min(over)[1] < 0 or any(e < 0 and z < min(over)[0] + .15 for z, e in over)            # the rim of a ceiling tile hangs a little lower than the ceiling
    def ground(i, j, top): return max((h for h, e in faces.get(i * 1000 + j, ()) if e > .6 and h <= top), default=None)
    at = lambda u, v: (round((u - U0) / S), round((v - V0) / S)); a = at(20, -33); z0 = ground(*a, -5); todo = [(*a, z0)]; seen = {(*a, round(z0))}; out = []; ends = {}
    while todo:
        i, j, h = todo.pop(); out.append((U0 + i * S, V0 + j * S, h))
        for x, y in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if not (0 <= x < NU and 0 <= y < NV): continue
            g = ground(x, y, h + 1.1)
            if g is None: ends['no floor'] = ends.get('no floor', []) + [(U0 + x * S, V0 + y * S, round(h, 1))]; continue
            if g < h - 1.2 or g < -10.2 or (x, y, round(g)) in seen or not free(x, y, g): continue
            seen.add((x, y, round(g))); todo.append((x, y, g))
    out = np.array(out); print(len(out), 'places,', len(ends.get('no floor', [])), 'edges without floor', [e for e in ends.get('no floor', []) if -108 < e[0] < 296 and -44 < e[1] < 64][::40][:25]); missed = [n for n, (u, v, z) in MUST.items() if not ((np.abs(out[:, 0] - u) < 2) & (np.abs(out[:, 1] - v) < 2) & (np.abs(out[:, 2] - z) < 1.8)).any()]
    if len(sys.argv) > 1 and sys.argv[1] != '--write':
        from PIL import Image
        im = np.full((NV, NU, 3), 40, 'u1'); o = np.argsort(out[:, 2]); i, j = np.round((out[o, 0] - U0) / S).astype(int), np.round((out[o, 1] - V0) / S).astype(int); c = np.clip((out[o, 2] + 10) / 18, 0, 1); im[j, i] = np.stack([80 + 175 * c, 220 - 60 * c, 255 - 230 * c], -1); Image.fromarray(im[::-1]).resize((NU * 2, NV * 2), 0).save(sys.argv[1])
    if '--write' in sys.argv and not missed: write(out, ground, free)
    print('NOT reached: ' + ', '.join(missed) if missed else 'OK'); return not missed
def write(out, ground, free):
    """floor.json for near.js: a wall wherever a step from a reached place is not allowed, so the walk in the city ends exactly where this test ends; trunks as posts."""
    import json, scan
    here = pathlib.Path(__file__).resolve().parent; out_ = json.loads((here / 'place.json').read_text())['outline']; run = {}
    bridge = json.loads((here / 'place.json').read_text()).get('floors', [])
    def ours(x, y, out_=out_):
        odd = False
        for (a, b), (c, d) in zip(out_, out_[-1:] + out_[:-1]):
            if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a: odd = not odd
        return odd
    level = lambda x, y, h: abs((ground(x, y, h + .1) or -99) - h) < .1; joint = lambda x, y, h: any(level(x + a, y + b, h) and level(x - a, y - b, h) for a, b in ((1, 0), (0, 1)))      # a test point in the gap between two stones is no hole
    for u, v, h in out:
        i, j = round((u - U0) / S), round((v - V0) / S)
        for k, (di, dj) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            x, y = i + di, j + dj; g = ground(x, y, h + 1.1); at_ = np.array(scan.world(U0 + x * S, V0 + y * S)).ravel()[:2]; shut = g is None and (ours(*at_) and not joint(x, y, h) and not (U0 + x * S < -112 and V0 + y * S < -58) or h > -3 and any(ours(*at_, o) for o in bridge) or h < -6.7 and U0 + x * S > 300)      # on the bridge no step off its side; at the east end the slope to the water stays shut (Junqueira's lies half a metre lower), the promenade is open; at the south-west corner Belém riverside closes the gap in our floor
            shut = shut or g is not None and (g < h - 1.2 or g < -10.2 or not free(x, y, g))
            if shut:      # stop under a deck that passes over this edge, or the wall stands in the way on it (the footbridge)
                decks = [d for a in (-1, 0, 1) for b in (-1, 0, 1) for d in [ground(i + a, j + b, h + 3.6)] if d is not None and d > h + 1.1]
                run.setdefault((k, i if dj == 0 else j), []).append((j if dj == 0 else i, h, min([h + 1.8] + [d - .25 for d in decks])))
    walls = []
    def end(k, line, a, b, z0, z1):                                             # free side on the left from a to b
        c = {0: S / 2, 1: -S / 2, 2: S / 2, 3: -S / 2}[k]; p, q = ((U0 + line * S + c, V0 + t * S) if k < 2 else (U0 + t * S, V0 + line * S + c) for t in (a - .5, b + .5)); p, q = (p, q) if k in (0, 3) else (q, p); walls.append([*(round(float(t), 2) for e in (p, q) for t in np.array(scan.world(*e)).ravel()[:2]), round(z0 - .1, 2), round(z1, 2)])
    for (k, line), l in run.items():
        open_ = []                                                              # runs on different floors over each other
        for t, h, top in sorted(l):
            m = next((r for r in open_ if r[1] == t - 1 and max(r[3], h) - min(r[2], h) < .5 and abs(r[4] - top) < .5), None)
            if m: m[1], m[2], m[3], m[4] = t, min(m[2], h), max(m[3], h), min(m[4], top)
            else: open_.append([t, t, h, h, top])
        for r in open_: end(k, line, r[0], r[1], r[2], r[4])
    posts = [[round(x, 2), round(y, 2), round(.22 * s if kind == 'big' else .1, 2), round(z, 2), round(z + 3, 2)] for kind, l in json.loads((here / 'green.json').read_text()).items() if kind in ('big', 'middle', 'young', 'dark') for x, y, z, _, s in l]
    (here / 'floor.json').write_text(json.dumps({'walls': walls, 'posts': posts}, separators=(',', ':'))); print('floor.json:', len(walls), 'walls,', len(posts), 'posts')
if __name__ == '__main__': sys.exit(not main())
