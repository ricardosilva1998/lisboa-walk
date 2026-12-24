# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Feet for the back and side walls of the house tool -> cache/feet.npz, which build.py joins to the shell.   $U parts/alfama/feet.py   (after rows.py, before build.py)
The tool gives only the street front a foot in the ground; back and sides end at the height of the street and hang in the air where the ground behind the house is lower."""
import json, subprocess, sys
import numpy as np
from study import HERE, ROOT
import lines
sys.path.insert(1, str(ROOT / 'parts/castle'))
from city import tiles; from study import CITY
WALL = (.50, .45, .34)      # the tool's own colour for bare walls
def upward(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); return T[np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9]
def feet(houses='data/houses.json', floors='cache/floors.npz'):
    F = json.loads(subprocess.run(['node', str(HERE / 'feet.mjs'), str(HERE / houses)], capture_output=True, text=True, check=True).stdout); E = np.array([p for f in F for p in (f['a'], f['b'])]); ours = lines.Height(upward(np.load(HERE / floors)['T'].astype(float))); city = lines.Height(upward(tiles(CITY, *E.min(0) - 15, *E.max(0) + 15)[0].astype(float))); out, told = [], []
    for f in F:
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); u = (b - a)/L; back = np.array([-u[1], u[0]]); D = f['cut'][2]; z = np.array(f['z'], float); high = lambda y: np.interp(y/L, np.linspace(0, 1, len(z)), z)
        p = [(0, 0), (f['cut'][0]*D, D), (L - f['cut'][1]*D, D), (L, 0)]      # along the front, into the house
        for i, side in enumerate('left back right'.split()):
            if side == 'left' and any(f['corner'][:1]) or side == 'right' and any(f['corner'][1:]): continue      # another front stands there, with its own foot
            if side == 'back' and f['lane']: continue      # the tool builds no back there, the shell closes the house
            q0, q1 = np.array(p[i], float), np.array(p[i + 1], float); w = np.hypot(*(q1 - q0)); n = max(1, round(w/1.5)); q = q0 + (q1 - q0)*np.linspace(0, 1, n + 1)[:, None]; o = np.array([q1[1] - q0[1], -(q1[0] - q0[0])])/max(w, 1e-6); g = np.full(n + 1, np.nan)
            for d in (-.5, 0, .5): xy = a + (q[:, :1] + o[0]*d)*u + (q[:, 1:] + o[1]*d)*back; g = np.fmin(g, np.fmin(ours(xy), city(xy)))
            top = high(q[:, 0]) + .06; ok = np.isfinite(g)
            if not ok.any() or not (g[ok] < top[ok] - .1).any(): continue
            low = np.minimum(np.interp(np.arange(n + 1), np.flatnonzero(ok), g[ok]) - .3, top - .05); xy = a + q[:, :1]*u + q[:, 1:]*back; told.append((round(float((top - low - .36).max()), 1), f['id'], side))
            for k in range(n): A, B, C, G = [*xy[k], low[k]], [*xy[k + 1], low[k + 1]], [*xy[k + 1], top[k + 1]], [*xy[k], top[k]]; out += [[A, B, C], [A, C, G], [A, C, B], [A, G, C]]      # seen from both sides
    return np.array(out, 'f4'), sorted(told, reverse=True)
if __name__ == '__main__':
    T, told = feet(); np.savez_compressed(HERE / 'cache/feet.npz', T=T, C=np.tile(np.array(WALL, 'f4'), (len(T), 1))); print(len(T), 'triangles; gaps closed, highest first:', told[:24], len(told)); assert any(i == 'w211288159_0' and h > .5 for h, i, _ in told), 'the gap usability saw is not among them'
