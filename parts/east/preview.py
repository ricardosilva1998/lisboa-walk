# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test render of this part through a photo's exact camera (roll and shifted centre, which tools/render.py has not). Light and options are those of tools/render.py:
python3 tools/slot.py blender -b --factory-startup -P parts/east/preview.py -- --photo 189 --out <x.png> --parts east [--width 1280] [--clay]
--clay: flat light without shadows, for east_overlay.py."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; TOOL = HERE.parents[1] / 'tools/render.py'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
def take(flag, n=1): i = sys.argv.index(flag); v = sys.argv[i + n]; del sys.argv[i:i + 1 + n]; return v
photo = take('--photo'); width = int(take('--width')) if '--width' in sys.argv else 1280; clay = '--clay' in sys.argv and take('--clay', 0)
code, _ = TOOL.read_text().split('bpy.ops.render.render(write_still=True)'); R = {'__file__': str(TOOL)}; exec(compile(code, 'render.py', 'exec'), R)      # takes .render.lock itself: do not lock here too
from mathutils import Matrix, Vector
from east_cameras import CAMS, axes
s = R['s']; c = CAMS[photo]; right, down, fwd = (Vector(v) for v in axes(c)); cam = s.camera; cam.matrix_world = Matrix.Translation(c[0]) @ Matrix((right, -down, -fwd)).transposed().to_4x4()
mm, shift, w, h = c[4:]; cam.data.lens = mm; cam.data.shift_y = shift / w; s.render.resolution_x, s.render.resolution_y = width, round(width * h / w)
if clay: R['sun'].data.energy = 0; s.cycles.samples = 16
R['bpy'].ops.render.render(write_still=True); print('RENDERED', R['o'].out)
