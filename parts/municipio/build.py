# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Praça do Município. python3 tools/slot.py blender -b --factory-startup -P parts/municipio/build.py -- [--far] [--only hall,...]
--far: light version far.blend, far.glb and the floor alone, floor.glb (plain colours). Without it: part.blend, part.glb (every picture once) and things.glb; with --only no glb, for pictures. --all: both, the light one first. --shot name,...: also pictures of the cameras in cams.json, straight from the scene."""
import json, os, pathlib, sys, time
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE)]; sys.dont_write_bytecode = True
from common import FAR, Mesh, LOOK, autouv, look
import mesh as K, mats
if '--all' in sys.argv:      # one place in the queue for both: the light version first, then the pieces
    import subprocess; subprocess.check_call([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', __file__, '--', '--far', '--shot', 'far_square'], stdout=sys.stderr)
ARG = lambda k: sys.argv[sys.argv.index(k) + 1].split(',') if k in sys.argv else []
ALL = [n for n in ('hall', 'ministry', 'plaza', 'pave', 'things') if (HERE / f'{n}.py').exists()]; ONLY = ARG('--only') or ALL
def shrink(f):
    """Shorter numbers in the glb, as the west row does it. shortcut: its file runs a whole export when imported, so only the functions above main() are taken."""
    src = (HERE.parent / 'west/export.py').read_text().split('\ndef main():')[0]; g = dict(__file__=str(HERE / 'build.py')); exec(src, g); g['shrink'](f)
KIND = dict(calw='calcada', calb='calcada', slab='calcada', kerb='calcada', asphalt='asphalt', rail='asphalt', sett='sett', steps='steps')
def floor_kind(k): m = mats._material('municipio_plain_' + k, rough=.85, tint=True); m.use_backface_culling = True; return m
def materials():
    if FAR: m = mats._material('municipio_plain', rough=.8, tint=True); m.use_backface_culling = True; return {k: m if k == 'plain' else floor_kind(k) for k in ('plain', *KIND.values())}
    M = {}
    for k in LOOK: img, col, rough, metal = look(k); M[k] = mats._material('municipio_' + k, rough=rough, metal=metal, tint=True, img=img, tex=HERE / 'tex'); M[k].use_backface_culling = True
    return M
def main():
    t0 = time.time()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    top = bpy.data.collections.new('municipio'); bpy.context.scene.collection.children.link(top); M = materials(); tris = {}; made = {}
    from common import COL
    for n in ONLY:
        if n == 'things' and not FAR: made[n] = __import__(n).place(top); tris[n] = sum(len(p.vertices) - 2 for o in made[n] for p in o.data.polygons); print(n, tris[n], flush=True); continue
        m = Mesh(); (__import__(n).far if n == 'things' else __import__(n).build)(m); T = {k: np.array(COL[k] if FAR else look(k)[1]) for k in dict.fromkeys(m.m)}; m.t = paint(m, T)
        if FAR: m.m = [KIND[k] if n == 'pave' else 'plain' for k in m.m]; m.uv = {}
        ob = K.build(m, 'municipio_' + n, top, M, (lambda n: lambda c, q: c[:, :2] * 0) if FAR else autouv, lightmap=False); ob.data.calc_loop_triangles(); tris[n] = len(ob.data.loop_triangles); made[n] = ob; print(n, tris[n], round(time.time() - t0, 1), 's', flush=True)
    print('TRIS', sum(tris.values()), tris); assert not FAR or sum(tris.values()) <= 30000, 'light version too heavy'
    for file, obs in ({'far': [o for n, o in made.items() if n != 'pave'], 'floor': [made['pave']]} if FAR else {'part': [made[n] for n in ALL if n != 'things'], 'things': made['things']} if ONLY == ALL else {}).items():
        bpy.context.view_layer.update(); [o.select_set(o in obs) for o in top.objects]; new = HERE / f'{file}.new.glb'
        bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_image_format='AUTO', export_vertex_color='MATERIAL', export_tangents=False)
        if not FAR and file != 'things': shrink(new)
        print('GLB', file, round(new.stat().st_size / 1e6, 2), 'MB'); os.replace(new, HERE / f'{file}.glb')
    if ONLY == ALL: bpy.ops.wm.save_as_mainfile(filepath=str(HERE / ('far.blend' if FAR else 'part.blend')), compress=True, relative_remap=True)
    if ARG('--shot'): __import__('shot').shoot(ARG('--shot'))
def paint(m, T):
    """Colour of every corner: the shape's own tone times the material's tint. A corner used by two materials takes the first."""
    t = np.array(m.t, float).reshape(-1, 3); done = np.zeros(len(t), bool)
    for f, k in zip(m.f, m.m):
        for i in f:
            if not done[i]: t[i] *= T[k]; done[i] = True
    return np.clip(t, 0, 1).tolist()
main()
