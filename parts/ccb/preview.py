# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick grey or textured look at this part alone, a second or two on any machine.
python3 tools/slot.py blender -b --factory-startup -P parts/ccb/preview.py -- <out.jpg> [--far] [--width 1280] [--samples 32] [--ev 0] [--grey] view [view...]      view: x,y,z,lookx,looky,lookz,mm   (several views become one picture, side by side)"""
import math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; A = sys.argv[sys.argv.index('--') + 1:]; far, grey = '--far' in A, '--grey' in A; W = int(A[A.index('--width') + 1]) if '--width' in A else 1280; out = A[0]; views = [a for a in A[1:] if a.count(',') == 6]
bpy.ops.wm.open_mainfile(filepath=str(HERE / ('far.blend' if far else 'part.blend'))); s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 3000; H = W * 2 // 3; s.render.resolution_x, s.render.resolution_y = W, H
me = bpy.data.meshes.new('g'); me.from_pydata([(-9500, -3000, -6.9), (-2500, -3000, -6.9), (-2500, 3500, -6.9), (-9500, 3500, -6.9), (-6462, -230, -6.9), (-6012, -236, -6.9), (-6012, 28.5, -6.9), (-6462, 33, -6.9)], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); s.collection.objects.link(bpy.data.objects.new('g', me))
if grey: s.render.engine = 'BLENDER_WORKBENCH'; s.display.shading.light = 'STUDIO'; s.display.shading.show_cavity = True; s.display.shading.show_backface_culling = True; s.display.shading.color_type = 'MATERIAL'
else:
    code = (HERE.parents[1] / 'tools/render.py').read_text(); part = code[code.index("w = bpy.data.worlds.new('w')"):code.index("c = L['cameras']")] + code[code.index("p = bpy.context.preferences"):code.index("r.resolution_x")] + code[code.index("v = s.view_settings"):code.index("v.exposure += o.ev")]      # the project's own light and colour
    import json; import types; L = json.loads((HERE.parents[1] / 'layout.json').read_text()); exec(part, dict(bpy=bpy, s=s, math=math, Vector=Vector, L=L, o=types.SimpleNamespace(samples=int(A[A.index('--samples') + 1]) if '--samples' in A else 32, seconds=20)))
    s.view_settings.exposure += float(A[A.index('--ev') + 1]) if '--ev' in A else 0
s.render.image_settings.file_format = 'PNG'; pics = []; tmp = pathlib.Path(bpy.app.tempdir) / 'v.png'
for v in views:
    x, y, z, a, b, c, mm = map(float, v.split(',')); cam.location = (x, y, z); cam.rotation_euler = (Vector((a, b, c)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = mm; s.render.filepath = str(tmp); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(str(tmp), check_existing=False); p = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(p); pics.append(p.reshape(H, W, 4)); bpy.data.images.remove(im)
cols = min(2, len(pics)); pics += [np.zeros_like(pics[0])] * (-len(pics) % cols); A_ = np.concatenate([np.concatenate(pics[i:i + cols], 1) for i in range(0, len(pics), cols)][::-1], 0); im = bpy.data.images.new('o', A_.shape[1], A_.shape[0]); im.pixels.foreach_set(A_.ravel()); im.file_format = 'JPEG'; im.save(filepath=out, quality=88)
