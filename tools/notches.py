# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do the outlines of the places still fit the houses of the simple city? The page hides a simple house when its middle (far/tiles/*.house) lies in a place's outline or hide shape.
Lists for every parts/*/place.json:  - notches (small holes cut in the outline to keep a house standing) with no house middle in them: that house vanishes
                                     - hidden houses the part neither names nor has a front beside. '?' = the part has no house list, only a hint
uv run -q --with numpy --with shapely python tools/notches.py [place ...]      exit code 1 = a BAD line.   Repair: put the notch at the [x, y] of the house in far/data/houses.json"""
import gzip, json, pathlib, re, struct, sys
import shapely
from shapely.geometry import LineString, Point, Polygon
ROOT = pathlib.Path(__file__).resolve().parent.parent
def middles():
    out = {}
    for f in (ROOT / 'far/tiles').glob('*.house'):
        b = gzip.decompress(f.read_bytes()); n = struct.unpack_from('<I', b)[0]
        for run in json.loads(b[4:4 + n])['runs']: out[str(run[0])] = tuple(run[1])
    return out
def shape(points): p = Polygon(points); return p if p.is_valid else p.buffer(0)
def parts_of(g): return [q for q in getattr(g, 'geoms', [g]) if not q.is_empty]
def empty_notches(outline, middle_points):
    """(number of notches, middles of those without a house)"""
    mitre = {'join_style': 'mitre'}; closed = outline.buffer(.05, **mitre).buffer(-.05, **mitre)       # a notch hangs on a slit narrower than 10 cm
    filled = shapely.union_all([Polygon(p.exterior) for p in parts_of(closed)]); d = filled.difference(outline).buffer(-.1, **mitre).buffer(.1, **mitre)
    n = [q for q in parts_of(d) if .02 < q.area < 1.5 and max(q.bounds[2] - q.bounds[0], q.bounds[3] - q.bounds[1]) < 1.5]; tree = shapely.STRtree(middle_points)      # a notch is about 30 x 30 cm; narrower or longer = a crack along the edge
    return len(n), [q.centroid for q in n if not len(tree.query(q.buffer(.05), predicate='contains'))]
def built(part):
    """(map numbers named in the part's house lists and scripts, its fronts as lines), what it replaces as far as one can read it"""
    lists = [f for n in ('data/houses.json', 'data/fronts.json', 'cache/rows.json', 'houses.json') if (f := part / n).exists()]; fronts = []
    for f in lists: rows = json.loads(f.read_text()); fronts += [LineString([r['a'], r['b']]) for r in rows if isinstance(r, dict) and 'a' in r and 'b' in r] if isinstance(rows, list) else []
    ids = {m for f in [*lists, *part.glob('*.py'), *part.glob('*.js'), part / 'place.json'] for m in re.findall(r'(?<!\d)\d{6,14}(?!\d)', f.read_text(errors='ignore'))}
    return ids, shapely.union_all(fronts)
def main(only):
    M = middles(); H = json.loads((ROOT / 'far/data/houses.json').read_text())['houses']; names = list(M); points = [Point(M[k]) for k in names]; tree = shapely.STRtree(points); bad = False
    for f in sorted((ROOT / 'parts').glob('*/place.json')):
        if only and f.parent.name not in only: continue
        J = json.loads(f.read_text()); outline = shape(J['outline']); areas = [outline, *(shape(h) for h in J.get('hide') or [] if isinstance(h, list))]
        n, empty = empty_notches(outline, points); hidden = sorted({names[i] for a in areas for i in tree.query(a, predicate='contains')}); ids, fronts = built(f.parent)
        # shortcut: a house counts as built when a front of the part runs within 15 m of its middle; ask the part for its list of replaced houses when that hides a real gap
        unknown = [k for k in hidden if re.sub(r'\D', '', k) not in ids and H[k][3] - H[k][2] > 3 and (fronts.is_empty or fronts.distance(Point(M[k])) > 15)]; blind = bool(unknown) and fronts.is_empty      # no house list
        lost = [] if blind else [(k, *M[k], round(H[k][3] - H[k][2])) for k in unknown]; bad |= bool(empty or lost)
        print(f"{'BAD ' if empty or lost else '?   ' if blind else 'ok  '}{f.parent.name}: {n} notches, {len(empty)} without a house {[(round(p.x, 1), round(p.y, 1)) for p in empty]}; {len(hidden)} houses hidden, " + (f'no house list; over 3 m high and not named in its scripts, look yourself (id, x, y, height): {[(k, *M[k], round(H[k][3] - H[k][2])) for k in unknown]}' if blind else f'{len(lost)} over 3 m high that the part does not seem to build (id, x, y, height) {lost}'))
    return bad
def test():
    sq = Polygon([(0, 0), (10, 0), (10, 10), (0, 10)]); cut = sq.difference(shapely.box(4.85, 4.85, 5.15, 5.15)).difference(shapely.box(5, 5, 5.01, 11))
    assert empty_notches(cut, [Point(5, 5)]) == (1, []) and len(empty_notches(cut, [Point(6, 5)])[1]) == 1 and empty_notches(sq, [Point(5, 5)]) == (0, []) and empty_notches(sq.difference(shapely.box(3, 9.9, 3.09, 10)).difference(shapely.box(3, 8, 3.09, 9.96)), []) == (0, [])
if __name__ == '__main__': test(); sys.exit(main(set(sys.argv[1:])))
