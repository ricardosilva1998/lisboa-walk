# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Walks Rua do Carmo on the floor that carries the walking (floor_light.glb) and on the full one: every 10 cm along the axis and both pavements, and along the seams.
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/carmo_streets/check.py      after every build of the ground"""
import json, sys
import numpy as np, shapely
from glb import height, tris
from ground import _lift, HERE, ROOT, L, at, half, chiado, city, sp
walk = json.loads((HERE / 'data/walk.json').read_text()); bad = []; mine = shapely.Polygon(walk['floor']).buffer(-.02)      # past the upper end the floor is Chiado's
def floor(name, want=None): return np.concatenate([t for _, m, t in tris(HERE / name, (-130, -290, -40, -85)) if m not in ('carmo_iron', 'carmo_pit')])
FULL, FAR = floor('floor.glb'), floor('floor_light.glb'); lift = np.concatenate([t for _, _, t in tris(ROOT / 'parts/lift/part.glb', (-85, -183, -55, -170)) if len(t)]); lift = lift[lift[:, :, 2].max(1) < 6.2]
lines = {'middle': [(-46.9, -95), (-58, -96)] + [at(s, 0) for s in np.arange(6, 196.6, .5)], 'east pavement': [(-46.9, -97.5), (-52.5, -99.5)] + [at(s, np.interp(s, [76, 79, 82.5, 85.5, 180, 192], [3.45, 2.1, 2.1, 3.1, 3.45, 4.2])) for s in np.arange(5, 200.2, .5)], 'west pavement': [(-46.9, -92), (-60, -95)] + [at(s, -max(3.45, float(half(s, -1)) + .45)) for s in np.arange(6, 195.6, .5)]}
# the lift's northern flight of steps ends in the pavement at x -77.48: the way along the east pavement goes past its head
for kind, F in (('light', FAR), ('full', FULL)):
    for name, pts in lines.items():
        p = np.array(pts, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1], .1); q = np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]; q = q[(sp(q)[:, 0] < 194) | shapely.contains_xy(mine, *q.T)]; z = height(F, q); hole = np.isnan(z)
        z[hole] = height(lift, q[hole], 6.2) if hole.any() else z[hole]; hole = np.isnan(z); j = np.abs(np.diff(z)); j[np.isnan(j)] = 0; k = int(j.argmax()); print(f'{kind:5} {name:14} {len(q)} points, {hole.sum()} holes, largest step {100 * j[k]:.1f} cm at {q[k].round(1)}, s {sp(q[k])[0, 0]:.0f}, z {np.nanmin(z):.2f} to {np.nanmax(z):.2f}')
        if hole.any() or j[k] > .05: bad.append((kind, name, q[hole][:3].round(1).tolist()))
def seam(name, pts, theirs, out=(0, 0)):
    p = np.concatenate([np.linspace(a, b, 12) for a, b in zip(pts, pts[1:])]); worst = []
    for F in (FAR, FULL): d = height(F, p + out) - theirs(p); worst.append(np.nanmax(np.abs(d)) * 100 if np.isfinite(d).any() else np.nan)
    print(f'seam {name}: light {worst[0]:.1f} cm, full {worst[1]:.1f} cm'); (max(worst) <= 5) or bad.append(('seam', name))
square = np.concatenate([t for _, m, t in tris(ROOT / 'parts/calcada_square/part.glb', (-62, -103, -44, -86))]); seam('Rossio, x -46.7', [(-46.8, -100.9), (-46.8, -89)], lambda p: height(square, p + (.15, 0)))
seam('city ground, Rua 1 de Dezembro', [(-70, -88.75), (-77.4, -88.75)], lambda p: city(p + (0, -.02))); C = np.array(walk['open']['chiado']);

# Rua Garrett: our floor 5 cm before the border against Chiado's real floor 5 cm behind it, both versions; 8 cm to either side may match too (the kerb's own step)
OUT = shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline'])
for kind, F, theirs in (('light', FAR, 'floor_light'), ('full', FULL, 'floor')):
    T = np.concatenate([t for _, m, t in tris(ROOT / f'parts/chiado/glb/{theirs}.glb', (-126, -288, -110, -276))]); u = (C[3] - C[2]) / np.hypot(*(C[3] - C[2])); n = np.array((-u[1], u[0])) * np.sign(u[0]); p = C[2] + u * np.arange(.1, 8.95, .1)[:, None]; a_, b_ = height(F, p + n * .055), np.array([height(T, p - n * .05 + u * k) for k in (-.08, 0, .08)]); d = 100 * np.abs(b_ - a_).min(0); print(f'seam Chiado, {kind}: {d.max():.1f} cm at {p[int(np.nanargmax(d))].round(1)}, holes {np.isnan(d).sum()}'); (d.max() <= 5) or bad.append(('seam', 'Chiado', kind))
    assert not shapely.contains_xy(OUT, *(p - n * .02).T).any() and shapely.contains_xy(OUT, *(p + n * .12).T).all(), 'the outline must end at the border: behind it only Chiado answers for the ground'
# the lift's two flights: our pavement meets the real top treads, and from the setts one walks down to its terrace, 16 cm a step
heads = [np.linspace(a, b, 12) for a, b in (((-77.41, -172.3), (-77.48, -174.7)), ((-79.76, -179.1), (-79.82, -181.2)))]
for name, p, top in (('north', heads[0], 5.77), ('south', heads[1], 6.10)):
    assert np.nanmax(np.abs(height(lift, p + (.12, 0)) - top)) < .012, 'the lift has moved its steps'; seam(f'lift, {name} steps', p, lambda q: np.full(len(q), top))
for kind, F in (('light', FAR), ('full', FULL)):
    for v in (4.6, 3.4, 2.3, -2.3, -3.3, -4.2):
        q = np.array([_lift(u, v) for u in np.arange(-24.4, .6, .05)]); z = np.nanmax([np.zeros(len(q))] + [height(m, q + (0, e), 6.6) for m in (F, lift) for e in (-.004, .004)], 0); z[z == 0] = np.nan; j = np.abs(np.diff(z)); (np.isnan(z).any() or np.nanmax(j) > .18) and bad.append(('steps', kind, v, q[np.isnan(z)][:3].round(2).tolist(), round(float(np.nanmax(j)), 2)))
    q = np.array([(x, y) for x in np.arange(-77.4, -76.0, .1) for y in np.arange(-175.0, -178.8, -.2) if x < -76.1 - (-174.9 - y) * .35]); np.isnan(height(F, q)).any() and bad.append(('hole between the flights', kind))
for w in walk['walls']: assert w[5] > w[4] and np.isfinite(w).all()
print(len(walk['walls']), 'walls;', 'ALL GOOD' if not bad else f'BAD: {bad}'); raise SystemExit(bool(bad))
