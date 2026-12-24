# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can the whole length be walked? Floors and walls of the pieces and their neighbours on a 0.5 m grid, no browser.      ./run.sh reach.py [out.png] [--write]
--write: the ways of ways.json go round walls and water, .9 m clear of them, and are written back.
Neighbours count where their outline is (their own floor is their business), minus the wall lists they keep in files."""
import heapq, json, pathlib, sys, struct
import numpy as np, shapely
from scipy.ndimage import distance_transform_edt, label
from PIL import Image, ImageDraw
P = pathlib.Path(__file__).resolve().parent.parent; S = .5; X0, Y0, X1, Y1 = -5080, -800, -1590, -220; w, h = int((X1 - X0)/S), int((Y1 - Y0)/S); px = lambda p: [((x - X0)/S, (Y1 - y)/S) for x, y in p]
im = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(im); start = json.loads((P/'alcantara/ways.json').read_text())
def floors(f):
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4'}[a['componentType']]; return np.frombuffer(B, t, a['count']*{'SCALAR': 1, 'VEC3': 3}[a['type']], v['byteOffset'])
    for m in J['meshes']:
        q = m['primitives'][0]
        if J['materials'][q['material']]['name'].startswith('riv_floor_'): v = acc(q['attributes']['POSITION']).reshape(-1, 3)[acc(q['indices'])].reshape(-1, 3, 3); yield from np.stack([v[..., 0], -v[..., 2]], -1)
for n in ('docas', 'maat', 'cordoaria', 'santos'):
    f = P/n/'place.json'
    if f.exists(): dr.polygon(px(json.loads(f.read_text())['outline']), fill=1)
for n in ('rocha', 'alcantara', 'junqueira'):
    for t in floors(P/n/'floor.glb'): dr.polygon(px(t), fill=1)
for n in ('rocha', 'alcantara', 'junqueira'):
    for a in json.loads((P/n/'data/walk.json').read_text()):
        if a[4] < -4: dr.line(px([a[:2], a[2:4]]), fill=0, width=2)
a = np.array(im); L, k = label(a); at = lambda x, y: L[int((Y1 - y)/S), int((x - X0)/S)]; bad = 0
for n, way in start.items():
    if 'viaduct' in n: continue          # this picture is flat: walls under a bridge would cut it; near.check.mjs and the browser walk it
    s = {int(at(*p)) for p in way}; ok = len(s) == 1 and 0 not in s; bad += not ok; print('ok  ' if ok else 'CUT ', n, [int(at(*p)) for p in way])
def around(way):          # shortest way through the free cells between its points, then only the corners that are needed
    out = [way[0]]
    for p, q in zip(way, way[1:]):
        c = [((x - X0)/S, (Y1 - y)/S) for x, y in (p, q)]; i0, j0 = (max(0, int(min(k)) - 300) for k in zip(*c)); f = free[j0:int(max(k[1] for k in c)) + 300, i0:int(max(k[0] for k in c)) + 300]
        A, B = ((int(k[1]) - j0, int(k[0]) - i0) for k in c); D, back, todo = {A: 0.}, {}, [(0., A)]
        while todo:
            d, u = heapq.heappop(todo)
            if u == B: break
            if d > D[u]: continue
            for a_, b_ in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                v = (u[0] + a_, u[1] + b_)
                if 0 <= v[0] < f.shape[0] and 0 <= v[1] < f.shape[1] and (f[v] or v == B) and d + np.hypot(a_, b_) < D.get(v, 1e9): D[v] = d + np.hypot(a_, b_); back[v] = u; heapq.heappush(todo, (D[v], v))
        r = [B]
        while r[-1] != A: r.append(back[r[-1]])
        r = r[::-1]; see = lambda a, b: all(f[tuple(np.round(np.array(a) + (np.array(b) - a)*t).astype(int))] for t in np.linspace(0, 1, 2*int(np.hypot(b[0] - a[0], b[1] - a[1])) + 2)[1:-1]); k = 0
        while k < len(r) - 1:
            m = next((m for m in [*range(len(r) - 1, k + 1, -max(1, len(r)//200)), k + 1] if see(r[k], r[m])), k + 1); k = m; out.append(q if k == len(r) - 1 else [round(X0 + (r[k][1] + i0 + .5)*S, 1), round(Y1 - (r[k][0] + j0 + .5)*S, 1)])
    return out
if '--write' in sys.argv:
    sys.argv.remove('--write'); free = distance_transform_edt(a)*S >= .9
    for n in start:
        if 'viaduct' not in n: start[n] = around(start[n]); print(n, len(start[n]), 'points')
    (P/'alcantara/ways.json').write_text(json.dumps(start))
if len(sys.argv) > 1: c = np.random.default_rng(2).integers(90, 255, (k + 1, 3)).astype('u1'); c[0] = 0; big = np.bincount(L.ravel()); c[big < 400] = [255, 0, 0]; c[0] = 0; Image.fromarray(c[L]).resize((w//2, h//2)).save(sys.argv[1])
sys.exit(bool(bad))
