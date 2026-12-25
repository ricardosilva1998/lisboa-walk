# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Signs on posts, a bollard, two bins (the wheelie's front to -Y) and three two-wheelers for the kerb helper (kerb.js) -> things.glb, nodes <name>, <name>_mid (two-wheelers only), <name>_far, origin on the ground, front to +Y (three: -Z).
uv run -q --with pillow python parts/kerb/tex.py; python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/kerb/things.py
Bollard, bins and two-wheelers are the finished ones of parts/props; their paint is pale here, the helper colours each copy."""
import sys, pathlib, math; D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D.parent / 'props')); sys.dont_write_bytecode = True
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import cafe, details, avenida_river as ar, street_props as sp
from details import Bag, T, finish, piece
cafe.SPEC['signs'] = dict(col='../../kerb/tex/signs', rough=.38); ZINC, ORDER = np.array((.36, .37, .375)), ('parking', 'no_parking', 'one_way', 'stop', 'give_way', 'crossing', 'no_entry')
ROUND = lambda n, r=.30, turn=0: [(r * math.cos(a), r + r * math.sin(a)) for a in np.arange(n) * math.tau / n + turn]
def outline(kind, level):      # (x to the viewer's right, height above the lower edge)
    if kind in ('no_parking', 'no_entry'): return ROUND(dict(near=28, far=10)[level])
    if kind == 'stop': return [(x / math.cos(math.pi / 8) * .98, .30 + (z - .30) / math.cos(math.pi / 8) * .98) for x, z in ROUND(8, turn=math.pi / 8)]
    if kind == 'give_way': return [(0, 0), (.36, .624), (-.36, .624)]
    return [(-.30, 0), (.30, 0), (.30, .60), (-.30, .60)]
@piece
def sign(kind='parking', low=2.2, wear=.35, seed=0, level='near'):
    """Lower edge 2.2 m above the pavement; plate on a grey steel post with two clamps, looks to +Y"""
    g = Bag(); P = outline(kind, level); i = ORDER.index(kind); size = .72 if kind == 'give_way' else .60; top = max(z for _, z in P); n = len(P); y = .046
    uv = [((i % 4 + min(.996, max(.004, .5 + x / size))) / 4, 1 - (i // 4 + min(.996, max(.004, (top - z) / size))) / 2) for x, z in P]; V = np.array([(-x, y, low + z) for x, z in P])      # the viewer stands at +Y: his right is -x
    g.add(V, [(0, 1, 0)] * n, uv, (1, 1, 1), [list(range(n))], 'signs'); g.add(V - (0, .008, 0), [(0, -1, 0)] * n, V[:, ::2], ZINC * 1.1, [list(range(n))[::-1]], 'plain')
    if level == 'near':
        mid = V.mean(0)
        for a in range(n):
            p, q = V[a], V[(a + 1) % n]; e = np.cross(q - p, (0, 1., 0)); e *= np.sign(e @ ((p + q) / 2 - mid)) / np.linalg.norm(e); g.add([p, q, q - (0, .008, 0), p - (0, .008, 0)], [e] * 4, [(0, 0)] * 4, ZINC * 1.3, [[0, 1, 2, 3] if np.cross(q - p, (0, -1., 0)) @ e > 0 else [3, 2, 1, 0]], 'plain')
        for z in (.16, .44): g.box((.13, .034, .035), T((0, .022, low + z)), 'plain', ZINC * .8, 0)
        g.lathe([(.055, 0), (.055, .006), (.034, .016)], (0, 0, 0), 'plain', ZINC * .7, 10); g.lathe([(.031, 0), (.033, .012), (0, .020)], (0, 0, low + top), 'plain', ZINC * .6, 10)
    g.tube([(0, 0, 0), (0, 0, low + top + (.004 if level == 'near' else 0))], .030, 10 if level == 'near' else 4, 'plain', ZINC, caps=False); return finish(g, f'sign_{kind}', level, wear, seed, settle=False)
PALE = (.80, .80, .80); COLOURED = dict(scooter=('maxi', dict(topbox=True)), vespa=('classic', {}), moto=('moto', dict(lean=9)))
MAKE = {**{f'sign_{k}': (lambda level, k=k: sign(k, level=level), ('near', 'far')) for k in ORDER}, 'bollard': (lambda level: ar.bollard('slim', level=level), ('near', 'far')), 'wheelie': (lambda level: sp.wheelie_bin(far=level == 'far'), ('near', 'far')), 'litter': (lambda level: ar.litter_bin(level=level), ('near', 'far')),
        **{n: (lambda level, k=k, o=o: details.scooter(k, colour=PALE, level=level, **o), ('near', 'mid', 'far')) for n, (k, o) in COLOURED.items()}}
def tris(me): me.calc_loop_triangles(); return len(me.loop_triangles)
for name, (f, levels) in MAKE.items():
    row = []
    for l in levels:
        me = f(l); o = bpy.data.objects.new(name + dict(near='', mid='_mid', far='_far')[l], me); bpy.context.scene.collection.objects.link(o); row.append(tris(me))
        if name.startswith('sign_'):      # every face looks the way its normal says
            for p in me.polygons: n = sum((np.array(me.corner_normals[i].vector) for i in p.loop_indices), np.zeros(3)); assert n @ np.array(p.normal) > 0, (name, l, p.index, me.materials[p.material_index].name)
    assert row == sorted(row, reverse=True), (name, row); print('PIECE', name, row, [m.name for m in me.materials], [round(v, 2) for v in o.dimensions])
(D / 'letters.json').write_text(details.json.dumps({**{c: [w, *u, *[1 - q for q in v[0]]] for c, (w, u, v) in details.GLYPH.items()}, 'blank': [(details.CELL['plain'][0] + details.CELL['plain'][2]) / 2, 1 - (details.CELL['plain'][1] + details.CELL['plain'][3]) / 2]}, ensure_ascii=False, separators=(',', ':')))      # width, u from and to, v below and above (glTF counts v downwards): the letters of the name plates
bpy.ops.export_scene.gltf(filepath=str(D / 'things.glb'), export_format='GLB', export_image_format='WEBP', export_vertex_color='ACTIVE', export_all_vertex_colors=False); print('GLB', (D / 'things.glb').stat().st_size)
