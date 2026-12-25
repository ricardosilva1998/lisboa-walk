# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Senhora do Monte from Wikimedia Commons, for looking only: python3 parts/monte/photos.py <n>... [--w 1280]. Numbers as in docs/city/photos/graca.json; pictures in reference/refs/monte/<n>.jpg (not in git)"""
import importlib.util, json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; spec = importlib.util.spec_from_file_location('commons', ROOT / 'docs/city/photos.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
a = sys.argv[1:]; want = int(a[a.index('--w') + 1]) if '--w' in a else 1280; a = a[:a.index('--w')] if '--w' in a else a; rows = json.loads((ROOT / 'docs/city/photos/graca.json').read_text())
for n in map(int, a):
    r = rows[n]; w = next((s for s in (1920, 1280, 960, 500) if s <= want and s < r[4]), 500); f = ROOT / f'reference/refs/monte/{n}.jpg'
    if not f.exists(): f.write_bytes(P.fetch(re.sub(r'/\d+px-', f'/{w}px-', r[9])))
    print(n, r[0][5:70], r[1], r[2], r[3], r[6:8], flush=True)
