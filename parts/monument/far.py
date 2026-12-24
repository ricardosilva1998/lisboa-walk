# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The monument for everybody beyond 150 m and while the real one loads: part.glb thinned and with small pictures.
python3 parts/monument/one.py blender -b --factory-startup --python-exit-code 1 -P parts/monument/far.py [-- in.glb]   -> part_far.glb (at most 40,000 triangles; 2 MB after the release's packing, `cache/packed.sh`)"""
import pathlib, sys
import bpy
HERE = pathlib.Path(__file__).resolve().parent; SRC = HERE / (sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else 'part.glb'); OUT = HERE / 'part_far.glb'
KEEP = dict(capital=.14, carving=.1, column=.3, figures=.1, pedestal=.35, letters=.1, wreath=.15, victories=.13, king=.17, justice=.085, fortitude=.085, prudence=.085, temperance=.085)      # share of the triangles left; what is not named stays whole
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=str(SRC)); total = 0
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    n = o.name.split('_', 1)[1].split('.')[0]
    if n == 'weeds': bpy.data.objects.remove(o); continue
    if n in KEEP: m = o.modifiers.new('thin', 'DECIMATE'); m.ratio = KEEP[n]; m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='thin')
    o.data.calc_loop_triangles(); k = len(o.data.loop_triangles); total += k; print(n, k)
for i in bpy.data.images:
    if i.size[0] > 256: f = 256 if any(s in i.name for s in ('marble', 'mon_', 'victory', 'king', 'plants', 'apron')) else max(256, i.size[0] // 4 if i.size[0] > 2048 else i.size[0] // 2); i.scale(f, round(f * i.size[1] / i.size[0]))
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format='GLB', export_image_format='WEBP', export_image_quality=70, export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
mb = OUT.stat().st_size / 1e6; print('FAR', total, 'triangles', round(mb, 2), 'MB'); assert total <= 40000 and mb <= 3.6, 'over budget'
