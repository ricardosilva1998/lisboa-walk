# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the row, for 40 m and more and for the first seconds of a visit. Run it again after every build.py (it reads part.blend):
python3 tools/slot.py blender -b --factory-startup -P parts/east/far.py
Plain volumes from the same tables and roof code under one picture taken straight on from our own full model: colour only, hollows darkened, no brand_ object in it. The background stands in it too, in plain colours.
Writes part_far.glb, part_far.blend and tex/far_c.webp. One material; objects far_row_N, far_row_S, far_church, far_cream, far_castle."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import bpy, bmesh, numpy as np
from mathutils import Matrix
import mats, mesh, tex
import east_unit as unit
from build import PARASOLS
from east_far import FAR
from east_paint import materials
from east_parts import *
LIMIT, MB, PX, K = 35_000, 4.0, 2048, 23.9            # triangles, file, picture, pixels per metre
Z = dict(wall=(DEEP, 21.2), roof=(15.5, 21.2))        # two pictures of every front: all of it, and the slopes without dormers
IRON, PANES, SHOPS = (.018, .021, .021), (.006, .008, .010), (.036, .033, .031)      # PANES: what a window mirrors of the sky, on average; SHOPS: what clear panes add to it since the walk gives them the sky mirror (measured against the full version, REVIEW3.md row 56)
ROW = dict(wall=dict(N=0, S=529, side=1058), roof=dict(N=1587, S=1725, side=1863)); WHITE = (30 / PX, 2025 / PX)      # their places in the sheet, from below; a white spot for plain colours
PLACE, _left = {}, dict(N=0, S=0, side=0)
for _f, _F in FRONTS.items(): _r = _f if _f in 'NS' else 'side'; PLACE[_f] = {k: (_left[_r], ROW[k][_r]) for k in Z}; _left[_r] += round(_F.len * K) + 4
assert max(_left.values()) <= PX + 4

def plain(m):
    """A material as its own colour times the shade of its hollows, plus half its glow."""
    n, l = m.node_tree.nodes, m.node_tree.links; I = n['Principled BSDF'].inputs; value = lambda key: I[key].links[0].from_socket if I[key].links else I[key].default_value
    def node(kind, *values, out=0, **k):
        a = n.new('ShaderNode' + kind); [setattr(a, q, v) for q, v in k.items()]
        for i, v in values: l.new(v, a.inputs[i]) if hasattr(v, 'is_output') else setattr(a.inputs[i], 'default_value', v)
        return a.outputs[out]
    [n.remove(o) for o in [o for o in n if o.type == 'OUTPUT_MATERIAL']]; ao = node('AmbientOcclusion', ('Distance', .8), out='AO', samples=6)
    if m.name == 'paper': ao = 1.      # taped right behind the pane, where the sun reaches it
    c = node('Mix', (0, 1.), (6, value('Base Color')), (7, node('MapRange', (0, ao), (3, .35))), out=2, data_type='RGBA', blend_type='MULTIPLY')
    if m.name == 'behind': c = node('Mix', (0, 1.), (6, c), (7, (*PANES, 1)), out=2, data_type='RGBA', blend_type='ADD')
    if m.name.startswith('shopglass'): c = node('Mix', (0, 1.), (6, c), (7, (*[p / .06 * (.35 if 'shade' in m.name else 1) for p in SHOPS], 1)), out=2, data_type='RGBA', blend_type='ADD')      # .06: alpha of the pane
    c = node('AddShader', (0, node('Emission', (0, c))), (1, node('Emission', (0, value('Emission Color')), (1, (.95 if m.name in ('stock', 'rooms') else .5) * I['Emission Strength'].default_value))))      # the rendered shop pictures hold light, not colour: .95 of it is the colour that gives the same brightness back in the sun
    l.new(node('MixShader', (0, value('Alpha')), (1, node('BsdfTransparent')), (2, c)), n.new('ShaderNodeOutputMaterial').inputs[0])

def picture():
    """Every front from 3 m away without perspective, laid into one sheet."""
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'part.blend')); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; s.cycles.samples = 24; s.cycles.use_denoising = False; s.cycles.transparent_max_bounces = 24; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    [plain(m) for m in bpy.data.materials if m.node_tree and 'Principled BSDF' in m.node_tree.nodes]
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .01; cam.data.clip_end = 12; full = np.zeros((PX, PX, 4), np.float32); file = HERE / 'cache/far.png'; file.parent.mkdir(exist_ok=True)
    apart = ('_railing_', '_lantern_', '_table_', '_chair_', '_parasol_'); bare = ('_dormer_', '_big_', '_small_', '_wall', '_shop', '_rail_')
    for k, (z0, z1) in Z.items():
        for ob in bpy.data.objects: ob.hide_render = ob.name.startswith(('brand_', 'far_')) or any(q in ob.name for q in apart + bare * (k == 'roof'))
        for f, F in FRONTS.items():
            px, pz = PLACE[f][k]; w, h = round(F.len * K), round((z1 - z0) * K); r.resolution_x, r.resolution_y = w, h; cam.data.ortho_scale = max(F.len, z1 - z0); p = F.world(3, F.len / 2, (z0 + z1) / 2)
            cam.matrix_world = Matrix(((F.u[0], 0, F.n[0], p[0]), (F.u[1], 0, F.n[1], p[1]), (0, 1, 0, p[2]), (0, 0, 0, 1))); r.filepath = str(file); bpy.ops.render.render(write_still=True)
            i = bpy.data.images.load(str(file)); a = np.zeros(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); full[pz:pz + h, px:px + w] = a.reshape(h, w, 4)
    file.unlink(); c, a = full[..., :3], (full[..., 3] > .5).astype(np.float32); c = c * a[..., None]
    for _ in range(24):      # colours grow over the empty edges, or the sky would bleed in when the picture gets small
        t = [(np.roll(c * a[..., None], d, x), np.roll(a, d, x)) for d in (1, -1) for x in (0, 1)]; w = sum(q for _, q in t); g = sum(q for q, _ in t) / np.maximum(w, 1)[..., None]; c = np.where(a[..., None] > 0, c, g); a = np.maximum(a, w > 0)
    c[a == 0] = (.6, .56, .5); c[2003:, :60] = 1; tex.TEX = HERE / 'tex'; tex.save(c, 'far_c', 84)

def cap(m, a, b, mat, tint):
    """A ridge or hip as a low tent, in place of its tiles."""
    a, b = np.array(a, float), np.array(b, float); s = np.cross(b - a, (0, 0, 1)); s *= .13 / np.linalg.norm(s); u, d = np.array((0, 0, .09)), np.array((0, 0, -.03)); m.add([a - s + d, a + u, a + s + d, b - s + d, b + u, b + s + d], [[0, 1, 4, 3], [1, 2, 5, 4]], mat)
unit.ridge = cap; unit.eave = lambda *a: None

def put(to, F, m, wear=None):
    """Adds m to the block. F: the front it is built in, None for world places. wear 'wall' or 'roof': the front's picture at the same place; None: the plain colours of m."""
    at = lambda p: WHITE
    if wear: (px, pz), (z0, z1) = PLACE[next(k for k, v in FRONTS.items() if v is F)][wear], Z[wear]; at = lambda p: ((px + min(max(p[1], .08), F.len - .08) * K) / PX, (pz + (min(max(p[2], z0 + .08), z1 - .08) - z0) * K) / PX); m.t = [(1, 1, 1)] * len(m.v)
    m.uv = {i: [at(m.v[a]) for a in f] for i, f in enumerate(m.f)}; m.m = ['far'] * len(m.f)
    if F: m.v = [tuple(F.world(*p)) for p in m.v]
    to.join(m)

def paint_plain(m, colour):
    """Brings the mean colours of the full model's materials into the tints."""
    of = {a: k for f, k in zip(m.f, m.m) for a in f}; m.t = [tuple(p * q for p, q in zip(t, colour(of[i]))) if i in of else t for i, t in enumerate(m.t)]; return m

def small_roof(m, q, y):
    """A dormer: box, eave, roof; the big one with its flared foot."""
    o, w, z0, ze, v = -q['back'], q['w'] / 2, q['z0'], q['eave'], q['over']; box(m, o - 2.2, o, y - w, y + w, z0, ze - .2, 'far'); box(m, -2.2, o + v * .7, y - w - v * .7, y + w + v * .7, ze - .2, ze, 'far')
    if q['top']:
        f = q['foot'] / 2; m.add([(.03, y + p, z) for p, z in ((-f, z0), (f, z0), (f - .06, z0 + .12), (w + .06, z0 + .42), (w, z0 + .72), (-w, z0 + .72), (-w - .06, z0 + .42), (.06 - f, z0 + .12))], [list(range(8))], 'far')
        m.add([(v, y - w - v, ze), (v, y + w + v, ze), (-2, y + w + v, ze + .1), (-2, y - w - v, ze + .1), (-.9, y, q['top']), (-3, y, q['top'])], [[0, 1, 4], [1, 2, 5, 4], [3, 0, 4, 5]], 'far')
    else: m.add([(o + .2, y - w - .1, ze + .03), (o + .2, y + w + .1, ze + .03), (-2.1, y + w + .1, 18.52), (-2.1, y - w - .1, 18.52)], [[0, 1, 2, 3]], 'far')

def bars(m, y):
    """Balcony rail; its balusters as flat strips."""
    w, d, h = BALCONY[0] / 2 - .07, BALCONY[1] - .07, SLAB[1]; k = dict(mat='far', tint=IRON); e = .014
    for z, t in ((h + .03, .02), (h + .955, .045)): box(m, 0, d + .04, y - w - .04, y + w + .04, z, z + t, **k)
    for q in np.linspace(-w, w, 14): m.add([(d, y + q - e, h), (d, y + q + e, h), (d, y + q + e, h + .96), (d, y + q - e, h + .96)], [[0, 1, 2, 3]], **k)
    for s in (-w, w):
        for o in (.12 * d, .56 * d): m.add([(o - e, y + s, h), (o + e, y + s, h), (o + e, y + s, h + .96), (o - e, y + s, h + .96)], [[0, 1, 2, 3]], **k)

def lamp(m, y):
    L = LAMP_OUT; hexa = lambda r, z: [(L + r * math.cos(w), y + r * math.sin(w), LAMP_Z + z) for w in np.arange(7) * math.tau / 6 + .2]; box(m, .07, L + .06, y - .02, y + .02, 8.0, 8.075, 'far', tint=IRON); box(m, .07, .14, y - .024, y + .024, 7.12, 8.26, 'far', tint=IRON)
    ring = lambda o, z, r: [(o + r * math.cos(w), z + r * math.sin(w)) for w in np.arange(7) * math.tau / 6]      # the whole bracket in its simplest form: lower edge, every scroll of the full lantern as a ring, the ship as a flat shape; half of it read as fragments (REVIEW2.md row 56)
    for pts in ([(1.95, 8.02), (1.25, 7.53), (.81, 7.51), (.52, 7.22), (.13, 7.20)], ring(.55, 7.85, .14), ring(.26, 7.90, .09), ring(.36, 7.52, .11), ring(1.47, 7.90, .09), ring(.80, 7.93, .06), ring(1.90, 7.93, .07), [(1.09, 7.79), (1.09, 7.98)]): tube(m, [(o, y, z) for o, z in pts], .026, 'far', 3, tint=IRON, up=(0, 1, 0))
    hull = [(1.28, 7.79), (1.27, 7.70), (1.19, 7.60), (.96, 7.60), (.90, 7.70), (.88, 7.77), (1.19, 7.79)]; [m.add([(o, y + s * .03, z) for o, z in hull], [list(range(len(hull)))[::s]], 'far', tint=IRON) for s in (-1, 1)]
    for r0, z0, r1, z1, t in ((.18, 0, .30, .62, (.17, .175, .165)), (.33, .62, .35, .69, IRON), (.35, .69, .10, .86, IRON), (.12, .86, .15, 1.0, IRON), (.02, -.20, .18, 0, IRON)): strip(m, hexa(r0, z0), hexa(r1, z1), 'far', tint=t)

def shopfront(F, name):
    """What stands out from the front (awnings, sign boxes, boards), taken from the full model and thinned."""
    with bpy.data.libraries.load(str(HERE / 'part.blend')) as (has, got): got.objects = [k for k in has.objects if k == name + '_shop' or k == 'ginjinha_standin' and name == 'NN1']
    b = bmesh.new(); [b.from_mesh(ob.data) for ob in got.objects]; at = lambda v: (*(np.array([F.n, F.u]) @ (np.array(v.co[:2]) - F.a)), v.co.z); out = {v: at(v)[0] for v in b.verts}
    bmesh.ops.delete(b, geom=[f for f in b.faces if max(out[v] for v in f.verts) < .10], context='FACES'); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.01); seen, small = set(), []
    for v in b.verts:
        if v in seen: continue
        isle, todo = [], [v]; seen.add(v)
        while todo: p = todo.pop(); isle.append(p); new = {e.other_vert(p) for e in p.link_edges} - seen; seen |= new; todo += new
        d = np.sort(np.ptp([p.co for p in isle], 0)); d[2] * d[1] < .2 and small.extend(isle)      # letters, rods and handles are in the picture
    bmesh.ops.delete(b, geom=small, context='VERTS'); bmesh.ops.dissolve_limit(b, angle_limit=.12, verts=b.verts, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free()
    if len(me.polygons) > 260: ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob); ob.modifiers.new('d', 'DECIMATE').ratio = 260 / len(me.polygons); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob)
    return mesh.Mesh().add([at(v) for v in me.vertices], [list(p.vertices) for p in me.polygons], 'far')

def block(name, colour):
    out = mesh.Mesh()
    for f, F in FRONTS.items():
        if F.block != name: continue
        m = mesh.Mesh(); m.add([(0, 0, DEEP), (0, F.len, DEEP), (0, F.len, FRIEZE + .1), (0, 0, FRIEZE + .1)], [[0, 1, 2, 3]], 'far'); top = CORNICE[name]
        c = mesh.Mesh(); run(c, [(o, top + z) for o, z in CORNICE_SHAPE], 0, F.len, 'far', step=999); c.v = [(o, y - o if y < 1 else y + o, z) for o, y, z in c.v]; m.join(c); m.add([(OUT, -OUT, top), (OUT, F.len + OUT, top), (-.6, F.len + OUT, top), (-.6, -OUT, top)], [[0, 1, 2, 3]], 'far')      # mitred round the block's corners
        for n, u in UNITS.items():
            if u['front'] != f: continue
            iron = mesh.Mesh()
            for y, k, d in zip(u['bays'], u['balcony'], u['dormers']):
                if k == 'o': box(m, 0, .26, y - 1.04, y + 1.04, HOOD[0] + .11, HOOD[1] + .04, 'far')
                if k != '-': box(m, 0, BALCONY[1], y - BALCONY[0] / 2, y + BALCONY[0] / 2, SLAB[0] + .07, SLAB[1], 'far'); bars(iron, y)
                if d != '-': small_roof(m, BIG if d == 'b' else SMALL, y)
            for k, dy, z, _ in u.get('ac', ()): box(m, 0, .40, u['bays'][k] + dy - .40, u['bays'][k] + dy + .40, z, z + .58, 'far')
            if n in LANTERNS: lamp(iron, u['span'][1] - (STRIP / 2 - .05) * u['last'])
            for o, y in PARASOLS if n == 'N07' else (): y = F.d(y=y); strip(iron, [(o + 1.75 * math.cos(w), y + 1.75 * math.sin(w), 2.15) for w in np.arange(9) * math.tau / 8], [(o, y, 2.75)] * 9, 'far', tint=(.075, .065, .075)); tube(iron, [(o, y, G), (o, y, 2.7)], .03, 'far', 3, tint=IRON)
            put(out, F, shopfront(F, n), 'wall'); put(out, F, iron); r, every = unit.roof({**u, 'on_roof': []}), unit.roof(u); a, b = len(r.v), len(r.f); put(out, F, r, 'roof')
            if u['on_roof']: q = mesh.Mesh(); q.v, q.t, q.f, q.m, q.s = every.v[a:], every.t[a:], [[i - a for i in p] for p in every.f[b:]], every.m[b:], every.s[b:]; put(out, F, paint_plain(q, colour))      # chimneys, aerials, boxes
        put(out, F, m, 'wall')
    border = BACKS[0 if name == 'N' else 3]                  # towards Praça da Figueira: its front stands in this plane, ours would flicker through it. The fronts of the side streets run on to it (its light houses have no walls there); a plain wall at the border closes the row while the square is not loaded
    for F, m in [(F, unit.back(F)) for F in BACKS if F.block == name and F is not border] + [(None, unit.lid(name))]: put(out, F, paint_plain(m, colour))      # the roofs' ends come with the lid
    at = lambda k: float(FRONTS[k].a[1] + FRONTS[k].u[1] * FRONTS[k].d(x=60)); y = [at('N_side'), 16.2] if name == 'N' else [at('S_south'), at('S_side')]; q = mesh.Mesh()
    unit.face(q, [(59.99, y[0], DEEP), (59.99, y[1], DEEP), (59.99, y[1], CORNICE[name]), (59.99, y[0], CORNICE[name])], (1, 0, 0), 'render'); put(out, None, paint_plain(q, colour))
    return out

if __name__ == '__main__':
    if '--shape' not in sys.argv: picture()
    bpy.ops.wm.read_factory_settings(use_empty=True); tex.TEX = HERE / 'tex'; M = materials(); known = {}
    def colour(k):
        """Mean colour of a material of the full model."""
        if k not in known:
            n = M[k].node_tree.nodes; c = n['Principled BSDF'].inputs['Base Color']; im = next((q.image for q in n if q.type == 'TEX_IMAGE' and q.image.colorspace_settings.name == 'sRGB'), None)
            if im: p = np.empty(len(im.pixels), 'f4'); im.pixels.foreach_get(p); p = p.reshape(-1, 4)[::97, :3]; known[k] = np.where(p <= .04045, p / 12.92, ((p + .055) / 1.055) ** 2.4).mean(0).tolist()
            else: known[k] = (1, 1, 1) if c.links else c.default_value[:3]      # linked without a picture: the tint alone
        return known[k]
    parts = {f'far_row_{k}': block(k, colour) for k in 'NS'}
    for name, f in FAR.items(): m, parts[name] = mesh.Mesh(), mesh.Mesh(); f(m); put(parts[name], None, paint_plain(m, colour))
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('east_far'); bpy.context.scene.collection.children.link(coll); look = {'far': mats._material('east_far', rough=.85, img='far', tint=True, tex=HERE / 'tex')}; total = 0
    for name, m in parts.items(): ob = mesh.build(m, name, coll, look, lambda k: lambda c, n: np.zeros((len(c), 2)), lightmap=False); ob.data.calc_loop_triangles(); n = len(ob.data.loop_triangles); total += n; print(name, n)
    assert total <= LIMIT, total; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part_far.blend'), relative_remap=True, compress=True)
    new = HERE / 'cache/far.new.glb'; bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL'); mb = new.stat().st_size / 1e6; print('FAR', total, 'triangles', round(mb, 2), 'MB'); assert mb <= MB and b'brand_' not in new.read_bytes(); new.replace(HERE / 'part_far.glb')
