# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bare walls on streets: from every street of the map, at eye height, what is the first wall at its edge? Lists each stretch over 2.5 m that is no house front: metres, what it is, house (or `ground`), middle, a spot to see it from. What the page draws, from parts/holes/dump.mjs, no browser, 10 s.
uv run -q --with numpy --with "shapely>=2.1" --with embreex python parts/bairro_alto/bare.check.py [bairro_alto|chiado] [--most metres]      (--most: exit 1 when the total is higher)
back: plain wall of backs.py; side: side or back wall of a row house; yard: wall of the ground; far: the simple city. `old wall` (material bairro_oldwall, near.js) is a wall on purpose: counted apart. Fault planted 27 December: without 242696129's front (dump.mjs --over) it is listed with 14 m."""
import json, math, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools'))
import guard, numpy as np, shapely
from shapely import LineString, Polygon
from embreex import rtcore_scene as rtcs
from embreex.mesh_construction import TriangleMesh
place = next((a for a in sys.argv[1:] if a in ('bairro_alto', 'chiado')), 'bairro_alto'); beside = dict(bairro_alto='sao_roque,santa_catarina,bica,chiado,alecrim', chiado='bairro_alto,carmo_streets,sao_carlos,alecrim,nova_do_almada')[place]
P = json.loads((ROOT / f'parts/{place}/place.json').read_text()); M = json.loads((ROOT / f'parts/{place}/data/map.json').read_text())['ways']; OUT = Polygon(P['outline']).buffer(0); shapely.prepare(OUT); x0, y0, x1, y1 = OUT.bounds
tmp = ROOT / f'parts/{place}/cache/bare'; tmp.parent.mkdir(exist_ok=True); c = OUT.representative_point()
tmp.with_suffix('.stations').write_text(json.dumps([dict(at=[c.x, c.y], box=[x0 - 15, y0 - 15, x1 + 15, y1 + 15])])); print(subprocess.run(['node', 'parts/holes/dump.mjs', '--places', f'{place},{beside}', '--stations', str(tmp) + '.stations', '--out', str(tmp)], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()[-400:])
D = json.loads(pathlib.Path(f'{tmp}-0.json').read_text()); assert 'failed' not in json.dumps(D['state']), D['state']; raw = pathlib.Path(f'{tmp}-0.bin').read_bytes(); n = D['triangles']; T = np.frombuffer(raw, np.float32, 9 * n).reshape(-1, 3, 3).astype(float); own = np.frombuffer(raw, np.uint32, n, 36 * n)
for f in tmp.parent.glob('bare-0.*'): f.unlink()
def kind(m):
    name, mat = m['name'], m['material']
    if m['unseen'] or m['glass'] or m['cut'] or name.startswith('rows / ') or name == 'posts' or mat.startswith('kit_') or 'lantern' in name or 'tree' in name: return None
    if m['place'] == 'city': return 'far'
    if mat.startswith('bairro_oldwall'): return 'old wall'
    if mat.startswith('bairro_back') or 'backs' in name: return 'back'
    if name in ('rows', 'rows_far'): return 'side'
    if 'near.glb' in name and m['place'] == 'bairro_alto' or name.startswith('sr floor') or name.startswith('sc floor'): return 'yard' if 'riser' not in name and 'kerb' not in name else 'model'
    return 'model'      # churches, shops and monuments with a file of their own
KIND = np.array([kind(m) or '' for m in D['meshes']])[own]; q = KIND != ''; T, KIND = T[q], KIND[q]
F = [(f['a'], f['b'], min(f['z']) - 1, f.get('top', max(f['z']) + 8)) for p in ROOT.glob('parts/*/data/houses.json') for L in [json.loads(p.read_text())] if isinstance(L, list) for f in L if isinstance(f, dict) and 'a' in f and 'b' in f and 'z' in f and x0 - 20 < f['a'][0] < x1 + 20 and y0 - 20 < f['a'][1] < y1 + 20]; front = shapely.STRtree([LineString(f[:2]) for f in F]); way = np.array([np.subtract(b, a) / math.dist(a, b) for a, b, *_ in F])
X = [[(*a, z0), (*b, z0), (*b, z1)] for a, b, z0, z1 in F] + [[(*a, z0), (*b, z1), (*a, z1)] for a, b, z0, z1 in F]; T = np.concatenate([T, np.array(X, float)]); KIND = np.r_[KIND, ['model'] * len(X)]      # every front as a closed sheet: doors and shop windows are other meshes, one looked through them at the back wall
N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]
o0 = T.reshape(-1, 3).mean(0); S = rtcs.EmbreeScene(); keep = TriangleMesh(S, (T - o0).astype(np.float32)); shoot = lambda o, d: (lambda r: (np.where(r['primID'] < 0, np.inf, r['tfar']), r['primID'].astype(int)))(S.run((o - o0).astype(np.float32), d.astype(np.float32), output=1))
HOUSE = {k: Polygon(w['p']).buffer(0) for k, w in M.items() if 'building' in w['tags'] and len(w['p']) > 3}; names = list(HOUSE); tree = shapely.STRtree(list(HOUSE.values())); solid = shapely.union_all(list(HOUSE.values())); shapely.prepare(solid)      # a street that touches a house: from its very edge one would look into the wall
G = json.loads((ROOT / f'parts/{place}/data/field.json').read_text()); Z = np.array(G['z'])
pts = np.array([(*l.interpolate(t).coords[0], *np.subtract(b, a) / l.length) for w in M.values() if w['tags'].get('highway') and w['tags']['highway'] != 'corridor' and w['tags'].get('layer', '0')[0] != '-' and w['tags'].get('covered') != 'yes' for a, b in zip(w['p'], w['p'][1:]) if a != b for l in [LineString([a, b])] for t in np.arange(.25, l.length, .5)])
pts = pts[shapely.contains_xy(OUT, *pts.T[:2]) & (shapely.distance(solid, shapely.points(pts[:, :2])) > .5)]; g = Z[((pts[:, 1] - G['y0']) / G['step']).round().astype(int).clip(0, len(Z) - 1), ((pts[:, 0] - G['x0']) / G['step']).round().astype(int).clip(0, Z.shape[1] - 1)]
hit = []
for side in (1, -1):
    for turn in np.radians(np.arange(-60, 61, 10)):
        a = np.arctan2(pts[:, 2] * side, -pts[:, 3] * side) + turn; d = np.c_[np.cos(a), np.sin(a), 0 * a]; o = np.c_[pts[:, :2], g + 1.6]; t, p = shoot(o, d); k = (t < 14) & (np.abs(N[p][:, 2]) < .3); hit.append(np.c_[(o + d * np.where(k, t, 0)[:, None])[k][:, :2], p[k], pts[k][:, :2]])
hit = np.concatenate(hit); at, p, eye = hit[:, :2], hit[:, 2].astype(int), hit[:, 3:]; u = np.c_[-N[p][:, 1], N[p][:, 0]]; u /= np.linalg.norm(u, axis=1)[:, None]; u *= np.where(u @ [.893, .449] < 0, -1, 1)[:, None]
i, j = front.query(shapely.points(at), 'dwithin', 1.); isfront = np.zeros(len(at), bool); isfront[i[np.abs((u[i] * way[j]).sum(1)) > .94]] = True
bare = ~isfront & (KIND[p] != 'model') & shapely.contains_xy(OUT.buffer(1), *at.T); at, p, u, eye = at[bare], p[bare], u[bare], eye[bare]; i, d = tree.query_nearest(shapely.points(at), return_distance=True, all_matches=False); near = np.array([names[k] if e < .8 else 'ground' for k, e in zip(i[1], d)])
group = {}
for h, k, w, c, e in zip(near, KIND[p], u, at, eye): group.setdefault((h, k, round(math.degrees(math.atan2(w[1], w[0])) / 3), round((-w[1] * c[0] + w[0] * c[1]) / .4)), []).append((w @ c, *c, *e))
rows = []
for (h, k, *_), l in group.items():
    l = np.array(sorted(l)); cut = np.flatnonzero(np.diff(l[:, 0]) > 1.3) + 1
    for s in np.split(l, cut): rows.append((round(float(s[-1, 0] - s[0, 0]), 1), k, h, s[len(s) // 2, 1:3].round(1).tolist(), (m := s[len(s) // 4:len(s) - len(s) // 4])[np.hypot(*(m[:, 1:3] - m[:, 3:]).T).argmax(), 3:].round(1).tolist()))
rows = sorted((r for r in rows if r[0] > 2.5), reverse=True); total = {k: round(sum(r[0] for r in rows if r[1] == k)) for k in ('back', 'side', 'yard', 'far', 'old wall')}; bad = sum(v for k, v in total.items() if k != 'old wall')
print(*(f'{r[0]:6.1f} m  {r[1]:9} {r[2]:12} {r[3]} seen from {r[4]}' for r in rows), sep='\n'); print(place, 'bare on streets:', bad, 'm in', sum(r[1] != 'old wall' for r in rows), 'stretches;', total); most = float(sys.argv[sys.argv.index('--most') + 1]) if '--most' in sys.argv else math.inf; raise SystemExit(bad > most)
