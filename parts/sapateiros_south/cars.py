# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where cars are parked: along the west kerb, facing south, with gaps, heights and slope from the finished floor -> data/cars.json of this part and of parts/crucifixo.
uv run -q --with numpy python parts/sapateiros_south/cars.py      after both builds. Photos baixa-grid 450, 463 (Sapateiros), 565 (Crucifixo)"""
import json, pathlib, random
import numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; COLOURS = ['silver', 'silver', 'white', 'white', 'grey', 'grey', 'black', 'blue', 'red']
# stretches between crossings, 6 m free at every corner; x range of the road; kerb to the car's middle
PLACES = dict(sapateiros_south=([(-204, -248), (-270, -315), (-367, -396), (-447, -473)], (-12, 5)), crucifixo=([(-376, -406), (-430, -484)], (-87, -75)))
def cross(T, y):      # the road surface cut at y: [x, z] along the cut
    lo, hi = T[:, :, 1].min(1), T[:, :, 1].max(1); out = []
    for t in T[(lo < y) & (hi > y)]:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (a[1] - y)*(b[1] - y) < 0: s = (y - a[1])/(b[1] - a[1]); out.append(a[[0, 2]] + s*(b - a)[[0, 2]])
    return np.array(out)
for place, (stretches, (x0, x1)) in PLACES.items():
    F = np.load(R / f'parts/{place}/cache/floors.npz'); T = F['T'][F['M'] == 'sett'].astype(float); c = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[(c[:, 0] > x0) & (c[:, 0] < x1) & (np.abs(n[:, 2]) > .7*np.linalg.norm(n, axis=1))]; r = random.Random(23); out = []
    def spot(y): q = cross(T, y); q = q[np.argsort(q[:, 0])]; x = q[0, 0] + 1.02; return x, float(np.interp(x, q[:, 0], q[:, 1])), q[-1, 0] - q[0, 0]
    for top, bottom in stretches:
        y = top - 2.1
        while y - 2.1 > bottom:
            if r.random() > .3:
                (xa, za, wide), (xb, zb, _), (x, z, _) = spot(y + 1.3), spot(y - 1.3), spot(y); assert wide > 4, (place, y, wide); d = np.array([xb - xa, -2.6]); L = np.hypot(*d); colour = r.choice([k for k in COLOURS if not out or k != out[-1][6]])
                out.append([round(x + r.uniform(-.04, .06), 2), round(y, 2), round((za + zb)/2, 3), round(d[0]/L, 4), round(d[1]/L, 4), round((zb - za)/L, 4), colour])
            y -= r.uniform(4.75, 5.4)
    free = [i for i in range(1, len(out) - 1) if min(abs(out[i][1] - out[k][1]) for k in (i - 1, i + 1)) > 5.0]; i = min(free, key=lambda i: abs(i - len(out)*.4)); out[i][6] = 'van'; out[i][0] = round(out[i][0] + .07, 2)      # one white van a street, where 5 m are free to both neighbours
    (R / f'parts/{place}/data/cars.json').write_text(json.dumps(out)); print(place, len(out), 'cars, van at', out[i][:2], out[0], out[-1])
