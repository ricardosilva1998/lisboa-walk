# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Church and fountain into a file of their own, so near.js can leave them out where houses hide them: part.blend -> square.glb, part.glb. Called by build.py; alone:
python3 tools/slot.py blender -b parts/alecrim/part.blend -P parts/alecrim/split.py"""
import pathlib
import bpy
HERE = pathlib.Path(__file__).resolve().parent
def split():
    all_ = [o for o in bpy.context.scene.objects if o.type == 'MESH']; down = [o for o in all_ if 'sao_paulo_' in o.name]; assert down and len(down) < len(all_)
    for name, l in (('square', down), ('part', [o for o in all_ if o not in down])):
        for o in all_: o.select_set(o in l)
        f = HERE / f'{name}.glb'; bpy.ops.export_scene.gltf(filepath=str(f), use_selection=True, export_format='GLB', export_apply=True, export_yup=True, export_image_format='WEBP', export_image_quality=84, export_tangents=False); print('GLB', f.name, len(l), 'objects', round(f.stat().st_size / 1e6, 2), 'MB', flush=True)
if __name__ == '__main__': split()
