# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small street things of Rossio: the three flower kiosks (kiosks.py) and the rest (things.py).
python3 tools/slot.py blender -b --factory-startup -P parts/street/build.py [-- --textures --next]
Writes part.blend and part.glb. Textures: tex.py, kiosks_tex.py and things_tex.py through uv, remade when missing or asked for."""
import json, pathlib, struct, subprocess, sys
D = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
import bpy, kit, kiosks, things

def main():
    for script, first in (('tex.py', 'alu_orm.webp'), ('kiosks_tex.py', 'kiosk_atlas.json'), ('things_tex.py', 'things_atlas.json')):
        if '--textures' in sys.argv or not (D / 'tex' / first).exists(): subprocess.run(['uv', 'run', '-q', '--with', 'numpy', '--with', 'pillow', 'python', str(D / script)], check=True)
    kit.start(); kiosks.build()
    things.build(kit.paving([(x, y) for x in range(-12, 24, 4) for y in (-85, -66, -93)]))
    bpy.context.view_layer.update()
    out = D / 'cache' / 'next' if '--next' in sys.argv else D; out.mkdir(parents=True, exist_ok=True)      # --next: build beside the live files, swap later
    bpy.ops.export_scene.gltf(filepath=str(out / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_all_vertex_colors=False, export_attributes=False)
    bpy.ops.wm.save_as_mainfile(filepath=str(out / 'part.blend'), compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
    tris, unique = 0, {}
    for ob in kit.top.objects:
        me = ob.data; me.calc_loop_triangles(); tris += len(me.loop_triangles); unique[me.name] = len(me.loop_triangles)
        assert all(.7 < s < 1.3 for s in ob.scale), ob.name
        if max(ob.dimensions) > 1.02:
            assert 'lightmap' in me.uv_layers and all(-1e-4 <= c <= 1.0001 for u in me.uv_layers['lightmap'].uv for c in u.vector), (ob.name, tuple(ob.dimensions))
            use, two = kit.overlap(me); print(f'{ob.name:28s} {len(me.loop_triangles):6d} tris, lightmap {use:.0%} used, {two:.2%} double'); assert two < .002, (ob.name, two)
    print('unique meshes', sum(unique.values()), dict(sorted(unique.items(), key=lambda t: -t[1])[:16]))
    for im in bpy.data.images: assert not im.size[0] or all(s & (s - 1) == 0 for s in im.size), (im.name, im.size[:])
    raw = (out / 'part.glb').read_bytes(); js = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]]); mb = len(raw) / 1e6
    assert all('COLOR_0' in p['attributes'] for m in js['meshes'] for p in m['primitives'] if 'paint' in js['materials'][p['material']]['name'])
    print(f'STREET {tris} triangles, {mb:.2f} MB, {len(js["images"])} images')
    if out == D: subprocess.run(['uv', 'run', '-q', '--with', 'pillow', 'python', str(D / 'public.py')], check=True)      # part_public.glb: no metro letter online
    assert tris <= 60_000 and mb <= 7, (tris, mb)

if __name__ == '__main__': main()
