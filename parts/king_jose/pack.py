# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/king_jose/pack.py. Meshopt for the two GLB files; near.js has the decoder. Apart from build.py because the MacBook that builds has no gltf-transform."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; TOOL = str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'); total = 0
for f in (HERE / 'part.glb', HERE / 'figures.glb'):
    if b'EXT_meshopt_compression' not in f.read_bytes()[:400000]:
        tmp = f.with_suffix('.tmp.glb'); subprocess.run([TOOL, 'meshopt', str(f), str(tmp), '--level', 'high', '--quantize-position', '16', '--quantize-normal', '10', '--quantize-texcoord', '14'], check=True, capture_output=True); tmp.replace(f)
    total += f.stat().st_size / 1e6; print(f.name, round(f.stat().st_size / 1e6, 1), 'MB')
assert total <= 12.5, total
