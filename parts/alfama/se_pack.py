# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After se_build.py: python3 parts/alfama/se_pack.py. Smaller number formats for the shapes, as parts/arch/pack.py does; three.js reads them without a decoder. Apart from se_build.py because the MacBook that builds has no gltf-transform."""
import pathlib, subprocess
HERE = pathlib.Path(__file__).resolve().parent; TOOL = str(HERE.parent.parent / 'node_modules/.bin/gltf-transform')
for f, most in ((HERE / 'se.glb', 14.5), (HERE / 'se_far.glb', .8)):
    new = f.with_name(f.stem + '.new.glb')      # a fresh build: put it in place only while no picture run (city.sh) is loading the old one
    if new.exists(): assert 'parts/alfama/city.sh' not in subprocess.run(['ps', '-axo', 'command'], capture_output=True, text=True).stdout, 'a picture run is loading the Sé: try again when it has ended'; assert int.from_bytes(new.read_bytes()[8:12], 'little') == new.stat().st_size, 'the build is still writing'; new.replace(f)
    if b'KHR_mesh_quantization' not in f.read_bytes()[:400000]:
        tmp = f.with_suffix('.tmp.glb'); subprocess.run([TOOL, 'quantize', str(f), str(tmp), '--quantize-position', '16', '--quantize-normal', '8', '--quantize-texcoord', '16'], check=True, capture_output=True); tmp.replace(f)
    size = f.stat().st_size / 1e6; print(f.name, round(size, 2), 'MB'); assert size <= most, (f.name, size)
