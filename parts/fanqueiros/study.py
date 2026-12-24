# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua dos Fanqueiros: walls from the map (docs/city/baixa-fronts.json), eaves and pavement from the laser -> data/fronts.json
uv run -q --with rasterio --with pyproj python parts/fanqueiros/study.py        (data/floor.json comes from cache/ground.py)"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'tools')); from height import height
from lay import pave
D = json.loads((ROOT / 'docs/city/baixa-fronts.json').read_text())
N, S = -118.7, -647                                                # Figueira ends in the north, the houses on Rua da Alfândega in the south
F = []
def front(id, a, b, side, street): F.append(dict(id=str(id), a=a, b=b, side=side, street=street))
own = set()
for side in 'WE':
    for h in D['Rua dos Fanqueiros'][side]:
        p, q = sorted((h['from'], h['to']), key=lambda v: v[1])      # south, north
        if q[1] > N and p[1] > -129 and side == 'W' or q[1] > N + .5: continue      # Figueira's S1 and E5
        own.add(h['id']); front(h['id'], *((p, q) if side == 'W' else (q, p)), side, 'F')
for i, (p, q) in enumerate(((-361, -345.6), (-378, -361), (-394.4, -378))): front(f'nicolau{i}', [172.55 - (-345.6 - p) * .009, p], [172.55 - (-345.6 - q) * .009, q], 'W', 'F')      # the block round the church of São Nicolau: missing in the list, seen in the laser
for st, v in D.items():
    if not st.startswith(('Rua de Santa Justa', 'Rua da Assunção', 'Rua da Vitória', 'Rua de São Nicolau', 'Rua da Conceição', 'Rua de São Julião', 'Rua do Comércio')): continue
    for side, L in v.items():
        for h in L:
            if h['id'] not in own: continue
            p, q = sorted((h['from'], h['to'])); front(f"{h['id']}{side.lower()}", *((p, q) if side == 'N' else (q, p)), side, st)
front('nicolaun', [158.5, -345.4], [172.55, -345.6], 'S', 'Rua da Vitória')
# laser: eave = roof surface 1 to 2 m behind the wall
P, k = [], []
for i, f in enumerate(F):
    a, b = np.array(f['a'], float), np.array(f['b'], float); L = np.hypot(*(b - a)); u = (b - a) / L; n = np.array([u[1], -u[0]])      # out of the wall
    f['L'] = round(float(L), 2)
    for t in np.linspace(.12, .88, 9): P += [a + u * L * t - n * 1.2]; k += [(i, 'roof')]
g, s = height([p[0] for p in P], [p[1] for p in P])
for i, f in enumerate(F):
    r = [s[j] for j, q in enumerate(k) if q == (i, 'roof')]; f['roof'] = round(float(np.nanpercentile(r, 60)), 2)
    a, b = np.array(f['a']), np.array(f['b']); u = (b - a) / np.hypot(*(b - a)); out = np.array([u[1], -u[0]]) * .3; m = max(2, round(f['L'] / 4) + 1); f['z'] = [round(pave(*(a + (b - a) * t + out)), 3) for t in np.linspace(0, 1, m)]      # the pavement as built (lay.py)
# a wall that climbs over 1.6 m along its foot is built in pieces, each on its own level (stairs of Santa Justa)
G = []
for f in F:
    f['own'] = f['id'].rstrip('ns') if f['street'] != 'F' else ''; m = max(1, int(np.ceil((max(f['z']) - min(f['z'])) / 1.6))); a, b = np.array(f['a']), np.array(f['b'])
    if m == 1: G.append(f); continue
    for i in range(m):
        p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; z = np.interp(np.linspace(i / m, (i + 1) / m, 4), np.linspace(0, 1, len(f['z'])), f['z']); G.append({**f, 'id': f"{f['id']}_{i}", 'a': p.round(2).tolist(), 'b': q.round(2).tolist(), 'L': round(f['L'] / m, 2), 'z': z.round(3).tolist()})
F = G
(HERE / 'data/fronts.json').write_text(json.dumps(F, ensure_ascii=False, indent=0))
for f in F: print(f"{f['id']:12} {f['side']} {f['street'][:16]:16} L {f['L']:5.1f}  y {f['a'][1]:7.1f}  roof {f['roof']:6.2f}  over the street {f['roof'] - max(f['z']):5.1f}  z {f['z']}")
