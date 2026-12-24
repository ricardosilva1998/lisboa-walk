# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map outlines of the station's platforms and tracks in the station frame -> data/osm.json {platforms: {way: [[s, t]...]}, rails: {way: [[s, t]...]}, points: [[s, t, tags]...]}. Once: uv run -q --with numpy python parts/cais_platforms/osm.py
Station frame (parts/cais_do_sodre/PLATFORMS.md): s metres west from the head of the tracks, t metres across, + north."""
import json, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; LAT, LON, B = 38.713798, -9.13937, math.radians(341.9)      # tools/height.py
def st(lat, lon):
    e, n = (lon - LON) * 111320 * math.cos(math.radians(LAT)), (lat - LAT) * 111000; x, y = e * math.cos(B) - n * math.sin(B), e * math.sin(B) + n * math.cos(B); dx, dy = x + 757, y + 662
    return round(-.9425 * dx + .334 * dy, 2), round(.334 * dx + .9425 * dy, 2)
def main():
    D = json.loads((HERE.parents[1] / 'far/cache/osm-20.json').read_text()); E = D['elements'] if isinstance(D, dict) else D; out = dict(platforms={}, rails={}, points=[])
    near = lambda p: -120 < p[0] < 420 and -70 < p[1] < 50
    nodes = {q['id']: (q['lat'], q['lon']) for q in E if q['type'] == 'node' and 'lat' in q}
    for q in E:
        g = q.get('tags', {})
        if q['type'] == 'node' and g and near(p := st(q['lat'], q['lon'])): out['points'].append([*p, g])
        if q['type'] != 'way': continue
        l = [st(p['lat'], p['lon']) for p in q['geometry'] if p] if 'geometry' in q else [st(*nodes[i]) for i in q.get('nodes', []) if i in nodes]
        if not any(map(near, l)): continue
        if g.get('railway') == 'platform' or g.get('public_transport') == 'platform': out['platforms'][q['id']] = l
        elif g.get('railway') == 'rail': out['rails'][q['id']] = l
        elif {'barrier', 'highway', 'indoor'} & set(g) and all(map(near, l)): out['points'].append([l[0], l[-1], g])
    (HERE / 'data/osm.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':'))); return out
if __name__ == '__main__':
    o = main(); assert len(o['platforms']) >= 6, len(o['platforms'])
    for k in ('platforms', 'rails'):
        for i, l in o[k].items(): print(k, i, l[:14], len(l))
    for p in o['points']: print(p)
