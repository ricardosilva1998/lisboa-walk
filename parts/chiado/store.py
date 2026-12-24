# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sides of the Armazéns do Chiado that armazens.glb does not have: Rua do Crucifixo (east, 93 m) and the lower end of Rua Nova do Almada (west, 31 m), as fronts for rows.js -> data/store.json.
Line: OSM way 96321698. Street heights and height of the walls: laser (parts/crucifixo/cache/scan.npz). Windows and shops are invented, we have no photo of these sides.
uv run -q --with numpy python parts/chiado/store.py"""
import json, math, pathlib
import numpy as np
H = pathlib.Path(__file__).resolve().parent; g = np.load(H.parent / 'crucifixo/cache/scan.npz')['ground']
def at(x, y): i, j = int((y + 520) * 2), int((x + 135) * 2); return float(np.median(g[i-1:i+2, j-1:j+2]))
EAST = [(-85.3, -346.2), (-84.1, -328.9), (-82.85, -311.8), (-81.4, -291.2), (-79.9, -270.7), (-78.6, -253.0)]; WEST = [(-115.47, -313.28), (-116.3, -329.2), (-117.1, -344.5)]; out = []
def add(id, a, b, off, **k):
    L = math.dist(a, b); u = ((b[0]-a[0])/L, (b[1]-a[1])/L); z = [at(a[0]+u[0]*t+u[1]*off, a[1]+u[1]*t-u[0]*off) for t in np.linspace(.6, L-.6, 9)]; z = [round(float(np.median(z[max(0, i-1):i+2])), 2) for i in range(9)]
    out.append(dict(id=id, a=a, b=b, z=z, plaster='f0f2e0', stone='d6c8b8', joinery='green', age='fresh', wear=.12, ac=0, pipe=1, **k))
F = [[4.55, 'fr', 'e', 'bars'], [8.2, 're', 'e', 'bars'], [11.8, 're', None, 'bars'], [15.4, 're', None, 'bars'], [19.0, 're', None, 'bars'], [22.6, 'sg', None, 'bars']]
for i, (a, b) in enumerate(zip(EAST, EAST[1:])): add(f'store_e{i}', a, b, 1.3, base=.65, top=27., floors=F, pitch=3.4, corner=[i == 0, False])
for i, (a, b) in enumerate(zip(WEST, WEST[1:])): base = (12.1, 10.3)[i]; add(f'store_w{i}', a, b, 1.5, base=base, top=29.4, floors=[[round(17-base, 2), 're', 'e', 'bars'], [round(22-base, 2), 'fr', 'e', 'bars']], pitch=3.7, deep=8., corner=[False, i == 1])
out[0]['z'][0] = 1.3      # south end: the steps of the lane begin here, baixa's pavement is 1.17 at y -345
(H / 'data/store.json').write_text('[\n' + ',\n'.join(json.dumps(f) for f in out) + '\n]\n'); [print(f['id'], f['z']) for f in out]
