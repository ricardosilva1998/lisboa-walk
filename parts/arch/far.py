# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light far version. blender -b --factory-startup -P parts/arch/far.py  -> cache/far.glb, copy it to far.glb when it looks right (one mesh, colours in the corners with soft shade baked in) and cache/far.blend for preview.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import bpy, numpy as np
import build          # first: geo.py puts ../buildings in front, which has a build.py too
import model as M, figures, sky
from geo import *
COL = dict(crust='958e82', stone='e5ded0', wall='dfd9cc', cornice='dcd4c7', shaft='d9d1c5', slab='d9cfc2', door='24372d', ornament='dbd4c7', vault='e5ded0', plaster='dbd4c7', field='deae54', pane='39424a', white='e4e3dd', iron='23282a', tile_old='6d4a3c', tile_new='b2563a', bronze='2b312e', wreath='cfc7b8', zinc='a9a59b', dial='ded6c7', mark='6b6257', floor='c3bdb0')
lin = lambda h: [(lambda c: c / 12.92 if c < .04045 else ((c + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)]
def mesh():
    m = Mesh(); M.tower(m, False); M.vault(m, False); M.wings(m, False); figures.all_figures(m, False); M.ramp(m); C = {}; build.letters(m, 0, 1)
    for w, h, at, face in M.capitals(m, False): put(m, C.setdefault((w, h), M.capital(False, w, h)), at, face)
    return M.crusted(put(m, M.clock(False), (0, M.VN, 0), 'N'))
def carved(faces):
    """Ornament and arch rings: the fine grid, thinned out by Blender where it is flat."""
    p = Mesh(); M.fronts(p, False, .06); out = Mesh(); parts = p.split(lambda k, c: 'rest' if k != 'ornament' else 'S' if c[1] < 0 else 'N'); out.join(parts['rest'])
    for k in 'SN':
        q = parts[k]; me = bpy.data.meshes.new(k); me.from_pydata(q.v, [], q.f); ob = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(ob); a = ob.modifiers.new('d', 'DECIMATE'); a.ratio = faces / tris(q); r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        out.add([tuple(v.co) for v in r.vertices], [list(f.vertices) for f in r.polygons], 'ornament', False); bpy.data.objects.remove(ob)
    return out
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; m = mesh(); m.join(carved(3300)); print('triangles', tris(m)); assert tris(m) < 33500
    v = M.world(np.array(m.v, float)); me = bpy.data.meshes.new('arch_far'); me.from_pydata(v.tolist(), [], m.f); me.polygons.foreach_set('use_smooth', m.s); me.update(); ob = bpy.data.objects.new('arch_far', me); c = bpy.data.collections.new('arch'); s.collection.children.link(c); c.objects.link(ob)
    s.render.engine = 'CYCLES'; s.cycles.samples = 48; s.world = bpy.data.worlds.new('w'); ao = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao; ob.select_set(True); bpy.context.view_layer.objects.active = ob
    mat = bpy.data.materials.new('arch_far'); mat.use_nodes = True; me.materials.append(mat); n = len(me.loops); (near, wide), _ = sky.seen(ob, (6, 30)); me.color_attributes.active_color = ao; vi = np.empty(n, int); me.loops.foreach_get('vertex_index', vi)
    cnt = np.array([len(f) for f in m.f]); base = np.repeat(np.array([lin(COL[k]) for k in m.m]), cnt, 0) * np.array(m.t)[vi]; ao.data.foreach_set('color', np.c_[base * (.64 + .36 * near[:, None]), wide].astype(np.float32).ravel())
    nt = mat.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .85; q = nt.nodes.new('ShaderNodeVertexColor'); q.layer_name = 'Col'; nt.links.new(q.outputs[0], p.inputs['Base Color'])
    (HERE / 'cache').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'cache/far.blend')); bpy.ops.export_scene.gltf(filepath=str(HERE / 'cache/far.glb'), export_format='GLB', export_vertex_color='ACTIVE', export_draco_mesh_compression_enable=False, export_animations=False); print('cache/far.glb', round((HERE / 'cache/far.glb').stat().st_size / 1e6, 2), 'MB')
