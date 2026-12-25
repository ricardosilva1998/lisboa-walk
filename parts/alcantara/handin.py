# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hand-in lists parts/<place>/r34-files.txt of our three places: python3 parts/alcantara/handin.py [package site].  Which files are missing in the package: pack.py says it. Run again after every build."""
import hashlib, os, pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; os.chdir(ROOT); base = sys.argv[1] if len(sys.argv) > 1 else 'parts/sky/cache/w/r33go/.public/site'
out = subprocess.run([sys.executable, 'parts/alcantara/pack.py', base], env={**os.environ, 'PKG': 'pkg-list'}, capture_output=True, text=True, check=True).stdout; shutil.rmtree('parts/alcantara/cache/pkg-list')
files = next(l for l in out.splitlines() if 'files put in:' in l).split('put in: ')[1].split(', '); own = {n: [f'parts/{n}/place.json'] + [f for f in files if f.startswith(f'parts/{n}/') and f != f'parts/{n}/place.json'] for n in ('alcantara', 'rocha', 'junqueira')}
code = [f for f in own['alcantara'] if f.endswith('.js') and not f.endswith('/near.js')]; shared = code + [f for f in files if not any(f in v for v in own.values())]          # stretch.js and trees.js serve all three
assert all((ROOT / f).exists() for f in files) and all(len(v) > 3 for v in own.values())
for n, mine in own.items():
    rows = [f'{hashlib.sha256((ROOT / f).read_bytes()).hexdigest()[:12]}  {f}' for f in dict.fromkeys(mine + shared)]
    (ROOT / f'parts/{n}/r34-files.txt').write_text(f'# {n}, on {base.split("/.public")[0]} with the city {os.environ.get("CITY", "far")}. "{n}" goes into app/places.json. The files outside parts/{n}/ are shared by alcantara, rocha and junqueira. junqueira goes in together with maat and belem_river. sha256 (first 12)  file in the repo\n' + '\n'.join(rows) + '\n'); print(n, len(rows), 'files')
