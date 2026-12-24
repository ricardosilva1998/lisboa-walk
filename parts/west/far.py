# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the west row, for 60 m and more. After every whole-row build: python3 tools/slot.py blender -b --factory-startup -P parts/west/far.py
Reads part.blend, writes part_far.glb and tex/far_c.webp. Same idea as parts/south/far.py: the full model is photographed straight on from every side into one picture
(colour darkened in the hollows, without any brand_ object), which lies on a closed box per house up to the cornice (thinning a wall full of windows tears it) and, above that, on our own cornices, dormers and roofs, thinned out by Blender."""
import math, pathlib, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; from west_houses import HOUSES
PX, LIMIT, MB = 2048, 25_000, 3.0
# view: place in the picture (from the left, from below), pixels per metre, angle its walls look to (0 east, 90 north, None up), camera plane (distance along that angle), range along the wall, range in height (for None: x), how deep it sees
VIEWS = dict(
    south=((0, 0), 23, 0, -43, (-89.4, -1), (-.95, 24.45), 27), north=((0, 586), 23, 0, -43, (-1, 87.4), (-.95, 24.45), 27), roofs=((0, 1172), 10, None, 40, (-109.5, 87.5), (-70, -45), 45),
    A=((0, 1424), 16, 90, -2, (46, 69.6), (-.95, 24.45), 8), B=((378, 1424), 16, 270, -2, (-69.6, -46), (-.95, 24.45), 8), G2n=((756, 1424), 16, 90, 89.5, (46, 69.6), (-.95, 24.45), 9), Ts=((1134, 1424), 16, 270, 90.5, (-69.6, -46), (-.95, 24.45), 8),
    Yn=((1512, 1424), 16, 90, -98.5, (60.5, 79.1), (-.95, 24.45), 9), Ye=((1812, 1424), 7.9, 340, -21.1, (-124.0, -115.3), (-.95, 24.45), 9), P=((1884, 1424), 7.9, 0, -57, (-32.6, -15.6), (1, 26.4), 13), Ze=((1810, 1627), 7.9, 0, -76, (-104.2, -88.2), (-.95, 24.45), 9), Zn=((1940, 1627), 7.9, 90, -87, (76.8, 90.2), (-.95, 24.45), 9),
    Ce=((0, 1832), 5.3, 0, -75, (-24.2, 22.3), (-1, 39.3), 100), Cl=((248, 1832), 5.3, 90, -3, (75, 172), (-1, 39.3), 25), Cr=((764, 1832), 5.3, 270, -3, (-172, -75), (-1, 39.3), 25), Ct=((1280, 1832), 2.2, None, 45, (-24.2, 22.3), (-172, -75.5), 50))
# object of the light version: (object names it is made of start with, triangles, views); the first view that covers a face's place colours whatever no view sees squarely
row = lambda *v: ('south', 'north', 'roofs', *v)
PARTS = dict(T=(('T_', 'Tside_'), 2600, row('Ts')), P=(('P_wall', 'P_shop', 'P_glass'), 1700, row()), A=(('A_', 'Aside'), 2400, row('A')), B=(('B_', 'Bside'), 2500, row('B')), C=(('C_',), 1900, row()), D=(('D_',), 1400, row()), E=(('E_',), 2000, row()), F=(('F_',), 900, row()), G1=(('G1_',), 1400, row()), G2=(('G2_', 'G2side_'), 2600, row('G2n')),
    Y=(('Y_wall', 'Y_shop', 'Y_glass', 'Yside_'), 1700, ('Yn', 'Ye', 'roofs')), between=(('Y_between',), 700, ('Ze', 'Zn', 'roofs')), graffiti=(('P_graffiti',), 300, ('P', 'roofs')), carmo=(('carmo_street',), 2100, ('Ce', 'Cl', 'Cr', 'Ct')))
OBJECTS = dict(row=('T', 'P', 'A', 'B', 'C', 'D', 'E', 'F', 'G1', 'G2', 'Y'), Y_between=('between',), P_graffiti=('graffiti',), carmo_street=('carmo',))      # west_far_<name>; the last three can be hidden like their near ones
CUT = 15.2                                               # real shapes above, boxes below; houses C and Y have one floor more
def outline(k):
    """Corners of a house's box, counter-clockwise from above, and the height where its real shapes begin."""
    if k == 'Y': return [(-61.1, -100.9), (-77.5, -100.9), (-79.9, -108.7), (-63.7, -108.7)], 18.6
    if k not in HOUSES: return None, None
    (a, b), x = HOUSES[k]['y'], -57.7 if k == 'P' else -69.3; return [(-46.7, a), (-46.7, b), (x, b), (x, a)], 18.6 if k == 'C' else CUT
def box(k):
    q, z = outline(k); z += .1; return np.array([t for (a, b), (c, d) in zip(q, q[1:] + q[:1]) for t in ([(a, b, -.9), (c, d, -.9), (c, d, z)], [(a, b, -.9), (c, d, z), (a, b, z)])])
def frame(k):
    """Picture right, picture up and towards the camera, in the world."""
    a = VIEWS[k][2]
    if a is None: return np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1.]])      # roofs: right is north, up is west
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[-s, c, 0], [0, 0, 1], [c, s, 0]])
def heights(k): z = VIEWS[k][5]; return (-z[1], -z[0]) if VIEWS[k][2] is None else z

def take():
    """Every mesh piece the light walls are made of: per part, triangles (n, 3, 3) of walls, shop fronts and panes."""
    out = {(k, g): [] for k in PARTS for g in (0, 1)}; names = [(p, k) for k, (ps, *_) in PARTS.items() for p in ps]
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.name.startswith('brand_') or o.name.endswith(('_inside', '_leaf')) or 'sash' in o.name: continue
        k = next((k for p, k in names if o.name.startswith(p)), None)
        if not k: continue
        glass = [s.material is not None and 'glass' in s.material.name for s in o.material_slots]; plain = not o.name.endswith(('_metal', '_iron')) and 'dormer' not in o.name and 'lamp' not in o.name
        me = o.data; me.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([p.co for p in me.vertices]) @ M[:3, :3].T + M[:3, 3]
        for g in (0, 1):
            keep = [t.vertices[:] for t in me.loop_triangles if glass[t.material_index] == bool(g) and (plain or g)]
            if keep: out[k, g].append(v[np.array(keep)])
    return {k: np.concatenate(v) for k, v in out.items() if v}
def balusters(tris):
    """House C's balustrade: thinned out, its posts turned into white dots. One closed board instead, which carries the picture of the posts and turns into an even grey far away."""
    from west_houses import TOP; z, h, a = TOP['bal']; b = HOUSES['C']['y'][1]; t = tris['C', 0]; c = t.mean(1); gone = (c[:, 0] > -47.4) & (c[:, 2] > z + .02) & (c[:, 2] < z + h + .1) & (c[:, 1] > a - .1); assert gone.sum() > 500, gone.sum()
    x0, x1, z0, z1 = -47.05, -46.72, z, z + h; q = lambda *p: [(p[0], p[1], p[2]), (p[0], p[2], p[3])]; P = lambda x, y, k: (x, y, k); f = [*q(P(x1, a, z0), P(x1, b, z0), P(x1, b, z1), P(x1, a, z1)), *q(P(x0, b, z0), P(x0, a, z0), P(x0, a, z1), P(x0, b, z1)), *q(P(x1, a, z1), P(x1, b, z1), P(x0, b, z1), P(x0, a, z1)), *q(P(x0, a, z0), P(x1, a, z0), P(x1, a, z1), P(x0, a, z1)), *q(P(x1, b, z0), P(x0, b, z0), P(x0, b, z1), P(x1, b, z1))]; tris['C', 0] = np.concatenate([t[~gone], np.array(f, t.dtype)])
def picture():
    sc = bpy.context.scene; r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; sc.cycles.samples = 16; sc.cycles.use_denoising = False; sc.cycles.transparent_max_bounces = 24; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.resolution_percentage = 100
    for m in bpy.data.materials:
        if not m.node_tree or 'Principled BSDF' not in m.node_tree.nodes: continue
        n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; c, a = p.inputs['Base Color'], p.inputs['Alpha']; ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .8; ao.samples = 6; k = n.new('ShaderNodeMapRange'); k.inputs[3].default_value = .35; l.new(ao.outputs['AO'], k.inputs[0])
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = c.default_value; c.links and l.new(c.links[0].from_socket, x.inputs[6]); l.new(k.outputs[0], x.inputs[7])
        w = n.new('ShaderNodeMix'); w.data_type = 'RGBA'; w.blend_type = 'MULTIPLY'; w.inputs[0].default_value = 1; l.new(x.outputs[2], w.inputs[6]); l.new(n.new('ShaderNodeObjectInfo').outputs['Color'], w.inputs[7])      # shop rooms are darker than the front by day, see below
        e = n.new('ShaderNodeEmission'); l.new(w.outputs[2], e.inputs[0]); t = n.new('ShaderNodeBsdfTransparent'); q = n.new('ShaderNodeMixShader'); q.inputs[0].default_value = a.default_value; a.links and l.new(a.links[0].from_socket, q.inputs[0]); l.new(t.outputs[0], q.inputs[1]); l.new(e.outputs[0], q.inputs[2]); l.new(q.outputs[0], n['Material Output'].inputs[0])
    for o in bpy.data.objects: o.hide_render = o.name.startswith('brand_'); o.color = (.25, .25, .25, 1) if '_shop_inside' in o.name else (1, 1, 1, 1)
    cam = bpy.data.objects.new('far_cam', bpy.data.cameras.new('far_cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_start = .01; full = np.zeros((PX, PX, 4), np.float32); file = HERE / 'cache/far.tmp.png'; file.parent.mkdir(exist_ok=True)
    for name, ((px, pz), k, _, d, (b0, b1), _, deep) in VIEWS.items():
        z0, z1 = heights(name); w, h = round((b1 - b0) * k), round((z1 - z0) * k); assert px + w <= PX and pz + h <= PX and not full[pz:pz + h, px:px + w].any(), name; R = frame(name); r.resolution_x, r.resolution_y = w, h; cam.data.ortho_scale = max(b1 - b0, z1 - z0); cam.data.clip_end = deep
        M = np.eye(4); M[:3, :3] = R.T; M[:3, 3] = R.T @ [(b0 + b1) / 2, (z0 + z1) / 2, d]; cam.matrix_world = Matrix(M.tolist()); r.filepath = str(file); bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(str(file)); a = np.zeros(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); full[pz:pz + h, px:px + w] = a.reshape(h, w, 4)
    file.unlink(); c, a = full[..., :3], (full[..., 3] > .5).astype(np.float32); c = c * a[..., None]
    for _ in range(20):      # colours grow over the empty edges, or the sky would bleed in when the picture gets small
        t = [(np.roll(c * a[..., None], s, x), np.roll(a, s, x)) for s in (1, -1) for x in (0, 1)]; w = sum(q for _, q in t); g = sum(q for q, _ in t) / np.maximum(w, 1)[..., None]; c = np.where(a[..., None] > 0, c, g); a = np.maximum(a, w > 0)
    c[a == 0] = (.55, .52, .47); im = bpy.data.images.new('far_c', PX, PX); im.pixels.foreach_set(np.concatenate([np.clip(c, 0, 1), np.ones((PX, PX, 1))], 2).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(HERE / 'tex/far_c.webp'), quality=80)
def uvs(views, co, n):
    """Picture place of every corner: the view that sees its face most squarely and from close enough; the rest takes the colour of the front before it."""
    mid = np.repeat(co.reshape(-1, 3, 3).mean(1), 3, 0); out = np.zeros((len(co), 2)); best = np.full(len(co), -9.)
    for k in views:
        (px, pz), q, a, d, (b0, b1), _, deep = VIEWS[k]; R = frame(k); z0, z1 = heights(k); p, m = co @ R.T, mid @ R.T; f = n @ R[2]; far = d - m[:, 2]; there = (m[:, 0] > b0 - .5) & (m[:, 0] < b1 + .5)
        f = np.where(there, np.where((f > .5) & (far > -.2) & (far < deep), f * (.9 if a is None else 1), -5 if a is not None else -6), -8); w = f > best      # slopes that both see belong to the front
        out[w] = np.stack([(px + (np.clip(p[:, 0], b0 + .1, b1 - .1) - b0) * q) / PX, (pz + (np.clip(p[:, 1], z0 + .1, z1 - .1) - z0) * q) / PX], 1)[w]; best = np.where(w, f, best)
    assert best.min() > -8, (views, mid[best <= -8][:3]); return out
def tidy(name, tri, cut, bit):
    """One mesh from loose triangles: what lies above the cut, without loose bits smaller than `bit`."""
    me = bpy.data.meshes.new(name); me.from_pydata(tri.reshape(-1, 3).tolist(), [], np.arange(len(tri) * 3).reshape(-1, 3).tolist()); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.004); seen, small = set(), []
    if cut: bmesh.ops.bisect_plane(b, geom=[*b.verts, *b.edges, *b.faces], plane_co=(0, 0, cut), plane_no=(0, 0, 1), clear_inner=True)
    for v in b.verts:
        if v in seen: continue
        isle, todo = [], [v]; seen.add(v)
        while todo: p = todo.pop(); isle.append(p); new = [e.other_vert(p) for e in p.link_edges if e.other_vert(p) not in seen]; seen.update(new); todo += new
        np.ptp(np.array([p.co for p in isle]), 0).max() < bit and small.extend(isle)
    bmesh.ops.delete(b, geom=small, context='VERTS'); bmesh.ops.dissolve_limit(b, angle_limit=.06, verts=b.verts, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(me); b.free(); return me
def thin(key, tri, panes):
    _, share, views = PARTS[key]; _, cut = outline(key); me = tidy(key, tri, cut, .7 if cut else .30); o = bpy.data.objects.new(key, me); bpy.context.scene.collection.objects.link(o); n = len(me.polygons)
    if n > share: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = share / n; me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    b = bmesh.new(); b.from_mesh(me); panes is not None and b.from_mesh(tidy('panes', panes, cut, .3))      # panes are never thinned: a window must stay closed
    if cut: w = bpy.data.meshes.new('box'); w.from_pydata(box(key).reshape(-1, 3).tolist(), [], np.arange(24).reshape(-1, 3).tolist()); b.from_mesh(w)
    b.to_mesh(me); b.free(); co = np.array([v.co for v in me.vertices]); at = np.array([l.vertex_index for l in me.loops]); nn = np.repeat(np.array([p.normal for p in me.polygons]), 3, 0); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uvs(views, co[at], nn).astype(np.float32).ravel()); print('FAR', key, len(tri), n, '->', len(me.polygons), flush=True); return o
def main():
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'part.blend')); tris = take(); balusters(tris); picture(); bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.materials.new('west_far'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(HERE / 'tex/far_c.webp')); m.node_tree.links.new(t.outputs[0], p.inputs['Base Color']); total = 0
    for name, keys in OBJECTS.items():
        os_ = [thin(k, tris[k, 0], tris.get((k, 1))) for k in keys]
        with bpy.context.temp_override(active_object=os_[0], selected_editable_objects=os_): len(os_) > 1 and bpy.ops.object.join()
        o = os_[0]; o.name = o.data.name = f'west_far_{name}'; o.data.materials.clear(); o.data.materials.append(m); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); total += len(o.data.polygons)
    assert total <= LIMIT, total; new = HERE / 'part_far.new.glb'; bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', export_image_format='AUTO'); mb = new.stat().st_size / 1e6; print('FAR', total, 'triangles', round(mb, 2), 'MB'); assert mb <= MB and b'brand_' not in new.read_bytes(); new.replace(HERE / 'part_far.glb')
main()
