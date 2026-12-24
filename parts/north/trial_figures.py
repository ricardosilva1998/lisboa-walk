# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trial, never released: the theatre with the gable relief and roof figures of parts/statues in place of the stand-ins, plus a check of how they fit.
python3 tools/slot.py blender -b --factory-startup -P parts/north/trial_figures.py -- --out parts/north/cache/trial [--lift 0] [--noglb]
Writes cache/trial/theatre.blend (one collection, like part.blend), theatre.glb and four pictures. In the browser: web.mjs --swap north=cache/trial/theatre.glb
--lift: metres added to the relief's height, to try another ledge."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
arg = sys.argv[sys.argv.index('--') + 1:]; get = lambda k, d: arg[arg.index(k) + 1] if k in arg else d; OUT = pathlib.Path(get('--out', HERE / 'cache/trial')).resolve(); OUT.mkdir(parents=True, exist_ok=True); lift = float(get('--lift', 0)); glb = '--noglb' not in arg
sys.argv = ['x', '--', '--out', str(OUT / 'x.png'), '--parts', 'north']; code, end = (HERE / 'preview.py').read_text().split("s = R['s']\n"); exec(compile(code, str(HERE / 'preview.py'), 'exec'))      # scene, sun and forecourt of the usual pictures
s = R['s']; north = bpy.data.collections['north']
[bpy.data.objects.remove(o) for o in list(north.objects) if o.name.startswith(('standin_', 'north_standin_', 'fig_'))]
bpy.context.view_layer.update(); tone = {}
def tree_of(obs):
    v, f = [], []
    for o in obs: n = len(v); me = o.data; me.calc_loop_triangles(); v += [o.matrix_world @ p.co for p in me.vertices]; f += [[n + i for i in t.vertices] for t in me.loop_triangles]
    return BVHTree.FromPolygons(v, f)
stone = tree_of([o for o in north.objects if o.type == 'MESH' and any(k in o.name for k in ('pediment', 'entablature', 'attic', 'crown'))])
for k in ('tympanum', 'apex', 'left', 'right'):
    d = np.load(ROOT / f'parts/statues/cache/north_{k}.npz'); v, f = d['v'], d['f']; me = bpy.data.meshes.new('fig_' + k); me.from_pydata(v.tolist(), [], f.tolist()); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', d['uv'].reshape(-1)); me.shade_smooth(); me.update()
    m = bpy.data.materials.new('fig_' + k); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; pic = {}
    for q, cs in (('', 'sRGB'), ('_n', 'Non-Color'), ('_orm', 'Non-Color')): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(ROOT / f'parts/statues/tex/north_{k}{q}.webp')); t.image.colorspace_settings.name = cs; pic[q] = t
    sep, nm = n.new('ShaderNodeSeparateColor'), n.new('ShaderNodeNormalMap'); l.new(pic[''].outputs[0], p.inputs['Base Color']); l.new(pic['_n'].outputs[0], nm.inputs['Color']); l.new(nm.outputs[0], p.inputs['Normal']); l.new(pic['_orm'].outputs[0], sep.inputs[0]); l.new(sep.outputs[1], p.inputs['Roughness']); l.new(sep.outputs[2], p.inputs['Metallic'])
    me.materials.append(m); at = bpy.data.objects['gap_north_' + k].location.copy(); at.z += lift if k == 'tympanum' else 0; o = bpy.data.objects.new('fig_' + k, me); o.location = at; north.objects.link(o); w = v + np.array(at)
    # fit: what lies under the foot, how much stone lies in front of it, where the figure is inside the building
    foot = w[v[:, 2] < .03]; gap = [(p, stone.ray_cast(Vector((*p[:2], p[2] + .05)), Vector((0, 0, -1)), 3)[3]) for p in foot]; gap = [(p, None if h is None else h - .05) for p, h in gap]; hang = [p for p, h in gap if h is None or h > .03]; hs = [h for _, h in gap if h is not None]
    print(f'FIT {k}: at', tuple(round(c, 3) for c in at), 'x', w[:, 0].min().round(3), w[:, 0].max().round(3), 'y', w[:, 1].min().round(3), w[:, 1].max().round(3), 'z', w[:, 2].min().round(3), w[:, 2].max().round(3)); print('  stone below the foot', (round(min(hs), 3), round(float(np.median(hs)), 3), round(max(hs), 3)) if hs else None, 'points without stone within 3 cm', len(hang), 'of', len(foot))
    over = stone.overlap(BVHTree.FromPolygons([Vector(p) for p in w], f.tolist())); pts = np.array([w[f[j]].mean(0) for _, j in over]) if over else np.zeros((0, 3)); print('  triangles that cut stone', len({j for _, j in over}), 'z', pts[:, 2].min().round(2) if len(pts) else None, pts[:, 2].max().round(2) if len(pts) else None)
    if k == 'tympanum':
        room = [(h - .0, w[i]) for i in range(0, len(w), 3) for h in [stone.ray_cast(Vector(w[i]) + Vector((0, 0, .001)), Vector((0, 0, 1)), 5)[3]] if h is not None]; print('  least room above', [(round(h, 3), tuple(c.round(2) for c in p)) for h, p in sorted(room, key=lambda q: q[0])[:4]])
# tone of the painted stone (picture times vertex colour, as sRGB numbers) on the gable's field and the roof blocks
from sizes import STATUE_BLOCKS
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255
def lin(c): return np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
shots = {}
for o in [o for o in north.objects if o.type == 'MESH' and 'pediment' in o.name]:
    me = o.data; uv = me.uv_layers.active_render if hasattr(me.uv_layers, 'active_render') else me.uv_layers[0]; uv = me.uv_layers[0]; col = me.color_attributes[0] if me.color_attributes else None; pics = {}
    for t in me.loop_triangles:
        c = o.matrix_world @ t.center; nrm = o.matrix_world.to_3x3() @ t.normal
        where = 'field' if nrm.y < -.95 and abs(c.y - 94.35) < .02 and 14.3 < c.z < 16.8 else next((f'block{i}' for i, b in enumerate(STATUE_BLOCKS) if b[0] - .02 < c.x < b[1] + .02 and b[2] - .03 < c.y < b[3] and b[4] - .4 < c.z < b[4] + .02 and nrm.y < -.9), None)
        if not where: continue
        mat = me.materials[t.material_index]
        if mat.name not in pics:
            node = next((q for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE' and q.image.colorspace_settings.name == 'sRGB'), None); im = node.image; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(im.size[1], im.size[0], 4)[..., :3]; pics[mat.name] = a      # numbers as stored: sRGB
        a = pics[mat.name]; h, w = a.shape[:2]; L = [np.array(uv.data[i].uv) for i in t.loops]; vc = np.array([col.data[i if col.domain == 'CORNER' else me.loops[i].vertex_index].color[:3] for i in t.loops]) if col else np.ones((3, 3)); b = np.random.default_rng(1).dirichlet((1, 1, 1), 400); q = b @ np.array(L); px = a[(q[:, 1] % 1 * h).astype(int) % h, (q[:, 0] % 1 * w).astype(int) % w]; c3 = lin(px) * (b @ vc)
        shots.setdefault((where, mat.name), []).append((t.area, c3))
for k, v in sorted(shots.items()): a = np.concatenate([c for _, c in v]); w = np.concatenate([np.full(len(c), r) for r, c in v]); mean = (a * w[:, None]).sum(0) / w.sum(); y = a @ (.2126, .7152, .0722); print('TONE', k, 'mean sRGB', srgb(mean).round(), 'dark and light tenth (grey)', srgb(np.quantile(y, (.1, .9))).round())
R['bpy'].context.view_layer.update()
if glb:
    from build import export      # only the function: build.py's own work stands behind __main__
    bpy.ops.object.select_all(action='DESELECT'); keep = [o for o in bpy.data.objects if o.name not in {q.name for q in north.all_objects}]; [setattr(o, 'hide_viewport', True) for o in keep]; bpy.ops.export_scene.gltf(filepath=str(OUT / 'theatre.glb'), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_apply=False, use_visible=True); [setattr(o, 'hide_viewport', False) for o in keep]; print('GLB MB', round((OUT / 'theatre.glb').stat().st_size / 1e6, 2))
bpy.data.libraries.write(str(OUT / 'theatre.blend'), {north}, path_remap='ABSOLUTE', compress=True)
ev = s.view_settings.exposure; s.cycles.samples = 48
if '--norender' in arg: sys.exit()
for n, p, q, mm, e in (('square', (2, 60, 1.7), (.8, 99.6, 15.6), 70, 2), ('314', (-.7, 43.4, 1.7), (.8, 94.5, 16.2), 95, 2), ('left', (-14, 72, 1.7), (.0, 94.5, 15.6), 60, 2), ('ledge', (6, 86, 14.6), (.8, 94.2, 14.9), 35, 2), ('side', (13, 88, 17), (8.7, 94.7, 16), 60, 2)):
    c = s.camera; c.location = p; c.data.lens = mm; c.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); s.render.resolution_x, s.render.resolution_y = 1280, 720; s.view_settings.exposure = ev + e; s.render.filepath = str(OUT / (n + '.png')); bpy.ops.render.render(write_still=True); print('RENDERED', n)
