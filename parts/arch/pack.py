# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/arch/pack.py. Smaller number formats for the shapes, as parts/king_jose/pack.py does; three.js reads them without a decoder. Apart from build.py because the MacBook that builds has no gltf-transform."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; TOOL = str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'); total = 0
for f in (HERE / 'cache/part.glb',):
    if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]:
        tmp = f.with_suffix('.tmp.glb'); subprocess.run([TOOL, 'quantize', str(f), str(tmp), '--quantize-position', '16', '--quantize-normal', '10', '--quantize-texcoord', '14'], check=True, capture_output=True); tmp.replace(f)
    total += f.stat().st_size / 1e6; print(f.name, round(f.stat().st_size / 1e6, 1), 'MB')
assert total <= 20, total
