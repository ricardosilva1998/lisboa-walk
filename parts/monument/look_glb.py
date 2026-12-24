# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of a finished monument glb in the light of tools/render.py, several views in one Blender start (the browser stand-in while the browser is closed).
python3 parts/monument/one.py blender -b --factory-startup -P parts/monument/look_glb.py -- <file.glb> <folder> name:x,y,z,lookx,looky,lookz,upright angle,width,height[,ev] ...
Metres as in the glb (paving 0, z up). A .blend works too; floor:x,y,z before the views lays a plain floor."""
import math, pathlib, sys
i = sys.argv.index('--'); GLB, OUT, *VIEWS = sys.argv[i + 1:]; FLOOR = [float(q) for q in VIEWS.pop(0)[6:].split(',')] if VIEWS[0].startswith('floor:') else None; sys.argv[i + 1:] = ['--out', 'unused.png', '--parts', '', '--seconds', '40', '--samples', '64']
P = pathlib.Path(__file__).resolve().parents[2] / 'tools/render.py'; src = P.read_text(); end = 'bpy.ops.render.render(write_still=True)'; assert src.count(end) == 1, 'tools/render.py has changed'
__file__ = str(P); exec(compile(src[:src.index(end)], str(P), 'exec'), globals())      # in our own names: s, r, v, cam are used below
if GLB.endswith('.blend'):      # a packed glb does not open in Blender: show the file it came from, on a plain floor
    with bpy.data.libraries.load(str(pathlib.Path(GLB).resolve())) as (A, B): B.collections = A.collections
    [s.collection.children.link(k) for k in B.collections if k and not any(k.name in h.children for h in B.collections if h)]
else: bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(GLB).resolve()))
if FLOOR: bpy.ops.mesh.primitive_plane_add(size=300, location=FLOOR)
base = v.exposure
for view in VIEWS:
    name, n = view.split(':'); n = [float(t) for t in n.split(',')]; at, to, angle, wide, high = Vector(n[:3]), Vector(n[3:6]), n[6], int(n[7]), int(n[8])
    cam.location = at; cam.rotation_euler = (to - at).to_track_quat('-Z', 'Y').to_euler(); cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 24; cam.data.lens = 12 / math.tan(math.radians(angle) / 2)
    r.resolution_x, r.resolution_y = wide, high; v.exposure = base + (n[9] if len(n) > 9 else 0); r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = str(pathlib.Path(OUT).resolve() / f'{name}.jpg')
    bpy.ops.render.render(write_still=True); print('RENDERED', name, flush=True)
