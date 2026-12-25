# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The border all round, read from the files, no browser: does city's ground start where ours ends, at the same height, with no hole and no sudden drop in the first metre?
WALK=far/cache/look/small uv run -q --with numpy --with shapely python parts/stadium_kit/edge.py luz|alvalade"""
import gzip, json, os, pathlib, struct, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
ROOT = pathlib.Path(__file__).resolve().parents[2]; p = sys.argv[1]; D = ROOT/os.environ.get('WALK', 'far/cache/look/small')/f'far-{p}'
def city():
    J = json.loads((D/'data/index.json').read_text()); out = []
    for t in J['tiles']:
        raw = (D/f'tiles/{t[0]}.tile').read_bytes(); raw = gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw; h = struct.unpack_from('<I', raw)[0]; H = json.loads(raw[4:4 + h]); n, m, o = H['n'], H['m'], 4 + h
        v = np.frombuffer(raw, '<u2', 4*n, o).reshape(-1, 4)[:, :3]*(.01, .01, .004) + (t[1] - 128, t[2] - 128, -20)
        w = 4 if n > 65535 else 2; I = np.frombuffer(raw, f'<u{w}', m, len(raw) - m*w); assert I.max() < n, t[0]          # the triangles are the end of the file (far/build.py)
        out.append(v[I[:len(I)//3*3].reshape(-1, 3)])
    return np.concatenate(out)
def ours():
    b = (ROOT/f'parts/{p}/floor.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC3': 3}[a['type']]; return np.frombuffer(B, {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']], a['count']*k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in J['meshes']:
        for q in m['primitives']:
            if '_floor_' in J['materials'][q['material']]['name']: X = acc(q['attributes']['POSITION'])[acc(q['indices']).ravel()].reshape(-1, 3, 3); out.append(np.stack([X[..., 0], -X[..., 2], X[..., 1]], -1))
    return np.concatenate(out)
class Ground:
    def __init__(o, T): g = np.array([Polygon(t[:, :2]) for t in T]); ok = shapely.area(g) > 1e-6; o.T, o.tree = T[ok], shapely.STRtree(g[ok])
    def at(o, q):          # highest surface over the point
        i = o.tree.query(Point(q).buffer(.004)); X = o.T[i]
        if not len(X): return np.nan
        a, b, c = X[:, 0], X[:, 1], X[:, 2]; d = (b[:, 0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(c[:, 0] - a[:, 0]); u = ((q[0] - a[:, 0])*(c[:, 1] - a[:, 1]) - (q[1] - a[:, 1])*(c[:, 0] - a[:, 0]))/d; v = ((b[:, 0] - a[:, 0])*(q[1] - a[:, 1]) - (b[:, 1] - a[:, 1])*(q[0] - a[:, 0]))/d
        s = np.hypot(*(b - a)[:, :2].T) + np.hypot(*(c - a)[:, :2].T); k = s*.004/np.abs(d)*s; k = np.minimum(k, .05); on = (u >= -k) & (v >= -k) & (u + v <= 1 + k); z = a[:, 2] + np.clip(u, 0, 1)*(b[:, 2] - a[:, 2]) + np.clip(v, 0, 1)*(c[:, 2] - a[:, 2]); return z[on].max() if on.any() else np.nan
if __name__ == '__main__':
    O = np.array(json.loads((ROOT/f'parts/{p}/place.json').read_text())['outline']); area = Polygon(O); near = lambda T: T[shapely.distance(shapely.points(T.mean(1)[:, :2]), area.exterior) < 30]
    A, B = Ground(near(ours())), Ground(near(city())); n = holes = 0; jump, drop, bad = [], [], []
    for a, b in zip(O, np.roll(O, -1, 0)):
        l = np.hypot(*(b - a)); u = (b - a)/l; o = np.array([u[1], -u[0]]); o = -o if area.contains(Point((a + b)/2 + o*.1)) else o
        for s in np.arange(.125, l, .25):
            q = a + u*s; n += 1; z0 = A.at(q - o*.02); Z = np.array([B.at(q + o*t) for t in np.arange(.02, 1.001, .02)]); h = int(np.isnan(Z).sum()) + int(np.isnan(z0)); holes += h > 0; d = np.nanmax(np.abs(np.diff(Z))) if np.isfinite(Z).sum() > 1 else np.nan; jump.append(Z[0] - z0); drop.append(d)
            k = 'hole' if h else 'step' if abs(Z[0] - z0) > .05 else 'drop' if d > .25 else ''; v = h*2 if h else (Z[0] - z0)*100 if k == 'step' else d*100
            if k and bad and bad[-1][0] == k and bad[-1][4] == n - 1: bad[-1][2:] = [q, max(bad[-1][3], v, key=abs), n]
            elif k: bad.append([k, q, q, v, n])
    jump, drop = np.abs(np.array(jump)), np.array(drop); print(f'{p}, {D.parent.name}: {n} places, every 25 cm. At the border our ground and city\'s differ by {np.nanmedian(jump)*100:.1f} cm in the middle, {np.nanmax(jump)*100:.0f} cm at most; holes at {holes} places')
    for k, a, b, v, _ in bad: print(f'  {k} {v:+.0f} cm, {np.hypot(*(b - a)) + .25:.1f} m long, {a.round(1).tolist()} to {b.round(1).tolist()}')
    print('OK' if not bad else f'{len(bad)} stretches to look at')
