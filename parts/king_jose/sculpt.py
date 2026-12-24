# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One piece from its fine shape to a light mesh with a picture sheet: blender -b --factory-startup -P parts/king_jose/sculpt.py -- <piece> [again]
"again" keeps the light mesh of the last run and only bakes.
Writes cache/<piece>.npz: v, f, uv (n x 3 x 2) and, per pixel of the sheet (row 0 = bottom), where it lies (pos), which way it faces (nor), the bumps of the fine shape (tan) and
three shades (ao: 35 cm and 5 cm of space around, sky: open above). paint.py makes the pictures from these, so colours can be tuned without Blender. Method: parts/statues/sculpt.py."""
import math, pathlib, sys, time
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
# piece: (fine cell in metres, triangles, sheet)
PIECES = dict(steed=(.011, 24000, 2048), rider=(.008, 28000, 2048), east=(.009, 28000, 2048), west=(.009, 28000, 2048), front=(.007, 30000, 2048), north=(.006, 12000, 2048), pedestal=(0, 0, 4096))
T0 = time.time(); say = lambda *a: print(*a, round(time.time() - T0, 1), 's', flush=True)

def fields(name, h):
    """The fine shapes of a piece: [(verts, faces)]."""
    if name == 'steed': import king; return [king.steed(h).mesh(), king.snakes().mesh()]
    if name == 'rider': import king; return [king.rider(h).mesh()]
    import figures, groups, relief
    if name in ('east', 'west'): return [getattr(groups, name)(h).mesh()]
    if name == 'north': return [relief.north(h).mesh()]
    return [relief.bust(h).mesh()] + [(v, f) for n in ('arms', 'wreath', 'crown') for _, _, v, f in figures.bodies(n, True)]

def obj(name, v, f):
    me = bpy.data.meshes.new(name); v = np.asarray(v, 'f4')
    if isinstance(f, np.ndarray): me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, f.shape[1], dtype='i4')); me.update(calc_edges=True)
    else: me.from_pydata(v.tolist(), [], [list(q) for q in f])
    me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def pick(*o): bpy.ops.object.select_all(action='DESELECT'); [x.select_set(True) for x in o]; bpy.context.view_layer.objects.active = o[0]
def join(o): pick(*o); len(o) > 1 and bpy.ops.object.join(); return bpy.context.view_layer.objects.active
def modify(o, kind, **k):
    pick(o); m = o.modifiers.new('m', kind)
    for a, b in k.items(): setattr(m, a, b)
    bpy.ops.object.modifier_apply(modifier='m')

def clash(uv, c, R=1024):
    """Triangles that lie on top of another part of the figure in the UV sheet (from parts/statues/sculpt.py)."""
    own = np.full((R, R), -1); bad = np.zeros(len(uv), bool); p = uv * R
    for i, (a, b, e) in enumerate(p):
        x0, y0 = np.maximum(np.minimum(np.minimum(a, b), e), 0).astype(int); x1, y1 = np.minimum(np.maximum(np.maximum(a, b), e), R - 1).astype(int); d = (b[0] - a[0]) * (e[1] - a[1]) - (b[1] - a[1]) * (e[0] - a[0])
        if abs(d) < 1e-6: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5 - a[0], np.arange(y0, y1 + 1) + .5 - a[1]); s = (X * (e[1] - a[1]) - Y * (e[0] - a[0])) / d; t = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / d
        k = (s >= 0) & (t >= 0) & (s + t <= 1); o = own[y0:y1 + 1, x0:x1 + 1]; j = o[k]; j = j[j >= 0]
        if len(j) and (((c[j] - c[i]) ** 2).sum(1) > .06 ** 2).any(): bad[i] = True
        else: o[k] = i
    return bad

def corners(m):
    n = len(m.loops); v = np.empty(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', v); li = np.empty(n, 'i4'); m.loops.foreach_get('vertex_index', li); return v.reshape(-1, 3), li.reshape(-1, 3)
def getuv(m): u = np.empty(len(m.loops) * 2, 'f4'); m.uv_layers[0].uv.foreach_get('vector', u); return u.reshape(-1, 3, 2)
def edit(sel='SELECT'): bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action=sel)
def done(): bpy.ops.object.mode_set(mode='OBJECT')

def unwrap(lo, smooth, angle):
    """Few large pieces, found on a smoothed copy; triangles that landed on another part become pieces of their own; packed by outline."""
    modify(lo, 'TRIANGULATE'); m = lo.data; cp = bpy.data.objects.new('cp', m.copy()); bpy.context.scene.collection.objects.link(cp)
    if smooth: modify(cp, 'SMOOTH', factor=.5, iterations=smooth)
    pick(cp); edit(); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.002); done(); assert len(cp.data.loops) == len(m.loops); uv = np.empty(len(m.loops) * 2, 'f4'); cp.data.uv_layers[0].uv.foreach_get('vector', uv); bpy.data.objects.remove(cp)
    m.uv_layers.new(name='UVMap').uv.foreach_set('vector', uv); pick(lo); v, f = corners(m); bad = clash(uv.reshape(-1, 3, 2), v[f].mean(1)); say('laid over another part:', int(bad.sum()), 'of', len(f))
    if bad.any(): edit('DESELECT'); done(); m.polygons.foreach_set('select', bad); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.002); done()
    edit(); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); smooth or closer(lo); bpy.ops.uv.pack_islands(shape_method='CONCAVE', rotate=True, scale=True, margin_method='FRACTION', margin=.0008); done()

def closer(lo):
    """The inscription gets twice the pixels."""
    done(); m = lo.data; v, f = corners(m); uv = getuv(m); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); c = v[f].mean(1); k = (n[:, 1] < -.9 * np.linalg.norm(n, axis=1)) & (c[:, 1] < -3.2) & (c[:, 2] > -4.27) & (c[:, 2] < -2.6); assert k.any(); uv[k] *= 2; m.uv_layers[0].uv.foreach_set('vector', uv.astype('f4').ravel()); edit(); bpy.ops.uv.select_all(action='SELECT')

def pedestal():
    """Dies, slab and pedestal as one skin without hidden faces, and the panels."""
    import model; B = [(n, v, f) for n, m, v, f in model.bodies(True) if n in ('die_ns', 'die_ew', 'slab', 'pedestal_round', 'pedestal_box', 'panel')]; core = [obj(n, v, f) for n, v, f in B if n != 'panel']
    for o in core[1:]: modify(core[0], 'BOOLEAN', operation='UNION', solver='EXACT', object=o); bpy.data.objects.remove(o)
    pick(core[0]); edit('DESELECT'); done(); m = core[0].data; [setattr(q, 'select', (q.center.z < -4.8 and q.normal.z < -.5) or (q.center.z > 4.7 and q.normal.z > .9)) for q in m.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); done()      # nobody sees its foot or what the rock covers
    o = join([core[0]] + [obj(n, v, f) for n, v, f in B if n == 'panel']); import bmesh; b = bmesh.new(); b.from_mesh(o.data)      # rings are cut into quarters: whole ones left most of the sheet empty
    side = lambda f: (lambda c: (c.x > 0) if abs(c.x) / 1.9 > abs(c.y) / 2.9 else 2 + (c.y > 0))(f.calc_center_median()); bmesh.ops.split_edges(b, edges=[e for e in b.edges if len(e.link_faces) == 2 and side(e.link_faces[0]) != side(e.link_faces[1])]); b.to_mesh(o.data); b.free(); return o

def run(name, again=False):
    h, tris, px = PIECES[name]; bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; hi = None
    f_ = HERE / f'cache/{name}.npz'; again = again and f_.exists() and f_.stat().st_mtime > max((HERE / x).stat().st_mtime for x in ('horse.py', 'king.py', 'groups.py', 'people.py', 'cloth.py', 'relief.py', 'figures.py'))      # a light mesh older than its shape is no use
    if again: z = np.load(HERE / f'cache/{name}.npz'); lo = obj('lo', z['v'], z['f']); lo.data.uv_layers.new(name='UVMap').uv.foreach_set('vector', z['uv'].astype('f4').ravel()); assert len(lo.data.polygons) == len(z['f'])
    if again and name != 'pedestal': hi = join([obj('hi', *p) for p in fields(name, h)]); say(name, 'fine'); hi.data.shade_smooth(); lo.data.shade_smooth()
    elif again: pass
    elif name == 'pedestal': lo = pedestal(); say('one skin,', len(lo.data.polygons), 'faces'); unwrap(lo, 0, 70)
    else:
        P = fields(name, h); hi = join([obj('hi', *p) for p in P]); say(name, 'fine', len(hi.data.polygons)); k = 1 if name == 'front' else 0; lo = join([obj('lo', *p) for p in P[k:]]); modify(lo, 'REMESH', mode='VOXEL', voxel_size=h * 1.25, use_smooth_shade=True) if len(P) > 1 else None; lo = join([lo] + [obj('open', *p) for p in P[:k]])      # the bust is an open shell: welding by voxels would tear them
        n = len(lo.data.polygons); modify(lo, 'DECIMATE', ratio=min(1, tris / (2 * n)), use_collapse_triangulate=True); say('light', len(lo.data.polygons))
        if name in ('east', 'west'):      # the underside on the terrace and what stands inside the wall: nobody sees it, and it took a tenth of the sheet
            low = min(q.co.z for q in lo.data.vertices); pick(lo); edit('DESELECT'); done(); [setattr(q, 'select', (q.normal.z < -.7 and q.center.z < low + .25) or abs(q.center.x) < 1.5) for q in lo.data.polygons]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='FACE'); done(); say('seen', len(lo.data.polygons))
        unwrap(lo, 25, 66)
        if name == 'north':      # an almost flat panel: laid straight over the whole sheet
            v, f = corners(lo.data); p = v[f].reshape(-1, 3); q = np.column_stack([-np.arctan2(p[:, 0], p[:, 1] - 1.21), p[:, 2]]); q = (q - q.min(0)) / np.ptp(q, 0) * .992 + .004; lo.data.uv_layers[0].uv.foreach_set('vector', q.astype('f4').ravel())
        hi.data.shade_smooth(); lo.data.shade_smooth()
    m = lo.data; v, f = corners(m); uv = getuv(m); area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2; used = np.abs(np.cross(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])).sum() / 2; say(len(f), 'triangles,', round(float(area), 1), 'm2, sheet used', round(float(used), 2), 'mm a pixel', round(float(1000 * math.sqrt(area / (used * px * px))), 2))
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; bk = s.render.bake; bk.cage_extrusion = h * 1.6; bk.max_ray_distance = h * 5; bk.margin = 6; s.world = bpy.data.worlds.new('w'); s.render.threads_mode = 'AUTO'
    ml = bpy.data.materials.new('lo'); ml.use_nodes = True; m.materials.clear(); m.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn; src = hi or lo; mh = ml
    if hi: mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.clear(); hi.data.materials.append(mh)
    nt = mh.node_tree; N = nt.nodes.new; L = nt.links.new; [nt.nodes.remove(x) for x in list(nt.nodes) if hi or x != tn]; out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); g = N('ShaderNodeNewGeometry'); got = {}
    if not hi: nt.nodes.active = tn
    pick(lo)
    if hi: hi.select_set(True)
    bk.use_selected_to_active = bool(hi)
    def bake(key, sock, samples, res=px, kind='EMIT'):
        img = bpy.data.images.new(key, res, res, alpha=False, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; tn.image = img; s.cycles.samples = samples; [setattr(x, 'select', x == tn) for x in ml.node_tree.nodes]; ml.node_tree.nodes.active = tn
        if sock: L(sock, em.inputs[0]); bpy.ops.object.bake(type='EMIT')
        else: bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        a = np.empty(res * res * 4, 'f4'); img.pixels.foreach_get(a); bpy.data.images.remove(img); say('baked', key); a = a.reshape(res, res, 4)[..., :3]; assert a.any(), 'nothing baked'; return a
    pos = bake('pos', g.outputs['Position'], 1); nor = bake('nor', g.outputs['Normal'], 1).astype('f2'); tan = bake('tan', None, 1).astype('f2') if hi else np.zeros(0)
    c = N('ShaderNodeCombineColor'); up = N('ShaderNodeCombineXYZ'); up.inputs[2].default_value = 1
    for i, (d, sky) in enumerate(((.35, 0), (.05, 0), (1.3, 1))):
        a = N('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inputs['Distance'].default_value = d; L(a.outputs['AO'], c.inputs[i])
        if sky: L(up.outputs[0], a.inputs['Normal'])
    sh = bake('shade', c.outputs[0], 8, min(px, 2048)).astype('f2'); (HERE / 'cache').mkdir(exist_ok=True)
    np.savez(HERE / f'cache/{name}.npz', v=v, f=f, uv=uv, pos=pos.astype('f4'), nor=nor, tan=tan, shade=sh, smooth=bool(hi)); say('DONE', name)

if __name__ == '__main__': a = sys.argv[sys.argv.index('--') + 1:]; run(a[0], 'again' in a)
