# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Build and look in one job: builds (unless --keep) and draws flat quick pictures from photo cameras or free places, into parts/maat/cache/look/.
python3 tools/slot.py blender -b --factory-startup -P parts/maat/look.py -- --far --views 028 092 "160,-60,5>165,20,0@28"      free view: u,v,z of the eye > of the target @ lens in mm"""
import json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); i = sys.argv.index('--views'); views = [a for a in sys.argv[i + 1:] if a != '--keep']; keep = '--keep' in sys.argv; del sys.argv[i:]
import build
if keep: bpy.ops.wm.open_mainfile(filepath=str(HERE / f'{build.NAME}.blend'))
else: build.main()
s = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; J = json.loads((HERE / 'cams.json').read_text()); out = HERE / 'cache/look'; out.mkdir(exist_ok=True)
s.render.engine = 'BLENDER_WORKBENCH'; d = s.display.shading; d.light = 'STUDIO'; d.color_type = 'VERTEX' if build.FAR else 'MATERIAL'; d.show_cavity = True; d.show_backface_culling = True; d.show_shadows = False; d.background_type = 'VIEWPORT'; d.background_color = (.3, .5, .9)
s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'JPEG'; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 3000
for n, v in enumerate(views):
    if v in J:
        c = J[v]; u, w, z, h, p, r, f = c['cam']; h, p, r = (math.radians(a) for a in (h, p, r)); F = Vector((math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p))); S = Vector((math.sin(h), -math.cos(h), 0)); D = F.cross(S); right, down = S * math.cos(r) + D * math.sin(r), D * math.cos(r) - S * math.sin(r)
        M = Matrix.Translation((u, w, z)) @ Matrix((right, -down, -F)).transposed().to_4x4(); cam.data.lens = 36 * f / c['w']; size = (1280, round(1280 * c['h'] / c['w'])); name = v
    else:
        e, t = v.split('>'); t, mm = t.split('@'); e, t = (Vector([float(a) for a in q.split(',')]) for q in (e, t)); M = Matrix.Translation(e) @ (t - e).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = float(mm); size = (1280, 800); name = f'free{n}'
    cam.matrix_world = build.PLACE @ M; s.render.resolution_x, s.render.resolution_y = size; s.render.filepath = str(out / f'{name}.jpg'); bpy.ops.render.render(write_still=True)
