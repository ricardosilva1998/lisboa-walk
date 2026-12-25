# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# Puts the metro on a private copy of the published 11.2 package (cache/site, made once from the package given). python3 build.py [package site [next folder]]
import json, pathlib, shutil, subprocess, sys
T = pathlib.Path(__file__).parent; R = T.parent.parent; N = T / (sys.argv[2] if len(sys.argv) > 2 else 'next'); S = T / ('cache/site' + N.name[4:])
if not S.exists(): S.parent.mkdir(exist_ok=True); subprocess.run(['cp', '-cR', str(R / (sys.argv[1] if len(sys.argv) > 1 else 'parts/sky/cache/w/r34w8p/.public/site')), str(S)], check=True)
for d in ('metro', 'metro_rossio', 'vehicles/metro'): shutil.copytree(R / 'parts' / d, S / 'parts' / d, dirs_exist_ok=True, ignore=shutil.ignore_patterns('*.md', '*.jpg', '*.patch', '*.check.mjs', 'near_metro_rossio.js'))
shutil.rmtree(S / 'parts/metro_trial', ignore_errors=True)
for f in ('app/game.js', 'app/town.js', 'app/metro.js', 'menu/menu.js', 'menu/controls.js'): shutil.copy(N / f, S / f)
p = S / 'app/places.json'; names = json.loads(p.read_text()); l = names if isinstance(names, list) else names['places']
l[:] = [n for n in l if n != 'metro_trial' and n != 'metro_rossio'] + ['metro_rossio']; p.write_text(json.dumps(names))
print('built')
