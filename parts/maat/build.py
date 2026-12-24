# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""MAAT and Tejo power station.
python3 tools/slot.py blender -b --factory-startup -P parts/maat/build.py -- --far       far version: far.blend, far.glb (colours only, no pictures)
Without --far: near version part.blend and museum.glb, station.glb, ground.glb (needs the pictures of tex.py); --only station,ground builds just those files, without part.blend"""
import os, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from common import FAR, L, Mesh
from common import LOOK, autouv, look
import maat, station, quay, mesh as K, mats, scan
ONLY = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else []; NAME = 'far' if FAR else 'part'; TEX = HERE / 'tex'
PLACE = Matrix.Translation((*scan.ORIGIN, 0)) @ Matrix.Rotation(scan.ANGLE, 4, 'Z')
def shrink(f):
    """Shorter numbers in the glb, as the west row does it. shortcut: its file runs a whole export when imported, so only the functions above main() are taken."""
    src = (HERE.parent / 'west/export.py').read_text().split('\ndef main():')[0]; g = dict(__file__=str(HERE / 'build.py')); exec(src, g); g['shrink'](f)
def materials():
    if FAR: m = mats._material('maat_plain', rough=.8, tint=True); m.use_backface_culling = True; return {'plain': m}
    M = {}
    for k in LOOK: img, col, rough, metal = look(k); M[k] = mats._material('maat_' + k, rough=rough, metal=metal, tint=True, img=img, tex=TEX); M[k].use_backface_culling = True
    for k in ('tiles', 'reveal'): M[k].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.7              # thick glaze: mirrors more than bare stone
    I = M['glass'].node_tree.nodes['Principled BSDF'].inputs; I['IOR'].default_value = 1.6; I['Specular Tint'].default_value = (.999, .999, .999, 1)              # only with a tint does the exporter write the mirror strength
    return M
def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('maat'); bpy.context.scene.collection.children.link(top); made = {}; M = materials(); tris = {}
    def piece(file, *fns):
        for fn in fns:
            m = Mesh(); fn(m); name = 'maat_' + file + ('' if FAR else '_' + fn.__name__)
            if FAR: m.m = ['plain'] * len(m.m); m.uv = {}
            else: T = {k: np.array(look(k)[1]) for k in dict.fromkeys(m.m)}; m.t = paint(m, T)
            ob = K.build(m, name, top, M, (lambda n: lambda c, q: c[:, :2] * 0) if FAR else autouv, lightmap=False); made.setdefault(file, []).append(ob); print(name, len(m.f), flush=True)
    if FAR: piece('museum', lambda m: [f(m) for f in (maat.skin, maat.opening, maat.roof_mesh, maat.edges, maat.end)]); piece('station', station.all_); piece('ground', quay.all_)
    else:
        import maat_near as A, station_near as B, quay_near as C
        for file, mod in (('museum', A), ('station', B), ('ground', C)):
            if not ONLY or file in ONLY: piece(file, *mod.PIECES)
    for o in [o for q in made.values() for o in q]: o.data.transform(PLACE); o.data.update(); o.data.calc_loop_triangles(); tris[o.name] = len(o.data.loop_triangles)
    print('TRIS', sum(tris.values()), tris); assert not FAR or sum(tris.values()) <= 30000, 'far version too heavy'
    if not ONLY: bpy.ops.wm.save_as_mainfile(filepath=str(HERE / f'{NAME}.blend'), compress=True, relative_remap=True)
    for file, obs in ({'far': [o for q in made.values() for o in q]} if FAR else made).items():
        bpy.context.view_layer.update(); [o.select_set(o in obs) for o in top.objects]; new = HERE / f'{file}.new.glb'
        bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_tangents=False)
        if not FAR: shrink(new)
        mb = new.stat().st_size / 1e6; print('GLB', file, round(mb, 2), 'MB'); assert mb < 20, 'too big'; os.replace(new, HERE / f'{file}.glb')      # swapped in whole, so a page never meets half a file
def paint(m, T):
    """Colour of every corner: the shape's own tone times the material's tint. A corner used by two materials takes the first."""
    t = np.array(m.t, float).reshape(-1, 3); done = np.zeros(len(t), bool)
    for f, k in zip(m.f, m.m):
        for i in f:
            if not done[i]: t[i] *= T[k]; done[i] = True
    return np.clip(t, 0, 1).tolist()
if __name__ == '__main__': main()
