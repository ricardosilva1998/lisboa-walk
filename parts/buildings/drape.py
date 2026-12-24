# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Real cloth simulation for tablecloths, stored in cache/ so every build gives the same folds."""
import hashlib, math, pathlib, bpy, numpy as np
from mathutils.bvhtree import BVHTree
CACHE = pathlib.Path(__file__).resolve().parent / 'cache'

def drape(size, turn, solids, z, faces, grid=56, bend=.35, seed=0):
    """Let a square cloth (side size, turned by turn) fall from height z over solids [(verts, faces)...]. Returns (verts, triangles)."""
    key = hashlib.md5(repr((size, turn, z, faces, grid, bend, seed, 3, [(np.round(v, 4).tolist(), len(f)) for v, f in solids])).encode()).hexdigest(); f = CACHE / f'drape_{key}.npz'
    if not f.exists():
        s = bpy.data.scenes.new('drape'); old = bpy.context.window.scene; bpy.context.window.scene = s; s.gravity = (0, 0, -9.81); rng = np.random.default_rng(seed)
        for v, fc in solids:
            me = bpy.data.meshes.new('solid'); me.from_pydata([tuple(p) for p in v], [], [list(p) for p in fc]); o = bpy.data.objects.new('solid', me); s.collection.objects.link(o); o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = .003; o.collision.cloth_friction = 12
        k = np.linspace(-size / 2, size / 2, grid); X, Y = np.meshgrid(k, k); c, w = math.cos(turn), math.sin(turn); v = np.stack([X * c - Y * w, X * w + Y * c, z + .004 * rng.normal(size=X.shape)], -1).reshape(-1, 3)
        me = bpy.data.meshes.new('cloth'); me.from_pydata(v.tolist(), [], [[j * grid + i, j * grid + i + 1, (j + 1) * grid + i + 1, (j + 1) * grid + i] for j in range(grid - 1) for i in range(grid - 1)]); o = bpy.data.objects.new('cloth', me); s.collection.objects.link(o)
        a = o.modifiers.new('cloth', 'CLOTH'); t = a.settings; t.quality = 10; t.mass = .25; t.tension_stiffness = t.compression_stiffness = 18; t.shear_stiffness = 6; t.bending_stiffness = bend; t.air_damping = 1.5
        a.collision_settings.distance_min = .003; a.collision_settings.collision_quality = 4; a.collision_settings.use_self_collision = True; a.collision_settings.self_distance_min = .003; a.point_cache.frame_end = 110
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, faces / (2 * (grid - 1) ** 2))
        for i in range(1, 111): s.frame_set(i)
        r = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r.calc_loop_triangles(); V = np.array([p.co[:] for p in r.vertices]); F = np.array([p.vertices[:] for p in r.loop_triangles]); np.savez(f, v=V, f=F)
        bpy.context.window.scene = old; [bpy.data.objects.remove(q) for q in list(s.collection.objects)]; bpy.data.scenes.remove(s)
    d = np.load(f); return d['v'], d['f']

def press(v, f, pts, lift=.0015):
    """Move points (o, y, z) along o until they lie on the cloth's front."""
    t = BVHTree.FromPolygons([tuple(p) for p in v], [tuple(map(int, p)) for p in f]); out = []
    for o, y, z in pts: h = t.ray_cast((2, y, z), (-1, 0, 0))[0]; out.append(((h[0] if h else o) + lift, y, z))
    return out
