# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mapped houses near given points, for tools/zonecheck.mjs.   echo '[[x, y], ...]' | uv run -q --with numpy --with shapely python tools/houses.py   -> [[ring, ...], ...], in our metres; holes are rings too.
Without open roofs and stations: there one can walk inside, and a missing floor counts."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'far'))
from osm import load
import shapely
OPEN = {'roof', 'carport', 'train_station', 'transportation'}
near = shapely.MultiPoint(json.load(sys.stdin)).buffer(3)
rings = lambda g: [[list(p) for p in r.coords] for q in shapely.get_parts(g) if q.geom_type == 'Polygon' for r in (q.exterior, *q.interiors)]
print(json.dumps([rings(g) for t, g in load()[-1].values() if t.get('building', 'no') not in OPEN | {'no'} and g.intersects(near)]))
