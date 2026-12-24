# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the map knows round the palace: names, kinds, outlines with size and place.   ../belem_river/run.sh ../ajuda/marks.py [x0 x1 y0 y1]"""
import sys; sys.path[:0] = ['tools', 'far']; import guard, osm
nodes, P, ids, T, L, A = osm.load('west')
X0, X1, Y0, Y1 = map(float, sys.argv[1:5]) if len(sys.argv) > 4 else (-5450, -4800, 620, 1260)
KEEP = ('name', 'building', 'building:levels', 'building:part', 'highway', 'leisure', 'landuse', 'amenity', 'tourism', 'historic', 'height', 'roof:shape', 'natural', 'barrier', 'surface', 'layer', 'man_made', 'artist_name', 'start_date', 'width', 'lanes', 'oneway', 'wall', 'levels', 'water', 'type')
inside = lambda c: X0 < c.x < X1 and Y0 < c.y < Y1
if __name__ == '__main__':
    for k, (t, g) in A.items():
        c = g.centroid; t = {a: b for a, b in t.items() if a in KEEP}
        if inside(c) and t: print(k, f'{c.x:.0f} {c.y:.0f} {g.area:.0f} m2', t)
    for i, g in L.items():
        c = g.centroid; t = {a: b for a, b in T.get(i, {}).items() if a in KEEP}
        if inside(c) and t and f'w{i}' not in A: print('line', i, f'{c.x:.0f} {c.y:.0f} {g.length:.0f} m', t)
    for i, n in nodes.items():
        if i in P and n.get('tags') and X0 < P[i][0] < X1 and Y0 < P[i][1] < Y1: print('node', i, [round(float(v)) for v in P[i]], {a: b for a, b in n['tags'].items() if a in KEEP + ('memorial', 'species', 'highway')})
