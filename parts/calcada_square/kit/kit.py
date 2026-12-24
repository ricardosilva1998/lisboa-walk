# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The paving kit: pictures of black and white calcada, and drawings that say where they go. How to use it: ten lines at the top of ../NOTES.md.
uv run -q --with numpy --with pillow --with scipy --with shapely python parts/calcada_square/kit/kit.py [name ...] [--small]     makes <name>_c/_n/_r.webp and kit.json"""
import json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[2]; sys.path.insert(0, str(ROOT / 'tools')); import guard
# name: tile in metres (W across, H up), picture in pixels
TILES = dict(white=(3, 3, 1024, 1024), black=(3, 3, 1024, 1024), grey=(3, 3, 1024, 1024), marques=(8.25, 5.0, 2048, 1248), ship=(9.6, 12.8, 1536, 2048))
# ornaments on a tile: tile, middle and size of the cell in metres from the tile's lower left corner
CELLS = dict(crest=('marques', 2.3, 2.5, 4.6, 5.0), fleur=('marques', 6.45, .9, 3.4, 1.66), wheel=('marques', 6.45, 3.4, 2.2, 2.2), ship=('ship', 4.8, 6.4, 9.6, 12.8))

def cell(name, x, y, angle):
    """Cell laid with its middle at (x, y), its right side turned to `angle` (radians): (four corners, function xy -> uv). Cut the corners out of the white floor."""
    t, cx, cy, w, h = CELLS[name]; W, H = TILES[t][:2]; c, s = math.cos(angle), math.sin(angle)
    return [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], lambda p: np.stack([(cx + (np.asarray(p)[..., 0] - x) * c + (np.asarray(p)[..., 1] - y) * s) / W, (cy - (np.asarray(p)[..., 0] - x) * s + (np.asarray(p)[..., 1] - y) * c) / H], -1)

LINE, INNER, OUTER, FLOWER, CREST, OPEN = .13, 40.25, 42.53, 41.39, 40.60, 1.90     # metres from the middle of the roundabout, measured in photo avenida-756 against the map's kerb (43.96)
def marques(x, y, axis):
    """Ring of Marques de Pombal round (x, y); axis = direction of the avenue (radians). (black: shapely area to lay with `black`, cells: [(name, x, y, angle)])"""
    from shapely import Point, Polygon, unary_union
    at = lambda r, a: (x + r * math.cos(axis + a), y + r * math.sin(axis + a)); q = math.pi / 2; m = Point(x, y); cells, rings, gaps, arcs = [], [], [], []
    for r in (INNER, OUTER): rings.append(m.buffer(r + LINE, 128).difference(m.buffer(r - LINE, 128)))
    band = m.buffer(OUTER + LINE, 128).difference(m.buffer(INNER - LINE, 128))
    for k in range(4):
        a = k * q; cells.append(('crest', *at(CREST + .25, a), axis + a - q)); gaps.append(Polygon(cell(*cells[-1])[0]))
        cells += [('fleur', *at(FLOWER, a + d * math.radians(6.9)), axis + a + d * (q + math.radians(6.9))) for d in (1, -1)]
        w = a + q / 2; p = Point(at(FLOWER, w)); cells.append(('wheel', p.x, p.y, axis + w - q)); gaps.append(p.buffer(OPEN, 32)); arcs.append(p.buffer(OPEN + LINE, 32).difference(p.buffer(OPEN - LINE, 32)).intersection(band))
        cells += [('fleur', *at(FLOWER, w + d * math.radians(7.6)), axis + w + d * (q + math.radians(7.6))) for d in (1, -1)]
    a = axis + math.pi; c = at(30.25, math.pi); cells.append(('ship', c[0] + .87 * math.sin(a), c[1] - .87 * math.cos(a), a - q))      # south of the monument, a little off the middle
    return unary_union([unary_union(rings).difference(unary_union(gaps)), *arcs]), cells

def municipio(x, y, turn, area, border=.9, cell=1.06):
    """Praca do Municipio (Eduardo Nery), round the pillory at (x, y), read from photos 798 and 820 seen from above. turn = direction of the square's long side towards the town hall (radians); area = shapely outline of the paved square; border = plain white edge.
    Every cell is half black; its black corner flips every four cells both ways. Round the pillory the same triangles run in five rings. Returns the area to lay with `grey`; steps of the pillory lie inside 5 m."""
    from shapely import Point, Polygon, affinity, box, unary_union
    local = affinity.rotate(affinity.translate(area, -x, -y), -turn, (0, 0), use_radians=True).buffer(-border); a, b, c, d = local.bounds; B = []
    for i in range(math.floor(a / cell), math.ceil(c / cell)):
        for j in range(math.floor(b / cell), math.ceil(d / cell)):
            e, n = i // 4 % 2, j // 4 % 2; q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; k = [[0, 3], [1, 2]][e][n]     # the corner towards the nearest black line
            if box(i * cell, j * cell, (i + 1) * cell, (j + 1) * cell).intersection(local).area < .75 * cell * cell: continue      # no torn-off tips outside the last full row; .75: the outline runs slightly askew to the grid (.6 broke off halfway)
            B.append(Polygon([(q[v % 4][0] * cell, q[v % 4][1] * cell) for v in (k - 1, k, k + 1)]))
    ring = lambda r0, r1: Point(0, 0).buffer(r1, 64).difference(Point(0, 0).buffer(r0, 64)); R = [6.75 + 1.65 * i for i in range(6)]; at = lambda r, k: (lambda t: (r * math.sin(t), -r * math.cos(t)))(math.radians(10 * k) + math.asin(2.75 / r) - math.asin(2.75 / 15)); arc = lambda r, k: [at(r, k + v / 4) for v in range(5)]
    grid = unary_union(B).difference(Point(0, 0).buffer(15.5, 64)); mill = [Polygon([*arc(r0, k), at(r1, k + 1)]) for r0, r1 in zip(R, R[1:]) for k in range(36)]
    return affinity.translate(affinity.rotate(unary_union([grid, *mill, ring(15., 15.5), ring(5.6, 6.25)]).intersection(local), turn, (0, 0), use_radians=True), x, y)

# ---- the drawings, in metres from the middle of the ornament, y up. A line: points and half widths
def marques_shapes():
    P = lambda L: [((X - 40) / 400, 2.8 - Y / 400) for X, Y in L]      # the crest was measured on a sheet of 400 units a metre
    L = [(P([(525, 100), (585, 175), (590, 260), (530, 345), (440, 415), (350, 490)]), [8, 36, 50, 45, 30, 12]), (P([(590, 240), (680, 200), (760, 188), (825, 215), (838, 262)]), [40, 36, 28, 28, 20]), (P([(560, 315), (680, 312), (760, 322), (810, 352), (852, 400)]), [45, 28, 25, 25, 14]),
         (P([(265, 490), (245, 555), (290, 610), (360, 665), (440, 725), (490, 800), (512, 900), (505, 980), (475, 1055), (478, 1110), (495, 1170), (480, 1260), (430, 1320), (360, 1340), (300, 1310), (275, 1260), (310, 1225), (350, 1250)]), [33, 14, 20, 22, 25, 28, 30, 30, 30, 30, 29, 30, 32, 28, 22, 20, 22, 14]),
         (P([(40, 470), (100, 510), (180, 580), (260, 660), (330, 730), (390, 800), (415, 880), (405, 960), (365, 1035), (385, 1110), (392, 1160), (385, 1190)]), [12, 13, 14, 15, 16, 18, 18, 18, 20, 18, 16, 10]),
         (P([(40, 600), (110, 612), (165, 668), (225, 722), (272, 785), (275, 845), (255, 900), (205, 940), (165, 1000), (105, 1055), (40, 1070)]), [14] * 11), (P([(40, 1232), (40, 1262), (40, 1300)]), [18, 24, 8]), (P([(155, 1330), (110, 1380), (70, 1430), (40, 1470)]), [9, 18, 27, 30]),
         (P([(275, 1380), (205, 1445), (170, 1520), (190, 1590), (260, 1650), (330, 1710), (385, 1768)]), [14, 22, 24, 26, 34, 40, 24]), (P([(40, 1645), (120, 1645), (200, 1650)]), [65, 65, 50]), (P([(185, 1670), (215, 1760), (222, 1830)]), [27, 24, 14]), (P([(40, 1700), (40, 1800)]), [18, 16]), (P([(118, 1795), (148, 1850), (105, 1905), (40, 1930)]), [18, 28, 32, 34])]
    crest = [(p, [w / 400 for w in r]) for p, r in L]; c = (0., 2.8 - 835 / 400)
    crest += [([(c[0] + r * math.sin(a), c[1] + r * math.cos(a)) for r in (.10, .20, .33)], [.028, .036, .010]) for a in np.arange(8) * math.pi / 4]
    crest = [q for p, r in crest for q in ((p, r), ([(-x, y) for x, y in p], r))]
    for r0, x0, x1 in ((INNER, 1.33, 2.32), (OUTER, 2.17, 2.32)):       # the two lines of the ring that run into the crest
        for s in (1, -1): X = np.linspace(x0, x1, 9); f = lambda e: [(s * x, math.sqrt((r0 + e) ** 2 - x * x) - CREST) for x in X]; crest.append(f(LINE) + f(-LINE)[::-1])
    half = [([(.955, .28), (.985, .37), (1.07, .435), (1.2, .45), (1.4, .46), (1.55, .50), (1.66, .62), (1.64, .77)], [.07, .07, .07, .07, .09, .10, .07, .015]), ([(.955, .28), (.985, .19), (1.07, .125), (1.2, .11), (1.4, .15), (1.52, .22), (1.54, .40)], [.07, .07, .06, .05, .08, .10, .10]), ([(1.72, .20), (1.9, .24), (2.1, .31), (2.25, .32), (2.34, .26), (2.29, .17)], [.015, .03, .04, .07, .08, .06]),
            ([(2.46, .0), (2.56, .10), (2.68, .02)], [.05, .05, .07]), ([(2.7, 0), (2.8, .05), (2.88, .14), (2.90, .24)], [.09, .07, .055, .02])]
    fleur = half + [([(x, -y) for x, y in p], r) for p, r in half] + [([(1.67, 0), (1.68, 0)], [.055] * 2), ([(1.85, 0), (2.0, 0), (2.1, 0)], [.012, .04, .055]), ([(.60, 0), (.61, 0)], [.13] * 2), ([(3.26, 0), (3.27, 0)], [.125] * 2), ([(3.64, 0), (3.65, 0)], [.08] * 2)]; fleur = [([(x - 2.1, y) for x, y in p], r) for p, r in fleur]
    circle = lambda r: [(r * math.cos(a), r * math.sin(a)) for a in np.arange(96) * math.tau / 96]; wheel = [circle(.85), {'off': circle(.64)}] + [[(r * math.cos(a) - w * math.sin(a), r * math.sin(a) + w * math.cos(a)) for r, w in ((.15, -.055), (.24, -.068), (.53, -.012), (.53, .012), (.24, .068), (.15, .055))] for a in np.arange(8) * math.pi / 4]
    return dict(crest=([(g if isinstance(g, list) else ([(x, y) for x, y in g[0]], g[1])) for g in crest], (0, .25)), fleur=(fleur, (0, 0)), wheel=(wheel, (0, 0)))

def make(names, small):
    sys.path.insert(0, str(ROOT / 'parts/avenida')); import tex as T, ship        # the avenue's stone cutter: same stones, so both lie side by side
    T.TEX = HERE; cut, write = T.stones, T.write; k = T.PX
    def even(c, px):
        m = (c.sum(-1) > .3).astype(float) if c.mean() > .1 else np.ones(c.shape[:2]); g = lambda a: T.nd.gaussian_filter(a, .09 / px, mode='wrap'); f = np.stack([g(c[..., i] * m) for i in range(3)], -1) / np.maximum(g(m), .02)[..., None]; return np.where(m[..., None] > 0, c * (c[m > 0].mean(0) / np.maximum(f, .01)) ** .85, c)      # no large blotches: they would show the tile again and again on a square
    def tile(shapes, name):
        """Drawings to the cutter's own units: middle of the tile = 0, y down."""
        W, H = TILES[name][:2]; out = []
        for n, (g, off) in shapes.items():
            _, cx, cy, _, _ = CELLS[n]; f = lambda p: ((p[0] - off[0] + cx - W / 2) * k, -(p[1] - off[1] + cy - H / 2) * k)
            u = lambda s: {'off': u(s['off'])} if isinstance(s, dict) else [f(p) for p in s] if isinstance(s, list) else (lambda l: (l[0], l[1] * k))(T.stroke([f(p) for p in s[0]], s[1])); out += [u(s) for s in g]
        return out
    for n in names:
        W, H, w, h = TILES[n]; q = 2 if small else 1
        if n in ('black', 'grey'): T.stones = lambda b, *a, **o: (lambda N, D, B, c: (N, D, ~B, c))(*cut(b, *a, **o))
        T.write = lambda name, c, *a: write(name, even(c, TILES[name][0] / c.shape[1]) * (1.7 if name == 'grey' else 1), *a)      # grey: black stones worn pale, as at the town hall (photos 798, 820: a quarter of the white; the avenue's: a seventh)
        T.paint(n, tile(marques_shapes(), n) if n == 'marques' else tile(dict(ship=(ship.shapes(), (0, 0))), n) if n == 'ship' else [], W, H, w // q, h // q, dict(white=5, black=6, grey=6).get(n, 1)); T.stones = cut
    (HERE / 'kit.json').write_text(json.dumps(dict(tiles={n: dict(size=[W, H], pictures=[f'{n}_{s}.webp' for s in 'cnr']) for n, (W, H, _, _) in {**TILES, 'star': (10, 7, 0, 0)}.items()}, cells={n: dict(tile=t, middle=[x, y], size=[w, h]) for n, (t, x, y, w, h) in CELLS.items()}), indent=1))
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[0] != '-']; make(a or list(TILES), '--small' in sys.argv)
