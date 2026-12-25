# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The church by plain code, without Blender, in seconds: shape.py's faces, cut, weathered and written as glTF.
uv run -q --with numpy --with pillow --with mapbox-earcut python parts/panteao/whole.py [--far]        -> part.glb or far.glb. First paint.py."""
import math, pathlib, sys, types
import numpy as np, mapbox_earcut as cut
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE))
def tess(rings): p = [np.array([list(v)[:2] for v in r], np.float64) for r in rings]; return cut.triangulate_float64(np.vstack(p), np.cumsum([len(r) for r in p]).astype(np.uint32)).reshape(-1, 3).tolist()
g_ = types.ModuleType('mathutils.geometry'); g_.tessellate_polygon = tess; m_ = types.ModuleType('mathutils'); m_.Vector = lambda t: tuple(t); m_.Matrix = m_.noise = None; m_.geometry = g_; sys.modules.update({'bpy': types.ModuleType('bpy'), 'bmesh': types.ModuleType('bmesh'), 'mathutils': m_, 'mathutils.geometry': g_})
import shape
from kit import FAR, Mesh
from ground import Glb
# material: picture, metres per sheet, roughness, tint (linear; multiplies the picture)
LOOK = dict(stone=('panteao/tex/stone', 6., .8, (.95, .93, .88)), trim=('carmo/tex/dressed', 2.2, .8, (.93, .90, .88)), dome=('panteao/tex/dome', 6., .8, (1., .98, .93)), paving=('alfama/tex/church_step', 3., .7, (.85, .83, .78)), glass=(None, 1, .1, (.028, .032, .036)), wood=(None, 1, .55, (.045, .022, .016)), iron=(None, 1, .5, (.02, .022, .024)), bronze=(None, 1, .55, (.05, .035, .028)), gate=(None, 1, .55, (.10, .19, .19)), dark=(None, 1, .8, (.03, .03, .03)))
FLAT = dict(stone=(.74, .70, .625), trim=(.76, .725, .655), dome=(.71, .64, .54), paving=(.52, .50, .45), glass=(.045, .048, .052), dark=(.035, .035, .035), shade=(.36, .335, .30), porch=(.20, .185, .165), wood=(.055, .032, .025), iron=(.035, .035, .038), bronze=(.07, .06, .05), gate=(.10, .19, .19))
def noise(p, s, seed):
    """Smooth random change in space, about -1 to 1, waves of roughly s metres."""
    r = np.random.default_rng(seed); k = r.normal(size=(9, 3)); k *= (2 * np.pi / s * r.uniform(.6, 1.8, 9) / np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 9)).sum(1) / 3.
def triangles(m):
    """Faces as triangles, one entry a triangle: corners, tint, material, smooth."""
    V, T = np.array(m.v, float), np.array(m.t, float).reshape(-1, 3); I, K = [], []
    for k, f in enumerate(m.f):
        if len(f) <= 4: t = [(0, i, i + 1) for i in range(1, len(f) - 1)]
        else:
            p = V[f]; n = np.cross(p - p[0], np.roll(p, -1, 0) - p[0]).sum(0); n /= np.linalg.norm(n) + 1e-12; a = np.cross(n, (1, 0, 0) if abs(n[0]) < .7 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(n, a); q = np.c_[p @ a, p @ b]
            t = [w if np.cross(*(np.c_[q[list(w)[1:]] - q[w[0]], [0, 0]])) [2] > 0 else w[::-1] for w in map(tuple, tess([q]))]
        I += [[f[i] for i in w] for w in t]; K += [k] * len(t)
    I, K = np.array(I), np.array(K); return V[I], T[I], np.array(m.m)[K], np.array(m.s, bool)[K]
def finer(P, T, most):
    """Every edge longer than most gets its middle, again and again: both neighbours cut the same edge alike, so no crack opens."""
    done = [(P[:0], T[:0])]
    while len(P):
        l = np.linalg.norm(np.roll(P, -1, 1) - P, axis=2); i = l.argmax(1); long = l.max(1) > most; done.append((P[~long], T[~long])); P, T, i = P[long], T[long], i[long]
        if not len(P): break
        r = np.arange(len(P)); o = lambda a, k: a[r, (i + k) % 3]; mid = lambda a: (o(a, 0) + o(a, 1)) / 2; two = lambda a: np.concatenate([np.stack([o(a, 0), mid(a), o(a, 2)], 1), np.stack([mid(a), o(a, 1), o(a, 2)], 1)]); P, T = two(P), two(T)
    return np.concatenate([a for a, _ in done]), np.concatenate([b for _, b in done])
def crust(p):
    """Black crust where the rain stands: on and under the cornices, on the scroll buttresses, the foot of the dome (photos 34, a153, a304)."""
    u, v, z = p.T; r = np.hypot(u, v); q = np.maximum(np.interp(z, [45.9, 46.5, 47.1, 47.3, 48.6], [0, .55, 1., .6, 0]), .8 * np.interp(z, [57.6, 58.4, 59.15, 59.5, 60.6, 60.95], [0, .35, .8, .25, .1, .45])) 
    q = np.where(r > 14, q, np.where(z > 60, .5 * np.interp(z, [72.6, 73.6, 75.4, 76.4], [0, 1, .5, 0]), 0)); g = np.clip(.8 + .7 * noise(p, 5, 11) + .4 * noise(p, 1.3, 12), 0, 1.1); return np.clip(q * g, 0, .88)
def where(p, n, size, mat):
    """Picture coordinates: walls by the way they face, drum and dome round their axis."""
    mat = np.broadcast_to(mat, len(p))[:, None]; c = p.mean(1); r = np.hypot(c[:, 0], c[:, 1]); a = np.arctan2(c[:, 1], c[:, 0]); d = p - c[:, None]; round_ = ((r < 13.5) & (c[:, 2] > 59.6))[:, None]; flat = (abs(n[:, 2]) > .75)[:, None] & ~(round_ & (mat == 'dome'))
    turn = np.arctan2(p[..., 1], p[..., 0]); turn = a[:, None] + (turn - a[:, None] + np.pi) % (2 * np.pi) - np.pi; ring = np.maximum(np.where(c[:, 2] > 75.5, 10.75, np.round(r)), 1)[:, None]; side = np.where((abs(n[:, 0]) > abs(n[:, 1]))[:, None], p[..., 1] * np.sign(n[:, :1]), -p[..., 0] * np.sign(n[:, 1:2]))
    u = np.where(flat, p[..., 0], np.where(round_, turn * ring, side)); w = np.where(flat, p[..., 1], np.where(round_ & (p[..., 2] > 75.5) & (mat == 'dome'), 75.5 + 15.5 * np.arcsin(np.clip((p[..., 2] - 75.5) / 12.6, 0, 1)) / 1.4, p[..., 2])); return np.stack([u, -w], -1) / size
def normals(P, s, W):
    """Faces marked smooth: the mean at one place over those within 50 degrees. The others: flat, but strips of a curved wall that meet within 25 degrees share their normal, each strip counted once."""
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); N = np.repeat(n[:, None], 3, 1); f = ~s & (np.linalg.norm(n, axis=1) > 1e-9)
    if f.any():
        own = np.repeat(n[f] / np.linalg.norm(n[f], axis=1)[:, None], 3, 0); _, at = np.unique(np.round(P[f].reshape(-1, 3), 3), axis=0, return_inverse=True); at = at.ravel()
        k, one = np.unique(np.c_[at, np.round(own * 100)].astype(int), axis=0, return_index=True); dirs = own[one]; first = np.searchsorted(k[:, 0], np.arange(at.max() + 2)); total = np.zeros_like(own)
        for j in range(np.diff(first).max()): i = first[at] + j; ok = i < first[at + 1]; d = dirs[np.where(ok, i, 0)]; total += d * (ok & ((d * own).sum(1) > .906))[:, None]
        N[f] = total.reshape(-1, 3, 3)
    if s.any():
        q, i = np.unique(np.round(P[s].reshape(-1, 3), 3), axis=0, return_inverse=True); a = np.zeros((len(q), 3)); f = N[s].reshape(-1, 3); np.add.at(a, i.ravel(), f); b = a[i.ravel()]; ok = (b * f).sum(1) > .64 * np.linalg.norm(b, axis=1) * np.linalg.norm(f, axis=1); N[s] = np.where(ok[:, None], b, f).reshape(-1, 3, 3)
    return N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-20)
def main():
    x, y, a = shape.PLACE; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); G = Glb(); G.full = not FAR; total = 0; m = Mesh()
    for f in [f for q in shape.PARTS.values() for f in q]: k = len(m.f); f(m); print(f.__name__, sum(len(q) - 2 for q in m.f[k:]), end='  ')
    P, T, mat, sm = triangles(m); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); area = np.linalg.norm(n, axis=1) / 2
    if FAR:                                                     # one material, colours in the corners; small faces are left out, by the size of the whole face they belong to
        keep = area > .008; P, T, mat, sm, n = P[keep], T[keep], mat[keep], sm[keep], n[keep]; col = np.array([FLAT[k] for k in mat])[:, None] * T; under = n[:, 2] < -.8 * np.linalg.norm(n, axis=1); col[under] *= .62; groups = {'far': (P, col, sm, mat)}
    else: groups = {k: (P[mat == k], T[mat == k], sm[mat == k], mat[mat == k]) for k in dict.fromkeys(mat)}
    for k, (P, T, sm, mt) in groups.items():
        pic, size, rough, tint = LOOK[k] if not FAR else ('panteao/tex/far', 6., .85, (1, 1, 1))
        if k in ('stone', 'dome'): A, B = finer(P[~sm], T[~sm], 2.6); P, T, sm = np.concatenate([A, P[sm]]), np.concatenate([B, T[sm]]), np.r_[np.zeros(len(A), bool), np.ones(sm.sum(), bool)]          # walls need corners for the slow changes of tone
        q = P.reshape(-1, 3); shade = 1 + .06 * noise(q, 9, 1) + .035 * noise(q, 3, 2) - .16 * np.clip(noise(q, 6, 3) - .55, 0, 1) - .10 * np.interp(q[:, 2], [32., 34.5], [1, 0]); dirt = crust(q)
        if FAR: dirt = dirt * np.repeat(mt == 'trim', 3) * .9
        w = (shade[:, None] * (1 - dirt[:, None] * np.array([.93, .96, 1.]))).reshape(P.shape) if pic else 1.; col = T * np.array(tint) * w; N = normals(P, sm, None); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-20
        if pic: uv = where(P, fn, size, mt if FAR else k)
        R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); total += G.mesh('panteao_' + k, P @ R + (x, y, 0), col, 'panteao_' + k, rough, uv if pic else None, pic, normal=N @ R)
    if not FAR:                                                 # the three saints over the arches, left to right (photo 34); origin at the back of the niche, front outwards: parts/statues/SAINTS.md
        z = np.load(HERE.parent / 'statues/cache/saints.npz'); assert len(shape.NICHES) == 3; A, B = [], []
        for (a, b, mid), (name, size) in zip(shape.NICHES, (('abbess', 1.2), ('friar', 1.25), ('founder', 1.15))):
            e = (np.array(b) - a) / math.dist(a, b); out = np.array([e[1], -e[0]]); v = z['v_' + name] * size; A.append(np.c_[a + (mid + v[:, 1:2]) * e + (v[:, :1] - .6) * out, 39.62 + v[:, 2]][z['f_' + name]]); B.append(z['uv_' + name])
        P, B = np.concatenate(A).astype(float), np.concatenate(B); total += G.mesh('panteao_saints', P @ R + (x, y, 0), np.full(P.shape, .95), 'panteao_saints', .8, B, 'statues/tex/saints', normal=normals(P, np.ones(len(P), bool), None) @ R)
    f = HERE / ('far.glb' if FAR else 'part.glb'); G.save(f); mb = f.stat().st_size / 1e6; print(f'\n{f.name}: {total} triangles, {mb:.2f} MB'); assert total < (26000 if FAR else 700000) and mb < (1.8 if FAR else 25)
if __name__ == '__main__': main()
