# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/martim_moniz/pack.py. Smaller number formats for normals and colours, no change to positions; three.js reads them without a decoder. Apart from build.py because the MacBook that builds has no gltf-transform."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; TOOL = str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'); size = {}
for n in ('part', 'plants', 'light'):
    f = HERE / f'{n}.glb'
    if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]:
        tmp = f.with_suffix('.tmp.glb'); subprocess.run([TOOL, 'quantize', str(f), str(tmp), '--pattern', '{NORMAL,COLOR_0}', '--quantize-normal', '8', '--quantize-color', '8'], check=True, capture_output=True); tmp.replace(f)
        subprocess.run([TOOL, 'weld', str(f), str(tmp)], check=True, capture_output=True); tmp.replace(f)      # the smaller formats leave many equal corners behind: 4 MB
    size[n] = f.stat().st_size / 1e6; print(f.name, round(size[n], 1), 'MB')
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'east')); import east_public; east_public.public(HERE / 'part.glb', HERE / 'part_public.glb')      # no real names online
assert size['part'] + size['plants'] <= 40 and size['light'] <= 3, size
