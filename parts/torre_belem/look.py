# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick grey or coloured shapes in a second (outline check).  blender -b --factory-startup -P parts/torre_belem/look.py -- --out <x.png> [--far] [--colour] <view> [<view>...]
A view is a photo number of cams.json or u,v,z,u,v,z,mm (own frame: eye, target, lens). Several views become x-<n>.png."""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from place import OX, OY, TURN
PLACE = Matrix.Translation((OX, OY, 0)) @ Matrix.Rotation(TURN, 4, 'Z')
def aim(cam, s, view, width):
    s.render.resolution_x = width; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 1000
    if ',' in view:
        e = [float(q) for q in view.split(',')]; cam.matrix_world = PLACE @ Matrix.Translation(e[:3]) @ (Vector(e[3:6]) - Vector(e[:3])).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = e[6]; s.render.resolution_y = width * 2 // 3; return
    c = json.loads((HERE / 'cams.json').read_text())['cams'][view]; u, v, z, yaw, pitch, roll, lf, ox, oy, _ = c['cam']; w, h = c['wh']; F = Vector((math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch))); S = Vector((math.sin(yaw), -math.cos(yaw), 0)); U = S.cross(F); cr, sr = math.cos(roll), math.sin(roll)
    right, up = S * cr + U * sr, U * cr - S * sr; cam.matrix_world = PLACE @ Matrix.Translation((u, v, z)) @ Matrix((right, up, -F)).transposed().to_4x4(); cam.data.lens = 36 * math.exp(lf) / w; cam.data.shift_x = -ox / w; cam.data.shift_y = oy / w; s.render.resolution_y = round(width * h / w)
def draw(out, views, far, colour=False):
    bpy.ops.wm.open_mainfile(filepath=str(HERE / ('far.blend' if far else 'part.blend'))); s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.light = 'STUDIO'; d.color_type = 'TEXTURE' if colour and not far else 'VERTEX' if far else 'SINGLE'; d.show_cavity = True; d.show_shadows = True; d.show_backface_culling = True; d.background_type = 'VIEWPORT'; d.background_color = (.3, .5, .9); s.render.film_transparent = False
    for i, v in enumerate(views): aim(cam, s, v, 1100); s.render.filepath = out.replace('.png', f'-{i}.png'); bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; draw(A[A.index('--out') + 1], [a for i, a in enumerate(A) if not a.startswith('--') and A[i - 1] != '--out'], '--far' in A, '--colour' in A)
