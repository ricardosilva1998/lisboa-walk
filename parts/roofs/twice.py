# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does a roof of <place>_bodies.json lie on one of <place>.json? Then both would be drawn. `--drop` takes it out of the bodies.
uv run -q --with numpy --with shapely python parts/roofs/twice.py [--drop place ...]"""
import json, pathlib, sys
from shapely.geometry import Polygon
D = pathlib.Path(__file__).parent / 'data'; drop = sys.argv[2:] if sys.argv[1:2] == ['--drop'] else []
for p in sorted(D.glob('*_bodies.json')):
    q = D / p.name.replace('_bodies', '')
    if not q.exists(): continue
    B, F = json.loads(p.read_text()), [(r['id'], Polygon(r['ring']).buffer(0)) for r in json.loads(q.read_text())]; bad = {}
    for b in B:
        P = Polygon(b['ring']).buffer(0); on = [(k, round(P.intersection(f).area / P.area, 2)) for k, f in F]; on = [o for o in on if o[1] > .05]
        if on: bad[b['id']] = on
    print(p.stem, len(B), 'twice:', bad or 'none')
    if p.stem[:-7] in drop: p.write_text(json.dumps([b for b in B if sum(s for _, s in bad.get(b['id'], [])) <= .5]) + '\n')
