# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees and shrub beds round the power station: green.glb (every kind once, near and light) and green.json (where the copies stand), read by near.js.
python3 tools/slot.py blender -b --factory-startup -P parts/maat/green.py
Trees come from parts/props/trees.py. Places, heights and widths from the laser (2 m cells), kinds from photos 012, 149, 156 and 201; ground of the beds: quay.BEDS."""
import json, math, os, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'props')]; sys.dont_write_bytecode = True
# species, shape, how much smaller the built tree is made (trees.py knows only big ones: a small crown would be a few balls of large leaves), measures before that, changes to its AVENUE entry: many small flat clouds with sky between them, leaves of 5 to 9 cm
AIRY = dict(lobe=.21, tall=.8, fat=.8, gaps=.16, limbs=(6, 8), droop=.3, out=(.18, .72), rise=(.30, .80), big=1.25, radial=.45, inside=.34)
KINDS = dict(big=('nettle', 1, .75, dict(height=16.7, spread=12., trunk=.27, clear=4.9), dict(AIRY, card=.66, dens=22., most=5600)), middle=('nettle', 2, .5, dict(height=14.4, spread=11.4, trunk=.17, clear=4.6), dict(AIRY, card=.66, dens=20., most=4600)),
             young=('nettle', 0, .32, dict(height=13.8, spread=9.8, trunk=.12, clear=4.9), dict(AIRY, card=.76, dens=15., most=2600, gaps=.22)), dark=('nettle', 1, .5, dict(height=14., spread=6.6, trunk=.19, clear=1.5, leaf=(.046, .084, .030)), dict(AIRY, lobe=.30, tall=.95, fat=.85, gaps=.12, out=(.2, .45), card=.70, dens=20., most=3200)))
TREES = dict(big=[(-90, 45.9, 13.3), (-70.5, 48.2, 12.3), (-83, 30, 10.4), (-53.5, 49.8, 12.8), (-35, 52, 10.2), (10, 56.9, 11.2)],
             middle=[(-75, 30.5, 9.4), (-87, 34, 7.6), (-93, 42, 6), (-67, 43, 7.4), (-58, 22.5, 8.6), (-102, 17, 7.2), (-42, 50.6, 6.2), (3.5, 56.3, 6.4), (-22.5, 48.6, 5.6), (-112, 37, 6.4), (-80, 26, 8.2), (34.1, 52.5, 7.2), (15.1, 49.3, 7.4), (1.8, 49, 6.8)],
             young=[(-57.4, 15, 4.4), (-60, 29, 5.2), (-111, 13, 4), (-54, -26, 3.6), (-46, -20, 3.2), (-54, -8, 3.8), (-24, -20, 4.4), (-24, -27, 4.3), (-99, -25, 4.3), (-12, 50, 4.2), (24, 58, 2.9), (34.4, 59, 3.8), (49.5, 54.6, 3),
                    (-58, -16, 4.6), (-48, -30, 3.9), (-39, -27, 4.1), (-33, -17, 4.4), (-17, -25, 3.8), (-64, -37, 3.4), (-92, -36, 4.2), (-96, -10, 5), (-101, 2, 4.6)],
             dark=[(-62, 43, 7.8), (-107, 30.5, 7.2), (-78, 44.6, 7.6), (-86, 41, 7), (-72, 34, 8), (-110.5, 33, 7.4), (-46, 43.6, 6), (-28, 41.6, 6.4), (36.6, 44, 6.6), (22, 42, 5.8), (8, 42.6, 6.2),
                  (-108, -16, 7.5), (-113, -4, 8.2), (-106, 6, 6.8), (-112, 20, 7.8), (-104, 24, 6.2), (-116, -26, 7)])
def places():
    """{kind: [x, y, z, turn in degrees, size]} in project metres"""
    import quay as Q, scan
    r = np.random.default_rng(77); out = {}; G = Q.YARD + .05; P, E = Q.PATH, Q.EDGE
    def put(k, u, v, z, s, turn=None): out.setdefault(k, []).append([round(float(c), 3) for c in (*scan.world(u, v), z, r.uniform(0, 360) if turn is None else turn, s)])
    for k, l in TREES.items():
        for u, v, h in l: put(k, u, v, G, h / KINDS[k][3]['height'] / KINDS[k][2])
    trunks = np.array([t[:2] for l in TREES.values() for t in l]); green = ('loose', 'laurel')
    for kinds, u0, u1, lo, hi, d, a, b, gap, z in (            # planting of photo 156, open lawn by the hall as in photo 201: kinds, from u, to u, lower and upper v, spacing, size, share left out, ground
            (green, -34.4, 37, lambda u: 40.5, lambda u: P(u) - 1.45, 1.5, .9, 1.65, .08, None), (('brown', 'mound'), -49.4, 37, lambda u: P(u) + 1.6, lambda u: E(u) - (2.1 if u < 33.5 else .95), 1., .78, 1.15, .10, None),
            (('brown', 'loose', 'silver'), 47.8, 53, lambda u: 50.5, lambda u: E(u) - 2, 1.05, .35, .65, .3, None), (('brown', 'brown', 'loose'), 58.6, 75, lambda u: 49.4, lambda u: E(u) - .9, 1.3, .5, 1., .3, Q.BANK),
            (('silver', 'silver', 'loose'), -111, -74, lambda u: 12, lambda u: 14.6, 1.45, .8, 1.4, .08, None), (green, -111, -70, lambda u: 17, lambda u: P(u) - 1.8, 4., .7, 1.5, .2, None), (green + ('silver',), -111, -57, lambda u: P(u) + 1.8, lambda u: Q.ROAD(u) - 4.2, 2.4, .8, 1.7, .12, None)):
        for u in np.arange(u0, u1, d):
            for v in np.arange(lo(u), hi(u) + .01, d):
                q = np.array([np.clip(u + r.normal(0, d * .25), u0, u1), 0]); q[1] = np.clip(v + r.normal(0, d * .25), lo(q[0]), max(lo(q[0]), hi(q[0])))
                if r.random() > gap and np.hypot(*(trunks - q).T).min() > .5: put(kinds[r.integers(len(kinds))], *q, z(q[0]) - .12 if z else G, r.uniform(a, b))
    for u, v, a, b in Q.SQUARE_BEDS:
        for x in np.arange(u - a / 2 + .45, u + a / 2 - .3, .75):
            for y in np.arange(v - b / 2 + .45, v + b / 2 - .3, .75): put(('loose', 'laurel', 'mound', 'silver')[r.integers(4)], x + r.normal(0, .12), y + r.normal(0, .12), G - .05, r.uniform(.45, .8))
    for u, v, a, b in Q.SQUARE_BEDS[:3]: put('young', u, v, G - .05, 4.6 / KINDS['young'][3]['height'] / KINDS['young'][2])          # a young tree in three of the square's beds (photo 165)
    for u0, u1, lo, hi in Q.BEDS['soil']:                                       # low plants close together over the whole beds (photo 156)
        for u in np.arange(u0 + .4, u1 - .3, .95):
            for v in np.arange(lo(u) + .35, hi(u) - .3, .85):
                q = u + r.normal(0, .22), v + r.normal(0, .18)
                if r.random() > .08: put(('tuft', 'tuft', 'dry')[int(1.5 + 1.4 * math.sin(q[0] * .45) * math.sin(q[1] * 1.1 + q[0] * .2))], *q, G - .06, r.uniform(.5, .95))
    for u0, u1 in ((-49.3, 33.6), (47.8, 53)):                                  # long clipped hedge along the white wall
        for i, u in enumerate(np.arange(u0, u1, .8)): put(('hedge', 'clipped')[i % 2], u, E(u) - 1, G, r.uniform(.94, 1.12), -17.6 + math.degrees(math.atan2(E(u + 1) - E(u - 1), 2)) + 180 * r.integers(0, 2))
    for i, v in enumerate(np.arange(-8.2, 1.5, .85)): put('cypress', 73.2 + r.normal(0, .08), v + r.normal(0, .12), G - .08, r.uniform(1.8, 2.9))          # photo 013
    import maat
    edge = np.array([(83.5, -3.), (90, 1.5), (96, 8.2), (98.5, 18), (97, 27)])          # heights.json 'north': the roof's west edge
    for a, b in zip(edge, edge[1:]):
        for t in np.arange(0, 1, .8 / np.linalg.norm(b - a)):
            u, v = a + (b - a) * t + (1.1 + r.normal(0, .15), r.normal(0, .15)); put('silver', u, v, maat.roof(u, v) - .04, r.uniform(.45, .7))
    return out
# shape and look of a bush 1 m high: sprays, colour, half size, length of a spray, box-shaped, seed
SHRUBS = dict(loose=(330, (.115, .19, .035), (.78, .74, .62), (.26, .44), 0, 1), laurel=(330, (.062, .125, .030), (.70, .76, .66), (.28, .48), 0, 4), silver=(280, (.155, .185, .115), (.74, .66, .50), (.18, .32), 0, 5), hedge=(420, (.055, .108, .030), (.60, .50, .47), (.20, .32), 1, 2), clipped=(420, (.066, .118, .032), (.60, .54, .44), (.20, .34), 1, 6),
              brown=(300, (.17, .088, .040), (.66, .58, .31), (.15, .24), 0, 3), mound=(300, (.150, .083, .040), (.60, .70, .28), (.15, .24), 0, 7), tuft=(70, (.105, .150, .045), (.80, .76, .34), (.20, .34), 0, 8), dry=(70, (.20, .14, .065), (.72, .80, .30), (.18, .30), 0, 9),
              cypress=(200, (.040, .085, .030), (.13, .13, .56), (.14, .24), 0, 10))
def shrub(T, kind):
    """A bush of leaf sprays round a closed dark body; no two kinds have the same outline."""
    n, col, R, (l0, l1), box, seed = SHRUBS[kind]; r = np.random.default_rng(seed); Q = T.Quads(); R = np.array(R); c = np.array([0, 0, R[2] * .62]); w = r.uniform(0, 6, 4)          # sunk: the lowest sprays stand in the earth
    p = r.normal(size=(n, 3)); p[:, 2] = np.abs(p[:, 2]) * 1.1 - .45; p = p / (np.linalg.norm(p, axis=1) if not box else (np.abs(p) ** 5).sum(1) ** .2)[:, None]; lump = 1 + (.07 if box else .22) * np.sin(p[:, :1] * 5 + w[0]) * np.sin(p[:, 1:2] * 6 + w[1]) + (.05 if box else .12) * np.sin(p[:, 2:] * 9 + w[2]); foot = c + p * R * lump * np.where(r.random(n) < (.12 if box else .28), r.uniform(.25, .6, n), r.uniform(.70, .95, n))[:, None]; N = T.unit(p + (0, 0, .35)); d = T.unit(p * .8 + r.normal(0, .55, (n, 3)) + (0, 0, .45)); f = T.unit(np.cross(d, r.normal(size=(n, 3)))); f *= np.sign((f * N).sum(1))[:, None] + 1e-9          # some sprays deep inside: no body shows
    L = r.uniform(l0, l1, n); k = (.55 + .6 * np.clip(foot[:, 2] / (2 * R[2]), 0, 1)) * r.uniform(.72, 1.28, n); C = T.rel(np.array(col) * k[:, None] * np.stack([r.uniform(.85, 1.35, n), np.ones(n), np.ones(n)], 1)); Q.cards(foot, d, f, L * 1.15, L * 1.0, r.integers(0, 4, n), C, N, r.random(n) < .5); box and Q.blob(c * (1, 1, .8), R * .72, T.rel(np.array(col) * .55)); return [Q.mesh(kind, 'leaf_olive')]
def main():
    import bpy, trees as T
    from mathutils import Matrix
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; top = bpy.data.collections.new('maat_green'); bpy.context.scene.collection.children.link(top); P = places(); count = {}
    def add(name, meshes):
        for i, me in enumerate(meshes): me.calc_loop_triangles(); count[name] = count.get(name, 0) + len(me.loop_triangles); o = bpy.data.objects.new(f'{name}_{i}', me); top.objects.link(o)
    for k, (f, shape, size, own, look) in KINDS.items():
        T.AVENUE.get(f, {}).update(look)
        for level in ('near', 'mid'): l = getattr(T, f)(shape=shape, level=level, seed=5, wear=.4, **own); [me.transform(Matrix.Scale(size, 4)) for me in l]; [me.materials.__setitem__(0, T.material('leaf_olive')) for me in l if 'leaf' in me.materials[0].name]; add(f'{k}_{level}', l)      # the olive's open sprigs: from 15 m the full nettle ones read as one big leaf each
    for k in SHRUBS: add(f'{k}_mid', shrub(T, k))
    print('GREEN', count, {k: len(v) for k, v in P.items()}, 'light in all', sum(count[k + '_mid'] * len(v) for k, v in P.items())); bpy.context.view_layer.update(); [o.select_set(True) for o in top.objects]
    new = HERE / 'green.new.glb'; bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', use_selection=True, export_yup=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_extras=True); g = dict(__file__=__file__); exec((HERE.parent / 'west/export.py').read_text().split('\ndef main():')[0], g); g['shrink'](new); mb = new.stat().st_size / 1e6; print('GLB green', round(mb, 2), 'MB'); assert mb < 6; os.replace(new, HERE / 'green.glb'); (HERE / 'green.json').write_text(json.dumps(P))
if __name__ == '__main__': main()
