# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""How much of the sky every corner of a mesh sees, baked in Blender. Corners touch other stone and would read 0, and whole walls came out dark; so each face is measured on a copy, a little inside its edges and 2 cm off the wall."""
import bpy, numpy as np
def seen(ob, distances):
    """Two lists, one array per distance in metres (1 = open, 0 = closed in): by corner of every face, by point."""
    me = ob.data; s = bpy.context.scene; nl, np_, nv = len(me.loops), len(me.polygons), len(me.vertices); vi = np.empty(nl, int); me.loops.foreach_get('vertex_index', vi); v = np.empty(nv * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
    cnt, c, n = np.empty(np_, int), np.empty(np_ * 3), np.empty(np_ * 3); me.polygons.foreach_get('loop_total', cnt); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', n); f = np.repeat(np.arange(np_), cnt); c, n = c.reshape(-1, 3)[f], n.reshape(-1, 3)[f]
    d = v[vi] - c; L = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; p = v[vi] - d / L * np.minimum(.20, .35 * L) + .02 * n; e = np.r_[0, np.cumsum(cnt)]
    t = bpy.data.meshes.new('sky'); t.from_pydata(p.tolist(), [], [list(range(a, b)) for a, b in zip(e, e[1:])]); t.materials.append(bpy.data.materials.get('sky') or bpy.data.materials.new('sky')); o = bpy.data.objects.new('sky', t); s.collection.objects.link(o); o.matrix_world = ob.matrix_world.copy()
    o.visible_shadow = o.visible_diffuse = o.visible_glossy = o.visible_camera = False      # it measures, it does not cast shade
    a = t.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT'); t.color_attributes.active_color = a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; R = []
    for r in distances: s.world.light_settings.distance = r; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS'); q = np.empty(nl * 4, np.float32); a.data.foreach_get('color', q); R.append(np.clip(q.reshape(-1, 4)[:, 0], 0, 1))
    bpy.data.objects.remove(o); bpy.data.meshes.remove(t)
    # points buried in other stone (a wall behind its pilaster) read 0 and would darken what is seen beside them: they take the mean of what is seen of their face, then of their neighbours
    ok = R[0] > .03; w = np.repeat(np.sqrt(np.bincount(f, L[:, 0] ** 2) / cnt), cnt) + 1e-6; m = np.bincount(f, ok, np_); R = [np.where(ok | (m[f] == 0), r, (np.bincount(f, r * ok, np_) / np.maximum(m, 1))[f]) for r in R]; ok = ok | (m[f] > 0)
    # few samples and long thin strips left stripes on plain walls: even out over 25 cm between corners that lie in one plane
    key = np.c_[np.round(n * 20 + .3), np.round((c * n).sum(1) * 20 + .3)]; _, g = np.unique(key, axis=0, return_inverse=True); order = np.argsort(g.ravel(), kind='stable'); size = np.bincount(g.ravel())
    for i in np.split(order, np.cumsum(size)[:-1]):
        if 8 <= len(i) <= 6000:          # shortcut: bigger planes (the ground of the carving) stay as they are, split them by place if stripes show there
            x = v[vi[i]]; K = np.exp(-((x[:, None] - x[None]) ** 2).sum(-1) / (2 * .25 ** 2)) * w[i]; K /= K.sum(1, keepdims=True)
            for r in R: r[i] = K @ r[i]
    k = np.bincount(vi, w * ok, nv); P = [np.bincount(vi, r * w * ok, nv) / np.maximum(k, 1e-9) for r in R]; seen_ = k > 0; e = np.empty(len(me.edges) * 2, int); me.edges.foreach_get('vertices', e); a, b = e.reshape(-1, 2).T; i, j = np.r_[a, b], np.r_[b, a]
    for _ in range(6): c = np.bincount(i, seen_[j], nv); new = ~seen_ & (c > 0); P = [np.where(new, np.bincount(i, q[j] * seen_[j], nv) / np.maximum(c, 1), q) for q in P]; seen_ = seen_ | new
    return [np.where(ok, r, q[vi]) for r, q in zip(R, P)], P
