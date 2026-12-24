# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Focal lengths (35 mm equivalent) the cameras wrote into the photos, from the Wikimedia API, one request. python3 parts/maat/lens.py 084 092 ..."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'lift'))
import photos as P
K = list(json.loads((P.ROOT / 'parts/maat/photos.json').read_text())); want = {K[int(n)]: n for n in sys.argv[1:]}
for p in P.api(prop='imageinfo', iiprop='metadata|size', titles='|'.join(want))['query']['pages'].values():
    i = p['imageinfo'][0]; m = {a['name']: a['value'] for a in i.get('metadata') or [] if a['name'] in ('FocalLength', 'FocalLengthIn35mmFilm', 'Model', 'DateTimeOriginal')}; print(want.get(p['title']), i['width'], i['height'], m)
