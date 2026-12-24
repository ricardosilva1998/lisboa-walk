# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# Puts the metro on a private copy of the online package (cache/site, made once from the package given). python3 build.py [package site]
import json, pathlib, shutil, subprocess, sys
T = pathlib.Path(__file__).parent; R = T.parent.parent; S = T / 'cache/site'
if not S.exists(): S.parent.mkdir(exist_ok=True); subprocess.run(['cp', '-cR', str(R / (sys.argv[1] if len(sys.argv) > 1 else 'parts/sky/cache/w/r34w3o/.public/site')), str(S)], check=True)
for d in ('metro', 'metro_rossio'): shutil.copytree(R / 'parts' / d, S / 'parts' / d, dirs_exist_ok=True)
shutil.rmtree(S / 'parts/metro_trial', ignore_errors=True)
for f in ('app/game.js', 'app/town.js', 'app/metro.js', 'menu/menu.js', 'menu/controls.js'): shutil.copy(T / 'next' / f, S / f)
p = S / 'app/places.json'; names = json.loads(p.read_text()); l = names if isinstance(names, list) else names['places']
l[:] = [n for n in l if n != 'metro_trial' and n != 'metro_rossio'] + ['metro_rossio']; p.write_text(json.dumps(names))
print('built')
