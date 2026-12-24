# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Dark stone of Praça de São Paulo's paving -> cache/star.npz (triangles on our ground); the white lies in the floor itself. Run after place.py.
Measured in photo 627, flattened to a view from above (camera 3.45 m up, 11.35 m from the star's middle): 16 white rays with round heads that run out to a point at the border, a white spike between every two,
border at 5.8 m, then dark and white bands, kerb of the roadway at 10.0 m. Lamps and sides: 627, 655. The half beyond the fountain is taken to be the mirror image.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio --with pillow python parts/alecrim/star.py [--draw]"""
import math, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity
import place as P, tiles
F = np.array((-656.1, -493.0)); S = np.array((-665.2, -484.85)); OUT = 12.2; SIDE = 6.6; END = 5.8      # fountain, star; frame: u from the fountain towards the church, v to the right of it
U = (S - F) / math.hypot(*(S - F)); V = np.array([U[1], -U[0]])
HEADS = (0, 31, 52, 71, 90, 109, 128, 149, 180)      # where the rays begin, degrees from the church side; the other half mirrored
def star():
    """Around (0, 0), church side up (+y), white shapes only."""
    zone = box(-SIDE, -OUT, SIDE, END); white = [Point(0, 0).buffer(1.13, 32).difference(Point(0, 0).buffer(.27, 16))]; a = [math.radians(h) for h in (*HEADS, *(-h for h in HEADS[1:-1]))]; a.sort()
    to = lambda t, r: np.array([math.sin(t), math.cos(t)]) * r
    def edge(t): return LineString([(0, 0), to(t, 40)]).intersection(zone).length
    for i, t in enumerate(a):
        gap = (a[(i + 1) % len(a)] - t) % math.tau; before = (t - a[i - 1]) % math.tau; w = .40 * min(gap, before) / math.radians(22.5) ** 1.; w = min(.40, max(.27, w)); R = edge(t); n = to(t + math.pi / 2, 1); c = to(t, 1.36 + w)
        white.append(unary_union([Point(c).buffer(w, 12), Polygon([c - n * w, c + n * w, to(t, R * 1.02) + n * .03, to(t, R * 1.02) - n * .03])]))
        m = t + gap / 2; R = edge(m); k = min(.62, gap * R * .17) if R < 8 else .62; n = to(m + math.pi / 2, 1); white.append(Polygon([to(m, 2.9), to(m, R * 1.05) + n * k, to(m, R * 1.05) - n * k]))
    return zone, unary_union(white).intersection(zone)
def dark():
    zone, white = star(); d = zone.difference(white); ring = Point(0, -OUT).buffer(5.0, 48); d = d.difference(ring.buffer(.35))      # white ring, then the dark one round the steps
    d = unary_union([d, box(-SIDE - 1.3, END + .5, SIDE + 1.3, END + 1.2), box(-SIDE - 1.3, END + 1.95, SIDE + 1.3, END + 2.5), *[box(*sorted((s * (SIDE + .5), s * (SIDE + 1.2)))[:1], -OUT, max(s * (SIDE + .5), s * (SIDE + 1.2)), END + .5) for s in (-1, 1)]])
    return unary_union([d, affinity.scale(d, 1, -1, origin=(0, -OUT)), ring.difference(Point(0, -OUT).buffer(3.85, 48))])
def to_map(g): return affinity.affine_transform(g, [V[0], U[0], V[1], U[1], S[0], S[1]])
def main():
    G = np.load(P.HERE / 'cache/ground.npz'); T = G['T'][G['K'] == P.KINDS.index('square')]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T = T[n > 1e-3]; floor = unary_union(shapely.buffer(shapely.polygons(T[:, :, :2]), .002)); d = to_map(dark()).buffer(0).intersection(floor); out = []; x0, y0, x1, y1 = d.bounds      # cut along the metre squares in which place.py's square() bends the ground
    for x in np.arange(math.floor(x0 - F[0]), x1 - F[0]) + F[0]:
        for y in np.arange(math.floor(y0 - F[1]), y1 - F[1]) + F[1]:
            for p in shapely.get_parts(d.intersection(box(x, y, x + 1, y + 1))):
                if p.geom_type == 'Polygon' and p.area > 4e-4: out += [np.array(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(p.simplify(.006)).geoms]
    q = np.array(out); z = tiles.heights(T, q.reshape(-1, 2)).reshape(-1, 3); bad = ~np.isfinite(z); z[bad] = (-6.631 + .0060 * (q[..., 0] - F[0]) + .0087 * (q[..., 1] - F[1]))[bad]; print('corners in a crack of the ground', int(bad.sum())); ok = np.isfinite(z).all(1); q, z = q[ok], z[ok]; mid = tiles.heights(T, q.mean(1)); off = np.abs(mid - z.mean(1)); a = np.cross(np.c_[q[:, 1] - q[:, 0], np.zeros(len(q))], np.c_[q[:, 2] - q[:, 0], np.zeros(len(q))])[:, 2]; q[a < 0] = q[a < 0][:, ::-1]; z[a < 0] = z[a < 0][:, ::-1]
    print('dark stone', round(float(np.abs(a).sum() / 2)), 'm2,', len(q), 'triangles, lost', int((~ok).sum()), 'highest ground above one', round(float(np.nanmax(mid - z.mean(1))), 4)); np.savez_compressed(P.HERE / 'cache/star.npz', T=np.dstack([q, z]))
    return q
if __name__ == '__main__':
    q = main()
    if '--draw' in sys.argv:
        from PIL import Image, ImageDraw
        k = 26; im = Image.new('RGB', (int(20 * k), int(40 * k)), (225, 222, 212)); dr = ImageDraw.Draw(im)
        for t in q: dr.polygon([(((p - S) @ V + 10) * k, (9 - (p - S) @ U) * k) for p in t], fill=(70, 72, 78))
        im.save(P.HERE / 'cache/sheets/star.png')
