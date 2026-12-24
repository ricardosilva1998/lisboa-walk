# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Street things at the positions of data/places.json (places.py): lamps, light columns, tram poles with their wires, bollards, stone half balls, red seats, parasols with tables.
Trees go into their own file, see trees(): python3 tools/slot.py blender -b --factory-startup -P parts/cais_do_sodre/things.py -- --trees  -> trees_far.glb, trees_near.glb: one tree of each kind in three levels, near.js places them.
Photos: c244 ornate lamps, half balls; c15 red seats; c224, c322 modern lamps, bollards; c336 tram poles; p732, p763 light columns; p741 white parasols."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import base
from base import *
from mathutils import Matrix
S = json.loads((HERE / 'data/places.json').read_text()); ALLP = lambda k: [tuple(q) for q in S.get(k, [])]; GREEN = (.012, .045, .030)
def column(m): lathe(m, [(.16, -.1), (.16, .03), (.115, .04), (.115, 6.1), (.108, 6.12), (.108, 6.2), (.115, 6.22), (.115, 6.75), (.0, 6.77)], (0, 0, 0), 'metal', L(20, 6)); [box(m, .105, .121, -.025, .025, h, h + .55, 'white') for h in (() if FAR else (5.0, 5.2))]
def tram_pole(m):
    """Green steel pole 7.4 m with a bracket to its left (-y ... towards the track); arm 4 m."""
    lathe(m, [(.17, -.1), (.17, .5), (.13, .56), (.11, 3.6), (.085, 7.3), (.10, 7.32), (.10, 7.4), (.02, 7.5)], (0, 0, 0), 'paint', L(14, 5), tint=GREEN)
    if not FAR: tube(m, [(0, 0, 6.15), (0, -4.0, 6.35)], .028, 'paint', 7, True, tint=GREEN); tube(m, [(0, 0, 7.15), (0, -2.6, 6.30)], .012, 'paint', 5, tint=GREEN); box(m, .1, .16, -.13, .13, 1.3, 1.65, 'paint', .01, tint=GREEN)
def lamp_modern(m):
    """Grey street lamp, 9 m, flat head on a short arm on both sides (photo c224)."""
    lathe(m, [(.16, -.1), (.16, .04), (.095, .06), (.09, 1.2), (.05, 9.0), (0, 9.02)], (0, 0, 0), 'metal', L(14, 5)); [tube(m, [(0, 0, 8.9), (0, s * 1.15, 9.12)], .028, 'metal', L(7, 3)) for s in (-1, 1)]
    for s in (-1, 1): y0, y1 = sorted((s * .95, s * 1.65)); box(m, -.15, .15, y0, y1, 9.09, 9.16, 'metal', .02, True); box(m, -.11, .11, y0 + .08, y1 - .08, 9.075, 9.09, 'white', back=True)
def bollard(m): lathe(m, [(.055, -.1), (.055, .80), (.062, .82), (.062, .90), (.045, .93), (0, .935)], (0, 0, 0), 'dark', L(12, 4))
def dome(m): lathe(m, [(.25, -.06), (.24, .04), (.14, .33), (.09, .375), (0, .385)], (0, 0, 0), 'stone', L(14, 6), tint=(.13, .13, .125))      # dark grey cones round the Duke (photos c244, c478)
def _spine(u): return np.c_[-3.0 + 6.0 * u, .75 * np.sin(math.tau * u)]      # the bench's middle line, one long S
def red_seat(m):
    """Long winding bench of thick red steel tubes (photo c15): about 7 m, a wide seat on both sides of a high back, the tubes one above the other round its whole outline."""
    n = L(34, 8); u = np.linspace(0, 1, n); p = _spine(u); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; s = np.c_[-t[:, 1], t[:, 0]]; cap = np.linspace(0, math.pi, L(9, 3))[1:-1]; red = (.52, .012, .014)
    def ring(k, z):
        end = lambda i, sg: p[i] + k * (np.cos(cap)[:, None] * s[i] * sg + np.sin(cap)[:, None] * t[i] * sg)
        q = np.concatenate([p + s * k, end(-1, 1), (p - s * k)[::-1], end(0, -1)]); q = np.r_[q, q[:1]]; w = np.clip(np.interp(q[:, 0], (-3.6, 3.6), (0, 1)), 0, 1); return np.c_[q, z + (.16 * np.sin(math.tau * w) if z > .5 else 0) + np.zeros(len(q))]
    prof = [(.62, .06), (.64, .13), (.65, .20), (.65, .27), (.65, .34), (.63, .41), (.52, .44), (.40, .44), (.28, .445), (.20, .50), (.18, .58), (.17, .66), (.16, .74), (.16, .82), (.17, .90)]
    for k, z in prof[::1 if not FAR else 5]: tube(m, ring(k, z), .024 if not FAR else .06, 'gloss', L(6, 3), tint=red)
    rings = [ring(.62, 0.)] + [ring(k, z) for k, z in prof]
    for i in range(0, len(rings[0]) - 1, 6 if not FAR else 99): tube(m, [r[i] - [0, 0, .025] for r in rings], .012, 'gloss', 4, tint=red)
def wires(m):
    """Contact wires 5.6 m over the middle of every track, hung from cross wires between the poles."""
    if FAR: return
    G = np.load(HERE / 'cache/ground.npz'); l = np.split(G['rails'], G['cuts'][:-1])
    for a, b in zip(l[::2], l[1::2]):
        k = min(len(a), len(b)); c = (a[:k] + b[:k]) / 2; c = c[np.unique(np.r_[np.arange(0, k, 4), k - 1])]
        if len(c) > 1: tube(m, c + [0, 0, 5.6], .007, 'dark', 3)
WALLS, POSTS = [], []
DECK = (-430., -805., 16.5, 4.8)      # middle and half axes of the oval timber deck under the river parasols (photo p741)
def _ground(pts):
    import tiles
    T = np.load(HERE / 'cache/ground.npz')['T0'].astype(float); h = tiles.heights(T, pts); return np.where(np.isfinite(h), h, -6.65)
def _oval(a, k=1.): x, y, rx, ry = DECK; return np.c_[x + k * rx * np.cos(a), y + k * ry * np.sin(a)]
def terrace(m):
    a = np.linspace(0, math.tau, 41); rings = [np.c_[p, _ground(p) + .03] for p in (_oval(a, k) for k in (.02, .35, .68, 1.))]
    for i, e in zip(rings, rings[1:]):
        v = np.r_[i, e]; n = len(a); m.add(v.tolist(), [[j, n + j, n + j + 1, j + 1] for j in range(n - 1)], 'planks', tint=(1.25, 1.1, .95), uv=(v[:, :2] / 1.2).tolist())
    for first, last in ((195, 250), (285, 345), (25, 70)):                   # curved white benches with wide gaps between
        a = np.radians(np.linspace(first, last, 9)); inner, outer = _oval(a, .93), _oval(a, 1.03); z = _ground(outer)
        P = [np.c_[inner, z], np.c_[inner, z + .46], np.c_[outer, z + .46], np.c_[outer, z]]
        for lo, hi in zip(P, P[1:]): strip(m, hi.tolist(), lo.tolist(), 'stone', tint=(1.05, 1.03, .98))
        for j in (0, -1): m.add([q[j].tolist() for q in (P if j else P[::-1])], [[0, 1, 2, 3]], 'stone', tint=(1.05, 1.03, .98))
        mid = _oval(a, .98)
        for p, q, h, g in zip(mid, mid[1:], z, z[1:]): WALLS.extend((( *p, *q, min(h, g) - .1, max(h, g) + .5), (*q, *p, min(h, g) - .1, max(h, g) + .5)))
def deckchair(m):
    """Wooden deckchair with a black sling, facing the river (-y)."""
    wood = (.55, .36, .18)
    for x in (-.29, .29): [tube(m, [(x, *p), (x, *q)], .022, 'paint', 4, tint=wood) for p, q in (((-.55, .02), (.45, .92)), ((-.35, .42), (.45, .02)), ((-.55, .36), (.15, .36)))]
    v = [(x, y, z) for y, z in ((-.5, .38), (-.05, .24), (.42, .88)) for x in (-.27, .27)]
    for f in ([0, 1, 3, 2], [2, 3, 5, 4]): m.add(v, [f, f[::-1]], 'paint', tint=(.02, .02, .022))
def chairs(b):
    xy = [(x, -819.9) for x in np.arange(-443, -418, 1.9)]; at = [(x, y, z, 0.) for (x, y), z in zip(xy, _ground(xy))]; b.copies('deckchair', deckchair, at, weather=False); POSTS.extend((x, y, .35, z, z + .9) for x, y, z, _ in at)
def stakes(m):
    """Three wooden stakes and their ties round every young tree (photos c224, c490)."""
    for x, y, z, w, k in ALLP('young'):
        q = [(x + .35 * math.cos(math.radians(w) + i * math.tau / 3), y + .35 * math.sin(math.radians(w) + i * math.tau / 3), z) for i in range(3)]
        for a, e in zip(q, q[1:] + q[:1]): tube(m, [(a[0], a[1], z - .05), (a[0], a[1], z + 1.5)], .03, 'paint', 5, tint=(.20, .13, .07)); tube(m, [(a[0], a[1], z + 1.35), (e[0], e[1], z + 1.35)], .012, 'paint', 3, tint=(.20, .13, .07))
def shared(b, name, of, places, part='trees_lamps', ratio=1.):
    """Copies of a finished thing out of another part's file; ratio: share of its triangles that stays."""
    with bpy.data.libraries.load(str(HERE.parent / part / 'part.blend')) as (src, dst): dst.meshes = [n for n in src.meshes if n == of]
    me = dst.meshes[0]
    if ratio < 1:
        o = bpy.data.objects.new('lighter', me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('d', 'DECIMATE').ratio = ratio; bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = of; me.validate(); bpy.data.objects.remove(o)
    me.calc_loop_triangles(); b.tris[name] = [len(me.loop_triangles), len(places)]
    for i, (x, y, z, w, k) in enumerate(places): ob = bpy.data.objects.new(f'cds_{name}_{i}', me); b.top.objects.link(ob); ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(w), 4, 'Z') @ Matrix.Scale(k, 4)
def pieces(b):
    if FAR: return                                                 # posts, lamps and seats are too thin to be seen from 150 m
    for n, f in dict(column=column, tram_pole=tram_pole, lamp_modern=lamp_modern, bollard=bollard, dome=dome, red_seat=red_seat).items(): p = ALLP(n); p and b.copies(n, f, p, weather=n == 'dome')
    b.piece('tram_wires', wires, cell=0, weather=False, lightmap=False)
    b.piece('young_stakes', stakes, cell=0, weather=False, lightmap=False)
    WALLS.clear(); POSTS.clear()
    if ALLP('parasol'): b.piece('river_deck', terrace, cell=0, lightmap=False); chairs(b)      # deck and deckchairs go with the river parasols (parts/ribeira_das_naus)
    for x, y, z, w, k in ALLP('red_seat'):      # one bumps into the bench all along it
        c, sn = math.cos(math.radians(w)), math.sin(math.radians(w)); POSTS.extend((x + a * c - q * sn, y + a * sn + q * c, .7, z - .3, z + .9) for a, q in _spine(np.linspace(0, 1, 9)))
    shared(b, 'lamp_ornate', next(iter(_mesh('lamp_ornate'))), ALLP('lamp_ornate'), ratio=.6)      # 16 lamps of 13,180 triangles were a fifth of the whole budget
    sys.path.insert(0, str(HERE.parent / 'props')); import cafe
    para = cafe.umbrella(size=4.0, cloth=(.80, .79, .75), frame=(.55, .55, .55)); chair = cafe.metal_chair(colour=(.75, .75, .73), tub=True); tab = cafe.table(cloth=None, bare=(.72, .72, .70), round_=True, foot='pedestal', on=()); n = 0
    def put(me, x, y, z, w): nonlocal n; ob = bpy.data.objects.new(f'cds_{me.name}_r{n}', me); b.top.objects.link(ob); ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(w), 4, 'Z'); n += 1
    for x, y, z, w, k in ALLP('parasol'):
        put(para, x, y, z, w)
        for q in (-1, 1): put(tab, x + q * 1.35, y + .2, z, 0); [put(chair, x + q * 1.35 + math.cos(t) * .66, y + .2 + math.sin(t) * .66, z, math.degrees(t) - 90) for t in (.5, 2.6, 4.7)]
def _mesh(start):
    with bpy.data.libraries.load(str(HERE.parent / 'trees_lamps/part.blend')) as (src, dst): return sorted(n for n in src.meshes if n.startswith(start))
THIN = dict(dens=10., most=700, card=.48, inside=0., gaps=.32, radial=.38, lobe=.24, fat=.55)      # an open crown with sky through it; laid over the nettle tree's row for the young trees
KINDS = dict(poplar=('nettle', dict(height=8.5, spread=2.6, trunk=.065, clear=2.3, leaf=(.180, .230, .070), bark=(.24, .23, .20)), 1.), young=('nettle', dict(height=6.2, spread=2.8, trunk=.055, clear=2.4, leaf=(.185, .235, .072), bark=(.20, .18, .15)), 1.), nettle=('nettle', dict(height=9., spread=7., trunk=.14, clear=2.6), 1.), jacaranda=('nettle', dict(height=9.5, spread=9.5, trunk=.18, clear=2.7, leaf=(.130, .175, .045), bark=(.085, .075, .066)), 1.),
    tipuana=('nettle', dict(height=11.5, spread=14., trunk=.34, clear=2.6, leaf=(.105, .165, .034), bark=(.060, .053, .047)), 1.), olive=('olive', {}, 1.), pine=('pine', {}, 1.), plane=('plane', dict(shape=2), 1.), washingtonia=('washingtonia', dict(shape=2), 1.))
def trees():
    """One tree of every kind in three levels: nodes <kind>_<near|mid|far>_<n>."""
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sys.path.insert(0, str(HERE.parent / 'props')); import trees as Tr; n = {}
    full = dict(Tr.AVENUE['nettle'])
    for kind, (f, a, k) in KINDS.items():
        if kind not in S: continue
        Tr.AVENUE['nettle'] = {**full, **(THIN if kind in ('poplar', 'young') else {})}
        for level in ('near', 'mid', 'far'):
            for i, me in enumerate(getattr(Tr, f)(level=level, **a)): ob = bpy.data.objects.new(f'{kind}_{level}_{i}', me); bpy.context.scene.collection.objects.link(ob); me.calc_loop_triangles(); n[ob.name] = len(me.loop_triangles)
    print('TREES', n); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'trees.blend'), compress=True)
    for part in ('far', 'near'):                                     # trees_far.glb comes with the light version, trees_near.glb (near and middle shapes) with the real thing
        [o.select_set(('_far_' in o.name) == (part == 'far')) for o in bpy.data.objects]; f = HERE / f'trees_{part}.glb'
        bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_image_format='WEBP', export_image_quality=82, export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_attributes=False); print('GLB', f.name, round(f.stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__' and '--trees' in sys.argv: trees()
