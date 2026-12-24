# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map study: plan picture and lists of streets, houses and things round the place. uv run -q --with numpy --with shapely --with matplotlib python parts/alecrim/study.py -> shots/01-plan.jpg, cache/study.txt"""
import json, pathlib, sys
import shapely
from shapely.geometry import Polygon, box
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'far'))
from osm import load
W = box(-800, -640, -400, -250); N, P, _, T, L, A = load('osm'); out = []
f, ax = plt.subplots(figsize=(22, 21)); ax.set_xlim(-800, -400); ax.set_ylim(-640, -250); ax.set_aspect('equal'); ax.set_xticks(range(-800, -399, 20)); ax.set_yticks(range(-640, -249, 20)); ax.tick_params(axis='x', rotation=90); ax.grid(lw=.2)
for k, (t, g) in A.items():
    if not g.intersects(W): continue
    b = 'building' in t; out.append(f"{'house' if b else 'area'} {k} ({g.centroid.x:.0f},{g.centroid.y:.0f}) {g.area:.0f}m2 {t}")
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'Polygon': ax.fill(*q.exterior.xy, fc='#e8c9a8' if b else 'none', ec='k' if b else '#3a3', lw=.5, zorder=1)
    if b and W.contains(g.centroid): ax.text(g.centroid.x, g.centroid.y, k[1:][-5:], fontsize=5, ha='center', clip_on=True)
for i, t in T.items():
    if i in L and L[i].intersects(W) and ('highway' in t or 'railway' in t or 'barrier' in t):
        c = {'tram': 'r'}.get(t.get('railway'), 'b' if 'highway' in t else 'm'); ax.plot(*L[i].xy, c, lw=.8); m = L[i].interpolate(.5, normalized=True); ax.text(m.x, m.y, t.get('name', '')[:28], fontsize=6, color='b', clip_on=True); out.append(f"way {i} {t} {[tuple(round(v) for v in p) for p in L[i].coords][:12]}")
for i, n in N.items():
    if 'tags' in n and W.contains(shapely.Point(P[i])): ax.plot(*P[i], 'g.', ms=3); out.append(f"node {i} ({P[i][0]:.1f},{P[i][1]:.1f}) {n['tags']}")
for p in ('cais_do_sodre', 'chiado'): ax.plot(*Polygon(json.loads((ROOT / f'parts/{p}/place.json').read_text())['outline']).exterior.xy, lw=2, label=p)
ax.legend(); f.tight_layout(); f.savefig(HERE / 'shots/01-plan.jpg', dpi=95); (HERE / 'cache/study.txt').write_text('\n'.join(out)); print(len(out))
