# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After street.py: python3 parts/alfama/street_pack.py. cache/street_raw.glb -> street.glb in one move, so that a page never loads half a file. Smaller number formats, way of se_pack.py; positions stay exact, patches lie only millimetres in front of the wall."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parents[1] / (sys.argv[1] if len(sys.argv) > 1 else 'alfama'); raw = HERE / 'cache/street_raw.glb'; f = HERE / 'street.glb'; tmp = HERE / 'cache/street_tmp.glb'
subprocess.run([str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'), 'quantize', str(raw), str(tmp), '--pattern', '{NORMAL,TEXCOORD_0,COLOR_0}', '--quantize-normal', '8', '--quantize-texcoord', '16', '--quantize-color', '8'], check=True); subprocess.run([str(HERE.parent.parent / 'node_modules/.bin/gltf-transform'), 'weld', str(tmp), str(tmp)], check=True); tmp.replace(f)      # weld: only points equal in everything become one
size = f.stat().st_size/1e6; print(round(size, 2), 'MB'); assert size < (4.5 if HERE.name == 'alfama' else 9), size
