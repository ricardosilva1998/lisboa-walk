# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Study: everything the map, the laser and the simple city know about the place. python3 through uv:
uv run -q --with numpy python parts/sao_roque/plan.py        prints houses, streets, points; writes data/map.json"""
import json, glob, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/sao_roque'; sys.path.insert(0, str(ROOT / 'city'))
from map import xy
BOX = (-430, -270, -20, 370)      # x0, x1, y0, y1
def read():
    nodes, ways, rels = {}, {}, {}
    for f in sorted(glob.glob(str(ROOT / 'far/cache/osm-*.json'))):
        for e in json.load(open(f))['elements']: {'node': nodes, 'way': ways, 'relation': rels}[e['type']][e['id']] = e
    return nodes, ways, rels
if __name__ == '__main__':
    nodes, ways, rels = read(); P = {k: xy(n['lat'], n['lon']) for k, n in nodes.items()}; inside = lambda p: BOX[0] < p[0] < BOX[1] and BOX[2] < p[1] < BOX[3]
    out = {'ways': {}, 'points': []}
    for k, w in ways.items():
        t = w.get('tags', {}); p = [P[n] for n in w['nodes'] if n in P]
        if t and any(map(inside, p)): out['ways'][k] = dict(tags=t, p=p)
    for k, n in nodes.items():
        if n.get('tags') and inside(P[k]): out['points'].append([*P[k], n['tags']])
    for k, r in rels.items():      # houses drawn as relations (with courtyards): their outer line, under r<id>
        if 'building' not in r.get('tags', {}): continue
        rest = [[P[n] for n in ways[m['ref']]['nodes'] if n in P] for m in r['members'] if m['type'] == 'way' and m['role'] != 'inner' and m['ref'] in ways]; n = 0
        while rest:
            line = rest.pop()
            while line[0] != line[-1]:
                q = next((q for q in rest if line[-1] in (q[0], q[-1])), None)
                if not q: break
                rest.remove(q); line = line + (q if q[0] == line[-1] else q[::-1])[1:]
            if line[0] == line[-1] and any(map(inside, line)): out['ways'][f'r{k}' + (f'_{n}' if n else '')] = dict(tags=r['tags'], p=line); n += 1
    out['rels'] = {k: dict(tags=r['tags'], members=[[m['ref'], m['role']] for m in r['members'] if m['type'] == 'way']) for k, r in rels.items() if 'building' in r.get('tags', {}) and any(str(m['ref']) and m['ref'] in out['ways'] for m in r['members'])}
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/map.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out['ways']), len(out['points']))
