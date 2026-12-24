# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""place.json for the shared walk: outline of our floor, and the map's houses that ours replace (parts/sky/NOTES.md). After floor.py and houses.py.
uv run -q --with numpy --with shapely --with pillow --with mapbox_earcut --with scipy python place_json.py"""
import json, pathlib
from shapely import Point, Polygon
from houses import REAR      # only a thin front before Rossio's west houses: hiding those rings opens the ground at (-52, 4.5)
# w96299598 (Station8 food court) stays in the simple city: its front belongs to Sao Domingos, which hides it when it comes
HERE = pathlib.Path(__file__).resolve().parent; read = lambda n: json.loads((HERE / 'data' / n).read_text())
BUILT = 'w96188732 w96188746 w96192142 w96299654 w96299630 w96530649 w663347630 r9583723 w1337161018 w96301724 w695316592 w1284272925 w664138736 w96188736 w96188737 w96530642'.split()      # eden, foz, condes, backs, station, avenida, the wall, boulevard, roofed block at the Largo
if __name__ == '__main__':
    out, A = read('floor.json')['outline'], read('map.json')['areas']; O = Polygon(out); ids = ({i for h in read('houses.json') for i in A if h['id'] == i or h['id'].startswith(i + '_')} | set(BUILT) | {'w1419068535'}) - set(REAR)      # a kiosk whose middle lies on our edge: the outline alone hides it by chance
    hide = {i: [[round(v, 2) for v in p] for p in Polygon(A[i]['ring']).simplify(.1).exterior.coords[:-1]] for i in ids if not O.buffer(-1).contains(Polygon(A[i]['ring']).centroid)}
    hide['corner'] = [[-70.4, 82.05], [-68.5, 82.05], [-67, 86.65], [-67, 88.9], [-70.4, 88.9]]      # two pieces of the city's pavement lie half under Rossio's west house, half 12 cm over our corner
    import re; near = (HERE / 'near.js').read_text(); houses = re.findall(r"'(\w+)'", re.search(r'BUILT = \[(.*?)\]', near)[1]); files = ['restauradores/' + f for f in ['floor', 'floor_light', 'hall', 'things', 'stock', 'trees'] + [n + e for n in houses for e in ('', '_far')]]      # for publish/build.py, which cannot follow names put together in near.js
    (HERE / 'place.json').write_text(json.dumps(dict(name='Praça dos Restauradores', add='addRestauradores', outline=[[round(v, 2) for v in p] for p in O.simplify(.05).exterior.coords[:-1]], hide=list(hide.values()), noCars=[], files=files)))
    miss = {h['id'] for h in read('houses.json')} - {h['id'] for h in read('houses.json') if any(h['id'] == i or h['id'].startswith(i + '_') for i in A)}; assert not miss, miss
    print(len(hide) - 1, 'houses replaced;', {i: (A[i]['tags'].get('name'), [round(v) for v in Polygon(A[i]['ring']).bounds]) for i in BUILT})
