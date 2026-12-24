# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A stair lane from map and laser: heights, and the room on both sides up to houses and garden walls. -> data/<name>.json for lane() in shapes.js. Seconds, under 500 MB.
uv run -q --with numpy --with shapely --with rasterio --with pyproj python parts/stairs/lane.py <name> <map way> <map way> ...      ways from data/census.json, foot first; pieces between them that are no stairs belong in too"""
import json, pathlib, sys
import numpy as np, shapely
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'far')]
import guard      # noqa: F401  ends the script over 2 GB outside the queue
from height import height
import osm
STEP, FAR, name, ids = .5, 7., sys.argv[1], [int(i) for i in sys.argv[2:]]
nodes, ways = {}, {}
for f in (ROOT / 'far/cache').glob('osm-*.json'):
    for e in json.loads(f.read_text())['elements']:
        if e['type'] == 'node': nodes[e['id']] = (e['lat'], e['lon'])
        elif e['type'] == 'way' and {'highway', 'building'} & e.get('tags', {}).keys(): ways[e['id']] = e
def line(i): return np.c_[osm.xy(*np.array([nodes[n] for n in ways[i]['nodes'] if n in nodes]).T)]
L = line(ids[0])
for i in ids[1:]:
    q = line(i); q = q if np.hypot(*(q[0] - L[-1])) < np.hypot(*(q[-1] - L[-1])) else q[::-1]; assert np.hypot(*(q[0] - L[-1])) < 1, f'way {i} does not go on where the one before ends'; L = np.r_[L, q[1:]]
g = shapely.LineString(L); area = g.buffer(FAR + 2); H = []
for i, w in ways.items():
    if 'building' in w['tags'] and len(w['nodes']) > 3 and shapely.Point(*np.ravel(osm.xy(*nodes[w['nodes'][0]]))).distance(g) < 80:
        h = shapely.make_valid(shapely.Polygon(line(i)))
        if h.intersects(area): H.append(h)
H = shapely.union_all(H); n = max(2, round(g.length / STEP)); D = np.linspace(0, g.length, n + 1); at = lambda d: np.array([g.interpolate(min(max(v, 0), g.length)).coords[0] for v in d])
c = at(D); u = at(D + .8) - at(D - .8); u /= np.hypot(*u.T)[:, None]; side = np.c_[-u[:, 1], u[:, 0]]; T = np.arange(0, FAR + .01, .1)
P = np.stack([c[:, None] + T[None, :, None] * s * side[:, None] for s in (1, -1)]); Z = height(*P.reshape(-1, 2).T)[0].reshape(P.shape[:3]); mid = np.nanmedian(np.concatenate([Z[0, :, :8], Z[1, :, :8]], 1), 1)      # the middle 1.4 m
inside = shapely.contains_xy(H, *P.reshape(-1, 2).T).reshape(P.shape[:3]); jump = np.abs(Z - mid[None, :, None]) > .7; stop = inside | jump; room = np.where(stop.any(2), T[stop.argmax(2)], FAR)
m = 5; soft = lambda a: np.array([np.median(a[max(0, i - m):i + m + 1]) for i in range(len(a))]); room = np.stack([np.minimum(soft(r), 6) for r in room])      # side streets and doors do not count
assert np.isfinite(mid).all() and (room.sum(0) > 1).all(), 'a hole in the laser, or a wall across the lane'
(pathlib.Path(__file__).parent / 'data' / f'{name}.json').write_text(json.dumps(dict(ways=ids, step=round(float(g.length / n), 4), line=L.round(2).tolist(), z=mid.round(2).tolist(), left=room[0].round(2).tolist(), right=room[1].round(2).tolist())))
print(name, round(g.length, 1), 'm,', round(float(np.ptp(mid)), 1), 'm up, room', room.sum(0).min().round(1), 'to', room.sum(0).max().round(1), 'm')
