# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One figure from signed distances to a game mesh: blender -b --factory-startup -P parts/fountain/sculpt.py -- <figure> [voxel mm] [triangles] [texture px]
Meshes the sculpt finely, decimates a copy, unwraps it, bakes the fine shape into a normal map and paints the patina from baked occlusion, slope and 3D noise.
Writes cache/<figure>.npz (mesh, uv, marks) and tex/<figure>{,_n,_orm}.webp. About a minute per figure on the CPU."""
import math, pathlib, sys, time
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import figures, geo, tex

def run(name, h=.005, tris=36000, px=2048, wet=.3):
    t0 = time.time(); fig = getattr(figures, name)(h); v, q = fig.mesh(); print(name, 'sculpted', len(q), 'quads', round(time.time() - t0, 1), 's', flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    me = bpy.data.meshes.new('hi'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype('i4').ravel())
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    hi = bpy.data.objects.new('hi', me); s.collection.objects.link(hi); lo = bpy.data.objects.new('lo', me.copy()); s.collection.objects.link(lo)
    bpy.context.view_layer.objects.active = lo; lo.select_set(True); m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = tris / (2 * len(q)); bpy.ops.object.modifier_apply(modifier='d')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.003); bpy.ops.object.mode_set(mode='OBJECT')
    print('decimated to', len(lo.data.polygons), 'and unwrapped', round(time.time() - t0, 1), 's', flush=True)

    # bake targets live in the low mesh's material; the high mesh emits what we want to record
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; bk = s.render.bake; bk.use_selected_to_active = True; bk.cage_extrusion = .02; bk.max_ray_distance = .05; bk.margin = 6
    ml = bpy.data.materials.new('lo'); ml.use_nodes = True; lo.data.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn
    mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.append(mh); nt = mh.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); comb = N('ShaderNodeCombineColor'); L(comb.outputs[0], em.inputs['Color'])
    geom = N('ShaderNodeNewGeometry'); ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 16; ao.inputs['Distance'].default_value = .25; co = N('ShaderNodeTexCoord')
    def math_(op, a, b, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def noise(scale, detail, stretch=(1, 1, 1)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(co.outputs['Object'], mp.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; L(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    sep = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Normal'], sep.inputs[0]); pos = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Position'], pos.inputs[0])
    passes = {'a': (ao.outputs['AO'], math_('MULTIPLY_ADD', geom.outputs['Pointiness'], 4, -1.5), math_('MULTIPLY_ADD', sep.outputs['Z'], .5, .5)),
              'b': (noise(2.2, 4), noise(22, 3), noise(1, 5, (26, 26, 1.6))), 'c': (noise(7, 5), noise(1, 4, (60, 60, 5)), math_('MULTIPLY', pos.outputs['Z'], .5))}
    hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; got = {}
    def bake(key, kind):
        img = bpy.data.images.new(key, px, px, alpha=False); img.colorspace_settings.name = 'Non-Color'; tn.image = img
        bpy.ops.object.bake(type=kind) if kind != 'NORMAL' else bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); got[key] = a.reshape(px, px, 4)[::-1, :, :3].copy(); bpy.data.images.remove(img); print('baked', key, round(time.time() - t0, 1), 's', flush=True)
    bake('n', 'NORMAL')
    for key, ch in passes.items():
        for i, c in zip(range(3), ch): L(c, comb.inputs[i])
        bake(key, 'EMIT')
    col, rough, metal = tex.patina(*np.moveaxis(got['a'], -1, 0), *np.moveaxis(got['b'], -1, 0), *np.moveaxis(got['c'], -1, 0), wet=wet)
    geo.save_tex(name, col); geo.save_tex(name + '_n', got['n'], False, 90); geo.save_tex(name + '_orm', np.stack([np.ones_like(rough), rough, metal], -1), False, 82)
    md = lo.data; md.calc_loop_triangles(); n = len(md.loop_triangles); vv = np.empty(len(md.vertices) * 3, 'f4'); md.vertices.foreach_get('co', vv)
    ti = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('vertices', ti); tl = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('loops', tl)
    uv = np.empty(len(md.loops) * 2, 'f4'); md.uv_layers[0].uv.foreach_get('vector', uv); geo.CACHE.mkdir(exist_ok=True)
    np.savez_compressed(geo.CACHE / f'{name}.npz', v=vv.reshape(-1, 3), f=ti.reshape(-1, 3), uv=uv.reshape(-1, 2)[tl].reshape(-1, 3, 2), **{'mark_' + k: np.asarray(x) for k, x in fig.marks.items()})
    print('DONE', name, n, 'triangles', round(time.time() - t0, 1), 's', flush=True)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; run(a[0], *(f(x) for f, x in zip((lambda x: float(x) / 1000, int, int), a[1:])))
