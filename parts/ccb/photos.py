# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of the CCB and the Praça do Império from Wikimedia Commons, for looking only. Uses the shared queue of docs/city/photos.py.
python3 parts/ccb/photos.py list [<category>...] | get <n>... [--w 500]    list in photos/ccb.json (title, date, licence, author, w, h, x, y of the camera, category, thumb); pictures in reference/refs/ccb-<n>.jpg (not in git)"""
import importlib.util, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('commons', ROOT / 'docs/city/photos.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
P.HERE = HERE; P.AREAS = {'ccb': ['Centro Cultural de Belém', 'Praça do Império (Lisbon)', 'Jardim da Praça do Império', 'Fonte Luminosa (Praça do Império)', 'Museu Coleção Berardo', 'Views of Centro Cultural de Belém', 'Avenida Brasília (Lisbon)', 'Belém train station']}
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'list':
        (HERE / 'photos').mkdir(exist_ok=True)
        if a[1:]: P.AREAS['ccb'] = a[1:]
        P.listing('ccb', words=('',), cap=300)
    else:
        want = int(a[a.index('--w') + 1]) if '--w' in a else 1280; a = a[:a.index('--w')] if '--w' in a else a
        rows = json.loads((HERE / 'photos/ccb.json').read_text())
        for n in map(int, a[1:]):
            r = rows[n]; w = next((s for s in (1920, 1280, 960, 500) if s <= want and s < r[4]), 500); f = ROOT / f'reference/refs/ccb-{n}{"-s" if w == 500 else ""}.jpg'
            if not f.exists(): f.write_bytes(P.fetch(re.sub(r'/\d+px-', f'/{w}px-', r[9])))
            print(f.name, *r[:4], flush=True)
