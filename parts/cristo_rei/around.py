# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What you see from Cristo Rei's platform: ground, roads, houses and trees within ROUND metres, from the laser scan (2 m grid). No Blender.
uv run -q --with rasterio --with pyproj --with scipy --with pillow --with fast-simplification --with "shapely>=2.1" python parts/cristo_rei/around.py
Writes round.bin (read by near.js: counts of ground corners, ground indices, house corners, trees; then the data) and the ground's pictures round_in.webp (240 m across the middle), round_mid.webp (840 m) and round_out.webp.
Coordinates here: metres from the monument's middle, axes of the project (not turned), z as in the project. Corners go out as x, z, -y."""
import math, pathlib, struct, sys
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent.parent/'tools')]
import numpy as np, rasterio.features, shapely
from fast_simplification import simplify
from PIL import Image, ImageDraw
from scipy.interpolate import CubicSpline
from scipy.ndimage import binary_dilation, binary_opening, correlate, gaussian_filter, grey_opening, label, map_coordinates, maximum, maximum_filter, median, minimum_filter, sum as sizes
from height import height
from shape import *
srgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
rng = np.random.default_rng(11); S = 2.; R = ROUND
blur = lambda n, s: (lambda a: (a - a.mean())/a.std())(gaussian_filter(rng.standard_normal((n, n)), s, mode='wrap'))
turn = lambda P: [(x*math.cos(TURN) - y*math.sin(TURN), x*math.sin(TURN) + y*math.cos(TURN)) for x, y in P]                    # own frame of the monument to the axes here

# read off the shaded laser picture; colours from photos 28, 70, 21 and 319
MOTORWAY = [(-287, 233), (-223, 227), (-240, 100), (-235, 33), (-253, -100), (-267, -220), (-300, -353), (-337, -533), (-355, -620), (-400, -620), (-383, -527), (-387, -300), (-367, -167), (-337, -73), (-300, 67), (-297, 180)]
PLAZA = [(-62, 68), (-20, 84), (12, 92), (32, 94), (55, 82), (96, 57), (150, 50), (152, 44), (60, 42), (52, 30), (50, -20), (48, -42), (44, -100), (30, -130), (-20, -160), (-90, -140), (-148, -118), (-138, -104), (-110, -112), (-78, -104), (-72, -45), (-56, 0), (-58, 36)]
FIELD = [(50, 24), (92, 24), (122, 14), (138, -8), (150, -48), (118, -46), (80, -40), (52, -44)]                               # grass under the olives of photo 319
GROVE = [(-62, 66), (-84, 42), (-104, 8), (-120, -40), (-146, -98), (-112, -110), (-100, -60), (-72, -40), (-58, 0), (-60, 36)]
MEADOW = [[(-200, -290), (-135, -290), (-110, -180), (-165, -140)], [(150, 45), (225, 62), (262, 100), (292, 60), (290, 10), (235, -5), (175, -25), (150, 10)], [(105, -292), (185, -228), (205, -280), (140, -322)]]
ROADS = [(9, [(287, -3), (233, -20), (187, -73), (133, -140), (40, -213), (-13, -253), (-93, -340), (-133, -367)]), (7, [(-200, 90), (-142, 112), (-100, 118), (-50, 148), (0, 159), (50, 184), (100, 179), (132, 172), (155, 178), (180, 214)]),
         (5, [(-142, 112), (-128, 145), (-150, 185), (-200, 222)]), (5, [(-163, -110), (-159, -50), (-150, 5), (-128, 70), (-96, 95), (-50, 98), (-37, 82)]), (9, [(200, -253), (330, -215), (470, -190), (530, -205), (620, -262), (700, -292), (800, -300), (900, -270)]), (8, [(205, -285), (330, -262), (480, -232), (545, -245)]), (9, [(600, -82), (650, -86), (700, -40), (770, 20)]), (8, [(770, 20), (850, -80), (915, -170)]),
         (9, [(287, -3), (300, -70), (420, -92), (600, -82)]), (8, [(200, -253), (240, -330), (285, -410)]), (9, [(-260, -545), (-150, -520), (0, -530), (110, -480), (200, -480), (285, -410), (420, -390), (600, -330), (760, -330), (900, -310)])]
TOLL = [(-354, -190), (-264, -206), (-267, -221), (-356, -206)]                                                                 # roof over the toll gates
WALK = (3.4, [(52, 27), (72, 8), (92, -16), (107, -42)])                                                                        # gravel between the two rows of olives
LAWN = turn([(-11, 54), (11, 54), (15, 84), (-15, 84)])                                                                         # grass with its white border north of the monument, photo 21

SANCTUARY = [(-150, -110), (-112, -196), (-10, -208), (60, -190), (200, -70), (162, 60), (60, 100), (-60, 100), (-160, 20)]          # its own few buildings are made by hand: the finder took clumps of trees for houses here and missed the pilgrims' house for its gables
HALLS = [((-94.6, -78.8), 77.2, 41.5, 19., 105.0, 1.7), ((-64, -99), 77.2, 32, 13, 103.8, 1.9), ((-125, -126), -12.5, 38, 11.5, 100.9, 1.6)]     # open halls with green metal roofs, photo 312: middle, direction, length, width, eaves, rise
HOUSE = turn([(-31.4, -164.6), (34.4, -164.6), (34.4, -190.5), (-31.4, -190.5)])                                                 # the pilgrims' house, built by build.py centre()
PALMS = [((15, -178), 17), ((60, 46), 9), ((90, 49), 9), ((118, 45), 9)]                                                         # photos 312 and 319: middle and reach of the groups
PITCH, AXIS = (104., -231.), 35.5                                                                                                # football ground of photo 312: middle and direction
SCRUB = [(50, -46), (130, -46), (118, -100), (52, -130)]                                                                         # palms stand between the trees here too, photo 312
def oblong(c, deg, l, w): c0, s0 = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return [(c[0] + x*c0 - y*s0, c[1] + x*s0 + y*c0) for x, y in ((-l/2, -w/2), (l/2, -w/2), (l/2, w/2), (-l/2, w/2))]
def grids():
    n = 2*math.ceil((R + 14)/S) + 1; a = (np.arange(n) - n//2)*S; x, y = np.meshgrid(a, a); g, s = (v.reshape(x.shape) for v in height((x + CENTRE[0]).ravel(), (y + CENTRE[1]).ravel()))
    hole = ~(np.isfinite(g) & np.isfinite(s)); g[hole] = np.nanmedian(g[-1]) if hole[-1].any() else -13.; low = g < -8.8
    if hole.any():                                                                                                             # no laser there: carry the last height on
        from scipy.ndimage import distance_transform_edt; i = distance_transform_edt(hole, return_indices=True)[1]; g, s = g[tuple(i)], s[tuple(i)]; s[hole] = g[hole]
    bed = grey_opening(g, (31, 31)); heap, n = label((g - bed > 2.5) & (np.hypot(*np.gradient(gaussian_filter(bed, 6), S)) < .3) & (y < 0)); k = np.arange(1, n + 1)                              # heaps of earth against tall houses: the scan took their walls for ground
    wrong = np.isin(heap, k[(sizes(np.ones_like(g), heap, k) < 260) & (maximum(g - bed, heap, k) > 5) & ((median(s - g, heap, k) > 9) | (maximum(g - bed, heap, k) > 14))]); g = np.where(binary_dilation(wrong, iterations=2), bed, g)
    c0, s0 = math.cos(math.radians(AXIS)), math.sin(math.radians(AXIS)); u, v = (x - PITCH[0])*c0 + (y - PITCH[1])*s0, (y - PITCH[1])*c0 - (x - PITCH[0])*s0; flat = (abs(u) < 60) & (abs(v) < 37); g = np.where(flat, 94., np.where((u > -108) & (u <= -60) & (abs(v) < 40), np.minimum(g, 97.5), g)); s = np.where((u > -108) & (u < 60) & (abs(v) < 40), g, s)
    return a, x, y, g, s, hole & (y < -300)
def mask(polys, a, grow=0): return rasterio.features.rasterize([shapely.Polygon(p).buffer(grow) for p in polys], out_shape=(len(a),)*2, transform=rasterio.Affine(S, 0, a[0] - S/2, 0, S, a[0] - S/2)).astype(bool)

def pieces(p):
    """A long outline in strips across its length, so that a row of houses can step down a hill."""
    q = np.array(p.minimum_rotated_rectangle.exterior.coords)[:4]; e = q[1] - q[0], q[2] - q[1]; L = [np.hypot(*v) for v in e]; k = int(np.argmax(L)); n = int(L[k]//16)
    if n < 2: return [p]
    u, w = e[k]/n, e[1 - k]; o = q[k]; return [c for i in range(n) for c in getattr(p.intersection(shapely.Polygon([o + u*i, o + u*(i + 1), o + u*(i + 1) + w, o + u*i + w])), 'geoms', [p.intersection(shapely.Polygon([o + u*i, o + u*(i + 1), o + u*(i + 1) + w, o + u*i + w]))]) if c.geom_type == 'Polygon' and c.area > 12]
def field(u0, v0, u1, v1):
    """A rectangle in the football ground's own axes, along it and across."""
    c0, s0 = math.cos(math.radians(AXIS)), math.sin(math.radians(AXIS)); return [(PITCH[0] + u*c0 - v*s0, PITCH[1] + u*s0 + v*c0) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
def stadium(tri, box, g, at):
    """Hall with a white arched roof, blue and grey seats in front of it, a low roofed stand along one side, white walls, masts and goals: photo 312."""
    spot = lambda u, v, z: (*field(u, v, u, v)[0], z)
    def quad(P, col, up):
        n = np.cross(np.subtract(P[2], P[0]), np.subtract(P[3], P[1])); m = np.subtract(spot(*up), spot(0, 0, 0)); P = P if np.dot(n, m) > 0 else P[::-1]
        for t in ((0, 1, 2), (0, 2, 3)): tri([P[i] for i in t], col, [(0, 0)]*3)
    def block(u0, v0, u1, v1, z0, z1, col): box(np.mean(field(u0, v0, u1, v1), 0), AXIS, u1 - u0, v1 - v0, z0, z1, col)
    H0, H1, V0, V1, low, white = -106, -75, -16, 30, 96.5, (226, 223, 214)
    arch = [(H0 + (H1 - H0)*k, 104 + 3.4*math.sin(math.pi*k)) for k in np.linspace(0, 1, 9)]
    for (u0, z0), (u1, z1) in zip(arch, arch[1:]):
        quad([spot(u0, V0 - .5, z0), spot(u1, V0 - .5, z1), spot(u1, V1 + .5, z1), spot(u0, V1 + .5, z0)], (228, 226, 219, 0), (0, 0, 1))
        for v, d in ((V0, -1), (V1, 1)): quad([spot(u0, v, low), spot(u1, v, low), spot(u1, v, z1), spot(u0, v, z0)], (*white, 128), (0, d, 0))
    for u, d in ((H0, -1), (H1, 1)): quad([spot(u, V0, low - 3), spot(u, V1, low - 3), spot(u, V1, 104), spot(u, V0, 104)], (*white, 128), (d, 0, 0))
    for i in range(11): block(-74 + 1.35*i, V0 + 2, -72.65 + 1.35*i, V1 - 2, 93.5, 100.6 - .5*i, (76, 104, 158) if i in (0, 1, 5, 10) else (166, 172, 178))                                 # rows of seats
    block(-34, 36.4, 26, 36.7, 94, 97.2, white); block(-34, 32.6, 26, 36.9, 97.2, 97.4, (214, 216, 214)); [block(-34 + 1.8*k, 34 + 1.2*k - 1.2, 26 - 1.8*k, 35 + 1.2*k - 1.2, 94, 94.45 + .4*k, (170, 172, 172)) for k in range(2)]
    for u in np.linspace(-33.8, 25.6, 9): block(u, 32.8, u + .2, 33, 94, 97.2, (64, 84, 140))
    ring = [(-107, -39.5), (59, -39.5), (59, 39.5), (-107, 39.5), (-107, -39.5)]
    for (u0, v0), (u1, v1) in zip(ring, ring[1:]):                                                                          # the wall, in steps down the slope
        n = int(np.hypot(u1 - u0, v1 - v0)//6)
        for k in range(n):
            p, q = ((u0 + (u1 - u0)*f, v0 + (v1 - v0)*f) for f in (k/n, (k + 1)/n)); z = [at(g, spot(*p, 0)[:2]), at(g, spot(*q, 0)[:2])]; block(min(p[0], q[0]) - .12, min(p[1], q[1]) - .12, max(p[0], q[0]) + .12, max(p[1], q[1]) + .12, min(z) - 1.2, max(z) + 2.5, white)
    for u in (-50, 50):
        s0 = 1 if u > 0 else -1; [block(u - .06, v - .06, u + .06, v + .06, 94, 96.44, (240, 240, 236)) for v in (-3.66, 3.66)]; block(u - .06, -3.72, u + .06, 3.72, 96.38, 96.5, (240, 240, 236)); [block(min(u, u + 1.6*s0), v - .03, max(u, u + 1.6*s0), v + .03, 94.02, 94.1, (225, 225, 220)) for v in (-3.66, 3.66)]
    for u in (-46, 46):
        for v in (-37.5, 37.8): block(u - .16, v - .16, u + .16, v + .16, 93.5, 114, (150, 152, 152)); block(u - 1.3, v - .15, u + 1.3, v + .15, 113.4, 115, (200, 202, 200))
def houses(x, y, g, s, a):
    up = s - g; f3 = lambda k: correlate(s, np.array(k, float)/9); mean = f3([[1]*3]*3); bx, by = 1.5*f3([[-1, 0, 1]]*3), 1.5*f3([[-1]*3, [0]*3, [1]*3]); rest = np.sqrt(np.clip(correlate(s*s, np.ones((3, 3))/9) - mean**2 - (bx**2 + by**2)*2/3, 0, None))     # how far 3 x 3 heights are from one plane: small on roofs, large in crowns and at walls
    inner = minimum_filter(up, 3) > 2; calm = inner & (rest < .6); core = binary_opening(calm, np.ones((2, 2))) | calm & (rest < .4); grow = binary_dilation(core, np.ones((3, 3))) & (up > 2); r = np.hypot(x, y); grow &= ~mask([SANCTUARY], a) & (r > 52) & (r < R + 6) & (g > -9) & ~mask([MOTORWAY, GROVE, field(-110, -42, 62, 42)], a) & ~mask([[(-320, 330), (-200, 330), (-215, 215), (-300, 215)]], a)
    lab, n = label(grow); on = lab*inner; count = np.maximum(np.bincount(on.ravel(), minlength=n + 1), 1); calmly = np.bincount(on.ravel(), calm.ravel(), n + 1)/count; V, C, U, roofs, polys = [], [], [], 0, []
    at = lambda f, p: f[tuple(np.clip(np.rint((np.array(p)[::-1] - a[0])/S).astype(int), 0, len(a) - 1))]
    def tri(P, c, uv): V.extend(P); C.extend([c]*3); U.extend(uv)
    for i, (p, k) in enumerate(rasterio.features.shapes(lab.astype(np.int32), lab > 0, transform=rasterio.Affine(S, 0, a[0] - S/2, 0, S, a[0] - S/2))):
        p = shapely.Polygon(p['coordinates'][0]).buffer(1, join_style='mitre').buffer(-1.4, join_style='mitre').simplify(1.9)
        if p.geom_type != 'Polygon' or p.area < 40: continue
        box = p.minimum_rotated_rectangle; calmness = calmly[int(k)]
        if calmness < (.42 if p.area < 260 else .3) or p.area/box.area < .5 and p.area < 200: continue                                 # crowns of trees
        if p.area/box.area > .8: p = box
        on_ = mask([list(p.exterior.coords)], a)
        if on_.any() and np.mean(g[on_] > np.percentile(s[on_], 20) - 1) > .3 and np.median(up[on_]) < 6: continue                     # a wood on a slope: its roof would run into the ground
        polys.append(p); todo = []; tint = srgb(rng.choice(['ddd6c8', 'e4dfd4', 'd6c9b0', 'd9cdbd', 'cfc6b8', 'dcc7a6', 'c9b9a6']))*rng.uniform(.94, 1.04)
        for q in pieces(p):
            inside = rasterio.features.rasterize([q.buffer(-1)] if not q.buffer(-1).is_empty else [q], out_shape=x.shape, transform=rasterio.Affine(S, 0, a[0] - S/2, 0, S, a[0] - S/2)).astype(bool)
            if inside.sum() < 2: continue
            h = s[inside]; todo.append([q, max(np.percentile(h, 20), g[inside].max() + 2.4), max(np.percentile(h, 92), g[inside].max() + 2.9), min(at(g, c) for c in q.exterior.coords) - .6])
        i = 0
        while i + 1 < len(todo):                                                                                               # strips of one height are one roof again
            (q, lo, hi, ft), (q2, lo2, hi2, ft2) = todo[i], todo[i + 1]; u = shapely.union(q.buffer(.05), q2.buffer(.05)).simplify(.2)
            if abs(hi - hi2) < 1.3 and u.geom_type == 'Polygon': todo[i] = [u, (lo + lo2)/2, (hi + hi2)/2, min(ft, ft2)]; todo.pop(i + 1)
            else: i += 1
        for q, lo, hi, ft in todo:
            q = shapely.geometry.polygon.orient(q); ring = np.array(q.exterior.coords)[:-1]; w = 2*q.area/q.length; pitched = p.area < 700 and (hi - lo > .5 and w < 11 or q.area < 170); eave = max(lo + (.1 if pitched else .4), ft + 2.6); wall = tint*rng.uniform(.97, 1.03)
            along = 0
            for b, c in zip(ring, np.roll(ring, -1, 0)):
                d = np.hypot(*(c - b)); f = [(0, 0), (d, 0), (d, eave - ft), (0, eave - ft)]; P = [(*b, ft), (*c, ft), (*c, eave), (*b, eave)]
                for t in ((0, 1, 2), (0, 2, 3)): tri([P[j] for j in t], (*wall, 255 if d > 3.4 else 128), [(f[j][0] + (0 if d < 3 else (d % 3.1)/-2), f[j][1]) for j in t])
            top = q.buffer(.35, join_style='mitre') if pitched else q; ridge = top.buffer(-w*.46, join_style='mitre') if pitched else None
            while ridge is not None and ridge.is_empty: w *= .85; ridge = top.buffer(-w*.46, join_style='mitre')
            red = srgb(rng.choice(['a8583c', 'b06446', '9c5a42', 'b5704f']))*rng.uniform(.93, 1.05); grey = srgb(rng.choice(['aaa59c', '9a958d', 'b9b3a8', 'a2867a'])); col = red if pitched else grey; rise = np.clip(max(hi - lo, w*.42), .9, 3.2)
            for part, inner in ((top.difference(ridge), 0), (ridge, 1)) if pitched else ((top, 1),):
                for t in getattr(shapely.constrained_delaunay_triangles(part), 'geoms', []):
                    P = np.array(shapely.geometry.polygon.orient(t).exterior.coords)[:3]; z = [eave + (rise if pitched and (inner or shapely.distance(top.exterior, shapely.Point(v)) > w*.2) else 0) for v in P]
                    tri([(*v, h) for v, h in zip(P, z)], (*col, 0), [(0, 0)]*3)
            roofs += 1
    top = np.median(s[mask([TOLL], a)]); hi, lo = ([(*p, z) for p in TOLL] for z in (top, top - 1.4)); face = lambda A, B, C, D: (tri([A, B, C], (201, 197, 188, 128), [(0, 0)]*3), tri([A, C, D], (201, 197, 188, 128), [(0, 0)]*3))
    face(*hi[::-1]); face(*lo); [face(lo[(i + 1) % 4], lo[i], hi[i], hi[(i + 1) % 4]) for i in range(4)]
    for c, deg, l, w, eave, rise in HALLS:                                                                                     # green roofs on posts, darkness under them
        E, I = oblong(c, deg, l, w), oblong(c, deg, l - 3, w - 3); d = max(l - w, 2)/2; m = math.radians(deg); ends = [(c[0] + k*d*math.cos(m), c[1] + k*d*math.sin(m), eave + rise) for k in (-1, 1)]; g0 = min(at(g, p) for p in E) - .5; V0 = [(*p, eave) for p in E]; col = (52, 78, 70, 0); polys.append(shapely.Polygon(E))
        for f in ((V0[0], V0[1], ends[1]), (V0[0], ends[1], ends[0]), (V0[1], V0[2], ends[1]), (V0[2], V0[3], ends[0]), (V0[2], ends[0], ends[1]), (V0[3], V0[0], ends[0])): tri(f, col, [(0, 0)]*3)
        for i in range(4):
            j = (i + 1) % 4
            for P, z0, z1, k in ((E, eave - .35, eave, (42, 62, 56, 128)), (I, g0, eave - .1, (74, 72, 66, 128))): a0, b0 = P[i], P[j]; q = [(*a0, z0), (*b0, z0), (*b0, z1), (*a0, z1)]; tri([q[0], q[1], q[2]], k, [(0, 0)]*3); tri([q[0], q[2], q[3]], k, [(0, 0)]*3)
            for u in np.linspace(0, 1, 7)[:-1]:
                p = [E[i][k] + (E[j][k] - E[i][k])*u for k in (0, 1)]; p = [p[k] + (c[k] - p[k])*.05 for k in (0, 1)]; Q = [(p[0] + x, p[1] + y) for x, y in ((-.14, -.14), (.14, -.14), (.14, .14), (-.14, .14))]
                for n in range(4): o = (n + 1) % 4; q = [(*Q[n], g0), (*Q[o], g0), (*Q[o], eave - .1), (*Q[n], eave - .1)]; tri([q[0], q[1], q[2]], (206, 202, 192, 128), [(0, 0)]*3); tri([q[0], q[2], q[3]], (206, 202, 192, 128), [(0, 0)]*3)
    def box(c, deg, l, w, z0, z1, col):                                                                                         # street things of the car park
        m = math.radians(deg); u, v = np.array((math.cos(m), math.sin(m)))*l/2, np.array((-math.sin(m), math.cos(m)))*w/2; Q = [c - u - v, c + u - v, c + u + v, c - u + v]; hi = [(*q, z1) for q in Q]; lo = [(*q, z0) for q in Q]
        for f in (hi, *[(lo[i], lo[(i + 1) % 4], hi[(i + 1) % 4], hi[i]) for i in range(4)]): tri(f[:3], (*col, 128), [(0, 0)]*3); tri((f[0], f[2], f[3]), (*col, 128), [(0, 0)]*3)
    stadium(tri, box, g, at); polys.append(shapely.Polygon(field(-108, -40, -56, 40)))
    edge = shapely.Polygon(PLAZA).exterior
    for d in np.arange(0, edge.length, 3.):
        a0, a1 = (np.array(edge.interpolate(k).coords[0]) for k in (d, min(d + 2.96, edge.length))); c = (a0 + a1)/2
        if np.hypot(*c) > 52 and np.hypot(*(a1 - a0)) > 1: box(c, math.degrees(math.atan2(*(a1 - a0)[::-1])), np.hypot(*(a1 - a0)), .22, at(g, c) - .2, at(g, c) + .13, (188, 183, 172))      # kerb
    for x0, deg in ((-55., 0), (37., 0)):                                                                                       # a row of wheel stops on each side, where cars stand in photo 302
        for y0 in np.arange(-112, -50, 2.5): c = np.array((x0, y0)); box(c, 90, 1.6, .18, at(g, c) - .05, at(g, c) + .11, (170, 166, 156))
    for y0 in np.arange(-106, -46, 11.):                                                                                        # stone benches along the east side
        c = np.array((44., y0)); z = at(g, c); box(c, 90, 1.9, .5, z + .38, z + .47, (190, 180, 162)); [box(c + (0, k), 90, .16, .44, z - .05, z + .38, (172, 163, 148)) for k in (-.72, .72)]
    for y0 in (-56., -70., -84., -98.):                                                                                         # brick pergolas west of the car park, photos 200 and 302
        c = np.array((-65., y0)); z = max(at(g, c + (i, j)) for i in (-2, 2) for j in (-3, 3))
        for i in (-1.9, 1.9):
            for j in (-2.9, 2.9): box(c + (i, j), 0, .55, .55, z - .8, z + 2.6, (152, 82, 60))
            box(c + (i, 0), 90, 7., .22, z + 2.6, z + 2.82, (104, 76, 54))
        for j in np.linspace(-3.1, 3.1, 8): box(c + (0, j), 0, 4.9, .11, z + 2.82, z + 2.96, (116, 86, 60))
    polys.append(shapely.Polygon(HOUSE)); print(len(polys), 'houses,', roofs, 'roofs,', len(V)//3, 'triangles'); return np.array(V), np.array(C), np.array(U), polys

def trees(x, y, g, s, built, a):
    """One tree per top of the canopy: x, y, ground, height, radius, kind (0 olive, 1 broad, 2 pine, 3 small, 4 palm)."""
    up = s - g; up[built | (np.hypot(x, y) < 50) | (g < -8) | mask([field(-110, -41, 61, 41)], a)] = 0; up[mask([MOTORWAY], a, 4) | mask([[(-330, 330), (-200, 330), (-200, 225), (-310, 225)]], a)] = 0; soft = gaussian_filter(up, .6); hood = np.where(soft > 6, maximum_filter(soft, 5), maximum_filter(soft, 3)); top = (soft == hood) & (soft > .55) & (up > .9); j, i = np.nonzero(top)
    r = np.hypot(x[j, i], y[j, i]); near = r < R + 8; j, i = j[near], i[near]; grove = mask([GROVE, FIELD], a, 3)[j, i]; h = maximum_filter(up, 3)[j, i]*1.08 + .25; steep = np.hypot(*np.gradient(gaussian_filter(g, 1), S))[j, i]; u = rng.random(len(j))
    kind = np.select([grove | (h < 3.6) & (steep < .2), h < 3.4, u < .22], [0, 3, 2], 1); palm = np.any([np.hypot(x[j, i] - c[0], y[j, i] - c[1]) < q for c, q in PALMS], 0) & (h > 2) & (u < .6) | mask([SCRUB], a)[j, i] & (h > 2.5) & (u > .74); kind[palm] = 4; h = np.where(kind == 0, np.clip(h, 2.4, 5), np.where(palm, np.clip(h, 3.5, 8), h)); rad = np.select([kind == 0, kind == 3, kind == 2, kind == 4], [h*.52, h*.62, h*.36, np.clip(h*.6, 2.4, 3.6)], h*.45); px, py = x[j, i] + rng.uniform(-.7, .7, len(j)), y[j, i] + rng.uniform(-.7, .7, len(j))
    keep = (steep < .9) | (h > 2.2) | (u < .5); T = np.stack([px, py, g[j, i] - .1, h, np.clip(rad, .6, 5.5), kind], 1)[keep]; row = turn([(x, -153.5) for x in (-28, -19, -10, 13, 22, 31)] + [(x, -203) for x in range(-30, 36, 11)]); T = np.vstack([T, [(px, py, map_coordinates(g, [[(py - a[0])/S], [(px - a[0])/S]], order=1)[0] - .1, h, h*.45, 1) for (px, py), h in zip(row, rng.uniform(5.5, 7.5, len(row)))]]); T[:, 3:5] *= np.where(T[:, 5] == 1, 1.15, 1)[:, None]; more = [(x + rng.uniform(-2, 2), v + rng.uniform(-2, 2), rng.uniform(6, 9.5), .42, 2 if rng.random() < .35 else 1) for x in (-212, -204) for v in np.arange(-190, 190, 6.5)]      # belts by the motorway and behind the house, the long palm row of photo 319
    more += [(x + .06*v*(v < 0) + rng.uniform(-2.5, 2.5), v + rng.uniform(-2.5, 2.5), rng.uniform(7, 12), rng.uniform(.42, .56), 2 if rng.random() < .3 else 1) for x in (-222, -214, -196, -188, -180) for v in np.arange(-330 if x > -190 else -260, 205, 5.5) if rng.random() < .82 and not (-60 < v < 30 and x > -200)]      # the dense wood beside it, photo 312
    more += [(*q, rng.uniform(4.5, 8), .55, 1) for q in ((x + rng.uniform(-2, 2), y0 + rng.uniform(-2, 2)) for x in np.arange(158, 285, 6.) for y0 in (60 + (x - 150)*.38, 67 + (x - 150)*.38)) if rng.random() < .85]                   # leafy row behind the palms, photo 319
    more += [(*q, rng.uniform(5.5, 9), .45, 1) for q in turn([(x + rng.uniform(-3, 3), v + rng.uniform(-3, 3)) for x in range(-70, 75, 8) for v in (-214, -224)])]
    more += [(*q, rng.uniform(5, 7), .5, 4) for p0, p1 in (((58, 60), (158, 46)), ((158, 40), (166, -50))) for q in (np.array(p0) + (np.array(p1) - p0)*k for k in np.arange(0, 1, 7/np.hypot(*np.subtract(p1, p0))))]
    T = np.vstack([T, [(q[0], q[1], map_coordinates(g, [[(q[1] - a[0])/S], [(q[0] - a[0])/S]], order=1)[0] - .1, q[2], q[2]*q[3], q[4]) for q in more]]); T[:, 3:5] *= np.where(np.isin(T[:, 5], (0, 2)), 1.18, 1)[:, None]; road = shapely.union_all([shapely.LineString(L).buffer(w/2 + 1.5) for w, L in ROADS]); T = T[shapely.distance(road, shapely.points(T[:, 0], T[:, 1])) > .8*T[:, 4]]; ground_ = shapely.Polygon(field(-110, -42, 62, 42)).union(shapely.Polygon(MOTORWAY).buffer(2)); T = T[~shapely.contains_xy(ground_, T[:, 0], T[:, 1])]; i, j = (np.clip(np.rint((T[:, k] - a[0])/S).astype(int), 0, len(a) - 1) for k in (1, 0)); T = T[~built[i, j]]; tall = T[:, 3] > 12; T[tall, 4] *= 12/T[tall, 3]; T[tall, 3] = 12; print(len(T), 'trees'); return T

def ground(x, y, g, a, gone, target=36000):
    """Runs on under the near version's own ground, 1.2 m deeper: a hole in it was pulled out of shape by the simplifier."""
    r = np.hypot(x, y); e = (lambda t: t*t*(3 - 2*t))(np.clip((r - EDGE)/5, 0, 1)); z = gaussian_filter(g, .7)*e + (GROUND[-1][1] - .02)*(1 - e) - 1.2*np.clip((EDGE - 1 - r)/3, 0, 1); n = len(a); i = np.arange(n*n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    q = q[(r.ravel()[q].max(1) < R + 10) & (z.ravel()[q].max(1) > -9.3) & ~gone.ravel()[q].any(1)]; t = np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); u, t = np.unique(t, return_inverse=True); return simplify(np.stack([x, y, z], -1).reshape(-1, 3)[u].astype(np.float32), t.reshape(-1, 3), target_count=target)

def picture(name, half, px, x, y, g, s, polys, T, a):
    """The ground from above, drawn: classes from slope and houses, then plazas, roads and paths; darker under trees."""
    k = px/(2*half); m = (np.arange(px) + .5)/k - half; row, col = np.meshgrid((m - a[0])/S, (m - a[0])/S, indexing='ij'); up_ = lambda f: map_coordinates(f.astype(float), (row, col), order=1)
    def draw(shapes, grow=0, soft=.5):
        im = Image.new('L', (px, px)); d = ImageDraw.Draw(im); out = lambda P: [((u + half)*k, (v + half)*k) for u, v in P]
        for q in shapes:
            q = q.buffer(grow) if grow else q
            for part in getattr(q, 'geoms', [q]):
                if not part.interiors: d.polygon(out(part.exterior.coords), fill=255); continue
                one = Image.new('L', (px, px)); e = ImageDraw.Draw(one); e.polygon(out(part.exterior.coords), fill=255); [e.polygon(out(i.coords), fill=0) for i in part.interiors]; im.paste(255, mask=one)
        return gaussian_filter(np.asarray(im)/255., soft*min(k, 2))[..., None]
    P = shapely.Polygon; line = lambda w, L: shapely.LineString(shapely.LineString(L).segmentize(6).coords).simplify(.1).buffer(w/2)
    wide, mid, fine, tiny = (blur(px, max(v*k, .5)) for v in (14, 3.5, .9, .3)); wide, mid, fine, tiny = (v[..., None] for v in (wide, mid, fine, tiny)); soft01 = lambda v, lo, hi: np.clip((v - lo)/(hi - lo), 0, 1)
    slope = up_(np.hypot(*np.gradient(gaussian_filter(g, 1), S)))[..., None]; town = np.zeros(x.shape); town[mask([list(p.exterior.coords) for p in polys], a)] = 1; town = up_(gaussian_filter(town, 7))[..., None] if polys else 0*slope
    dry, green, earth, scrub, tar, gravel = (srgb(c) for c in ('9b8c5e', '6f7440', '8d7a5b', '59603a', '837f79', 'b3a78f')); mix = lambda c, d, t: c*(1 - t) + d*t
    c = mix(dry, green, soft01(wide*.6 + mid*.5, -.3, .9)); c = mix(c, earth, .8*soft01(mid*.6 + fine*.5 - wide*.3, .5, 1.3)); c = mix(c, scrub, soft01(slope + .08*mid, .22, .5)*.8); c = mix(c, tar*(1 + .02*mid), soft01(town, .10, .16)*soft01(slope, .16, .09))
    for q in MEADOW: c = mix(c, mix(srgb('a3935f'), srgb('86854a'), soft01(wide*.5 + mid*.6, -.4, 1)), draw([P(q)], soft=2))
    c = mix(c, tar*.98*(1 + .015*mid), draw([P(MOTORWAY)])); c = mix(c, srgb('8f887c')*(1 + .012*wide + .02*fine + .035*tiny), draw([P(PLAZA)]))      # old tar, the gravel comes on it below; photos 200 and 302
    marks0 = [(x0 + o, y0) for x0 in (-40.5, -13, 24.5) for o, y0 in ((-1.7, 0), (-.9, 0), (.8, 0), (1.6, 0))]
    worn = draw([P(PLAZA)]); drive = np.random.default_rng(23); marks = []                       # wheels go round the monument's circle and off to the road in the south and east
    for _ in range(70):
        w = drive.choice(3, p=(.45, .3, .25)); off = drive.normal(0, 5); L = [[(58*math.cos(q) + (off + 4)*math.cos(q), 58*math.sin(q) + (off + 4)*math.sin(q)) for q in np.linspace(*sorted(drive.uniform(-2.9, 2.2, 2)), 14)], [(-45 + off*2, -50), (-30 + off*2, -90), (-8 + off, -130), (14 + off*.4, -165)], [(20, 78 + off*.6), (60, 66 + off*.6), (100, 48 + off*.3), (150, 47 + off*.2)]][w]
        L = [(u + e, v + f) for (u, v), (e, f) in zip(L, drive.normal(0, 2.2 if w else .5, (len(L), 2)))]
        if len(L) > 1 and shapely.LineString(L).length > 5: l = shapely.LineString(CubicSpline(range(len(L)), L)(np.linspace(0, len(L) - 1, 60))); marks += [l.offset_curve(s*.75).buffer(.16) for s in (1, -1)]
    marks += [shapely.LineString([(x0 + drive.normal(0, .3), y0) for y0 in np.linspace(-46, -116, 7)]).buffer(.16) for x0, _ in marks0]
    lane = draw([shapely.Point(0, 0).buffer(61).difference(shapely.Point(0, 0).buffer(52)), line(7, [(-38, -50), (-26, -90), (-8, -130), (14, -165)]), line(6, [(20, 80), (60, 68), (100, 50), (150, 47)])], soft=3)
    rut = draw([m for m in marks if not m.is_empty], soft=.5); swept = gaussian_filter(rut[..., 0], 1.1*k)[..., None]; kerbside = worn - draw([P(PLAZA).buffer(-3.2)], soft=3); park = draw([P([(-56, -46), (38, -46), (38, -116), (-56, -116)])], soft=4); aisle = draw([line(3.6, [(x0, -47), (x0, -115)]) for x0 in (-40.5, -13, 24.5)], soft=2.5)      # wheels sweep the gravel off the tar into the strips between them, against the kerbs and into patches
    track = draw([m.buffer(.45) for m in marks if not m.is_empty], soft=.3); pick = np.random.default_rng(7); bare = []
    for _ in range(46):                                                                                                        # where the gravel is gone to the old tar
        cx, cy = pick.uniform((-140, -150), (100, 85)); r = pick.uniform(2, 7); turn_ = pick.uniform(0, math.pi); q = np.linspace(0, 2*math.pi, 13)[:-1]; rr = r*pick.uniform(.55, 1.45, 12); ex, ey = rr*np.cos(q)*1.8, rr*np.sin(q)*.7
        bare.append(P(list(zip(cx + ex*math.cos(turn_) - ey*math.sin(turn_), cy + ex*math.sin(turn_) + ey*math.cos(turn_)))))
    bare = soft01(draw(bare, soft=.5) + .22*fine + .18*tiny, .35, .65)
    loose = soft01(.80 + .14*fine + .14*tiny + .5*kerbside - .85*track - .55*lane*swept - .9*bare - .5*aisle, .15, .65); ridge = soft01(swept - track*1.2, .10, .34)*soft01(fine + .5*tiny, -.6, .3); loose = np.maximum(loose, ridge*.9)
    c = mix(c, srgb('bab09e')*(1 + .035*fine + .06*tiny), worn*loose*.62); c = c*(1 - worn*(.10*rut*(1 - loose) + .13*soft01(tiny + .5*fine, 2.1, 2.7) + .11*track))
    rim = worn - draw([P(PLAZA).buffer(-1.8)], soft=2); foot = draw([shapely.Point(0, 0).buffer(50.4)], soft=2) - draw([shapely.Point(0, 0).buffer(47.6)]); weeds = np.clip(rim*.9 + foot + .5*draw([line(1., [(x0, -114), (x0, -48)]) for x0 in (-55.6, 37.6, -26, 8)], soft=1), 0, 1); c = mix(c, mix(srgb('77743f'), srgb('5b6a30'), soft01(fine, -1, 1)), weeds*soft01(fine*.45 + tiny*.8 + mid*.35, .55, 1.15)*.8)      # tufts of grass along the edges
    c = mix(c, mix(srgb('7f7a4a'), srgb('5f7534'), soft01(mid*.8 + fine*.3 + wide*.4, -.2, 1.1)), np.maximum(draw([P(FIELD)], soft=1), draw([P(GROVE)], soft=1))); c = mix(c, mix(gravel, earth, soft01(fine + mid, .6, 1.6)*.5), draw([line(*WALK)], soft=.8))
    c = mix(c, srgb('c3bdb1'), draw([P(LAWN)], 1.6)); c = mix(c, mix(srgb('5a7230'), srgb('6c7c38'), soft01(fine*.6 + mid, -.5, 1)), draw([P(LAWN)]))
    c = mix(c, srgb('c0b8aa'), draw([line(w + 3, L) for w, L in ROADS])*.8); c = mix(c, srgb('77757a')*(1 + .012*mid), draw([line(w, L) for w, L in ROADS]))
    bays = [line(.11, [(x0 - s*.4, y0), (x0 + s*4.6, y0)]) for x0, s in ((-55., 1), (37., -1)) for y0 in np.arange(-113.25, -48, 2.5)]; c = mix(c, srgb('cfccc2'), draw(bays, soft=.3)*(.55 + .2*np.clip(fine, -1.5, 1.5)))      # faded lines of the bays
    apron, path = P(turn([(-36, -196), (39, -196), (39, -160), (-36, -160)])), P(turn([(-1, -161), (4, -161), (4, -62), (-1, -62)]))      # round the pilgrims' house and up to the monument
    for q in (apron, path): c = mix(c, srgb('8d877c'), draw([q], .45, soft=.3)); c = mix(c, srgb('bfb5a3')*(1 + .025*mid + .04*tiny), draw([q], soft=.3))
    beds = [P(turn([(x0, -158), (x1, -158), (x1, -149), (x0, -149)])) for x0, x1 in ((-32, -5), (8, 35))]
    c = mix(c, srgb('d6d0c2'), draw(beds, .4, soft=.3)); c = mix(c, mix(srgb('566b2e'), srgb('76793f'), soft01(mid + fine*.6, -.5, 1.2)), draw(beds, soft=.3))
    c = c*(1 - .34*draw([P(HOUSE).buffer(.9, join_style='mitre')], soft=1.4))                                                    # dirt and damp at the foot of the walls
    edges = list(zip(PLAZA, PLAZA[1:] + PLAZA[:1])); c = mix(c, srgb('d6d0c2'), draw([line(3.2, e) for e in edges], soft=.3)*(1 - draw([P(LAWN)]))); c = mix(c, mix(srgb('5a6c2e'), srgb('80763f'), soft01(mid + fine*.6, -.5, 1.2)), draw([line(2.4, e) for e in edges], soft=.3))   # grass verge between kerbs
    rows = [line(.11, [(x0 - 4.6, y0), (x0 + 4.6, y0)]) for x0 in (-26., 8.) for y0 in np.arange(-113.25, -63, 2.5)] + [line(.11, [(x0, -113.25), (x0, -65.75)]) for x0 in (-26., 8.)]; c = mix(c, srgb('cfccc2'), draw(rows, soft=.3)*.5)      # two double rows of bays in the middle
    turf = mix(srgb('6d8a38'), srgb('8f8a4e'), soft01(mid*.6 + wide*.5 + fine*.2, .4, 1.5)); stripes = np.sin(((np.arange(px) + .5)/k - half)[None, :]*math.cos(math.radians(AXIS))*2*math.pi/11 + ((np.arange(px) + .5)/k - half)[:, None]*math.sin(math.radians(AXIS))*2*math.pi/11)[..., None]
    c = mix(c, srgb('a59a82')*(1 + .03*fine), draw([P(field(-107, -39, 59, 39))])); c = mix(c, turf*(1 + .03*np.sign(stripes)), draw([P(field(-54, -33.5, 54, 33))])); c = mix(c, srgb('a08a5c'), draw([P(field(u - 5, -5, u + 5, 5)) for u in (-47, 47)] + [P(field(-4, -4, 4, 4))], soft=5)*.6)      # football ground, worn before the goals
    w = max(.09, .35/k); chalk = [P(field(*q)).exterior.buffer(w) for q in ((-50, -32, 50, 32), (-50, -20.2, -33.5, 20.2), (33.5, -20.2, 50, 20.2), (-50, -9.2, -44.5, 9.2), (44.5, -9.2, 50, 9.2))] + [shapely.Point(*PITCH).buffer(9.15).exterior.buffer(w), shapely.LineString([field(0, v, 0, v)[0] for v in (-32, 32)]).buffer(w)]; c = mix(c, srgb('e6e6dc'), draw(chalk, soft=.3)*.8)
    walks = [line(2.6, q) for q in (turn([(-36, -178), (-70, -170), (-105, -140)]), turn([(39, -178), (75, -165), (105, -120), (112, -60)]), turn([(1, -196), (6, -235), (40, -262)]))]; c = mix(c, srgb('c2b496')*(1 + .04*mid + .05*tiny), draw(walks, soft=.4))   # gravel paths
    for off in (-14, 0, 14):                                                                                                   # lanes of the motorway
        axis = shapely.LineString([(-262 + off, 200), (-268 + off, 60), (-300 + off*1.6, -120), (-330 + off*1.6, -330), (-362 + off, -600)]); d = axis.segmentize(6).coords; c = mix(c, srgb('d8d5cc'), draw([shapely.LineString(d[i:i + 2]).buffer(.16) for i in range(0, len(d) - 1, 2)], soft=.3)*.8)
    near = T[(abs(T[:, 0]) < half + 6) & (abs(T[:, 1]) < half + 6)]; c = c*(1 - .38*draw([shapely.Point(t[0], t[1]).buffer(t[4]*.85) for t in near], soft=1.6)) if len(near) else c
    walls = draw(polys, 1.6, 1.4)*(1 - draw(polys)) if polys else 0; c = c*(1 - .3*walls)*(1 + .028*fine + .02*tiny)
    Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).save(HERE/name, quality=82, method=6); print(name, round((HERE/name).stat().st_size/1e3), 'kB')

def main():
    a, x, y, g, s, gone = grids(); s = np.where(np.hypot(x, y) < 24, g, s)
    floor = [(shapely.Polygon(HOUSE).buffer(7), 98.6)] + [(oblong(c, deg, l + 8, w + 8), float(min(g[int(round((p[1] - a[0])/S)), int(round((p[0] - a[0])/S))] for p in oblong(c, deg, l, w)))) for c, deg, l, w, eave, rise in HALLS]
    for q, level in floor:                                                                                                     # level ground under the hand-built house and halls
        m_ = mask([list((shapely.Polygon(q) if not hasattr(q, 'exterior') else q).exterior.coords)], a).astype(bool); s = np.where(m_, np.minimum(s, level + (s - g)), s); g = np.where(m_, level, g)
    V, C, U, polys = houses(x, y, g, s, a); built = binary_dilation(mask([list(p.exterior.coords) for p in polys], a, 1), iterations=2); T = trees(x, y, g, s, built, a); gv, gt = ground(x, y, g, a, gone)
    out = lambda P: np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1).astype('<f4').tobytes()
    (HERE/'round.bin').write_bytes(struct.pack('<4I', len(gv), 3*len(gt), len(V), len(T)) + out(gv) + gt.astype('<u4').tobytes() + out(V) + U.astype('<f4').tobytes() + np.clip(C, 0, 255).astype(np.uint8).tobytes() + out(T) + T[:, 3:].astype('<f4').tobytes())
    n = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); assert (n[C[::3, 3] == 0][:, 2] > -1e-6).all(), 'a roof looks down'; assert np.isfinite(V).all() and np.isfinite(gv).all() and len(T) < 15000
    print('ground', len(gt), 'triangles; round.bin', round((HERE/'round.bin').stat().st_size/1e6, 2), 'MB'); picture('round_in.webp', 120, 2048, x, y, g, s, polys, T, a); picture('round_mid.webp', 420, 2048, x, y, g, s, polys, T, a); picture('round_out.webp', R + 14, 2048, x, y, g, s, polys, T, a)
if __name__ == '__main__': main()
