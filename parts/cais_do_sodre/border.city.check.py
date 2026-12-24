# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Steps between our edge and the simple city, every half metre, by calculation. Also writes data/border-heights.json: our height at each point, for the far session.
uv run -q --with 'numpy<2.4' --with shapely --with scipy --with pyproj --with rasterio python parts/cais_do_sodre/border.city.check.py [mesh]      against far/tiles (what the walk loads); mesh: against far/cache/mesh.npz (the city session's work file)"""
import json, sys
import numpy as np, shapely
from shapely.geometry import Point, Polygon
import plan, tiles
LIMIT = .15      # a kerb of the simple city is 13 to 14 cm
def main(mesh):
    line = lambda f: Polygon(json.loads((plan.ROOT / f'parts/{f}/place.json').read_text())['outline'])
    o, square, b = line('cais_do_sodre'), line('comercio').buffer(.2), None; b = o.buffer(60).bounds
    if mesh: X = np.load(plan.ROOT / 'far/cache/mesh.npz')['X'].astype(float); m = X.mean(1); X = X[(m[:, 0] > b[0]) & (m[:, 0] < b[2]) & (m[:, 1] > b[1]) & (m[:, 1] < b[3])]
    else: X = tiles.read(b)[0]
    ours, city, e, rows, steps, bare = plan.Floor(np.load(plan.HERE / 'cache/ground.npz')['T0'].astype(float)), plan.Floor(X), o.exterior, [], [], 0
    houses, walls = shapely.union_all(list(plan.buildings().values())), 0
    for d in np.arange(0, e.length, .5):
        a, u = (np.array(e.interpolate(d + v).coords[0]) for v in (0, .05)); u = (u - a) / max(np.hypot(*(u - a)), 1e-9); w = np.array([-u[1], u[0]]) * .04; w = w if o.contains(Point(a + w)) else -w
        if square.contains(Point(a)): continue
        i, c = [float(z) for z in ours.at(a + w)], [float(z) for z in city.at(a - w)]
        if not i: continue
        rows.append([*a.round(2).tolist(), round(max(i), 3)]); bare += not c
        if any(houses.contains(Point(a + w * q)) for q in (-7.5, 7.5)): walls += 1; continue      # 30 cm to either side a house stands on the edge: nobody sees or walks this step
        if c: steps.append((min(abs(p - q) for p in i for q in c), *a.round(1).tolist()))      # nearest pair: the footbridge at (-551, -822) has three layers
    (plan.HERE / 'data/border-heights.json').write_text(json.dumps(dict(note='Edge of Cais do Sodre every 0.5 m, without the border to Praca do Comercio: [x, y, our height]', rows=rows), separators=(',', ':')))
    assert len(steps) > 2000, len(steps); steps.sort(reverse=True); bad = [s for s in steps if s[0] > LIMIT]
    print('mesh.npz' if mesh else 'tiles', len(steps), 'points, highest step %.1f cm at (%.1f, %.1f)' % (steps[0][0] * 100, *steps[0][1:]), '|', len(bad), f'over {LIMIT * 100:.0f} cm |', bare, 'points where the city has no ground |', walls, 'along house walls left out'); [print('  %.2f m at (%.1f, %.1f)' % s) for s in bad[:12]]; return bool(bad)
if __name__ == '__main__': sys.exit(main('mesh' in sys.argv))
