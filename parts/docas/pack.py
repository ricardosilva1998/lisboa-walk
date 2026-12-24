# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/docas/pack.py. Meshopt for part.glb (30 to about 10 MB); near.js has the decoder. The raw file stays in cache/.
Apart from build.py because the MacBook that builds has no gltf-transform."""
import pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent; TOOL = str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'); f = HERE / 'part.glb'; raw = HERE / 'cache/part-raw.glb'; raw.parent.mkdir(exist_ok=True)
if b'EXT_meshopt_compression' not in f.read_bytes()[:400000]:
    tmp = f.with_suffix('.tmp.glb'); shutil.copy(f, raw); subprocess.run([TOOL, 'meshopt', str(f), str(tmp), '--level', 'high', '--quantize-position', '16', '--quantize-normal', '10', '--quantize-texcoord', '14'], check=True, capture_output=True); tmp.replace(f)
size = f.stat().st_size / 1e6; print(f.name, round(size, 1), 'MB'); assert size <= 20, size
