# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hanging cloth by simulation (Blender 5.3 cloth), for carved drapery that relief folds cannot make: a mantle over a lap, a skirt between two legs, a cloth over an arm.
In: the mesh of the plain dressed form the cloth lies on (vertices, quads; metres at the figure's real size, z up) and guide points. Out: the settled cloth as a grid of points, and as a
closed thick mesh ready for sdf.Field.solid.

    import drape
    P = drape.simulate(v, q, rows, guide, surplus=1.5, bend=.5)        # inside Blender; about a minute for 12,000 points
    drape.save(path, P)                                               # npz: P (rows, columns, 3), v and f of the closed sheet 2.6 cm thick
    V, F = drape.solid(P / scale, th=.013 / scale)                    # closed mesh in the units of a figure modelled at another scale

rows: lines of guide points from the edge that is held (the first row is pinned) down to the hem; every row runs the same way round the figure and has the same number of points.
guide: [(point, radius)] more places where the cloth is held (a knee under a hand, a shin, an instep); a row must pass through each. Take what collides with the cloth but lies ON it
(a hand, a forearm) out of the form first, put what it may come to rest on (the block under the figure) into it, and give `clear` (points -> points) if you can move points out of the form: nothing may start inside it.
surplus: how many times wider the cloth is than what it covers; the extra stands off as upright ripples at the start and becomes the folds. bend: bending stiffness.

Settings (parts/statues/women.py SIMS, Justice of the Dom Pedro IV monument; which one won is noted there and in NOTES-women.md): surplus 1.35 to 1.65, bend .5 to 2.5, mass .5, tension 20,
shear 5, quality 8, collision distance 1.2 cm, friction 8 on the cloth and 12 on the form, self collision at 8 mm, 110 frames. From parts/people/garments.py: bending .15 to .6 is soft,
2 and more is cardboard at life size; self collision only lightly; never two cloths in one simulation."""
import numpy as np
from sdf import spline, smooth

def sheet(rows, guide, surplus=1.5, grid=.022, waves=7, rise=(0, .22), relief=None):
    """The cloth before it falls: a grid through the rows, made `surplus` times wider than what it covers by upright ripples standing off the figure (none in the held first row and at the
    guide points), so the extra cloth is there for the solver to fold. rise: between which heights of the sheet (0 held edge, 1 hem)
    the ripples grow to full size; relief (points -> metres out): folds the cloth already has when it falls; the solver keeps lengths and bends as they are at the start, so stiff cloth holds them. Answers points (rows, columns, 3) and which are held."""
    R = np.array(rows, float); nu = int(np.linalg.norm(np.diff(R, axis=1), axis=2).sum(1).max() * surplus / grid) + 1; nv = int(np.linalg.norm(np.diff(R, axis=0), axis=2).sum(0).max() / grid) + 1
    def along(P, n):      # n points evenly along a smooth line through P
        Q = spline(P, 12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, L[-1], n), L, Q[:, i]) for i in range(3)], 1)
    G = np.stack([along(r, nu) for r in R]); G = np.stack([along(G[:, i], nv) for i in range(nu)], 1)      # (nv, nu, 3)
    du, dv = np.gradient(G, axis=1), np.gradient(G, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; out = G - np.array([0, -.9, 0]); out[..., 2] = 0; n *= np.sign((n * out).sum(2, keepdims=True))
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); w = smooth(*rise, v)
    for q, r in guide: w = w * (1 - np.exp(-(np.linalg.norm(G - np.array(q), axis=2) / (1.6 * r)) ** 2))
    wide = lambda a: np.linalg.norm(np.diff(G + n * (a * w * (1 - np.cos(2 * np.pi * waves * u)) / 2)[..., None], axis=1), axis=2).sum(1)[nv // 2:].mean() / np.linalg.norm(np.diff(G, axis=1), axis=2).sum(1)[nv // 2:].mean()
    lo, hi = 0., .6
    for _ in range(30): a = (lo + hi) / 2; lo, hi = (a, hi) if wide(a) < surplus else (lo, a)
    P = G + n * (a * w * (1 - np.cos(2 * np.pi * waves * u)) / 2)[..., None]; pin = (v < .5 / nv)
    if relief: P = P + n * (relief(G.reshape(-1, 3)).reshape(nv, nu) * smooth(0, .15, v))[..., None]
    for q, r in guide: pin |= np.linalg.norm(G - np.array(q), axis=2) < r
    return P, pin

def solid(P, th=.013):
    """The settled cloth (grid of points) as a closed mesh th thick each way (vertices, triangles), in the units of P, for sdf.Field.solid."""
    P = np.asarray(P, float); m, l = P.shape[:2]; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; a, c = P + n * th, P - n * th
    Vv = np.vstack([a.reshape(-1, 3), c.reshape(-1, 3)]); i = np.arange(m * l).reshape(m, l); N = m * l; q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); f = [q[:, [0, 1, 2]], q[:, [0, 2, 3]], q[:, [2, 1, 0]] + N, q[:, [3, 2, 0]] + N]
    rim = np.r_[i[0, :], i[1:, -1], i[-1, ::-1][1:], i[::-1, 0][1:-1]]; nx = np.roll(rim, -1); f += [np.stack([nx, rim, rim + N], 1), np.stack([nx, rim + N, nx + N], 1)]; return Vv, np.vstack(f)

def simulate(v, q, rows, guide, surplus=1.5, bend=.5, frames=110, clear=None, grid=.022, **start):
    """Blender: lets the cloth fall on the form (v, q: vertices and quads) and answers the settled grid of points. Held along its first row and at the guide points."""
    import bpy
    P, pin = sheet(rows, guide, surplus, grid, **start); nv, nu = pin.shape
    if clear: P = clear(P)
    sc = bpy.context.scene; keep = (sc.frame_start, sc.frame_end, sc.frame_current); sc.frame_start = 1; sc.frame_end = frames      # in the scene that is there: emptying it would delete a posed base body that the caller still needs
    def ob(nm, v, q):
        me = bpy.data.meshes.new(nm); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', np.asarray(q, 'i4').ravel()); me.polygons.add(len(q))
        me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True); o = bpy.data.objects.new(nm, me); sc.collection.objects.link(o); return o
    body = ob('body', v, q); body.modifiers.new('collision', 'COLLISION'); body.collision.thickness_outer = .012; body.collision.thickness_inner = .03; body.collision.cloth_friction = 12; body.collision.damping = .6
    i = np.arange(nv * nu).reshape(nv, nu); cl = ob('cloth', P.reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)); g = cl.vertex_groups.new(name='pin'); g.add([int(x) for x in np.flatnonzero(pin.ravel())], 1., 'REPLACE')
    c = cl.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality = 8; s.mass = .5; s.tension_stiffness = s.compression_stiffness = 20; s.shear_stiffness = 5; s.bending_stiffness = bend; s.tension_damping = s.compression_damping = s.shear_damping = 8; s.bending_damping = .6
    s.air_damping = 2; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; cs = c.collision_settings; cs.use_collision = True; cs.distance_min = .012; cs.collision_quality = 3; cs.friction = 8; cs.use_self_collision = True; cs.self_distance_min = .008; cs.self_friction = 3
    c.point_cache.frame_start = 1; c.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    out = np.empty(nv * nu * 3, 'f4'); cl.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices.foreach_get('co', out); out = out.reshape(nv, nu, 3); e = np.linalg.norm(np.diff(out, axis=1), axis=2) / np.linalg.norm(np.diff(P, axis=1), axis=2)
    print('DRAPE surplus', surplus, 'bend', bend, 'grid', nv, nu, 'held', int(pin.sum()), 'stretch of edges, 50th and 99th percentile:', np.percentile(e, [50, 99]).round(2), 'lowest point', round(float(out[..., 2].min()), 3), flush=True)
    for o in (cl, body): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    sc.frame_start, sc.frame_end = keep[:2]; sc.frame_set(keep[2]); return out.astype(float)

def save(path, P, th=.013):
    """npz with the settled grid P and the closed sheet (v, f) th thick each way."""
    v, f = solid(P, th); np.savez_compressed(path, P=np.asarray(P, 'f4'), v=v.astype('f4'), f=f.astype('i4'))

if __name__ == '__main__':      # self-check without Blender: python3 parts/statues/drape.py
    rows = [[(-.5, y, z), (0., y - .1, z), (.5, y, z)] for y, z in ((-1., 1.), (-1.3, .6), (-1.4, .2))]; P, pin = sheet(rows, [((0., -1.4, .6), .05)], 1.5)
    w = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1); V, F = solid(P); e = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); _, n = np.unique(e[:, 0].astype(np.int64) * len(V) + e[:, 1], return_counts=True)
    assert pin[0].all() and pin.sum() > pin.shape[1] and abs(w[-1] / 1.02 - 1.5) < .12 and (n == 2).all(), (w[[0, -1]], n.min(), n.max()); print('drape.py ok: sheet', P.shape, 'hem', w[-1].round(2), 'm for 1.02 m covered; closed sheet', len(F), 'triangles')
