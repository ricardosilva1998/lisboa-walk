# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Alfama's river front from Wikimedia Commons, for looking only. Uses the shared queue of docs/city/photos.py.
python3 parts/terreiro_do_trigo/photos.py list [<category>...] | get <n>... [--w 500]    list in photos/trigo.json (title, date, licence, author, w, h, x, y of the camera, category, thumb); pictures in reference/refs/trigo-<n>.jpg (not in git)"""
import importlib.util, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('commons', ROOT / 'docs/city/photos.py'); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
P.HERE = HERE; P.AREAS = {'trigo': ["Chafariz d'El-Rei", "Palacete do Chafariz d'El-Rei", 'Terminal de Cruzeiros de Lisboa', 'Museu do Fado', 'Largo do Chafariz de Dentro', 'Doca do Terreiro do Trigo', 'Terreiro do Trigo', 'Rua do Cais de Santarém', 'Rua do Jardim do Tabaco', 'Rua do Terreiro do Trigo']}
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'check': P.check()
    elif a[0] == 'list':
        (HERE / 'photos').mkdir(exist_ok=True)
        if a[1:]: P.AREAS['trigo'] = a[1:]
        P.listing('trigo', words=('',), cap=300)
    else:
        want = int(a[a.index('--w') + 1]) if '--w' in a else 1280; a = a[:a.index('--w')] if '--w' in a else a
        rows = json.loads((HERE / 'photos/trigo.json').read_text())
        for n in map(int, a[1:]):
            r = rows[n]; w = next((s for s in (1920, 1280, 960, 500) if s <= want and s < r[4]), 500); f = ROOT / f'reference/refs/trigo-{n}{"-s" if w == 500 else ""}.jpg'
            if not f.exists(): f.write_bytes(P.fetch(re.sub(r'/\d+px-', f'/{w}px-', r[9])))
            print(f.name, *r[:4], flush=True)
