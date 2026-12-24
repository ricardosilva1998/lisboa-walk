# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Front of Nossa Senhora da Vitória, Rua da Vitória (Commons "Igreja de Nossa Senhora da Vitória (Lisbon) 01", 2016; "Traveling in Europe (42184870614)" for its height beside the yellow house).
front(a, b, foot) -> triangles (n, 3, 3) in project metres and linear colours (n, 3). Heights above the door step are read off the photos, +-0.4 m. Check: python vitoria_church.py"""
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
lin = lambda h: np.array([(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)])
WALL, STONE, OLD, FOOT, DARK, WOOD, IRON = map(lin, ('e3c06c', 'dcd6c8', 'bdb5a4', 'a39c8e', '0c0b0a', '3a2416', '1b1c1e'))
JOINT = OLD * .45
def front(a, b, foot):
    a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); d = (b - a) / L; q = np.array([d[1], -d[0]]); c = L / 2; T, C = [], []
    at = lambda s, z, o: np.array([*(a + d * s + q * o), foot + z])
    def put(g, o0, o1, col):      # an outline in the front's plane (s, z) as a body from depth o0 to o1 (o: out of the wall)
        for p in getattr(g, 'geoms', [g]):
            if p.is_empty: continue
            p = shapely.geometry.polygon.orient(p); tri = [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p).geoms]
            for t in tri:
                (u, v) = t[1] - t[0], t[2] - t[0]; t = t[::-1] if u[0] * v[1] < u[1] * v[0] else t
                T.append([at(*v, o1) for v in t]); C.append(col)
            for ring in (p.exterior, *p.interiors):
                r = np.array(ring.coords)
                for (s0, z0), (s1, z1) in zip(r, r[1:]): A, B, D, E = at(s0, z0, o0), at(s1, z1, o0), at(s1, z1, o1), at(s0, z0, o1); T.extend([[A, B, D], [A, D, E]]); C.extend([col * .97] * 2)
    arc = lambda x, z, w, h, n=12: [(x - w + 2 * w * i / n, z + h * np.sin(np.pi * i / n)) for i in range(n + 1)]      # low bow, from left to right
    mirror = lambda pts: Polygon([(c + s, z) for s, z in pts] + [(c - s, z) for s, z in pts[::-1]])
    def soft(p, k=2):      # corners cut twice: curves instead of a jagged outline
        for _ in range(k): p = [p[0]] + [((1 - t) * u[0] + t * v[0], (1 - t) * u[1] + t * v[1]) for u, v in zip(p, p[1:]) for t in (.25, .75)] + [p[-1]]
        return p
    door, win = box(c - 1.15, 0, c + 1.15, 4.3), box(c - .8, 7.4, c + .8, 9.9); top = 12.4
    put(box(0, -1.4, L, top).difference(door).difference(win), -.5, 0, WALL); put(door, -.52, -.42, WOOD); put(win, -.52, -.40, DARK)
    put(door.difference(box(c - 1.11, -.01, c + 1.11, 4.26)), -.42, .01, STONE); put(win.difference(box(c - .76, 7.44, c + .76, 9.86)), -.40, .01, STONE)      # stone reveals (photo 846), the wall's were yellow
    for s in (-.58, 0, .58): put(box(c + s - .02, .1, c + s + .02, 4.2), -.42, -.39, DARK)
    for z in (1.4, 2.9): put(box(c - 1.15, z, c + 1.15, z + .05), -.42, -.39, DARK)
    for i in range(1, 8): put(box(c - .8 + i * .2 - .015, 7.4, c - .8 + i * .2 + .015, 9.9), -.12, -.09, IRON)
    for i in range(1, 11): put(box(c - .8, 7.4 + i * .227 - .015, c + .8, 7.4 + i * .227 + .015), -.12, -.09, IRON)
    put(box(0, -1.4, L, .7).difference(box(c - 1.6, -2, c + 1.6, 1)), 0, .10, FOOT); put(box(c - 1.6, -1.4, c + 1.6, 0), 0, .30, FOOT)
    for s in (.35, L - 1.55): put(box(s, .7, s + 1.2, 11.2), 0, .18, STONE); put(box(s - .08, -1.4, s + 1.28, 1.1), 0, .27, OLD); put(box(s - .08, 10.75, s + 1.28, 11.2), 0, .27, STONE)
    put(box(0, 11.2, L, 11.6), 0, .22, STONE); put(box(0, 11.6, L, 12.0), 0, .14, STONE); put(box(-.1, 12.0, L + .1, 12.2), 0, .38, STONE); put(box(-.15, 12.2, L + .15, 12.42), 0, .58, OLD)
    for z in np.arange(1.85, 10.7, .74):
        for s in (.35, L - 1.55): put(box(s, z, s + 1.2, z + .014), .18, .183, JOINT)      # the stone in blocks
    for i, x in enumerate(np.arange(.9, L - .3, 1.15)): put(box(x, 11.2, x + .014, 11.6), .22, .223, JOINT); put(box(x + .5, 11.6, x + .514, 12.0), .14, .143, JOINT)
    eye = Point(c, 12.75).buffer(.62, 16).intersection(box(0, 12.75, L, 20)); ring = Point(c, 12.75).buffer(.85, 16).intersection(box(0, 12.6, L, 20)).difference(eye)      # half round window in the gable
    gable = Polygon([(-.05, 12.42), (L + .05, 12.42), (c, 14.75)]); put(gable.difference(eye), -.5, .10, STONE); put(eye, -.5, -.2, DARK); put(ring, .10, .24, OLD)
    for x in (-.25, L + .25): put(LineString([(x, 12.5), (c, 14.95)]).buffer(.2, cap_style='flat'), -.5, .55, OLD)
    put(box(c - .5, 14.7, c + .5, 15.5), -.4, .45, STONE); put(box(c - .62, 15.5, c + .62, 15.66), -.45, .55, OLD)
    for x in (.45, L - .45): put(box(x - .3, 12.6, x + .3, 13.35), -.3, .3, STONE); put(Polygon([(x - .12, 13.35), (x + .12, 13.35), (x + .34, 13.75), (x + .26, 14.05), (x + .08, 14.3), (x - .08, 14.3), (x - .26, 14.05), (x - .34, 13.75)]), -.25, .25, STONE)
    # doorway: jambs with scrolls, panel with medallion, bowed cornice
    put(mirror(soft([(1.55, 0), (1.55, 2.9), (1.78, 3.1), (1.72, 3.5), (1.85, 3.9), (1.75, 4.45), (1.45, 4.75), (1.2, 5.0), (1.12, 5.75)])).difference(door), 0, .24, OLD); put(box(c - 1.32, 0, c + 1.32, 4.47).difference(door), .24, .32, STONE)
    put(Point(c, 5.25).buffer(.5, 12).difference(Point(c, 5.25).buffer(.38, 12)), .24, .34, STONE); put(Point(c, 5.25).buffer(.22, 8), .24, .32, STONE)
    up = arc(c, 5.75, 1.75, .62); put(Polygon(up + [(s, z + .3) for s, z in up[::-1]]).union(Polygon(up)), 0, .30, OLD); put(Polygon([(s, z + .12) for s, z in up] + [(s, z + .36) for s, z in up[::-1]]), .30, .62, STONE)
    # window: frame with ears, bowed cornice, scrolls below
    put(box(c - 1.05, 7.15, c + 1.05, 10.15).union(box(c - 1.2, 9.7, c + 1.2, 10.15)).difference(win), 0, .16, STONE); put(box(c - 1.15, 7.0, c + 1.15, 7.2), 0, .28, STONE); put(Point(c, 6.85).buffer(.26, 8), 0, .2, OLD)
    up = arc(c, 10.2, 1.25, .38); put(Polygon(up + [(c, 10.1)]), 0, .18, STONE); put(Polygon(up + [(s, z + .2) for s, z in up[::-1]]), 0, .40, STONE)
    return np.array(T, float), np.array(C, float)
if __name__ == '__main__':
    T, C = front((-65.9, -333.5), (-56.6, -333.6), -1.0); assert len(T) == len(C) and np.isfinite(T).all(); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); f = np.abs(n[:, 1]) > .9 * np.linalg.norm(n, axis=1)
    assert (n[f, 1] < 0).all(), 'faces look into the wall'; print(len(T), 'triangles', T.reshape(-1, 3).min(0).round(2), T.reshape(-1, 3).max(0).round(2))
