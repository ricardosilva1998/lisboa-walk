# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map and laser of the three river landmarks (arte_antiga, necessidades, congressos), from files already here.
run.sh area.py <place>  -> <place>/cache/map.json (W ways, T nodes, R relations), cache/scan.npz (ground, top; 1 m grid), list of what the map knows"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'parts/alcantara')]
import guard, numpy as np
BOX = dict(arte_antiga=(-2420, -480, -1990, -230), necessidades=(-3080, -140, -2560, 420), congressos=(-4420, -460, -3960, -150))   # x0 y0 x1 y1
def load(place):
    m = json.loads((ROOT / 'parts' / place / 'cache/map.json').read_text()); s = np.load(ROOT / 'parts' / place / 'cache/scan.npz')
    return ({int(k): v for k, v in m[n].items()} for n in 'WTR'), s['ground'], s['top']
def sample(place, grid, x, y):
    x0, y0, *_ = BOX[place]; return grid[np.clip(np.rint(np.asarray(y) - y0).astype(int), 0, grid.shape[0] - 1), np.clip(np.rint(np.asarray(x) - x0).astype(int), 0, grid.shape[1] - 1)]
if __name__ == '__main__':
    import osm; from height import height; from shapely.geometry import Polygon, LineString
    p = sys.argv[1]; C = ROOT / 'parts' / p / 'cache'; osm.BOX = b = BOX[p]; m = osm.read(); (C / 'map.json').write_text(json.dumps(m))
    x, y = np.meshgrid(np.arange(b[0], b[2] + .1), np.arange(b[1], b[3] + .1)); g, s = (h.reshape(x.shape).astype('f4') for h in height(x.ravel(), y.ravel())); np.savez_compressed(C / 'scan.npz', ground=g, top=s)
    drop = ('source', 'name:', 'addr', 'wiki', 'ref', 'website', 'phone', 'contact', 'opening', 'operator', 'network', 'check', 'fixme', 'note')
    say = lambda t: {k: v for k, v in t.items() if not k.startswith(drop)}
    for i, w in sorted(m['W'].items(), key=lambda q: q[1]['pts'][0][0]):
        q, t = w['pts'], say(w['tags']); shut = q[0] == q[-1] and len(q) > 3; G = Polygon(q) if shut else LineString(q); c = G.centroid
        if t and b[0] < c.x < b[2] and b[1] < c.y < b[3]: print(i, f'{c.x:.0f} {c.y:.0f}', f'{G.area:.0f}m2' if shut else f'{G.length:.0f}m', t)
    for i, e in m['R'].items(): print('rel', i, say(e['tags']), e['members'][:6])
    for i, e in m['T'].items():
        t = say(e['tags'])
        if t and t.get('highway') != 'crossing': print('node', i, [round(v) for v in e['p']], t)
