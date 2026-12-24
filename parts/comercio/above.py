# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square for the start screen, seen from 500 m up and more: above.glb, two materials, one picture each. python3 tools/slot.py blender -b --factory-startup -P parts/comercio/above.py
Flat fronts that wear small copies of the light version's pictures (light.py first), the same roofs and tower tops, and the floor as one picture painted here from floor.npz and wear.webp."""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import light as L, build as K, wings as W, tower as T, bay as B, bpy, bmesh, numpy as np, math
from geo import Mesh
from mesh import fuse
HERE = K.HERE; TEX = HERE / 'tex'; BOX = (-99.5, -874.5, 260.5, 282.4); FLOOR = 768          # west, south, metres across and up: the floor's picture
PLAIN = (.03, .985)          # a white spot in the fronts' picture, for what has only a colour
def pixels(path, w, h):
    i = bpy.data.images.load(str(path)); i.scale(w, h); a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); return a.reshape(h, w, 4)[..., :3].copy()          # row 0 is the bottom
def image(name, a):
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h); i.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); i.file_format = 'PNG'; i.pack(); return i
lin = lambda a: np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055)
def fronts():
    """Bottom to top: wing with its arcade, closed wing, tower, white. Across, each repeats."""
    f = pixels(TEX / 'far_front.webp', 256, 256); y = (np.arange(256) + .5) / 256 * 4 * B.P % B.P - B.P / 2; z = L.Z0 + (np.arange(256)[:, None] + .5) / 256 * L.ZH; dark = (abs(y) < B.A) & (z < B.ZS + np.sqrt(np.clip(B.A ** 2 - y ** 2, 0, None)))
    f = np.where(dark[..., None], srgb(lin(f) * L.WARM), f); return np.concatenate([f, pixels(TEX / 'far_side.webp', 256, 256), pixels(TEX / 'far_tower.webp', 256, 256), np.ones((256, 256, 3))])
def floor():
    """Picture of the whole floor from straight above, 3 pixels a metre, from the polygons and the stains."""
    z = np.load(HERE / 'cache/floor.npz'); st = np.r_[0, np.cumsum(z['f'])]; v = z['v']; n = FLOOR * 2; out = np.zeros((n, n, 3)); top = np.full((n, n), -99.); tone = {k: lin(pixels(TEX / f'{ {"quay": "slab"}.get(k, k)}_c.webp', 64, 64)).mean((0, 1)) for k in set(z['m'].tolist())}
    for a, b, k in zip(st, st[1:], z['m'].tolist()):          # triangles, the higher one wins
        q = v[z['i'][a:b]]; p = (q[:, :2] - BOX[:2]) / BOX[2:] * n
        for i in range(1, len(q) - 1):
            A, B_, C = p[0], p[i], p[i + 1]; d = (B_[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B_[1] - A[1])
            if abs(d) < 1e-6: continue
            lo = np.clip(np.floor(np.minimum(np.minimum(A, B_), C)).astype(int), 0, n); hi = np.clip(np.ceil(np.maximum(np.maximum(A, B_), C)).astype(int) + 1, 0, n); y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]] + .5; s = ((x - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (y - A[1])) / d; t = ((B_[0] - A[0]) * (y - A[1]) - (x - A[0]) * (B_[1] - A[1])) / d; h = q[0, 2] + s * (q[i, 2] - q[0, 2]) + t * (q[i + 1, 2] - q[0, 2]); w = (slice(lo[1], hi[1]), slice(lo[0], hi[0])); on = (s >= -.01) & (t >= -.01) & (s + t <= 1.01) & (h > top[w]); top[w] = np.where(on, h, top[w]); out[w] = np.where(on[..., None], tone[k] * (1.0001 if k == 'pale' else 1), out[w])
    y, x = (np.mgrid[:n, :n] + .5) / n; x, y = x * BOX[2] + BOX[0], y * BOX[3] + BOX[1]; stain = pixels(HERE / 'wear.webp', 1024, 1024); u, w = np.clip(((x + 90) / 230 * 1024).astype(int), 0, 1023), np.clip(((1 - (-y - 640) / 230) * 1024).astype(int), 0, 1023); s = stain[w, u]; pale = abs(out - tone['pale'] * 1.0001).sum(-1) < 1e-6
    p = np.c_[x.ravel(), y.ravel(), top.ravel()]; out *= (np.where(pale, s[..., 0], s[..., 1]) / .74)[..., None] * (K.patchy(p) * K.wet(p)).reshape(n, n, 3)
    hole = top < -90; mean = out[~hole].mean(0); out[hole] = mean; return srgb(np.clip(out, 0, 1)).reshape(FLOOR, 2, FLOOR, 2, 3).mean((1, 3))
def ground():
    """The floor's shape without the corners that only separate materials."""
    z = np.load(HERE / 'cache/floor.npz'); st = np.r_[0, np.cumsum(z['f'])]; me = bpy.data.meshes.new('floor'); me.from_pydata(z['v'].tolist(), [], [z['i'][a:b].tolist() for a, b in zip(st, st[1:])]); m = bmesh.new(); m.from_mesh(me); bmesh.ops.remove_doubles(m, verts=m.verts, dist=.02); bmesh.ops.dissolve_limit(m, angle_limit=math.radians(4), verts=m.verts, edges=m.edges); bmesh.ops.triangulate(m, faces=m.faces); m.to_mesh(me); m.free()
    vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); me.uv_layers.new(name='UVMap').data.foreach_set('uv', ((v[vi, :2] - BOX[:2]) / BOX[2:]).ravel()); return me
class Flat(L.Light):
    """light.py's shapes on one picture: `band` moves each of its pictures to its place, everything else goes to the white spot."""
    def add(s, mat, v, uv, col, f):
        k = dict(front=0, side=1, tower=2).get(mat); uv = [PLAIN] * len(v) if k is None else [(a, (k + min(max(b, .008), .992)) / 4) for a, b in uv]; col = [c * q for c, q in zip(col, L.LIN(L.FLAT['crown']))] if mat == 'stone' else col; super().add('fronts', v, uv, col, f)
def houses():
    A = Flat(); out, roofs, runs = W.layout(); corner = Mesh(); W.box(corner, -.6, .3, -W.W0 / 2, W.W0 / 2, -1.5, 18., 'wall')
    for F, y0, y1, p, kind in runs:
        fn, _ = L.world(F.at(0)); pic = 'side' if kind == 'side' else 'front'; L.chain(A, fn, pic, [(0, -.9), (0, 15.4), (.7, 16.1), (.04, 16.3), (.04, 18.)], y0, y1, lambda y, z: ((y - y0) / (4 * p), (z - L.Z0) / L.ZH), L.grey(1)); L.chain(A, fn, 'plain', [(.04, 18.), (-.45, 18.), (-.45, 16.9)], y0, y1, lambda y, z: (0, 0), L.LIN(L.FLAT['crown']))
    for n, p in out:
        if n == 'corner': L.solid(A, corner, p)
    for F, *q in roofs:
        y0, y1, d = q[:3]; L.solid(A, W.hip(*q), F.at(0)); b = Mesh(); e = -d + .6
        for v in ([(e, y1 - .5, -1.5), (e, y0 + .5, -1.5), (e, y0 + .5, 16.8), (e, y1 - .5, 16.8)], [(e, y0 + .55, -1.5), (-.5, y0 + .55, -1.5), (-.5, y0 + .55, 16.8), (e, y0 + .55, 16.8)], [(-.5, y1 - .55, -1.5), (e, y1 - .55, -1.5), (e, y1 - .55, 16.8), (-.5, y1 - .55, 16.8)]): b.add(v, [[0, 1, 2, 3]], 'plaster')
        L.solid(A, b, F.at(0))
    top = T.top(); crown = fuse(T.trophy(), .2, 60)
    for x, y, z, turn, mir in T.PLACES:
        P = (x, y, z, turn, 1, mir); fn, _ = L.world(P); L.solid(A, top, P)
        for k in range(4):
            c, s = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]; w = lambda p: fn((c * (p[0] + T.W2) - s * p[1], s * (p[0] + T.W2) + c * p[1], p[2])); d = L.Light(); uv = lambda q, h: (q / 24.6 + .5, (h - L.Z0) / 27.7); L.chain(d, w, 'tower', [(.1, -.9), (0, 7.), (0, 15.), (.55, 15.8), (0, 16.4), (0, 24.), (.7, 24.6), (0, 25.1), (0, 26.7)], -T.W2, T.W2, uv, K.CREAM, 1.); L.chain(d, w, 'plain', [(0, 26.7), (-.42, 26.7), (-.42, 25.3)], -T.W2, T.W2, uv, L.LIN(L.FLAT['pilot']), 1.)
            for m, (V, U, C, f) in d.d.items(): A.add(m, V, U, C[0], [q[::-1] for q in f] if mir else f)
            L.solid(A, L.T.paste(Mesh(), crown, lambda v: np.c_[c * (v[:, 0] + T.W2 - 1) - s * (v[:, 1] + T.W2 - 1), s * (v[:, 0] + T.W2 - 1) + c * (v[:, 1] + T.W2 - 1), v[:, 2] + T.TT]), P, .85)
    return A
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; c = bpy.data.collections.new('above'); s.collection.children.link(c); A = houses(); L.objects(A, c, dict(fronts=L.material('above_fronts', image('fronts', fronts()), .85))); me = ground(); me.materials.append(L.material('above_floor', image('floor', floor()), .9, colour=False)); c.objects.link(bpy.data.objects.new('above_floor', me)); n = A.tris()['fronts'], len(me.polygons); print('TRIANGLES', n); assert sum(n) < 12000, n
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in c.objects]; f = HERE / 'above.glb'; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=78, export_vertex_color='MATERIAL', export_animations=False, export_normals=False); mb = f.stat().st_size / 1e6; print('above.glb', round(mb, 2), 'MB'); assert mb < .8, mb; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'cache/above.blend'), compress=True)
if __name__ == '__main__': main()
