# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square's piece of the city map (far/cache/osm-*.json, OpenStreetMap, ODbL) in layout.json metres -> parts/figueira/data/osm.json
python3 parts/figueira/osm.py    prints what lies in and round the square"""
import glob, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(ROOT / 'city'))
import map as M
BOX = (44, 240, -165, 60)      # x, x, y, y
SKIP = ('source', 'name:', 'wiki', 'old_', 'contact', 'opening', 'check', 'survey', 'addr:post', 'addr:city', 'phone', 'website', 'email', 'fax', 'payment', 'image')
def main():
    P, W, T = {}, {}, {}
    for f in sorted(glob.glob(str(ROOT / 'far/cache/osm-*.json'))):
        for e in json.loads(pathlib.Path(f).read_text())['elements']:
            t = {k: v for k, v in e.get('tags', {}).items() if not k.startswith(SKIP)}
            if e['type'] == 'node':
                p = M.xy(e['lat'], e['lon'])
                if BOX[0] - 60 < p[0] < BOX[1] + 60 and BOX[2] - 60 < p[1] < BOX[3] + 60: P[e['id']] = p; T.update({e['id']: t} if t else {})
            elif e['type'] == 'way': W[e['id']] = (t, e['nodes'])
    inside = lambda p: BOX[0] < p[0] < BOX[1] and BOX[2] < p[1] < BOX[3]
    out = dict(ways=[], nodes=[])
    for i, (t, n) in W.items():
        p = [P[k] for k in n if k in P]
        if t and any(map(inside, p)): out['ways'].append(dict(id=i, tags=t, p=p, closed=n[0] == n[-1]))
    out['nodes'] = [dict(id=i, tags=t, p=P[i]) for i, t in T.items() if inside(P[i])]
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/osm.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('{"id"', '\n{"id"'))
    return out
if __name__ == '__main__':
    o = main()
    for w in o['ways']:
        t = w['tags']
        if 'building' in t: continue
        print('W', w['id'], {k: v for k, v in t.items() if k not in ('maxspeed', 'lit', 'surface:note')}, w['p'][:14], '...' if len(w['p']) > 14 else '')
