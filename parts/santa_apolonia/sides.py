# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Santa Apolónia station, one long side with its wing: corner bay is in station.py, then 11 bays, a gabled block with seven arches, 13 bays, an end block; roof of the wing, half the roof of the train hall.
Built as the river side; the page sets the same piece mirrored about the middle of the station (y = E / 2 of station.py) as the north side.
python3 tools/slot.py blender -b --factory-startup -P parts/santa_apolonia/sides.py -- --shot front,arches,far        sides.blend, .glb, _far.glb, shots/sides-*.jpg
Frame: o metres out of the river side, y from the square to the back (left to right seen from the river). Lengths from the city's outline, heights from the scan 2024, bays from Wikimedia photos 154, 175, 632."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import station as S
from station import *
D = S.D_; END, PO, IN = 156., 1.4, 12.6; P0, P1, Q = 48.7, 85.7, 135.3; HALF = S.E / 2; h = S.h
H.update(name='sides', place=Matrix(((D[0], -D[1], 0, S.B_[0]), (D[1], D[0], 0, S.B_[1]), (0, 0, 1, 0), (0, 0, 0, 1)))); assert H['place'].determinant() > .999 and (P(0, END, 0).xy - Vector((1471.3, -400.0))).length < 4, P(0, END, 0)
S.WALLS = [((0, S.DEEP), (0, P0), 'row'), ((PO, P0), (PO, P1), 'pav'), ((0, P1), (0, Q), 'row'), ((0, Q), (0, END), 'last'), ((0, END), (-IN, END), 'back'), ((-IN, END), (-IN, 17.6), 'inner'), *([((-IN, 17.6), (-HALF, 17.6), 'inner')] if FAR else [])]
S.RETS = [((0, P0), (PO, P0)), ((PO, P1), (0, P1))]; PATH = [(0, S.DEEP), (0, P0), (PO, P0), (PO, P1), (0, P1), (0, END), (-IN, END)]
C7 = [18.5 + 4.07 * k for k in range(-3, 4)]; S.LONG = dict(pav=[C7[:1], C7[1:2], C7[2:5], C7[5:6], C7[6:]])
S.STRIPS = dict(pav=lambda n: [(0, 1.2), (3.4, 4.5), (n - 4.5, n - 3.4), (n - 1.2, n)], last=lambda n: [(0, .75), (4.7, 5.45), (n - 5.45, n - 4.7), (n - .75, n)], back=lambda n: [] if FAR else [(0, .75), (n - .75, n)])
top, win = lambda c: (c, 1.04, h(14.35), h(16.35), 0, 'top'), lambda c: (c, 1.04, h(8.3), h(10.55), .20, 'win'); low = lambda c: [(c, .98, h(5.2), h(6.15), 0, 'mez'), (c, 1.05, h(1.25), h(3.35), .525, 'low')]
door = lambda c: [(c, 1.13, h(14.45), h(16.45), .16, 'top'), (c, 1.44, h(7.47), h(10.72), .22, 'door')]
bay = lambda c: [top(c), win(c), *low(c)]
def openings(n, k):
    if k == 'inner': return []
    if k == 'pav': return [q for c in (2.3, n - 2.3) for q in (top(c), win(c), (c, 1.05, h(1.25), h(3.82), .525, 'low'))] + [q for c in C7 for q in (*door(c), (c, 2.3, h(.03), h(3.95), 1.15, 'hall'))]
    if k == 'last': return [q for c in (3.1, n - 3.1) for q in (*door(c), (c, 1.9, h(.12), h(3.65), .95, 'gate'))] + [q for i in (1, 2, 3) for q in bay(3.1 + (n - 6.2) / 4 * i)]
    j = 3 if k == 'back' else round(n / 3.85); return [q for i in range(j) for q in bay(n / j * (i + .5))]
S.openings, S.BARE = lambda n, k: [] if FAR and k == 'back' else openings(n, k), True
def ledges(m): S.ledges(m, PATH, ((0, 2), (4, 7)), ((1, 5),))
def gable(m): S.gable(m, ((PO, P0), (PO, P1)), False)
def roof(m):
    z, r, T = h(18.55), h(22.8), (.24, .085, .05); c = (P0 + P1) / 2; A = S.APEX - .04
    tiled(m, [(-.5, 8, z), (-.5, END - .5, z), (-6.3, END - 6.3, r), (-6.3, 8, r)], T, 180); tiled(m, [(.5 - IN, END - .5, z), (.5 - IN, 8, z), (-6.3, 8, r), (-6.3, END - 6.3, r)], T); m.add([(-.5, END - .5, z), (.5 - IN, END - .5, z), (-6.3, END - 6.3, r)], [[0, 1, 2]], 'matt', tint=T)
    m.add([(PO, P0 - .5, h(18.5)), (PO, c, A), (-6.4, c, A), (-.5, P0 - .5, h(18.5)), (PO, P1 + .5, h(18.5)), (-.5, P1 + .5, h(18.5))], [[0, 1, 2, 3], [1, 4, 5, 2]], 'matt', tint=T)
    if not FAR: on(m, (-IN, 17.6), (-HALF, 17.6), lambda t, n: pane(t, [(0, h(8.7)), (n, h(8.7)), (n, S.TOP), (0, S.TOP)], [], 0, 'plain', RED))      # above the train hall; below it hall.glb has arches and its own roof
    n = 2 if FAR else 0; v = [(-IN + (IN - HALF) * i / n, h(8.75 + 2.5 * i / n)) for i in range(n + 1)] if n else []      # train hall, half its roof (laser: 2.5 to 5.0)
    for d, w in ((0, 1), (-.25, -1)): m.add([(o, y, a + d) for o, a in v for y in (17.6, END)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2][::w] for i in range(n)], 'matt', tint=(.36, .37, .37))
    m.add([(o, END, a + d) for o, a in v for d in (0, -.25)], [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2][::-1] for i in range(n)], 'matt', tint=(.30, .31, .31))
    if FAR: return
    grey = (.42, .43, .44)
    for a, b in ((S.DEEP, P0 - .3), (P1 + .3, END - .2)):
        for dz in (.85, .43): tube(m, [(-.25, a, S.TOP + dz), (-.25, b, S.TOP + dz)], .02, 'paint', 4, tint=grey)
        for y in np.linspace(a, b, round((b - a) / 1.7) + 1): tube(m, [(-.25, y, S.TOP - .1), (-.25, y, S.TOP + .85)], .018, 'paint', 3, tint=grey)
PARTS = dict(walls=[S.walls, gable, S.base], openings=[S.windows], stone=[ledges, S.balconies], roof=[roof]); FARPARTS = dict(all=[S.walls, gable, S.base, ledges, S.windows, S.balconies, roof])
CAMS = dict(front=((95., 78., h(9.)), (0., 78., h(8.)), 21), arches=((40., 50., h(1.7)), (0., 64., h(8.5)), 24), far=((38., -26., h(1.7)), (0., 45., h(8.)), 30))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, {}, CAMS, {}, [(-50.4, -.02, .05, S.DEEP - .02, G, h(19.), RED)], eyes=[(95., 78., h(9.)), (30., 50., h(1.7))], look=(6.5, END - .3, G + .1, h(22.)), limit=(130000, 7e6))
