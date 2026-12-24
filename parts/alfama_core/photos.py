# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Alfama's lanes from Wikimedia Commons, for looking only. Uses the shared queue of docs/city/photos.py.
python3 parts/alfama_core/photos.py list [<category>...] | get <n>... [--w 500]    list in photos/core.json (title, date, licence, author, w, h, x, y of the camera, category, thumb); pictures in reference/refs/alfama-core-<n>.jpg (not in git)"""
import importlib.util, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('commons', ROOT / 'docs/city/photos.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
P.HERE = HERE; P.AREAS = {'core': ['Rua de São Miguel (Lisbon)', 'Largo de São Miguel (Lisbon)', 'Igreja de São Miguel (Lisbon)', 'Rua dos Remédios (Lisbon)', 'Rua de São Pedro (Lisbon)', 'Rua da Regueira (Lisbon)', 'Beco do Carneiro', 'Largo de Santo Estêvão (Lisbon)', 'Igreja de Santo Estêvão (Lisbon)', 'Escadinhas de Santo Estêvão', 'Streets in Alfama', 'Becos of Alfama', 'Rua Norberto de Araújo', 'Largo de São Rafael', 'Rua da Judiaria (Lisbon)']}
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'check': P.check()
    elif a[0] == 'list':
        (HERE / 'photos').mkdir(exist_ok=True)
        if a[1:]: P.AREAS['core'] = a[1:]
        P.listing('core', words=('',), cap=300)
    else:
        want = int(a[a.index('--w') + 1]) if '--w' in a else 1280; a = a[:a.index('--w')] if '--w' in a else a
        rows = json.loads((HERE / 'photos/core.json').read_text())
        for n in map(int, a[1:]):
            r = rows[n]; w = next((s for s in (1920, 1280, 960, 500) if s <= want and s < r[4]), 500); f = ROOT / f'reference/refs/alfama-core-{n}{"-s" if w == 500 else ""}.jpg'
            if not f.exists(): f.write_bytes(P.fetch(re.sub(r'/\d+px-', f'/{w}px-', r[9])))
            print(f.name, *r[:4], flush=True)
