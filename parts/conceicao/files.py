# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""List for sky of every file a package lacks for our seven places: python3 parts/conceicao/files.py <our checked copy, .../site> > parts/conceicao/r33-files.txt
Roof lists depend on the neighbours in the package, so those of the checked copy are kept in parts/conceicao/r33set/ and listed from there. Stops when the folder and the copy differ."""
import hashlib, pathlib, shutil, sys
R = pathlib.Path(__file__).resolve().parents[2]; T = pathlib.Path(sys.argv[1]).resolve(); sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:12]
P = 'conceicao_west conceicao_east juliao_middle nicolau_west nicolau_east rua_comercio_west rua_comercio_east'.split(); L = []
for q in P:
    for f in ('place.json', 'near.js', 'floor.glb', 'part.glb', 'data/houses.json', 'data/walls.json', 'data/roofs.json'):
        a, b = R / 'parts' / q / f, T / 'parts' / q / f
        if f.endswith('roofs.json') and sha(a) != sha(b):
            a = R / 'parts/conceicao/r33set' / q / 'roofs.json'; a.parent.mkdir(parents=True, exist_ok=True); shutil.copy(b, a)
        L.append((a, b))
L += [(R / f, T / f) for f in ('parts/conceicao/street.js', 'parts/windows/haberdasher.js', 'parts/roofs/roofs.js')]
print('# Conceição for r33: every file r33g lacks (sha256, first 12). Entries for app/places.json, in this order, after the places of r33g:', *P)
print('# Also needed: far-2200 as the city, Crucifixo version A, sky\'s app/town.js with the strip, app/walls.json made anew. House files stay as in r33g.')
for a, b in L:
    assert sha(a) == sha(b), f'{a} is not what was checked in {b}'
    x, y = a.relative_to(R), b.relative_to(T); print(sha(a), '', x, *([] if x == y else ['->', y]))
