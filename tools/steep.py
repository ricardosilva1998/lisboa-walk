#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heaps, folds and pits in open ground: uv run -q --with numpy --with scipy --with pyproj --with "shapely>=2.1" python tools/steep.py mouraria|luz|alvalade [folder]     (folder: another state: near.glb of the place, or data/ and tiles/ of its small city; --test: the rules, a second)
From the finished triangles, no browser. A height every half metre on all ground outside houses. Two neighbours more than STEP apart are a finding when no upright wall takes the height and no stair lies there; also a hole closed on all sides deeper than PIT with a side like that, walls or not: nobody digs one beside a path.
Neighbouring points are one finding; those lower than HIGH in all are left out. A repair that cuts a finding in two moves its middle: then look again and change KNOWN. Known and looked at: KNOWN below, each with its reason. Exit code 1: something new.
Limits set on 26 December 2026 so that the heap in Mouraria, the pit at the Luz and the folds at Alvalade all show in the state before their repair. It does not see: ground hidden under other ground, furniture, what near.js adds later."""
import gzip, json, os, pathlib, struct, sys
import numpy as np, shapely
from scipy import ndimage as nd
ROOT = pathlib.Path(__file__).resolve().parent.parent
C, STEP, HIGH, PIT = .5, .45, 1., .8      # metres: raster, step between neighbours (42 degrees), height of a finding, depth of a closed hole
STAIRS, WALLS = ('steps', 'tread', 'riser'), ('stone', 'quay', 'rubble', 'concrete', 'lioz')
NEAR = 30      # metres: a small city counts only this far from its place, further out it is scenery
# why a finding may stay. LASER: the scan has as large a drop within 4 m, so the ground is not invented; ours lacks the face of a wall or is a steep bank. Compared by numbers only, no picture looked at
LASER = 'laser has the drop too (numbers only)'
SEEN = 'laser has the drop too; looked at: bank or wall with too few faces, not a heap or pit'
STREET = 'looked at: street in a cutting'
STRIP = 'side of a real bank, cut steep by the level strip of the slip road; as before the repair of 26 December'
WALL = 'retaining wall made by hand, far/corner.py'
NOTES = "Martim Moniz' rubble face, see parts/mouraria/NOTES.md"
KNOWN = {
    'mouraria': {(527.4, -0.4, 2): LASER, (475.4, -26.6, 2): LASER, (540.9, -9.2, 2): LASER, (468.5, 18.8, 2): LASER, (522, 65.2, 2): SEEN, (482.1, -27.7, 2): LASER, (473.4, 20.2, 2): LASER, (559.3, 20.6, 2): LASER, (492.6, -32.7, 2): LASER, (525.4, 72.5, 2): LASER, (518.3, -28.5, 2): LASER, (564.2, 6.8, 2): LASER, (453.5, 63.3, 2): LASER, (516.6, 4.6, 2): LASER, (451.8, 59.3, 2): LASER, (483.2, 71.8, 2): LASER, (439.7, 4.4, 2): LASER, (466.4, 14.9, 2): LASER, (486.5, 72.5, 2): LASER},
    'luz': {(-2292, 5387.2, 2): SEEN, (-2329.8, 5451.9, 2): SEEN, (-2280.6, 5340, 2): LASER, (-2408.1, 5488.8, 2): LASER, (-2309.9, 5419.5, 2): LASER, (-2524.6, 5377.5, 2): STRIP, (-2387.7, 5475.2, 2): LASER, (-2382.4, 5468.6, 2): LASER, (-2514.8, 5376.2, 2): LASER, (-2323.4, 5465.7, 2): LASER, (-2312.2, 5424.5, 2): LASER, (-2524.3, 5344.7, 2): LASER, (-2304, 5414.5, 2): LASER},
    'alvalade': {(-202.3, 5439.5, 2): STREET, (-206.4, 5440.7, 2): STREET, (-204.4, 5709.8, 2): SEEN, (-14.3, 5663.4, 2): WALL, (15.1, 5528.6, 2): SEEN, (-1.5, 5492.7, 2): SEEN, (-280.2, 5638.5, 2): LASER, (-275.6, 5622.2, 2): LASER, (-247.5, 5472, 2): LASER, (-30.3, 5681, 2): LASER, (-293.8, 5584.5, 2): LASER, (-271.4, 5606.5, 2): LASER, (14.2, 5620.8, 2): LASER, (-23.4, 5706.4, 2): LASER, (-60.8, 5713, 2): LASER, (-272.6, 5610, 2): LASER, (-57.2, 5711.9, 2): LASER, (-32.2, 5686.6, 2): LASER, (-251, 5656.7, 2): LASER, (-181.4, 5440, 2): LASER, (-174.5, 5437.7, 2): LASER, (-240.3, 5454.2, 2): LASER, (-245.7, 5464.5, 2): LASER, (-177.7, 5439, 2): LASER, (-25.6, 5698.5, 2): LASER},
}

def tiles(D):      # a small city: triangles and their kind
    J = json.loads((D / 'data/index.json').read_text()); T, K = [], []
    for t in J['tiles']:
        raw = (D / f'tiles/{t[0]}.tile').read_bytes(); raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw; h = struct.unpack_from('<I', raw)[0]; H = json.loads(raw[4:4 + h]); n, m, o = H['n'], H['m'], 4 + h
        v = np.frombuffer(raw, '<u2', 4*n, o).reshape(-1, 4)[:, :3]*(.01, .01, .004) + (t[1] - 128, t[2] - 128, -20); w = 4 if n > 65535 else 2; I = np.frombuffer(raw, f'<u{w}', m, len(raw) - m*w); I = I[:len(I)//3*3].reshape(-1, 3); T.append(v[I]); K.append(np.frombuffer(raw, 'u1', n, o + 10*n)[I[:, 0]])
    return np.concatenate(T), np.array(J['kinds'])[np.concatenate(K)]
def glb(f, *words):      # triangles of the meshes with one of these words in the name, kind = last word of the name
    b = f.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; T, K = [], []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(B, {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']], a['count']*k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in J['meshes']:
        for q in m['primitives']:
            if any(w in m['name'] for w in words): X = acc(q['attributes']['POSITION'])[acc(q['indices']).ravel()].reshape(-1, 3, 3).astype(float); T.append(np.stack([X[..., 0], -X[..., 2], X[..., 1]], -1)); K += [m['name'].split('_')[-1]]*len(X)
    return np.concatenate(T), np.array(K)
def buildings(place):
    if place == 'mouraria': T = np.load(ROOT / 'parts/mouraria/cache/shell.npz')['T'].astype(float); P = shapely.polygons(T[:, :, :2]); return shapely.union_all(shapely.make_valid(P[shapely.area(P) > 1e-7])).buffer(.3)
    S = ROOT / f'far/cache/small/{place}/far'; sys.path[:0] = [str(S), str(ROOT / 'city')]; here = os.getcwd(); os.chdir(S)
    from osm import load
    A = load()[5]; os.chdir(here); return shapely.union_all([g for t, g in A.values() if t.get('building') or t.get('leisure') == 'stadium']).buffer(.3)

def find(T, K, free, box):
    """[(x, y, height, why, places)] on the ground T of kinds K, inside the polygon free."""
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-9; T, K, n = T[ok], K[ok], n[ok]/a[ok][:, None]; up = n[:, 2] > .05; F, FK, N = T[up], K[up], n[up]
    x0, y0, x1, y1 = np.floor(box[:2]).tolist() + list(box[2:]); X, Y = np.meshgrid(np.arange(x0, x1, C) + .013, np.arange(y0, y1, C) + .017); P = np.c_[X.ravel(), Y.ravel()]; i, j = shapely.STRtree(shapely.polygons(F[:, :, :2])).query(shapely.points(P), 'intersects'); z = F[j, 0, 2] - ((P[i] - F[j, 0, :2])*N[j, :2]).sum(1)/N[j, 2]
    o = np.argsort(z, kind='stable'); Z = np.full(len(P), np.nan); G = np.zeros(len(P), int); Z[i[o]] = z[o]; G[i[o]] = j[o]; Z, G = Z.reshape(X.shape), G.reshape(X.shape); inn = shapely.contains_xy(free, X, Y) & np.isfinite(Z); Z[~inn] = np.nan
    W = T[~up & np.isin(K, WALLS)]; low = W[:, :, 2].min(1); high = W[:, :, 2].max(1); foot = np.array([shapely.LineString(t[np.ix_([k.argmin(), k.argmax()], [0, 1])]) for t in W for k in [t[:, 0] + t[:, 1]*1.01]] or [shapely.LineString()]); tree = shapely.STRtree(foot); stair = np.isin(FK[G], STAIRS)
    bad, raw = np.zeros(X.shape, bool), np.zeros(X.shape, bool)
    for dy, dx in ((0, 1), (1, 0)):
        q = np.full(X.shape, 0.); e = np.abs(np.diff(Z, axis=dy == 0 and 1 or 0)); q[:e.shape[0], :e.shape[1]] = np.nan_to_num(e); y, x = np.nonzero(q > STEP); y2, x2 = y + dy, x + dx; s = stair[y, x] | stair[y2, x2]; y, x, y2, x2 = y[~s], x[~s], y2[~s], x2[~s]
        if not len(y): continue
        l = shapely.linestrings(np.stack([np.c_[X[y, x], Y[y, x]], np.c_[X[y2, x2], Y[y2, x2]]], 1)); a, b = np.minimum(Z[y, x], Z[y2, x2]), np.maximum(Z[y, x], Z[y2, x2]); u, v = tree.query(l, 'dwithin', .06) if len(W) else (np.zeros(0, int),)*2
        lo, hi = np.full(len(l), 1e9), np.full(len(l), -1e9); np.minimum.at(lo, u, low[v]); np.maximum.at(hi, u, high[v]); taken = np.minimum(hi, b) - np.maximum(lo, a) > .6*(b - a); raw[y, x] = raw[y2, x2] = True; bad[y[~taken], x[~taken]] = bad[y2[~taken], x2[~taken]] = True
    # closed holes: water poured over the ground stays in them
    E = np.where(np.isfinite(Z), Z, -1e3); from_edge = np.where(np.isfinite(Z), 1e3, -1e3); from_edge[[0, -1]] = E[[0, -1]]; from_edge[:, [0, -1]] = E[:, [0, -1]]
    for _ in range(4000):
        new = np.maximum(E, nd.minimum_filter(from_edge, footprint=[[0, 1, 0], [1, 1, 1], [0, 1, 0]]))
        if (new == from_edge).all(): break
        from_edge = new
    deep = from_edge - E; pit, k = nd.label(deep > PIT); out = []
    for m in range(1, k + 1):
        q = pit == m; ring = nd.binary_dilation(q, iterations=3)
        if q.sum() > 8 and (ring & raw).sum() > 4: out.append((q, 'closed hole', deep[q].max()))
    lab, k = nd.label(bad, np.ones((3, 3)))
    for m in range(1, k + 1):
        q = lab == m; h = np.nanmax(Z[q]) - np.nanmin(Z[q])
        if h > HIGH and q.sum() > 5: out.append((q, 'steep without a wall', h))
    return sorted([(round(float(X[q].mean()), 1), round(float(Y[q].mean()), 1), round(float(h), 1), w, int(q.sum())) for q, w, h in out], key=lambda r: -r[4])

def test():
    def field(f, step=1.): g = np.arange(0, 20, step); q = [np.array([[x, y], [x + step, y], [x + step, y + step], [x, y + step]]) for x in g for y in g]; return np.array([np.c_[p[k], [f(*c) for c in p[k]]] for p in q for k in ([0, 1, 2], [0, 2, 3])])
    room = shapely.box(1, 1, 19, 19); go = lambda T, K: [r[3] for r in find(T, K, room, (0, 0, 20, 20))]; soft = lambda T: np.full(len(T), 'green')
    flat, bank, heap, hole = (field(f) for f in (lambda x, y: 0, lambda x, y: x*.6, lambda x, y: 3*(abs(x - 10) < .1 and abs(y - 10) < .1), lambda x, y: -3*(7 < x < 13 and 7 < y < 13)))
    assert go(flat, soft(flat)) == [] == go(bank, soft(bank)); assert 'steep without a wall' in go(heap, soft(heap)); assert 'closed hole' in go(hole, soft(hole))
    two = np.concatenate([(l := field(lambda x, y: 0))[l[:, :, 0].max(1) <= 10], (h := field(lambda x, y: 3))[h[:, :, 0].min(1) >= 10]]); face = np.array([[[10, 0, 0], [10, 20, 0], [10, 20, 3]], [[10, 0, 0], [10, 20, 3], [10, 0, 3]]], float)
    assert go(two, soft(two)) == ['steep without a wall']; assert go(np.concatenate([two, face]), np.r_[soft(two), ['stone', 'stone']]) == []; print('rules hold: flat, bank of 31 degrees and a drop with a wall pass; heap, hole and a drop without a wall are found')

if __name__ == '__main__':
    if '--test' in sys.argv: test(); sys.exit()
    place = sys.argv[1]; out = np.array(json.loads((ROOT / f'parts/{place}/place.json').read_text())['outline']); area = shapely.Polygon(out)
    if place == 'mouraria': D = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / 'parts/mouraria'; T, K = glb(D / 'near.glb', 'floor_', 'side_'); free = area.buffer(-.5)
    else:
        D = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / f'far-{place}'; T, K = tiles(D); free = area.buffer(NEAR).difference(area)
        X = T.mean(1); q = shapely.dwithin(area, shapely.points(X[:, :2]), NEAR + 40); T, K = T[q], K[q]
    free = free.difference(buildings(place)); shapely.prepare(free); b = free.bounds; found = find(T, K, free, b); new = 0
    for x, y, h, w, n in found:
        why = next((t for (u, v, r), t in KNOWN.get(place, {}).items() if np.hypot(x - u, y - v) < r), None); new += why is None; print(f"{'known' if why else 'NEW  '} ({x}, {y})  {h} m  {w}, {n} places, {shapely.Point(x, y).distance(area):.0f} m from the outline{'  ' + why if why else ''}")
    print(place, D, len(found), 'findings,', new, 'new'); sys.exit(new > 0)
