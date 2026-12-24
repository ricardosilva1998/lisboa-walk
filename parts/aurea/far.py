# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version for everything beyond about 150 m. python3 tools/slot.py blender -b --factory-startup -P parts/aurea/far.py   (after build.py: reads part.blend, writes far.glb and tex/far_c.webp)
Each front is photographed straight on in even light from the full model, without any name; plain walls, attics and roofs wear these pictures."""
import json, re, sys, pathlib
sys.dont_write_bytecode = True; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import *; import east
OUT, PIC, TMP = HERE / 'far.glb', HERE / 'tex/far_c.webp', HERE / 'cache/far.png'; PX, PY, Z = 2048, 1280, (-1.3, 21.9)
W, E = [{k: h for k, h in json.loads((HERE / f'data/{n}.json').read_text()).items() if k != 'about'} for n in ('west', 'east')]
YW, YE = (-172.5, -123.6), (123.6, 172.95); DW, DE = W['H4']['depth'], E['E3']['depth']; SW, SE = -172.5, 172.95
# view: frame of the row, turned by, foot of its middle axis (o, s), range along the front, place in the picture (px, from below), pixels per metre
VIEW = dict(W=('W', 0, (0, 0), YW, (0, 0), 27), E=('E', 0, (0, 0), YE, (0, 640), 27), WS=('W', -90, (0, SW), (-DW, 0), (1400, 0), 27), ES=('E', 90, (0, SE), (0, DE), (1400, 640), 27))
RAIL = re.compile(r'rail_\d|galleryrail_')          # the east row's railings stand as strips of their own (far_rail), so they stay out of the picture
def frame(k): f, a, (o, s), *_ = VIEW[k]; return FRAME[f] @ T((o, s, 0)) @ R(math.radians(a))
def picture():
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'part.blend')); sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .01; cam.data.clip_end = 30; full = np.zeros((PY, PX, 4), np.float32)
    for k, (f, _, _, (a, b), (px, py), q) in VIEW.items():
        for ob in bpy.data.objects: ob.hide_render = ob.name.startswith(('brand_', 'G_', 'S_', 'detail_props_scooter', 'detail_props_wheelie')) or bool(RAIL.match(ob.name)) or ob.type == 'MESH' and ((ob.matrix_world.translation if ob.data.users > 1 else ob.matrix_world @ ob.data.vertices[0].co).x > -36) != (f == 'E')          # only this row
        n, h = round((b - a) * q), round((Z[1] - Z[0]) * q); assert px + n <= PX and py + h <= PY; r.resolution_x, r.resolution_y = n, h; r.resolution_percentage = 100; cam.data.ortho_scale = max(b - a, Z[1] - Z[0]); cam.matrix_world = frame(k) @ T((6, (a + b) / 2, sum(Z) / 2)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
        r.filepath = str(TMP); bpy.ops.render.render(write_still=True); im = bpy.data.images.load(str(TMP)); v = np.empty(n * h * 4, np.float32); im.pixels.foreach_get(v); bpy.data.images.remove(im); v = v.reshape(h, n, 4); v[..., :3] = np.where(v[..., 3:] > .5, v[..., :3], (.45, .45, .43)); v[..., 3] = 1; full[py:py + h, px:px + n] = v
    im = bpy.data.images.new('far', PX, PY); im.pixels.foreach_set(full.ravel()); im.filepath_raw = str(PIC); im.file_format = 'WEBP'; sc.render.image_settings.file_format = 'WEBP'; sc.render.image_settings.quality = 78; im.save_render(str(PIC), scene=sc); TMP.unlink()
def build():
    U = {k: Mesh() for k in VIEW}
    def face(k, P, shift=0):          # corners (o, s, z) of the view's own frame; shift: the row is lifted there
        _, _, _, (a, b), (px, py), q = VIEW[k]; U[k].add([(o, s, z + shift) for o, s, z in P], [list(range(len(P)))], 'far', uv=[((px + (min(b, max(a, s)) - a) * q) / PX, (py + (z + shift - Z[0]) * q) / PY) for _, s, z in P])
    def plain(k, P, mat, up): U[k].add([(o, s, z + up) for o, s, z in P], [list(range(len(P)))], mat)
    up = lambda k, s0, s1, o, z0, z1, d: face(k, [(o, s0, z0), (o, s1, z0), (o, s1, z1), (o, s0, z1)], d); flat = lambda k, s0, s1, o0, o1, z0, z1, mat, d: plain(k, [(o0, s0, z0), (o0, s1, z0), (o1, s1, z1), (o1, s0, z1)], mat, d)
    def flank(k, P, d, right): plain(k, P if right else P[::-1], 'side', d)
    for k, h in W.items():
        s0, s1 = sorted(h['y']); d = pave(sum(h['y']) / 2); c = h['cornice']; corner = 'side' in h; b = -h.get('depth', 14.); up('W', s0, s1, 0, BASE - d, c, d); a, eave = (-1., h['attic'][1]) if 'attic' in h else (0., c); e0 = s0 + corner
        if a: flat('W', s0, s1, .4, a, c, c, 'ledge', d); up('W', e0, s1, a, c, eave, d)
        tile = (h['attic'][2] if a else h['roof']) == 'tile'; r = eave + 2.4 * tile; flat('W', e0, s1, a, -6.5, eave, r, 'tile' if tile else 'ledge', d); flat('W', e0, s1, -6.5, b, r, eave, 'tile' if tile else 'ledge', d); flat('W', s0, s1, b, b, eave, BASE - d, 'side', d); P = [(0, BASE - d), (0, c), (a, c), (a, eave), (-6.5, r), (b, eave), (b, BASE - d)]
        flank('W', [(o, s1, z) for o, z in P], d, True); corner or flank('W', [(o, s0, z) for o, z in P], d, False)
        if corner: up('WS', -DW, 0, 0, BASE - d, c, d); flat('WS', -DW, 0, .4, -1., c, c, 'ledge', d); up('WS', -DW, -1., -1., c, eave, d)
    for k, h in E.items():
        s0, s1 = (-y for y in h['y']); d = pave(sum(h['y']) / 2); c = h['top']; R_ = h.get('roof', [[-.2, c + .8], [-5.6, c + 3], [-DE, c + 3]]); (e, ze), (r, zr), (b, zb) = R_; e1 = min(e, 0); up('E', s0, s1, 0, BASE - d, max(c, ze), d); last = k == 'E3'
        P = [(e1, s0, ze), (e1, s1, ze), (r, s1 - (r != 0) * last * 5.4, zr), (r, s0, zr)]; plain('E', P, 'tile', d); flat('E', s0, s1 - last * 5.4, r, b, zr, zb, 'tile', d); flat('E', s0, s1, b, b, zb, BASE - d, 'side', d); Q = [(0, BASE - d), (0, c), (e1, ze), (r, zr), (b, zb), (b, BASE - d)]
        flank('E', [(o, s0, z) for o, z in Q], d, False); flat('E', s0, s1, .66, 0, h['gallery'], h['gallery'], 'ledge', d)
        if last: up('ES', 0, DE, 0, BASE - d, max(c, ze), d); plain('E', [(e1, s1, ze), (b, s1, ze), (b, s1 - 5.4, zr), (r, s1 - 5.4, zr)], 'tile', d); flat('ES', 0, DE, .66, 0, h['gallery'], h['gallery'], 'ledge', d)
        else: flank('E', [(o, s1, z) for o, z in Q], d, True)
    return U
def main():
    ours(OUT, PIC, TMP); picture(); U = build(); [U['E'].join(u.m['far_rail'], (0, 0, lift)) for u, _, lift in east.build().values()]; print('FAR', sum(kit.tris(m) for m in U.values()), 'triangles'); bpy.ops.wm.read_factory_settings(use_empty=True); m = kit.mats._material
    M = dict(far_rail=m('far_rail', (.03, .035, .03), .7), far=m('far', img='far', tex=HERE / 'tex', rough=.9), tile=m('far_tile', img='eroof', tex=HERE / 'tex', rough=.95), ledge=m('far_ledge', (.42, .40, .36), .9), side=m('far_side', (.52, .47, .36), .9))
    kit.mats.SIZE['tile'] = 2.64
    for k, q in U.items(): ob = kit._build(q, 'far_' + k, bpy.context.scene.collection, M, kit.mats.autouv({}), lightmap=True); ob.data.transform(frame(k))
    M['far_rail'].use_backface_culling = False; bpy.ops.export_scene.gltf(filepath=str(OUT), export_format='GLB'); s = OUT.stat().st_size / 1e6; print('FAR', round(s, 2), 'MB'); assert s < 3
if __name__ == '__main__': main()
