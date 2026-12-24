# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees of the place: olives from parts/props/trees.py, the umbrella pine by hand (photo 69): thick leaning forked trunk, wide crown of rounded clumps that hides the limbs.
Positions, heights and widths from the laser. Photos 19, 41 (olive in the Largo), 69, 98 (pine, terrace olives).
z: which floor zone the tree stands on. The dark evergreen of the palace court has no kind of its own there: an olive with darker leaves."""
import importlib.util, math
import bpy, numpy as np
import base as B, place as P
s = importlib.util.spec_from_file_location('props_trees', B.HERE.parent / 'props/trees.py'); T = importlib.util.module_from_spec(s); s.loader.exec_module(T)
DARK = (.085, .13, .05); GREY = (.25, .29, .19)
TREES = [('olive', 'low', 66.7, 84.2, 0, dict(height=7.8, spread=7.2, trunk=.38, leaf=GREY)), ('pine', 'court', 70.4, 133.4, 0, dict(height=14.0, spread=19.5, trunk=.62)), ('olive', 'court', 52.7, 132.5, 1, dict(height=8.6, spread=8.6, trunk=.28, leaf=DARK)),
         ('olive', 'ramp', 92.3, 123.8, 0, dict(height=7.2, spread=7.6, trunk=.24, leaf=GREY)), ('olive', 'ramp', 85.0, 124.0, 1, dict(height=7.0, spread=7.8, trunk=.23, leaf=GREY)), ('olive', 'ramp', 101.2, 117.9, 0, dict(height=7.4, spread=8.0, trunk=.24, leaf=GREY))]
def pine(height, spread, trunk, seed=1):
    rng = np.random.default_rng(seed); R = spread / 2; bark = np.array((.25, .14, .085)); M = T.Wood(); Q = T.Quads()
    n = 38; a, q = T.spiral(rng, n); s = rng.uniform(1.9, 2.55, n); rim = height - 5.6      # clumps on a flat dome
    c = np.c_[np.cos(a) * q * (R - 1.8), np.sin(a) * q * (R - 1.8), rim + 1.3 + 2.7 * (1 - q ** 2) ** .6] + rng.normal(0, .25, (n, 3)); r = np.c_[s, s, s * .80]
    fork = np.array((-.9, .2, 4.6))
    def limb(P_, r0, r1, sides):
        P_ = np.array(P_, float); t = np.linspace(0, 1, len(P_)); M.tint = T.rel(bark, rng.uniform(.9, 1.1)); T.T.tube(M, P_, r0 + (r1 - r0) * t, sides, 2., max(1, round(2 * math.pi * r0 / 2)), 0, rng.random(), None)
    limb([(.5, 0, -.3), (.3, 0, 1.2), (-.2, .1, 2.8), fork], trunk * 1.15, trunk * .85, 10)
    for e, rad in (((-5., -1., 10.6), .36), ((2.6, .8, 11.4), .38), ((-.6, 3.6, 10.8), .28)):
        e = np.array(e, float); m = fork + (e - fork) * .45 + (0, 0, -.7); limb([fork - (0, 0, .2), m, e], rad, rad * .45, 7)
        for k in range(3): at = m + (e - m) * rng.uniform(.0, .7); d = c[np.argsort(np.linalg.norm(c - e, axis=1))[k * 2 + 1]]; limb([at, (at + d) / 2 - (0, 0, .4), d], rad * .4, .04, 4)
    T.crown(Q, rng, (c, r), 36, 6200, .74, np.array((.088, .175, .058)), None, height * .6, up=.9, radial=.5, inside=.24, gaps=0, shade=.3)
    return [M.mesh('pine_wood', ['pine'], .4, rng), Q.mesh('pine_leaves', 'leaf_pine')]
def fuller(me, k=1.25):
    """Every leaf spray k times larger round its own middle: a denser crown with the same triangles."""
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 4, 3); m = v.mean(1, keepdims=True); me.vertices.foreach_set('co', (m + (v - m) * k).astype(np.float32).ravel()); me.update()
def make(K):
    for i, (kind, zone, x, y, shape, size) in enumerate(TREES):
        assert P.inside(dict(low=P.LOW, court=P.COURT, ramp=P.RAMP)[zone], x, y), (kind, zone, x, y)      # the pine once floated 0.7 m above the court
        if kind == 'pine': got = pine(**size)
        else: got = T.olive(shape=shape, level='near', seed=i, wear=.4, **size); fuller(got[1])
        for me in got:
            o = bpy.data.objects.new(f'tree{i}_{me.name}', me); K.coll.objects.link(o); o.location = (x, y, float(P.z(zone, x, y))); o.rotation_euler.z = 0 if kind == 'pine' else i * 1.3
