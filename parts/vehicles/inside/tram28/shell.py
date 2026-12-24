# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near tram without its present inside, for look.mjs and check.mjs: python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram28/shell.py ; writes cache/inside/tram28/shell.glb. This is the split tram.py needs: inside(B) as an object of its own, `inside_0`"""
import pathlib, sys
VEH = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(VEH))
import bpy, kit, tram as T, tram_run as R
T.inside = lambda M: None
bpy.ops.wm.read_factory_settings(use_empty=True); kit.MATS.clear(); R.materials(); c = bpy.data.collections.new('near'); bpy.context.scene.collection.children.link(c); R.build(c, 0)
f = VEH / 'cache/inside/tram28/shell.glb'; f.parent.mkdir(parents=True, exist_ok=True)
for x in bpy.data.objects: x.select_set(True)
bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_yup=True, export_extras=True, export_image_format='AUTO', export_apply=False, export_animations=False); R.dark(f); kit.pack(f); print('SHELL', f.stat().st_size)
