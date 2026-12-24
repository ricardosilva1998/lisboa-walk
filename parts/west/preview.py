# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test render of this part. Options, light and camera are those of tools/render.py; it only takes away the plain blocks that stand where our houses are and fills in the paving.
python3 tools/slot.py blender -b --factory-startup -P parts/west/preview.py -- --out <x.png> --parts west,buildings --ev 1 --pos=.. --look=.. --mm .. [--photo 82 --width 1280]
--nobrands hides every chain's lettering.
--photo: the exact camera of a photo (west_cams.py), for overlay.py."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
def take(flag, default=None):
    if flag not in sys.argv: return default
    i = sys.argv.index(flag); v = sys.argv[i + 1]; del sys.argv[i:i + 2]; return v
photo, width = take('--photo'), int(take('--width', 1280)); hide = '--nobrands' in sys.argv; sys.argv = [a for a in sys.argv if a != '--nobrands']
code, end = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); R = {'__file__': str(TOOL)}; exec(compile(code, 'render.py', 'exec'), R)      # takes .render.lock itself: do not lock here too
bpy, s = R['bpy'], R['s']
for ob in [o for o in bpy.data.objects if o.name in ('ctx0', 'ctx0a', 'ctx0b') or o.name.removeprefix('shop_').split('_')[0].split('.')[0] == 'R']: bpy.data.objects.remove(ob)      # stand-in blocks, and the kit's short piece R of our house P
for ob in bpy.data.objects: ob.hide_render |= hide and ob.name.startswith('brand_')
R['box']('ground_west', -47.2, -22, 74, 100, -.02, .12, (.35, .34, .31))
if photo:
    from mathutils import Matrix, Vector
    from west_cams import CAMS, axes
    c = CAMS[photo]; right, down, fwd = (Vector(v) for v in axes(c)); cam = s.camera; cam.matrix_world = Matrix.Translation(c[0]) @ Matrix((right, -down, -fwd)).transposed().to_4x4()
    f, shift, w, h = c[4:]; k = max(w, h); cam.data.lens = 36 * f / k; cam.data.shift_y = shift / k; s.render.resolution_x, s.render.resolution_y = width, round(width * h / w)
bpy.ops.render.render(write_still=True); print('RENDERED', R['o'].out)
