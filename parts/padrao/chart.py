# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The engraved world map in the middle of the rose: names, dates, ships, small roses, as shapes in the frame of the map (metres, middle 0, 0, x east, y north on the map). Places read off photo 131 (px = pixel of the straightened picture), drawings after photos 102 and 146 to 149; names no photo shows clearly are marked ? in NAMES."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import numpy as np
from shapely import affinity as A
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union
LEAN = np.radians(-12.3)                # slabs, letters and ships stand towards true north, the map does not
SLAB = .58
at = lambda px, py: np.array([px / 100 - 8.2, 8.2 - py / 100])
CARRACKS = [(565, 718), (637, 860), (625, 972), (552, 1032), (1025, 915), (960, 982), (1122, 1022), (1262, 937)]
CARAVELS = [(690, 632), (742, 767), (705, 822), (720, 902), (780, 942), (775, 1007)]
NAMES = [('R. DA PRATA', 545, 1008), ('1500', 598, 922), ('PORTO SEGURO', 588, 931), ('1502', 560, 957), ('CANANEA', 552, 966), ('1500', 652, 655), ('TERRA NOVA', 645, 664), ('1427', 706, 762), ('AÇORES', 703, 771), ('MADEIRA', 742, 788), ('1445 C. VERDE', 700, 842), ('BOJADOR', 760, 806), ('1446', 752, 838), ('GUINÉ', 757, 847), ('PRINCIPE', 798, 898), ('S. TOMÉ', 786, 907), ('R. CONGO', 838, 926), ('1485', 835, 958), ('1486', 842, 985), ('1488', 846, 1012), ('1488', 862, 1046), ('NATAL', 893, 1022), ('1488', 888, 1034), ('1497', 896, 1010), ('CABO DA BOA', 838, 1079), ('ESPERANÇA', 838, 1088), ('R. DE QUELIMANE', 916, 990), ('1498', 902, 980),
         ('MADAGASCAR', 936, 1012), ('1500', 930, 1022), ('1503', 942, 1000), ('ORMUZ', 962, 868), ('1507', 965, 878), ('DIU', 1036, 876), ('1509', 1052, 877), ('DAMÃO', 1056, 885), ('GOA', 1060, 899), ('1498', 1064, 912), ('CALECUTE', 1064, 921), ('CEILÃO', 1088, 954), ('MALACA', 1165, 984), ('JAPÃO', 1322, 906), ('CHINA', 1213, 936), ('TIMOR', 1206, 1042)]
def lines(p, w): return unary_union([LineString(q).buffer(w / 2, quad_segs=2, cap_style='round') for q in p])
def bow(a, b, h, n=9): a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n)[:, None]; d = b - a; m = np.array([-d[1], d[0]]); return a + d * t + m * h * 4 * t * (1 - t)
def cross(c, r): c = np.array(c); return unary_union([Polygon([c + r * (np.array(u) * x + np.array((-u[1], u[0])) * y) for x, y in ((.08, .10), (.62, .16), (1, .42), (1, -.42), (.62, -.16), (.08, -.10))]) for u in ((1, 0), (0, 1), (-1, 0), (0, -1))])
def carrack():
    """(ink, red lines): width about 1, keel at y 0."""
    hull = Polygon([(-.34, .26), (-.30, .02), (-.05, 0), (.28, .0), (.40, .03), (.38, .18), (.24, .16), (.20, .09), (-.05, .06), (-.18, .10)]); red = []; ink = [hull.difference(lines([bow((-.33, .19), (.39, .12), -.06), bow((-.32, .13), (.39, .07), -.05), bow((-.31, .08), (.38, .04), -.04)], .010)), lines([bow((-.52, .0), (-.30, .0), .03), bow((.38, .02), (.52, .0), -.03), [(-.42, .40), (-.28, .22)], [(-.20, .1), (-.18, .83)], [(.07, .1), (.09, .94)], [(.29, .1), (.32, .52)], [(-.02, .06), (-.02, .16)], [(.03, .06), (.03, .16)], [(-.04, .11), (.06, .11)]], .010)]
    red += [bow((-.36, .60), (-.03, .56), .04), bow((-.36, .60), (-.34, .28), .10), bow((-.03, .56), (-.05, .15), .06), bow((-.34, .28), (-.05, .15), .06), [(-.28, .78), (-.06, .76)], [(-.28, .78), (-.36, .60)], [(-.06, .76), (.00, .62)], bow((-.03, .60), (.30, .58), .03), bow((.30, .58), (.24, .12), .12), bow((-.05, .15), (.24, .12), -.05), bow((-.02, .58), (-.03, .2), -.03), [(-.02, .81), (.21, .80)], [(-.02, .81), (-.08, .62)], [(.21, .80), (.31, .58)], [(.24, .20), (.47, .68)], bow((.47, .68), (.49, .27), -.05), bow((.49, .27), (.24, .20), .08), bow((-.36, .36), (-.38, .15), .25), bow((-.60, .30), (-.36, .36), .14), bow((-.60, .30), (-.42, .15), -.30), bow((-.55, .20), (-.38, .15), .1), [(.08, .94), (-.03, .91), (-.03, .82), (.08, .84)]]
    dots = [Point(x, y).buffer(.006, quad_segs=1) for k in (0, .05) for x0, x1, y0 in ((-.31, -.08, .31), (-.02, .23, .29)) for x in np.linspace(x0, x1, 9) for y in [y0 + k - (x - x0) * .22]]
    return unary_union(ink), unary_union([lines(red, .009), cross((-.19, .46), .105), cross((.10, .46), .105), cross((-.47, .27), .06), cross((.40, .38), .045)] + dots)
def caravel():
    hull = Polygon([(-.42, .10), (-.30, .0), (.34, .0), (.44, .13), (.26, .09), (-.20, .07)]); sail = lambda x, h: [[(x - .13, .16), (x + .10, h)], bow((x + .10, h), (x + .17, .13), -.08), bow((x + .17, .13), (x - .13, .16), .05), [(x, .05), (x + .03, h * .98)]]
    return unary_union([hull.difference(lines([bow((-.36, .07), (.40, .08), -.05)], .010)), lines([bow((-.52, 0), (.52, 0), .01), [(-.44, .55), (-.42, .10)], [(-.44, .55), (-.36, .52), (-.44, .48)]] + sail(-.24, .50) + sail(.02, .62) + sail(.26, .44), .011)]), None
def star(n, r1, r2, turn=0.): a = turn + np.arange(2 * n) * np.pi / n; r = np.where(np.arange(2 * n) % 2, r2, r1); return np.column_stack([r * np.sin(a), r * np.cos(a)])
def halves(n, r1, r2, turn=0.):
    """Star of n points, every point split: (left halves, right halves)."""
    p = star(n, r1, r2, turn); m = len(p); return [Polygon([(0, 0), p[i - 1], p[i]]) for i in range(0, m, 2)], [Polygon([(0, 0), p[i], p[(i + 1) % m]]) for i in range(0, m, 2)]
GOLD, SLATE, ROSE, PALE, INK, BROWN, GREY = (.33, .245, .13), (.16, .17, .175), (.35, .18, .14), (.64, .61, .55), (.050, .047, .045), (.15, .075, .06), (.29, .30, .28)
def roses():
    """[(colour, shape)] of the small compass roses, from below."""
    o = []; put = lambda c, r, items: o.extend((k, A.translate(A.rotate(g, LEAN, use_radians=True, origin=(0, 0)), *at(*c))) for k, g in items); disc = lambda r: Point(0, 0).buffer(r, quad_segs=12); both = lambda n, a, b, t, k, l: [(k, MultiPolygon(halves(n, a, b, t)[0])), (l, MultiPolygon(halves(n, a, b, t)[1]))]; q = np.pi / 4
    put((707, 707), 0, [(GOLD, disc(.33))] + both(4, .30, .10, q, SLATE, GOLD) + both(4, .53, .055, 0, SLATE, GREY) + [(SLATE, disc(.16)), (PALE, Polygon(star(12, .15, .10))), (ROSE, disc(.075)), (PALE, disc(.05))])
    put((728, 1078), 0, [(ROSE, disc(.34))] + both(8, .31, .14, q / 2, SLATE, GREY) + both(4, .40, .12, q, GOLD, (.24, .17, .09)) + both(4, .56, .085, 0, PALE, SLATE))
    put((316, 915), 0, both(4, .52, .13, q, GREY, PALE) + both(4, .72, .17, 0, ROSE, (.55, .30, .22)) + [(c, A.translate(Polygon(star(2, .10, .055, a)), .60 * np.sin(a), .60 * np.cos(a))) for a in q + np.arange(4) * 2 * q for c in (ROSE,)] + [(SLATE, Point(.44 * np.sin(a), .44 * np.cos(a)).buffer(.035, quad_segs=3)) for a in q + np.arange(4) * 2 * q])
    put((1331, 978), 0, [(ROSE, disc(.49))] + both(4, .40, .13, q, GREY, SLATE) + both(4, .48, .11, 0, GOLD, SLATE) + [(PALE, A.translate(Polygon(star(5, .055, .024)), .39 * np.sin(a), .39 * np.cos(a))) for a in q / 2 + np.arange(8) * q])
    put((1023, 1078), 0, [(GOLD, disc(.26)), (PALE, Polygon(star(8, .24, .12))), (ROSE, disc(.09)), (INK, cross((0, 0), .06))]); return o
def beasts():
    """Wind heads with long hair, the fish and Neptune on his dolphin, in ink."""
    r = np.random.default_rng(3); o = []
    for (px, py), s, turn in (((283, 600), -1, -.35), ((1047, 512), 1, .1), ((1370, 1120), 1, -.3), ((1115, 1112), 1, 0.)):      # s: hair flies to the east or west
        face = [bow((0, .09), (-.07 * s, .02), -.2 * s), [(-.07 * s, .02), (-.10 * s, -.005), (-.07 * s, -.02), (-.085 * s, -.04), (-.06 * s, -.05)], bow((-.06 * s, -.05), (0, -.09), .25 * s), bow((-.05 * s, .02), (-.02 * s, .02), .3)]; hair = [bow((r.uniform(-.02, .05) * s, y), (r.uniform(.22, .34) * s, y * 1.5 + r.uniform(-.05, .05)), r.uniform(-.25, .25)) for y in np.linspace(-.09, .10, 17)]
        o.append((INK, A.translate(A.rotate(lines(face + hair, .007), turn, use_radians=True, origin=(0, 0)), *at(px, py)))); o += [(INK, A.translate(lines([bow((-.14 * s - i * .05 * s, .05 - j * .05), (-.36 * s - i * .05 * s, .06 - j * .07), .12 * (-1) ** j)], .004), *at(px, py))) for i in (0, 1) for j in range(4)]
    body = np.vstack([bow((-.34, .04), (.16, .0), -.12, 12), bow((.16, .0), (.30, -.02), .3, 6)]); fish = unary_union([LineString(body).buffer(.055, quad_segs=3), Polygon([(-.32, .04), (-.44, .15), (-.40, .04), (-.46, -.04)])]); o.append((INK, A.translate(A.rotate(unary_union([fish.difference(fish.buffer(-.008)), Point(.22, .01).buffer(.028).difference(Point(.22, .01).buffer(.018))] + [Point(x, y).buffer(.022, quad_segs=3).exterior.buffer(.003, quad_segs=1).intersection(fish) for x in np.arange(-.3, .12, .034) for y in np.arange(-.12, .1, .034)]), LEAN, use_radians=True, origin=(0, 0)), *at(345, 1055))))
    nep = [bow((-.26, -.06), (.24, -.08), -.10), bow((-.26, -.06), (-.14, .03), .5), bow((-.14, .03), (.12, -.06), -.12), bow((-.02, .0), (.0, .16), .1), bow((.06, .0), (.05, .15), -.1), bow((.05, .12), (.17, .10), .2), [(.17, -.05), (.17, .20)], [(.13, .23), (.13, .19), (.21, .19), (.21, .23)], [(.17, .19), (.17, .24)]] + [bow((x, -.10), (x + .09, -.10), .25, 6) for x in np.arange(-.30, .26, .1)] + [bow((x, -.13), (x + .09, -.13), .25, 6) for x in np.arange(-.25, .2, .1)]
    o.append((INK, A.translate(A.rotate(unary_union([lines(nep, .008), Point(.025, .19).buffer(.035).exterior.buffer(.004)]), LEAN, use_radians=True, origin=(0, 0)), *at(602, 787)))); return o
def text(t, height, font='/System/Library/Fonts/Optima.ttc', space=.18, thin=0.):
    """Words as shapes, middle at 0, 0; `height` of the capitals."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    fp = FontProperties(fname=font); H = TextPath((0, 0), 'H', size=100, prop=fp).get_extents().height; x = 0; g = []
    for c in t:
        if c == ' ': x += H * .55; continue
        p = TextPath((0, 0), c, size=100, prop=fp); shape = None
        for q in sorted((Polygon(q).buffer(0) for q in p.to_polygons(closed_only=True) if len(q) > 3), key=lambda q: -q.area): shape = q if shape is None else shape.symmetric_difference(q)
        b = shape.bounds; g.append(A.translate(shape, x - b[0], 0)); x += b[2] - b[0] + H * space
    u = unary_union(g).simplify(H * .008); b = u.bounds; k = height / H; u = A.scale(A.translate(u, -(b[0] + b[2]) / 2, -H / 2), k, k, origin=(0, 0)); return u.buffer(thin) if thin else u
def drawings():
    """[(colour, shape)] in the frame of the map, from below."""
    o = roses() + beasts(); place = lambda g, c, s=1.: A.translate(A.rotate(A.scale(g, s, s, origin=(0, 0)), LEAN, use_radians=True, origin=(0, 0)), *(at(*c) - [0, .16 * s / .38]))
    ink, red = carrack(); o += [(k, place(g, c, .38)) for c in CARRACKS for k, g in ((INK, ink), (BROWN, red))]; ship = caravel()[0]; o += [(INK, place(ship, c, .34)) for c in CARAVELS]
    o += [(INK, A.translate(A.rotate(text(t, .042), LEAN, use_radians=True, origin=(0, 0)), *at(x, y))) for t, x, y in NAMES]; return o
