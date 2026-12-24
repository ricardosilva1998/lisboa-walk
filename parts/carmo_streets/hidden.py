# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which walls of our plain bodies (data/bodies.json) hide a modelled wall behind them (REVIEW4, 1 and 2)? Every edge without `front`: share of its length and height at which a modelled wall lies from 25 cm before it (its recessed windows are covered then) to half a metre behind it. Bodies with `full` (houses.py): that outline.
uv run -q --with numpy python parts/carmo_streets/hidden.py      after houses.py; prints all edges above 20 %, exits 1 if there is one"""
import json, sys
import numpy as np
from glb import tris
from ground import HERE, ROOT
B = json.loads((HERE / 'data/bodies.json').read_text()); box = (-160, -295, -40, -85); T = []
for n in ('sample', 'east', 'east2', 'w3', 'west', 'w5'): T += [t for _, m, t in tris(HERE / f'{n}.glb', box) if len(t) and 'rooms' not in m]      # a shop's own back walls may lie behind
for f in json.loads((ROOT / 'parts/chiado/data/houses.json').read_text()):      # their fronts are built in the page: here as flat walls
    a, b, z, t = f['a'], f['b'], min(f['z']), f['top']; T.append(np.array([[[*a, z], [*b, z], [*b, t]], [[*a, z], [*b, t], [*a, t]]], float))
T = np.concatenate(T); a, e, f = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n = np.cross(e, f); steep = abs(n[:, 2]) < .3 * np.linalg.norm(n, axis=1); a, e, f = a[steep], e[steep], f[steep]
def behind(o, d, far):      # does a ray from o along d meet a wall within `far`?
    h = np.cross(d, f); k = (e * h).sum(1); ok = abs(k) > 1e-9; k = np.where(ok, k, 1); s = o - a; u = (s * h).sum(1) / k; q = np.cross(s, e); v = (q * d).sum(1) / k; t = (f * q).sum(1) / k
    return bool((ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > .004) & (t < far)).any())
bad = 0; PARTY = ('96321689', 2)      # Grandella against E8: the wall between two houses, nobody sees it
for g in B:
    g = {**g, **g.get('full', {})}
    if g['id'].startswith('joint'): continue      # fills a slit of 10 cm between two walls
    p = np.array(g['p'], float)
    for k in range(len(p)):
        if k in g['front']: continue
        A, C = p[k], p[(k + 1) % len(p)]; l = np.hypot(*(C - A)); u = (C - A) / l; into = np.array([-u[1], u[0], 0])      # outlines run counter-clockwise: inside is left
        hit = [behind(np.array([*(A + u * s), z]) - .25 * into, into, .75) for s in np.linspace(.1, .9, 7) * l for z in np.linspace(g['z'] + 2.5, g['top'] - .5, 7)]
        if np.mean(hit) > .2 and (g['id'], k) != PARTY: bad += 1; print('BAD', g['id'], 'edge', k, A.round(1).tolist(), C.round(1).tolist(), f'{l:.1f} m, {100 * np.mean(hit):.0f} % hidden')
print('ALL GOOD' if not bad else f'{bad} edges hide a wall'); sys.exit(bad > 0)
