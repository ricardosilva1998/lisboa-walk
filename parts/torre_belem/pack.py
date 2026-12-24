# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/torre_belem/pack.py. lean.mjs takes out what nobody can see and writes floor.glb; then meshopt (near.js and the walk have the decoder). The raw file stays in cache/ for glb.py.
Then: node parts/torre_belem/floors.mjs   (floor.json, eyes.json, checks the floor). Apart from build.py because the MacBook that builds has no gltf-transform."""
import pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; TOOL = str(ROOT / 'node_modules/.bin/gltf-transform'); f = HERE / 'part.glb'; raw = HERE / 'cache/part-raw.glb'; lean, ground = HERE / 'cache/lean.glb', HERE / 'cache/ground.glb'
if b'EXT_meshopt_compression' not in f.read_bytes()[:400000]: shutil.copy(f, raw)
subprocess.run(['node', str(HERE / 'lean.mjs'), str(raw), str(lean), str(ground)], check=True)
for a, b in ((lean, f), (ground, HERE / 'floor.glb')):
    tmp = b.with_suffix('.tmp.glb'); subprocess.run([TOOL, 'meshopt', str(a), str(tmp), '--level', 'high', '--quantize-position', '16', '--quantize-normal', '10', '--quantize-texcoord', '14'], check=True, capture_output=True); tmp.replace(b); a.unlink()
    size = b.stat().st_size / 1e6; print(b.name, round(size, 2), 'MB'); assert size <= 20, size
