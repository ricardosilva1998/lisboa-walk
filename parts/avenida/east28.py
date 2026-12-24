# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade, east side, the long office block with window bands and an arcade, left of Hotel Heritage (no house number on the map). Measures, sources, guesses: east28.md. Shared tools and options: houses.py, houses2.py, houses3.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/east28.py -- --shot photo,front,close        east28.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = 49.95 - o), y = 48.98 - s (southwards, to the right seen from the avenue; y = 41.41 is the wall shared with Hotel Heritage), z up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from no69a import cabinet           # the lit shop room; its own start() is replaced below
from houses3 import *
start('east28', 'east', 48.98, 49.95)
E, FOOT, DEEP = 41.41, 6.6, 17.0; PALE, PINK, MARBLE, DARK_, LIP, FRAME = (.435, .41, .36), (.42, .36, .31), (.125, .090, .065), (.022, .022, .024), (.74, .73, .69), (.05, .047, .043)
ROWS = [(12.10, 13.90), (15.15, 16.75), (18.58, 20.13), (22.00, 23.55), (25.42, 26.97)]; A, B, LOW, PAR, BLOCK, TOP, END = 2.0, 39.4, 10.60, 28.35, 31.4, 35.9, 4.6      # window bands; their ends; arcade head, parapet, end blocks, roof; width of the end blocks
COLS, CW = tuple(1.8 + 5.6 * k for k in range(7)), 1.05; BACK = -2.7; STRIP = 40.46; N = 26
WORN = weather(28, PALE, (.54, .515, .46), (.19, .175, .15), 8., [a - .02 for a, _ in ROWS] + [31.2]); STEP = (B - A) / N
def walls(m):
    if FAR:
        for a, b in zip((LOW, *(r[1] for r in ROWS)), (*(r[0] for r in ROWS), PAR)): face(m, 0, 0, E, a, b, 'plain', PALE)
        [face(m, 0, p, q, r[0], r[1], 'plain', PALE) for r in ROWS for p, q in ((0, A), (B, E))]; [face(m, 0, p, q, FOOT, LOW, 'plain', PALE) for p, q in ((0, .95), (STRIP, E))]; [face(m, 0, p, q, PAR, BLOCK, 'plain', PALE) for p, q in ((0, END), (E - END, E))]; return
    t = Mesh(); pane(t, [(0, LOW), (STRIP, LOW), (STRIP, BLOCK), (E - END, BLOCK), (E - END, PAR), (END, PAR), (END, BLOCK), (0, BLOCK)], [rect((A + B) / 2, B - A, *r) for r in ROWS], 0, 'plain', PALE); face(t, 0, 0, .95, FOOT, LOW, 'plain', PALE); wear(t, PALE, WORN, 1.1); m.join(t)
    t = Mesh(); face(t, -.02, STRIP, E, FOOT, BLOCK, 'plain', PINK); wear(t, PINK, weather(4, PINK, (.50, .44, .385), (.21, .18, .15), 8., [31.2]), 1.1); m.join(t)
    [grooves(m, 0, 0, STRIP, np.array([z]), [(A, B, *r) for r in ROWS] + [(END, E - END, PAR, 40.)], PALE, .014, 0, .62) for z in [LOW + .75, *(r[1] + .52 + d for r in ROWS for d in (0,)), 29.6]]
    for y in np.arange(A + STEP * 2, B - 1, STEP * 2):                              # upright joints of the slabs, one for every second pane
        for a, b in zip((LOW, *(r[1] for r in ROWS)), (*(r[0] for r in ROWS), PAR)): face(m, .002, y - .006, y + .006, a, b, 'plain', mul(PALE, .6))
    for y0, y1 in ((0, A), (B, STRIP)): grooves(m, 0, y0, y1, np.arange(12.1, 31., 1.74), (), PALE, .012, 0, .62)
    grooves(m, -.02, STRIP, E, np.arange(8.6, 31., 1.16), (), PINK, .012, 0, .6)
def bands(m):
    r = np.random.default_rng(28)
    for j, (a, b) in enumerate(ROWS):
        if FAR: face(m, 0, A, B, a, b, 'paint', (.028, .031, .034)); face(m, .01, A, B, b + .44, b + .52, 'paint', LIP); continue
        hole(m, rect((A + B) / 2, B - A, a, b), 0, -.42, 'plain', mul(PALE, .9)); bar(m, -.06, .05, A - .02, B + .02, a - .07, a + .012, 'plain', mul(PALE, 1.02), b=.01); bar(m, 0, .055, A, B, b + .45, b + .52, 'paint', LIP, b=.01)
        for i in range(N):
            y0, y1 = A + STEP * i, A + STEP * (i + 1); k = r.uniform(.22, .55); glass(m, rect((y0 + y1) / 2, y1 - y0, a, b), -.42, k=k)
            if r.random() < .22: h = (b - a) * r.uniform(.25, .9); face(m, -.405, y0 + .05, y1 - .05, b - h, b - .05, 'paint', mul((.34, .32, .28), r.uniform(.7, 1.1)))                # blind let down
            bar(m, -.42, -.33, y0 - .03, y0 + .03, a, b, 'paint', FRAME)
        for z in (a, b - .06): bar(m, -.42, -.34, A, B, z, z + .06, 'paint', FRAME)
def top(m):
    """Parapet, the storey set back between two end blocks, the upper one, roof: sizes from the laser, looks guessed."""
    w = .22
    if not FAR: bar(m, -w, .05, END, E - END, PAR - .02, PAR + .08, 'plain', mul(PALE, 1.02), True); [bar(m, -w, .05, p, q, BLOCK - .02, BLOCK + .08, 'plain', mul(PALE, 1.02), True) for p, q in ((0, END), (E - END, E))]
    plate(m, [(-1.9, END), (0, END), (0, E - END), (-1.9, E - END)], 27.4, 'matt', (.33, .31, .29)); [plate(m, [(-4., p), (0, p), (0, q), (-4., q)], BLOCK, 'matt', (.36, .35, .33)) for p, q in ((0, END), (E - END, E))]
    for y, s in ((END, 1), (E - END, -1)): q = [(0, y, PAR - 1), (-1.9, y, PAR - 1), (-1.9, y, BLOCK), (0, y, BLOCK)]; m.add(q, [[0, 1, 2, 3][::s]], 'plain', tint=mul(PALE, .95))
    def storey(o, y0, y1, z0, z1, n):
        face(m, o, y0, y1, z0, z0 + .5, 'plain', mul(PALE, .9)); face(m, o, y0, y1, z1 - .55, z1, 'plain', mul(PALE, .9)); s = (y1 - y0) / n
        if FAR: face(m, o, y0, y1, z0 + .5, z1 - .55, 'paint', (.035, .04, .045)); return
        for i in range(n): glass(m, rect(y0 + s * (i + .5), s, z0 + .5, z1 - .55), o, k=RND.uniform(.4, .8)); bar(m, o, o + .08, y0 + s * i - .04, y0 + s * i + .04, z0 + .5, z1 - .55, 'paint', FRAME)
    storey(-1.9, END, E - END, 27.4, BLOCK, 18); storey(-4., 0, E, BLOCK, TOP, 22); [bar(m, o - .3, o + .35, p, q, z, z + .16, 'plain', PALE, True) for o, p, q, z in ((-1.9, END, E - END, BLOCK), (-4., 0, E, TOP))]
    plate(m, [(-4., 0), (-1.6, 0), (-1.6, E), (-4., E)], BLOCK + .165, 'matt', (.36, .35, .33)); plate(m, [(-DEEP, 0), (-4., 0), (-4., E), (-DEEP, E)], TOP + .1, 'matt', (.38, .37, .35)); bar(m, -11.5, -7.5, 14., 22., TOP, 38.3, 'plain', mul(PALE, .85), True)
    q = [(0, FOOT), (0, BLOCK), (-4., BLOCK), (-4., TOP + .1), (-DEEP, TOP + .1), (-DEEP, FOOT)]
    for y0 in (0, E): t = Mesh(); pane(t, [((o if y0 == 0 else -min(o, -.02)), z) for o, z in q], [], 0, 'plain', mul(PALE, .85)); t.v = [((v if y0 == 0 else -v), y0, z) for _, v, z in t.v]; m.join(t)
    m.add([(-DEEP, E, FOOT), (-DEEP, 0, FOOT), (-DEEP, 0, TOP + .1), (-DEEP, E, TOP + .1)], [[0, 1, 2, 3]], 'plain', tint=mul(PALE, .8))
def level(y): return pav(min(max(y, .4), E - .4)) + .012
def arcade(m):
    a, b = .95, STRIP
    if FAR: [m.add([(0, y, FOOT), (-.9, y, FOOT), (-.9, y, LOW), (0, y, LOW)], [[0, 1, 2, 3][::s]], 'plain', tint=mul(PALE, .8)) for y, s in ((a, 1), (b, -1))]; face(m, -.9, a, b, FOOT, LOW, 'paint', (.085, .075, .062)); [bar(m, -.9, -.04, c - CW / 2, c + CW / 2, FOOT, LOW, 'paint', MARBLE) for c in COLS]; plate(m, [(-.9, a), (0, a), (0, b), (-.9, b)], LOW, 'plain', mul(PALE, .5), down=True); face(m, .1, 27.4, 35.4, 10.95, 11.90, 'paint', LIP); return
    Y_ = np.linspace(a, b, 13)
    for p, q in zip(Y_, Y_[1:]): plate(m, [(BACK, p), (.0, p), (.0, q), (BACK, q)], (level(p), level(p), level(q), level(q)), 'stone', (.40, .385, .35))
    plate(m, [(BACK, a), (0, a), (0, b), (BACK, b)], LOW, 'plain', mul(PALE, .82), down=True); bar(m, -.02, .03, a, b, LOW - .01, LOW + .10, 'plain', mul(PALE, .9), b=.01)
    for y, s in ((a, 1), (b, -1)): m.add([(0, y, FOOT), (BACK, y, FOOT), (BACK, y, LOW), (0, y, LOW)], [[0, 1, 2, 3][::s]], 'plain', tint=mul(PALE, .8))
    for c in COLS: bar(m, -.95, -.05, c - CW / 2, c + CW / 2, FOOT, LOW, 'stone', MARBLE, True, b=.02); [bar(m, -.96, -.04, c - CW / 2 - .004, c + CW / 2 + .004, z, z + .012, 'paint', mul(MARBLE, .4), True) for z in (8.9, 10.0)]
    for y in np.arange(a + 1.4, b - .5, 1.87): plate(m, [(-1.45, y - .09), (-1.27, y - .09), (-1.27, y + .09), (-1.45, y + .09)], LOW - .008, 'bulb', down=True)
def shops(m):
    if FAR: return
    ends = [.95, *COLS[1:], STRIP]
    for k, (p, q) in enumerate(zip(ends, ends[1:])):                                # one shop behind every bay: two show windows and a door between them
        w = q - p - .5; c = (p + q) / 2; z0 = level(c); d = 1.05; s = (w - d) / 2; t = Mesh(); H_ = LOW - .75; col = (DARK_, (.33, .325, .31), MARBLE)[k % 3]
        for y, ww, lo, deep, kind in ((c - (d + s) / 2, s - .20, z0 + .32, 1.3, 'cloth'), (c, d, z0 + .01, 3., 'cloth'), (c + (d + s) / 2, s - .20, z0 + .32, 1.3, 'cloth' if k % 2 else 'jewel')):
            cabinet(t, y, ww, lo, H_, deep, kind); face(t, -.23 - deep, y - ww / 2 + .06, y + ww / 2 - .06, H_ - .62, H_ - .14, 'bulb'); border(t, rect(y, ww + .04, lo - .02, H_ + .02), -.24, .06, .08, col); lo > z0 + .1 and bar(t, -.24, -.12, y - ww / 2 - .06, y + ww / 2 + .06, FOOT, lo, 'paint', col)
        bar(t, -.24, -.10, c - w / 2, c + w / 2, H_ + .02, LOW, 'paint', col); bar(t, -.10, -.06, c - 1.1, c + 1.1, H_ + .18, H_ + .56, 'paint', (.60, .59, .56), True); [bar(t, -.24, -.10, y - .13, y + .13, FOOT, LOW, 'paint', col) for y in (c - w / 2 - .13, c + w / 2 + .13)]
        bar(t, -.17, -.12, c - .42, c - .38, z0 + .9, z0 + 1.4, 'metal', (.5, .5, .48), True); t.v = [(o + BACK + .26, y, z) for o, y, z in t.v]; m.join(t)
def things(m):
    if FAR: return
    bar(m, 0, .12, 27.4, 35.4, 10.95, 11.90, 'paint', LIP, b=.01); tube(m, [(.05, STRIP, BLOCK), (.05, STRIP, LOW - .1), (.05, STRIP, level(STRIP))], .055, 'paint', 8, tint=(.62, .61, .58)); [bar(m, 0, .11, STRIP - .07, STRIP + .07, z, z + .04, 'paint', (.5, .49, .46), True) for z in np.arange(9.5, 31., 3.4)]
    bar(m, 0, .35, 38.6, 39.0, 11.55, 11.75, 'paint', (.5, .5, .48), True)
def stains(m):
    for a, b in ROWS: runs(m, .008, A, B, a - .06, .95); runs(m, .010, A, B, b + .45, .42)
    runs(m, .010, 0, A, 31.3, 1.8); runs(m, .010, E - END, STRIP, 31.3, 1.8); runs(m, .010, 0, END, 31.3, 1.6); runs(m, .010, END, E - END, PAR - .02, 1.1); runs(m, -.008, STRIP + .06, E, 31.3, 2.2)
    for c in COLS: runs(m, -.032, c - CW / 2, c + CW / 2, LOW, .7)

PARTS = dict(walls=[walls], bands=[bands], top=[top], arcade=[arcade], shops=[shops], things=[things], runs=[stains]); FARPARTS = dict(far=[walls, bands, top, arcade]); BRANDS = {}
CAMS = dict(front=((36., 21., 10.), (0, 20.7, 20.), 21), close=((9., 24., 9.5), (-1., 32.5, 11.4), 22), corner=((22., 50., 9.6), (0, 28., 18.), 22), roofs=((55., -20., 48.), (-5., 20., 28.), 34))
PHOTOS = dict(photo=(23.156, 67.384, 9.605, -.537, .226, -.011, 1879.7, 1920, 1440)); BLOCKS = [(-15, -.1, E + .02, E + 15, 6, 33., (.25, .40, .50)), (-16, -.1, -30, -.02, 6, 35., (.55, .54, .50))]
EYES = ((3., 5., 9.4), (3., 20., 9.4), (3., 38., 9.4), (12., 12., 9.5), (14., 52., 9.4), (36., 21., 10.), (55., -20., 48.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, BRANDS, CAMS, PHOTOS, BLOCKS, eyes=EYES, look=(.1, 41.3, 7.9, 35.))
