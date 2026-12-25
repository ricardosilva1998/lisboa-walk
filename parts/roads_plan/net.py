# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do all pieces hang together? On the map, before any ground is built: from the Marques over the crossings of today's city and all pieces, on foot and by car.
uv run -q --with numpy --with "shapely>=2.1" --with rasterio --with pyproj python parts/roads_plan/net.py [piece ...]    (piece: lists its ways that are not reached)
It says whether a way leads there, not whether the built street can be walked: that is reach.mjs, on city's finished tiles."""

import collections, sys
import shapely
from plan import AREA, CARS, FOOT, HERE, P, PIECES, W, under
from shapely import Point, Polygon

SHUT = ("private", "no", "customers")
order = [k for k in PIECES if k != "fontes"]
G = {k: Polygon(PIECES[k]) for k in order}
land = shapely.union_all([AREA.buffer(1), *(g.buffer(1) for g in G.values())])
shapely.prepare(land)
inside = {n for n, q in P.items() if land.contains(Point(q))}


def open_to(i, car):
    t = W[i][0]
    if car:
        return i in CARS and t.get("motor_vehicle", t.get("vehicle", t.get("access"))) not in SHUT
    return t.get("foot", t.get("access")) not in SHUT and not (i in CARS and (t["highway"].startswith(("motorway", "trunk")) or under(t)) and t.get("foot") not in ("yes", "designated"))


def reached(car):  # -> all open ways, those that hang together with the Marques inside our land, and those that do so only over streets beyond it
    ways = [i for i in CARS | FOOT if open_to(i, car)]
    out = []
    for nodes in (inside, P):
        at = collections.defaultdict(list)
        for i in ways:
            for n in W[i][1]:
                if n in nodes:
                    at[n].append(i)
        start = min((i for i in ways if i in CARS), key=lambda i: W[i][2].distance(Point(-480, 1500)))
        seen, todo = {start}, [start]
        while todo:
            for n in W[todo.pop()][1]:
                for j in at.get(n, ()):
                    if j not in seen:
                        seen.add(j)
                        todo.append(j)
        out.append(seen)
    return ways, *out


if __name__ == "__main__":
    for car in (False, True):
        ways, seen, wide = reached(car)
        near = shapely.STRtree([W[i][2] for i in sorted(seen)])
        for k in order:
            here = [i for i in ways if W[i][2].intersects(G[k])]
            km = lambda s: sum(shapely.intersection(W[i][2], G[k]).length for i in s) / 1000
            lost = [i for i in here if i not in seen and (car or not len(near.query(W[i][2], "dwithin", 6)))]  # on foot one also steps over from a street beside it
            beyond = [i for i in lost if i in wide]
            lost = [i for i in lost if i not in wide]
            print(f"{'car ' if car else 'foot'} {k:14} {km(here):6.1f} km, no way there {km(lost):5.2f} km in {len(lost):3}, only from beyond our land {km(beyond):5.2f} km in {len(beyond):3}")
            if k in sys.argv[1:]:
                for i in sorted([*lost, *beyond], key=lambda i: -W[i][2].length)[:25]:
                    x, y = W[i][2].interpolate(0.5, normalized=True).coords[0]
                    print(f"      {i} {W[i][0]['highway']} {W[i][0].get('name', '-')} {W[i][2].length:.0f} m at {x:.0f}, {y:.0f}{' (beyond)' if i in beyond else ''}")
    assert all(any(i in seen for i in ways if W[i][2].intersects(G[k])) for k in order)
