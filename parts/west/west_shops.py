# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shops of the row. One table entry each (front['shops'] in west_houses.py); nothing about a single shop stands here.
brand: name of a chain (its lettering becomes the object brand_<name>).
kind: what is in it (STOCK below), or 'shutter', 'door' (house door), 'case' (a timber show case on the wall, no opening).
y, sill, top, arch: the opening; sill > pavement gives a window. frame: a material; posts, rail, door, swing, kick, side: its division (kit's glazing).
board: colour of the sign board between glass and top; sign: [(text, y, z, size, colour, font, edge colour)]; awning: (z, out, drop, colour, valance); half: height down to which a roller shutter hangs.
room: wall, floor, ceiling; spread: how far the room runs on behind the wall at both sides; light: material of the hidden strip ('cove', 'covewarm', 'cool'), None = lamps off; depth."""
import math, random, numpy as np
import fronts
from mesh import *
from fronts import quad, glazing, room, pendant, C
from west_tex import SHELF, PRINT, WALLS
from west_kit import awning, oneside
from west_signs import REAL, ROOMS
G = .12
RAISED = .21      # smaller letters are painted: their edges were 2 cm deep, unseen, and cost five times the letter
def lettering(m, s, y, z, size, o, mat, font='Arial Bold.ttf', tint=(1, 1, 1), depth=0, grow=0):
    """The kit's lettering, but with few points on small letters: a street of signs would cost more than its houses."""
    k = len(m.f)
    if grow: fronts.lettering(m, s, y, z, size, o, mat, font, tint, depth, grow)
    else: text(m, s, y, z, size, o + .003 * (depth == 0), mat, font, depth, 1 if size < .3 else 2, tint=tint)
    if depth: oneside(m, k)
LAMP = ['']       # shop() sets it: '' lamps off, '_mid' a few on at the back, '_lit' all on: which copy of the pictures (build.py: dress) its room, walls and shelves use
LIT = [False]     # shop() sets it: only a shop with lit=True has light under its shelves and battens on its ceiling. By day the others are darker than the stone beside them (187, 1292, 1293)
def lights(m, y, z, o0, o1, n, mat='cool', w=.6):
    """Ceiling light: battens in a lit shop, else a few small warm spots."""
    if LIT[0]: return fronts.lights(m, y, z, o0, o1, n, 'cool', w)
    for i in range(min(n, 3)): o, p = o0 + (o1 - o0) * (i + .4) / 3, y + w * (.7, -.8, .2)[i]; m.add([(o - .035, p - .035, z), (o - .035, p + .035, z), (o + .035, p + .035, z), (o + .035, p - .035, z)], [[0, 1, 2, 3]], 'glow')
def wallpic(m, kind, p, q, z1, at=0., z0=G + .02):
    """A wall with what hangs and stands on it, as one picture (west_tex.walls), from plan point p to q as seen from inside the room."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); x, y = WALLS[kind]; k = min(L / 5, 1); at *= 1 - k; u0, u1 = (x + 1024 * at) / 2048, (x + 1024 * (at + k)) / 2048; v0, v1 = y / 1024 + .002, (y + 512 * min(1, (z1 - z0) / 2.9)) / 1024 - .002; m.add([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [[0, 1, 2, 3]], 'walls' + LAMP[0], uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
_W = WHITE = (.62, .62, .60); NIGHT = (.010, .013, .028)

def shoe(m, o, y, z, turn, col, far=False, sole=(.55, .55, .53)):
    """Trainer 28 cm long: pale sole, upper that rises to the ankle; far: a third of the triangles."""
    L = ((0, .034, .088), (.07, .040, .098), (.13, .038, .078), (.20, .046, .054), (.27, .034, .036)); L = L if not far else (L[0], L[2], L[4]); c, s = math.cos(turn), math.sin(turn); v, t = [], []
    for x, w, h in L: q = [(-w, 0), (w, 0), (w * 1.02, .024), (w * .62, h), (-w * .62, h), (-w * 1.02, .024)] if not far else [(-w, 0), (w, 0), (w * .7, h), (-w * .7, h)]; v += [(o + (x - .13) * c - a * s, y + (x - .13) * s + a * c, z + b) for a, b in q]; t += [sole if b < .03 else col for a, b in q]
    n = len(v) // len(L); m.add(v, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(len(L) - 1) for j in range(n)] + [list(range(n)), [len(v) - n + j for j in range(n)][::-1]], 'matte', not far, t)
SUITS = dict(running=(4, 5), leather=(1, 3, 7), underwear=(2, 0, 4), hosiery=(6, 0), clothes=(3, 0, 7, 5)); SHOWN = []      # which rendered figures of west_dummies.py suit a shop; SHOWN: all so far, so that neighbours differ
def dummy(m, kind, o, y, z, rnd):
    """Shop figure as a rendered cut-out, 1 x 2 m, on a card that bows towards the glass; every second one mirrored."""
    pool = SUITS[kind]; i = min(pool, key=lambda q: (SHOWN[-3:].count(q), SHOWN.count(q), pool.index(q))); SHOWN.append(i); flip = SHOWN.count(i) % 2 == 0; X = (0, .3, .7, 1); u = [(i + .004 + .992 * (1 - x if flip else x)) / 8 for x in X]; k = rnd.uniform(.85, 1.05)
    m.add([(o + (.06 if 0 < x < 1 else -.04), y - .5 + x, z + h) for h in (0, 2) for x in X], [[j, j + 1, j + 5, j + 4] for j in range(3)], 'dummies', True, (k, k, k), [(q, h) for h in (.003, .997) for q in u])
def card(m, kind, p, q, z0, z1, k=1., at=0., strip=None, wide=1.):
    """Back or side wall of a shop as one picture of stocked shelves (west_tex.cards), from plan point p to q as seen from the street; strip: material of the light under every shelf; wide: goods drawn longer, for a wall always seen at a slant."""
    L = math.hypot(q[0] - p[0], q[1] - p[1]); x, y = SHELF[kind]; W, H = (1024, 512) if y >= 2048 else (2048, 1024); mat = ('cards', 'cards2', 'cards3')[y // 1024] + LAMP[0]; y %= 1024; u0 = (x + 256 * at) / W; u1 = min(u0 + 256 * L / wide / W, (x + 1024) / W); v0, v1 = y / H + .002, (y + 512) / H - .002; m.add([(*p, z0), (*q, z0), (*q, z1), (*p, z1)], [[0, 1, 2, 3]], mat, tint=(k, k, k), uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    if strip:
        n = {'trainers': 6, 'leather': 6, 'linen': 4, 'bottles': 5, 'books': 6, 'optics': 5, 'cakes': 5, 'perfume': 6, 'hosiery': 5}[kind]; h = (z1 - z0) / n; d = np.array([q[1] - p[1], p[0] - q[0]]) / L
        for i in range(1, n + 1): z = z0 + i * h - .012; e = [(*(np.array(s) + d * g), z + t) for s, g, t in ((p, .02, -.03), (q, .02, -.03), (q, .13, 0), (p, .13, 0))]; LIT[0] and m.add(e, [[0, 1, 2, 3]], 'cool'); m.add([(*(np.array(s) + d * g), z + t) for s, g, t in ((p, .13, 0), (q, .13, 0), (q, .13, .022), (p, .13, .022))], [[0, 1, 2, 3]], 'matte', tint=(.42, .41, .39) if LIT[0] else (.16, .15, .14))
def sides(m, kind, a, c, spread, D, strip, z0=.45, z1=2.75):
    """Shelves along both side walls, closed by a board towards the street; a shallow window has none."""
    if D < 1.8: return
    for s, y in ((-1, a - spread[0] + .03), (1, c + spread[1] - .03)): card(m, kind, *[(-1.3, y), (-D - .25, y)][::s], z0, z1, .9, .5, strip, 1.8); box(m, -1.32, -1.29, *sorted((y, y - s * .17)), z0 - .08, z1 + .04, 'matte', 0, True, (.42, .41, .39) if LIT[0] else (.16, .15, .14))
def wall_of(m, put, o, a, c, z0, rows, h, gap, shelf=(.55, .54, .52), strip=None):
    """Shelves on the back wall; put(o, y, z) sets one thing down every gap metres."""
    for i in range(rows):
        z = z0 + i * h; box(m, o, o + .30, a, c, z - .025, z, 'matte', 0, True, shelf); n = max(1, int((c - a) / gap))
        if strip: m.add([(o + .02, a, z + h - .05), (o + .02, c, z + h - .05), (o + .10, c, z + h - .028), (o + .10, a, z + h - .028)], [[3, 2, 1, 0]], strip)
        for j in range(n): put(o + .15, a + (c - a) * (j + .5) / n, z)
def poster(m, o, y0, y1, z0, z1, base, band, words=()):
    """Printed panel hung behind the glass: two soft fields of colour and a few words."""
    k = z0 + (z1 - z0) * .38; box(m, o - .012, o, y0, y1, z0, z1, 'matte', 0, True, base); m.add([(o + .002, y0, z0), (o + .002, y1, z0), (o + .002, y1, k + .16), (o + .002, y0, k)], [[0, 1, 2, 3]], 'matte', tint=[band, band, tuple(.7 * b + .3 * q for b, q in zip(band, base)), band])
    for s, z, size, t in words: lettering(m, s, (y0 + y1) / 2, z, size, o + .004, 'matte', 'Arial Bold.ttf', t)

def stock(m, kind, a, c, posts, door, z1, rnd, D=4.6, spread=(.22, .22)):
    """What stands in the window and on the walls. a, c: the opening; the display keeps clear of the door."""
    ed = [a, *posts, c]; bays = [(p, q) for p, q in zip(ed, ed[1:]) if not (door and p < sum(door) / 2 < q)]; pick = lambda *s: tuple(v * rnd.uniform(.8, 1.1) for v in C(rnd.choice(s))); run_ = ('e6e4df', 'f0efe9', '24262b', '2f3f63', '8e9197', 'b7463f', '6f8f86', 'd8a9a0', '39404a')
    if kind in ('trainers', 'running'):
        for p, q in bays:
            box(m, -1.05, -.36, p + .08, q - .08, G + .02, .42, 'matte', .01, True, (.52, .53, .54)); n = max(2, int((q - p - .2) / .30))
            for i in range(n): shoe(m, -.52, p + .16 + (q - p - .32) * (i + .5) / n, .42, rnd.uniform(-.35, .5), pick(*run_))
            for i in range(max(1, n // 2)): y = p + .3 + (q - p - .6) * (i + .5) / max(1, n // 2); h = .66 + .16 * ((i + (kind == 'running')) % 3); box(m, -.98, -.72, y - .17, y + .17, .42, h, 'matte', .008, True, (.60, .60, .59) if i % 2 else (.05, .09, .22)); shoe(m, -.85, y, h, .25 + rnd.uniform(-.2, .2), pick(*run_), True); box(m, -.71, -.705, y - .05, y + .05, h - .12, h - .05, 'white')
        card(m, 'trainers', (-D - .28, a), (-D - .28, c), .45, 2.75, 1, rnd.uniform(0, .1), 'cool'); sides(m, 'trainers', a, c, spread, D, 'cool')
        y = (a + c) / 2; box(m, -3.2, -2.6, y - .7, y + .7, G + .02, .46, 'matte', .02, True, (.06, .10, .24) if kind == 'trainers' else (.07, .07, .075)); lights(m, y, z1 - .06, -1.1, -4.2, 4, 'cove', (c - a) * .36)
        if kind == 'running': dummy(m, 'running', -.66, bays[0][0] + .45, .42, rnd); dummy(m, 'running', -.70, bays[0][1] - .55, .42, rnd); poster(m, -D - .24, a + .3, c - .3, 2.75, z1 - .05, C('1d3c78', .9), C('5f8fc4', .8), [('NOVA COLEÇÃO', 2.86, .20, WHITE)])
        else: poster(m, -1.10, bays[0][0] + .12, bays[0][1] - .12, 1.55, 2.55, C('cfd8df', .8), C('6f9cc2', .8), [('NOVIDADES', 2.32, .17, NIGHT), ('PRIMAVERA', 1.68, .10, WHITE)])
    elif kind == 'leather':             # wooden wall units, each shelf with its own warm light (photo 82), jackets on busts
        wood = (.20, .115, .06); w = (c - a) / 3
        for i in range(3):
            y0 = a + i * w; box(m, -3.62, -3.2, y0 - .03, y0 + .03, G, 3.0, 'matte', 0, True, wood); card(m, 'leather', (-3.55, y0 + .03), (-3.55, y0 + w - .03), .45, 2.85, 1, 1.2 * i, 'glow')
        for p, q in bays:
            box(m, -.95, -.36, p + .08, q - .08, G + .02, .34, 'matte', .01, True, (.42, .38, .32)); n = max(2, int((q - p - .2) / .36))
            for i in range(n): y = p + .18 + (q - p - .36) * (i + .5) / n; shoe(m, -.52, y, .34, rnd.uniform(-.1, .5), pick('3a2418', '1d1a19', '7a4a2a', 'd8d0c2', '2b3242'), False, (.12, .10, .08))
            dummy(m, 'leather', -.80, (p + q) / 2, .34, rnd)
        box(m, -2.4, -1.9, a + .4, a + 1.7, G + .02, .44, 'matte', .02, True, (.30, .27, .24)); lights(m, (a + c) / 2, z1 - .06, -1.0, -2.8, 3, 'cool', (c - a) * .3)
    elif kind in ('underwear', 'hosiery'):      # hosiery: packs of tights on pegs, legs in the window
        wall = 'hosiery' if kind == 'hosiery' else 'linen'
        soft = rnd.choice((('d8a9b4', 'e9e4df', 'b5464f'), ('8fa3b8', 'e9e4df', '3a4a66'), ('cdb79c', 'e9e4df', '2a282c'), ('b5464f', '2a282c', 'e9e4df'), ('9ab8a4', 'f0ebe4', 'd8a9b4')))      # every window its own few colours
        for p, q in bays:
            box(m, -.95, -.36, p + .08, q - .08, G + .02, .30, 'matte', .01, True, (.56, .55, .53)); [dummy(m, kind, -.68 - .14 * j, p + (q - p) * f, .30, rnd) for j, f in enumerate((.27, .68) if q - p > 1.6 else (rnd.uniform(.4, .6),))]
            [box(m, -.56 + .01 * j, -.40, y - .10, y + .10, .30 + .045 * j, .341 + .045 * j, 'matte', 0, True, pick(*soft)) for i in range(1) for y in (p + (q - p) * .93,) for j in range(3)]      # folded, in piles
        card(m, wall, (-D - .28, a - .1), (-D - .28, c + .1), .35, 2.75, 1, rnd.uniform(0, max(0, 3.7 - c + a)), 'cove'); sides(m, wall, a, c, spread, D, 'cove', .35); lights(m, (a + c) / 2, z1 - .06, -1.0, -3.6, 3, 'cool', (c - a) * .34)
        if (c - a) > 2.5: box(m, -3.4, -2.8, a + .3, a + 1.5, G + .02, .95, 'matte', .02, True, (.55, .54, .52))

def shutter(m, a, c, z1, o=-.12):
    """Roller shutter, let down: slats with a dark line under each, guide rails, bottom bar."""
    n = round((z1 - G) / .085); [m.add([(o + .012, a, z), (o + .012, c, z), (o, c, z + .072), (o, a, z + .072), (o - .008, c, z + .085), (o - .008, a, z + .085)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'render', tint=[(k := .33 + .03 * math.sin(i * 2.7) - .16 * math.exp(-(z - G) / .35) - .07 * math.exp(-i / 4),) * 3, (k * (.86 + .1 * math.sin(i * 1.3 + a)),) * 3, (k * 1.1,) * 3, (k * (.9 + .12 * math.sin(i * .9 + c)),) * 3] + [(.04,) * 3] * 2) for i, z in enumerate(G + .06 + (z1 - G - .06) * np.arange(n) / n)]
    [box(m, o - .02, o + .03, y - .03, y + .03, G, z1, 'grey') for y in (a + .03, c - .03)]; box(m, o - .01, o + .03, a, c, G, G + .07, 'grey', .006); box(m, -.36, .012, a, c, G, G + .03, 'stone', .006, tint=(.6, .57, .53)); quad(m, o - .05, a, c, G, z1, 'matte', (.02, .02, .02))
def house_door(m, a, c, z1, wood='wood'):
    """Panelled house door under a barred fanlight."""
    k = z1 - .62; quad(m, -.30, a, c, G, z1, 'matte', (.015, .015, .015)); [box(m, -.28, -.14, *q, wood, .008) for q in ((a, a + .09, G, z1), (c - .09, c, G, z1), (a, c, k, k + .09), (a, c, z1 - .07, z1))]; y = (a + c) / 2; box(m, -.27, -.20, a + .09, c - .09, G + .05, k, wood)
    for p, q in ((a + .09, y), (y, c - .09)): [box(m, -.21, -.175, p + .09, q - .09, r, t, wood, .014) for r, t in ((.36, .95), (1.12, k - .14))]
    box(m, -.21, -.165, y - .02, y + .02, G + .05, k, wood, .008); quad(m, -.22, a + .09, c - .09, k + .09, z1 - .07, 'shopglass'); [tube(m, [(-.17, p, k + .09), (-.17, p, z1 - .07)], .008, 'iron', 4) for p in np.linspace(a + .2, c - .2, 6)]; ball(m, (-.15, y + .12, 1.15), .028, 'gilt', 7, 5); box(m, -.36, .03, a - .02, c + .02, G, G + .09, 'stone', .015, tint=(.62, .59, .54))

def bulbs(m, a, c, z0, z1, o, step=.125):
    """String of small bulbs round a window."""
    P = [(a, z) for z in np.arange(z0, z1, step)] + [(y, z1) for y in np.arange(a, c, step)] + [(c, z) for z in np.arange(z1, z0, -step)]; r = .016
    for y, z in P: m.add([(o + r, y, z), (o, y + r, z), (o, y, z + r), (o, y - r, z), (o, y, z - r)], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1]], 'opal', True)
def tins(m, o, y0, y1, z0, z1, cols, rows, rnd, k=.85, first=0, turn=0.):
    """Wall of upright tins, colour by colour as they stand in the shop: one printed sleeve each. first: which colour starts; turn: how far their right edge stands back."""
    w, h = (y1 - y0) / cols, (z1 - z0) / rows
    for i in range(cols):
        for j in range(rows): y, z = y0 + i * w, z0 + j * h; fronts.picture(m, [(o, y + .06 * w, z), (o - turn, y + .94 * w, z), (o - turn, y + .94 * w, z + .86 * h), (o, y + .06 * w, z + .86 * h)], 'tin', (first + i * 3 + j // 5) % 8, k * rnd.uniform(.8, 1.1))
def fairground(m, y0, y1, z0, z1, o, rnd):
    """Painted panel of the sardine shop on its board: one picture (west_tex.panel, photo 12); a narrower panel shows less of its sides."""
    box(m, o - .05, o, y0, y1, z0, z1, 'matte', .006, True, (.030, .040, .085)); e = max(0, .5 - (y1 - y0) / 1.6); m.add([(o + .003, y, z) for y, z in ((y0 + .025, z0 + .025), (y1 - .025, z0 + .025), (y1 - .025, z1 - .025), (y0 + .025, z1 - .025))], [[0, 1, 2, 3]], 'panel', uv=[(e, 0), (1 - e, 0), (1 - e, 1), (e, 1)])
def packs(m, o, a, c, z0, z1, rows, rnd, tones=((.60, .60, .57), (.52, .54, .56), (.10, .14, .30), (.42, .06, .05), (.50, .42, .20))):
    """Shelves of cartons with printed fronts (body, label band, body), in uneven groups with gaps; every other group carries a picture."""
    for i in range(rows):
        z = z0 + (z1 - z0) * i / rows; box(m, o - .16, o, a, c, z - .012, z, 'matte', 0, True, (.40, .41, .40)); y = a + .02 + rnd.uniform(0, .1)
        while y < c - .12:
            col, lab, n = rnd.choice(tones), rnd.choice(tones), rnd.randint(1, 4); w, h = rnd.uniform(.085, .14), rnd.uniform(.09, .19); up = rnd.uniform(.2, .45); printed = rnd.random() < .55 and rnd.randrange(1, 8)
            for _ in range(n):
                if y + w < c:
                    f, t = o - .02 - rnd.uniform(0, .05), rnd.uniform(-.012, .012); g = rnd.uniform(.8, 1.1)
                    if printed: fronts.picture(m, [(f, y, z), (f, y + w - .006, z), (f + t, y + w - .006, z + h), (f + t, y, z + h)], 'tin' if n < 4 else 'card', printed, g); y += w; continue
                    for p, q, rgb in ((0, up, col), (up, up + .28, lab if lab != col else (.55, .52, .45)), (up + .28, 1, col)): m.add([(f, y, z + h * p), (f, y + w - .006, z + h * p), (f, y + w - .006 + t * q, z + h * q), (f, y + t * q, z + h * q)], [[0, 1, 2, 3]], 'matte', tint=tuple(v * g for v in rgb))
                    y += w
            y += rnd.uniform(.01, .12)
def sardines(m, a, c, z0, z1, D, rnd, green=False):
    """Dark red fairground room: tins from floor to ceiling, a gilded middle piece, draped curtains, bulbs (15, 12). green: the window painted green with big sardines (12)."""
    [(ball(m, (-1.1 - .5 * i, a + (c - a) * q, z1 - .55 - .2 * (i % 2)), .045, 'glow', 6, 4), tube(m, [(-1.1 - .5 * i, a + (c - a) * q, z1 - .5 - .2 * (i % 2)), (-1.1 - .5 * i, a + (c - a) * q, z1)], .006, 'rubber', 3)) for i, q in enumerate((.3, .72, .5)) if D > 1.3 + .5 * i]
    if green: return shoal(m, a, c, z0, z1, D, rnd)
    red = (.22, .022, .016); w = (c - a) / 3
    for i in range(3):
        y0, y1 = a + i * w + .06, a + (i + 1) * w - .06
        if i == 1: box(m, -D + .02, -D + .3, y0, y1, G, z1 - .7, 'matte', .02, True, (.16, .015, .012)); m.add([(-D + .32, y0 - .05, z1 - .72), (-D + .32, y1 + .05, z1 - .72), (-D + .32, (y0 + y1) / 2 + .2, z1 - .3), (-D + .32, (y0 + y1) / 2 - .2, z1 - .3)], [[0, 1, 2, 3]], 'matte', tint=(.45, .20, .03)); tins(m, -D + .31, y0 + .1, y1 - .1, 1.0, z1 - .85, 5, 9, rnd, .55)
        else: box(m, -D + .02, -D + .06, y0, y1, G, z1 - .2, 'matte', 0, True, red); tins(m, -D + .07, y0 + .06, y1 - .06, .5, z1 - .45, 6, 11, rnd, .5, i)
    for y, g in ((a, 1), (c, -1)):              # painted wings beside the glass
        p, q = sorted((y + g * .02, y + g * .52)); box(m, -.60, -.56, p, q, z0, z1 - .05, 'matte', 0, True, (.17, .022, .012)); box(m, -.56, -.55, p + .06, q - .06, z1 - 1.0, z1 - .15, 'matte', 0, True, (.24, .045, .016)); fronts.quad(m, -.548, p + .05, q - .05, z0 + .1, z1 - 1.2, 'matte', (.022, .075, .10)); tins(m, -.546, p + .09, q - .09, z0 + .2, z1 - 1.35, 3, 7, rnd, .6); ball(m, (-.545, (p + q) / 2, z1 - .55), (.01, .13, .13), 'matte', 12, 6, (.05, .16, .20)); ball(m, (-.54, (p + q) / 2, z1 - .55), (.012, .07, .07), 'matte', 10, 5, (.50, .28, .05))
    if z0 > .5:                                 # the window itself, as photo 15: stacks of tins in three depths
        for j, o in enumerate((-.42, -.66, -.92)):
            y = a + .08 + .07 * j
            while y < c - .22:
                n = rnd.randint(1, 3) + j; q = z0 + .06 + .10 * j; fronts.quad(m, o - .03, y, y + .15, G, q, 'matte', (.20, .02, .014)); tins(m, o, y, y + .155, q, q + .085 * n, 1, n, rnd, 1.0, rnd.randrange(8), rnd.choice((0, 0, .02, -.02, .05))); y += .165 + rnd.uniform(0, .05)
    for y, g in ((a - .14, 1), (c + .14, -1)):
        for i in range(min(4, int((D - 1.2) / .34))):
            for j in range(int((z1 - .9) / .34)):
                p, q, r = -.95 - .34 * i, y + g * .005, .6 + .34 * j; e = [(p, q, r), (p - .28, q, r), (p - .28, q, r + .26), (p, q, r + .26)]; fronts.picture(m, e if g > 0 else e[::-1], 'tin', (i // 2 + 3 * j) % 8, rnd.uniform(.55, .85))
    if D < 2.6: return
    y = (a + c) / 2; box(m, -2.3, -1.5, y - .8, y + .8, G, .95, 'matte', .02, True, (.13, .02, .015)); [tins(m, -1.49, y - .75 + .5 * i, y - .27 + .5 * i, .45, .92, 3, 2, rnd) for i in range(3)]; [ball(m, (-1.9 + .2 * (i % 2), y - .7 + .23 * i, 1.0), (.07, .08, .05), 'matte', 7, 4, (.45, .25, .05)) for i in range(7)]
def shoal(m, a, c, z0, z1, D, rnd):
    """The green window: a painted wall of leaves of colour, three big silver sardines over it, and a pyramid of tins in five colours before it."""
    o = -1.5; w = (c - a) / 6; edge = (.42, .25, .04)
    for i in range(6): quad(m, o, a + i * w, a + (i + 1) * w, G, z1 - .05, 'matte', (.020, .105, .060) if i % 2 else (.040, .190, .105))
    for p, q, r, t in ((a, c, z1 - .20, z1 - .12), (a, c, z0 + .55, z0 + .60)): box(m, o, o + .03, p, q, r, t, 'matte', 0, True, edge)
    for i, (y, z, g) in enumerate(((.36, .80, 1), (.62, .57, -1), (.40, .34, 1))):
        y, z = a + (c - a) * y, z0 + .6 + (z1 - z0 - .8) * z; L = .62; n = 14; k = np.linspace(0, math.pi, n + 1); up, lo = [[(o + .03, y - g * L * math.cos(q), z + s * h * math.sin(q) ** .8) for q in k] for s, h in ((1, .085), (-1, .115))]; mid = [(o + .06, p[1], z + .012) for p in up]
        for p, q, t in ((mid, up, (.05, .11, .16)), (lo, mid, (.50, .53, .52))): strip(m, p[::g], q[::g], 'gloss', True, t)
        e = y + g * L; f = [(o + .035, e - g * .05, z), (o + .035, e + g * .17, z + .13), (o + .035, e + g * .10, z), (o + .035, e + g * .17, z - .13)]; m.add(f, [[0, 3, 2, 1][::g]], 'gloss', tint=(.16, .20, .24)); ball(m, (o + .07, y - g * L * .80, z + .015), (.008, .018, .018), 'gloss', 8, 5, (.01, .01, .012))
    for j in range(5):                          # the pyramid, every layer one tin shorter
        n = 9 - 2 * j; y = (a + c) / 2 - n * .085; q = z0 + .06 + .115 * j; [tins(m, -.62 - .02 * j, y + .17 * i, y + .17 * (i + 1), q, q + .13, 1, 1, rnd, 1., j * 3 + (i == n // 2), rnd.choice((0, 0, .03, -.03))) for i in range(n)]
    box(m, -1.2, -.40, a, c, z0 - .02, z0 + .05, 'matte', 0, True, (.09, .03, .015))
def souvenir_shop(m, a, c, z0, z1, D, rnd):
    wallpic(m, 'shop', (-D - .28, a - .15), (-D - .28, c + .15), 2.95, rnd.random()); y = a + (c - a) * .72; fronts.souvenirs(m, -1.5, y, c - .08, G + .02, 1.75, 5, rnd.randrange(99), True)
    tube(m, [(-.9, a + .42, G), (-.9, a + .42, 1.95)], .014, 'iron', 5); box(m, -1.05, -.75, a + .27, a + .57, G, G + .02, 'iron', 0, True)      # revolving stand of postcards
    for i in range(6):
        for j in range(4): y, z = a + .16 + .135 * j, .62 + .22 * i; fronts.picture(m, [(-.80, y, z), (-.80, y + .115, z), (-.84, y + .115, z + .17), (-.84, y, z + .17)], 'card', rnd.randrange(16), rnd.uniform(.8, 1.05))
    lights(m, (a + c) / 2, z1 - .06, -1.0, -D + .6, 3, 'cool', (c - a) * .3)
def tobacco(m, a, c, z0, z1, D, rnd):
    packs(m, -.42, a + .06, c - .06, z0 + .10, z0 + .95, 3, rnd); packs(m, -D + .3, a, c, 1.0, z1 - .1, 5, rnd); poster(m, -.30, a + .08, a + .42, z0 + 1.2, z0 + 1.65, (.62, .61, .57), (.45, .10, .06), [('LOTARIA', z0 + 1.55, .055, (.40, .04, .03)), ('Hoje', z0 + 1.28, .07, _W)]); poster(m, -.30, c - .50, c - .12, z0 + 1.05, z0 + 1.55, (.60, .60, .58), (.10, .22, .42), [('JORNAIS', z0 + 1.44, .055, (.05, .10, .25)), ('E REVISTAS', z0 + 1.13, .04, _W)])
    if D > 2.6: box(m, -D + 1.0, -D + 1.5, a, c, G, 1.05, 'wood', .01)
    lights(m, (a + c) / 2, z1 - .06, -.8, -D + .5, 2, 'cool', (c - a) * .3)
def exchange(m, a, c, z0, z1, D, rnd):
    y = (a + c) / 2; box(m, -D + .8, -D + 1.3, a - 1.3, c + 1.2, G, 1.05, 'matte', .01, True, (.07, .09, .16)); box(m, -D + .8, -D + 1.36, a - 1.3, c + 1.2, 1.05, 1.09, 'marble', .008, True, (.8, .8, .8)); m.add([(-D + 1.05, p, z) for p, z in ((a - 1.3, 1.09), (c + 1.2, 1.09), (c + 1.2, 2.0), (a - 1.3, 2.0))], [[0, 1, 2, 3]], 'shopglass'); quad(m, -D - .25, y - 1.2, y + 1.2, G, 2.1, 'matte', (.055, .065, .11)); box(m, -D + .02, -D + .06, y - .45, y + .45, 1.75, 2.35, 'matte', 0, True, (.012, .012, .014))
    for i in range(6): fronts.quad(m, -D + .065, y - .40, y + .40, 1.80 + .085 * i, 1.85 + .085 * i, 'matte', (.42, .16, .03) if i % 2 else (.16, .34, .12))
    box(m, -2.2, -1.9, a - .75, a - .30, G, 1.5, 'matte', .01, True, (.40, .40, .39)); lights(m, y, z1 - .05, -1.0, -D + .8, 2, 'cool', .35)
def cafe(m, a, c, z0, z1, D, rnd, goods='bottles'):
    y = (a + c) / 2; [seat(m, -.95, a + .42, rnd)] if c - a > 2.4 else 0; box(m, -D + .9, -D + 1.5, a, c, G, 1.08, 'wood', .01); box(m, -D + .9, -D + 1.56, a, c, 1.08, 1.12, 'marble', .008, True, (.75, .74, .72)); card(m, goods, (-D + .06, a), (-D + .06, c), 1.2, min(z1 - .1, 3.0), 1, rnd.uniform(0, 1), 'covewarm')
    [pendant(m, -D + 1.5, p, 2.15, z1 - .05) for p in np.linspace(a + .4, c - .4, max(2, round(c - a)))]; box(m, -D + 1.05, -D + 1.4, y - .28, y + .28, 1.12, 1.42, 'gloss', .03, True, (.20, .02, .018)); box(m, -D + 1.4, -D + 1.46, y - .22, y + .22, 1.16, 1.20, 'alu', .008); [lathe(m, [(.03, 0), (.04, .07)], (-D + 1.2, y + .5 + .09 * i, 1.12), 'white', 6) for i in range(5)]
def seat(m, o, y, rnd, top=(.42, .41, .39), wood=(.16, .085, .045)):
    """Small round table with two chairs, laid for one."""
    lathe(m, [(.20, G), (.03, G + .05), (.025, .74), (.31, .745), (.31, .775), (0, .776)], (o, y, 0), 'matte', 10, top); lathe(m, [(.035, .776), (.045, .84), (0, .83)], (o + .10, y - .08, 0), 'white', 6); box(m, o - .16, o - .04, y + .02, y + .16, .776, .782, 'white', 0, True)
    for g in (-1, 1):
        p = o + g * .56; box(m, p - .19, p + .19, y - .19, y + .19, .46, .50, 'matte', 0, True, wood); box(m, p + g * .16 - .012, p + g * .16 + .012, y - .18, y + .18, .68, .92, 'matte', 0, True, wood); [tube(m, [(p + i * .17, y + j * .17, G), (p + i * .17, y + j * .17, .92 if i == g else .46)], .013, 'matte', 3, tint=wood) for i in (-1, 1) for j in (-1, 1)]
def bar(m, a, c, z0, z1, D, rnd):
    """Restaurant on E by day (187): a dark room with bare bulbs, a steel drum over a curtain of threads with a display in it, a steel counter with its tap in the last bay, stools at the bar behind."""
    wallpic(m, 'bar', (-D - .28, a - .2), (-D - .28, c + .2), z1); y, o, r = a + .585 * (c - a), -1.15, .62
    for i in range(9): p, q, z = -1.2 - 2.4 * (i * .38 % 1), a + .25 + (c - a - .5) * (i * .618 % 1), 2.45 + .55 * (i * .27 % 1); ball(m, (p, q, z), .034, 'glow', 8, 4); tube(m, [(p, q, z + .03), (p, q, z1)], .005, 'rubber', 3)
    lathe(m, [(0, 2.86), (r, 2.86), (r, z1)], (o, y, 0), 'alu', 20); lathe(m, [(r, G), (r, .82), (0, .821)], (o, y, 0), 'gloss', 20, (.52, .52, .50)); [m.add([(o + r * .95 * math.cos(w), y + r * .95 * math.sin(w) - .005, .82), (o + r * .95 * math.cos(w), y + r * .95 * math.sin(w) + .005, .82), (o + r * .95 * math.cos(w), y + r * .95 * math.sin(w) + .005, 2.86), (o + r * .95 * math.cos(w), y + r * .95 * math.sin(w) - .005, 2.86)], [[0, 1, 2, 3]], 'alu') for w in np.linspace(-1.35, 1.35, 22)]
    for k, h in enumerate((.82, 1.22, 1.60)):
        if k: lathe(m, [(0, h - .012), (.40, h - .012), (.40, h), (0, h)], (o, y, 0), 'lampglass', 14)
        for i in range(5): w = i * 1.257 + k; lathe(m, [(.036, h), (.036, h + .17), (.013, h + .22), (.013, h + .29), (0, h + .29)], (o + .26 * math.cos(w), y + .26 * math.sin(w), 0), 'gloss', 6, ((.02, .05, .025), (.05, .02, .01), (.30, .28, .22))[(i + k) % 3])
    p, q = c - 1.30, c - .10; box(m, -1.18, -.50, p, q, G + .10, 1.08, 'gloss', .01, True, (.20, .205, .21)); [box(m, -.50, -.488, p + .03 + .39 * i, p + .39 + .39 * i, G + .16, 1.02, 'gloss', .006, tint=(k, k * 1.01, k * 1.03)) for i, k in enumerate((.26, .23, .28))]; [box(m, -.488, -.47, p + .10 + .39 * i, p + .32 + .39 * i, .93, .95, 'alu') for i in range(3)]; box(m, -1.14, -.56, p + .04, q - .04, G, G + .10, 'rubber'); box(m, -1.22, -.46, p - .03, q + .02, 1.08, 1.115, 'alu', .008, True); tube(m, [(-.80, p + .30, 1.11), (-.80, p + .30, 1.36), (-.74, p + .30, 1.41), (-.66, p + .30, 1.39)], .018, 'alu', 6); box(m, -1.10, -.72, q - .52, q - .10, 1.115, 1.40, 'rubber', .02, True); [lathe(m, [(.03, 1.115), (.04, 1.185), (0, 1.18)], (-.60, p + .55 + .10 * i, 0), 'white', 6) for i in range(3)]
    box(m, -D + .9, -D + 1.45, a, c - 1.6, G, 1.10, 'matte', .01, True, (.030, .030, .032)); box(m, -D + .85, -D + 1.52, a, c - 1.6, 1.10, 1.14, 'alu', .008, True); [(tube(m, [(-D + 1.95, u, G), (-D + 1.95, u, .74)], .025, 'alu', 6), lathe(m, [(.17, .74), (.18, .78), (0, .80)], (-D + 1.95, u, 0), 'matte', 10, (.10, .02, .018)), lathe(m, [(.20, G), (.03, G + .03)], (-D + 1.95, u, 0), 'alu', 10)) for u in np.arange(a + .5, c - 1.8, .75)]
def coffee(m, a, c, z0, z1, D, rnd):
    """Café Gelo: a long counter down the right wall, globes of milk glass in a row, small tables at the window."""
    wallpic(m, 'cafe', (-D - .28, a - .2), (-D - .28, c + .2), z1, rnd.random()); wide = c - a > 2; [seat(m, -.98 - 1.35 * i, a + .38 + .1 * i, rnd) for i in range(1 + wide)]
    if wide: box(m, -D, -1.45, c - .52, c + .08, G, 1.08, 'wood', .01); box(m, -D, -1.40, c - .57, c + .12, 1.08, 1.12, 'marble', .008, True, (.70, .69, .66)); box(m, -2.5, -1.9, c - .40, c, 1.12, 1.50, 'alu', .03, True); m.add([(-1.75, c - .5, 1.12), (-1.45, c - .5, 1.12), (-1.45, c - .42, 1.42), (-1.75, c - .42, 1.42)], [[0, 1, 2, 3]], 'shopglass')
    for i in range(3 if wide else 2): p, q = -1.1 - 1.15 * i, (a + c) / 2 - .1; ball(m, (p, q, 2.62), .11, 'opal', 14, 9); tube(m, [(p, q, 2.72), (p, q, z1)], .008, 'gilt', 4)
def tavern(m, a, c, z0, z1, D, rnd):
    """Beer house: tiles and plaster, a barrel as a table by the window or plates of food on its sill, copper shades, a short bar with brass taps at the back."""
    wallpic(m, 'tavern', (-D - .28, a - .2), (-D - .28, c + .2), z1, rnd.random()); wood = (.17, .085, .040); box(m, -D + .55, -D + 1.1, a + .5, c + .2, G, 1.06, 'wood', .01); box(m, -D + .5, -D + 1.15, a + .5, c + .2, 1.06, 1.10, 'matte', .008, True, wood); [tube(m, [(-D + .85, a + .9 + .16 * i, 1.10), (-D + .85, a + .9 + .16 * i, 1.42), (-D + .95, a + .9 + .16 * i, 1.42)], .016, 'gilt', 5) for i in range(3)]
    [pendant(m, -1.2 - 1.1 * i, a + .55 + (c - a - 1.1) * i, 2.12, z1 - .05, (.30, .10, .04), .19) for i in range(2)]
    if z0 > .5:
        box(m, -.86, -.34, a, c, z0 + .04, z0 + .08, 'marble', .008, True, (.72, .71, .68))
        for i in range(n := round((c - a) / .32)): p, q = -.58 + .10 * (i % 2), a + (c - a) * (i + .5) / n; h = z0 + .08; lathe(m, [(.05, h), (.125, h + .022), (0, h + .012)], (p, q, 0), 'white', 12); [ball(m, (p + .055 * math.cos(w), q + .055 * math.sin(w), h + .035), (.030, .036, .024), 'gloss', 6, 4, ((.36, .17, .05), (.30, .035, .02), (.10, .13, .03), (.42, .30, .12))[i % 4]) for w in np.arange(5) * 1.257]
    else: lathe(m, [(.24, G), (.31, .42), (.31, .60), (.24, .94), (0, .941)], (-.86, a + .45, 0), 'matte', 12, wood); [lathe(m, [(r + .004, z - .02), (r + .004, z + .02)], (-.86, a + .45, 0), 'iron', 12) for r, z in ((.268, .22), (.30, .74))]; [lathe(m, [(.035, .941), (.04, 1.06), (0, 1.05)], (-.86 + .1 * i, a + .38 + .15 * i, 0), 'gloss', 7, (.45, .26, .05)) for i in range(2)]; seat(m, -2.0, a + .5, rnd, (.40, .36, .28))
def clothes(m, a, c, z0, z1, D, rnd):
    fronts.rail_of_clothes(m, -1.5, a + .1, (a + c) / 2); card(m, 'linen', (-D - .28, a - .2), (-D - .28, c + .2), .35, 2.75, 1, 0); dummy(m, 'clothes', -.75, a + (c - a) * rnd.uniform(.25, .42), G + .02, rnd); lights(m, (a + c) / 2, z1 - .06, -1.0, -D + .8, 3, 'cool', (c - a) * .34)
def walled(m, kind, a, c, D, light, both=True, z0=.40, z1=2.75):
    """Stocked shelves on the back wall and both sides, as pictures."""
    card(m, kind, (-D - .28, a - .1), (-D - .28, c + .1), z0, z1, 1, .3, light)
    if both: sides(m, kind, a, c, (.22, .22), D, light, z0, z1)
def books(m, a, c, z0, z1, D, rnd):
    walled(m, 'books', a, c, D, 'covewarm'); y = (a + c) / 2; box(m, -2.7, -1.9, y - .6, y + .6, G + .02, .80, 'wood', .01); box(m, -.92, -.36, a + .08, c - .08, G + .02, .62, 'wood', .01); col = lambda: tuple(v * rnd.uniform(.8, 1.1) for v in C(rnd.choice(('7a1f1a', '1f3a5a', 'e0d8c4', '2f4a34', 'b8842c', 'a83a30', '4a7a90'))))
    for i in range(n := int((c - a - .3) / .27)):       # books on their feet in the window, piles between them
        p = a + .28 + (c - a - .56) * i / max(1, n - 1); t = col(); m.add([(-.52, p - .075, .62), (-.52, p + .075, .62), (-.60, p + .075, .85), (-.60, p - .075, .85)], [[0, 1, 2, 3]], 'matte', tint=t); m.add([(-.528, p - .05, .66), (-.528, p + .05, .66), (-.548, p + .05, .72), (-.548, p - .05, .72)], [[0, 1, 2, 3]], 'matte', tint=(.62, .60, .55)) if i % 2 else None
        for k in range(rnd.randint(1, 4)): box(m, -.88, -.70, p - .08, p + .06, .62 + .035 * k, .652 + .035 * k, 'matte', 0, True, col())
    for i in range(4): box(m, -2.6, -2.0, y - .55 + .28 * i, y - .33 + .28 * i, .80, .84 + .04 * rnd.randint(0, 4), 'matte', 0, True, col())
    lights(m, y, z1 - .06, -1.0, -D + .6, 3, 'cool', (c - a) * .3)
def optics(m, a, c, z0, z1, D, rnd):
    walled(m, 'optics', a, c, D, 'cool'); w = (.62, .63, .63); n = max(2, round((c - a) / .62))
    for i in range(n):                          # white blocks of three heights, a pair of glasses on each
        p = a + (c - a) * (i + .5) / n; h = .62 + .22 * ((i * 2) % 3); box(m, -.80, -.42, p - .19, p + .19, G + .02, h, 'matte', 0, True, w); [tube(m, [(-.56 + .002 * j, p + s * .036 + .029 * math.cos(q), h + .045 + .023 * math.sin(q)) for q in np.linspace(0, math.tau, 9)], .0045, 'rubber', 3) for j, s in enumerate((-1, 1))]; box(m, -.66, -.52, p - .07, p + .07, h, h + .012, 'matte', 0, True, (.35, .36, .37))
    y = (a + c) / 2; box(m, -2.9, -2.3, y - .8, y + .8, G + .02, .82, 'matte', .02, True, w); lights(m, y, z1 - .06, -1.0, -D + .6, 4, 'cool', (c - a) * .34)
def perfume(m, a, c, z0, z1, D, rnd):
    walled(m, 'perfume', a, c, D, 'cove'); y = (a + c) / 2
    for i, (o, h) in enumerate(((-.52, .45), (-.78, .72))): box(m, o - .13, o + .13, a + .08, c - .08, G + .02, h, 'matte', .008, True, (.50, .46, .41)); [box(m, o - .05, o + .05, p - (w := rnd.uniform(.035, .06)), p + w, h, h + rnd.uniform(.09, .19), 'gloss', 0, True, C(rnd.choice(('d8b0a8', 'c8a45a', '2a2c34', 'e8dcd0', '9ab4b8', '7a2a3a')))) for p in np.arange(a + .22 + .1 * i, c - .16, .24)]
    box(m, -2.9, -2.2, y - .5, y + .5, G + .02, .95, 'matte', .02, True, (.45, .42, .38)); lights(m, y, z1 - .06, -1.0, -D + .6, 3, 'cove', (c - a) * .3)
def gelato(m, a, c, z0, z1, D, rnd):
    """Ice cream behind the window: chest with coloured tubs under a leaning pane, cakes on the shelves behind."""
    p, q = a + .10, c - .10; o0, o1 = -1.25, -.45; box(m, o0, o1, p, q, G, .92, 'matte', .015, True, (.60, .60, .58)); box(m, o1, o1 + .012, p + .05, q - .05, .30, .80, 'matte', 0, True, (.30, .10, .08)); n = max(3, round((q - p) / .22))
    for i in range(n):
        for j in range(2): u = p + .04 + (q - p - .08) * (i + .5) / n; o = o1 - .16 - .30 * j; e = (q - p) / n * .42; t = tuple(v * rnd.uniform(.85, 1.1) for v in C(rnd.choice(('e8d8b0', 'd87a90', '5a3220', 'a8c890', 'f0ece0', 'e0a040', 'b03048', '8a6248')))); m.add([(o + .12, u - e, .935 + .05 * j), (o + .12, u + e, .935 + .05 * j), (o - .12, u + e, .965 + .05 * j), (o - .12, u - e, .965 + .05 * j), (o, u, 1.03 + .05 * j)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]], 'matte', True, t)
    m.add([(o1, p, .92), (o1, q, .92), (o1 - .30, q, 1.38), (o1 - .30, p, 1.38)], [[0, 1, 2, 3]], 'shopglass'); box(m, o0, o1 - .28, p, q, 1.38, 1.41, 'alu'); card(m, 'cakes', (-D - .28, a), (-D - .28, c), .9, 2.7, 1, rnd.uniform(0, .8), 'covewarm'); lights(m, (a + c) / 2, z1 - .06, -.9, -D + .6, 3, 'cool', (c - a) * .3)
    [pendant(m, -1.5, u, 2.2, z1 - .05) for u in np.linspace(a + .4, c - .4, 2)]

# ---------------------------------------------------------------- pieces of single fronts
def dome(m, a, c, z, out, high, val, tint):
    """Domed awning over an arched opening: a barrel that closes towards the street, pleated along its hoops, straight valance (1292)."""
    y, r = (a + c) / 2, (c - a) / 2; H = np.linspace(0, math.pi / 2, 7); W = np.linspace(math.pi, 0, 15); L = [[(.03 + out * math.sin(u), y + r * math.cos(w), z + high * math.sin(w) * math.cos(u) ** .8 if u < 1.57 else z) for w in W] for u in H]
    for i, (p, q) in enumerate(zip(L, L[1:])): strip(m, q, p, 'cloth', False, [tuple(v * k for v in tint) for k in (.75, 1.35) for _ in W])
    o = .03 + out
    for g, k in ((1, 1), (-1, .7)): e = [(.03, a, z), (o, a, z), (o, c, z), (.03, c, z)][::g]; strip(m, [(p[0] - .004 * (g < 0), p[1], z - val) for p in e], e, 'cloth', False, tuple(v * k for v in tint))
    tube(m, [(.03, a, z), (o, a, z), (o, c, z), (.03, c, z)], .012, 'grey', 4)
def column(m, y, z1, o=.17):
    """Stone column with an Ionic capital, on its own base (187, 1292)."""
    t = (.93, .92, .90); box(m, o - .21, o + .21, y - .21, y + .21, BASE, .50, 'stone', .01, True, (.80, .78, .74)); lathe(m, [(.20, .50), (.205, .55), (.165, .60), (.175, .64), (.145, .68), (.138, 2.2), (.122, z1 - .42), (.14, z1 - .40), (.125, z1 - .37), (.15, z1 - .26)], (o, y, 0), 'stone', 12, t)
    for s in (-1, 1): disc_ = [(y + s * .135 + .078 * math.cos(w), z1 - .235 + .078 * math.sin(w)) for w in np.arange(10) * math.tau / 10]; prism(m, disc_, o - .15, o + .165, 'stone', .012, t); prism(m, [(y + s * .135 + (p - y - s * .135) * .42, z1 - .235 + (q + .235 - z1) * .42) for p, q in disc_], o + .165, o + .180, 'stone', .008, t)
    box(m, o - .15, o + .155, y - .14, y + .14, z1 - .215, z1 - .155, 'stone', 0, True, t); box(m, o - .19, o + .19, y - .20, y + .20, z1 - .155, z1 - .10, 'stone', .012, True, t); box(m, .0, o + .16, y - .17, y + .17, z1 - .10, z1, 'stone', 0, True, t)
BASE = -.9
def brick(m, key, a, c, z0, z1, o=.10):
    """Salmon ribbed tiles between white ledges that stand out on three sides, a stepped outline (187, 1292)."""
    box(m, .0, o, a, c, z0, z1, 'facade_st_' + key); n = max(1, round((z1 - z0) / .33)); h = (z1 - z0) / n
    for i in range(n): z = z0 + i * h; fronts.STREET[key].ops.append(('stone', (a - .01, c + .01, z, z + h), ('c9a596', 'cdac9e', 'c29f92')[(i * 7) % 3], (h, .5))); box(m, .0, o + .055, a - .045, c + .045, z + h - .060, z + h - .004, 'snow', .012, True)
    fronts.STREET[key].ops += [('stone', (y, y + .035, z0, z1), 'b48a7c') for y in np.arange(a + .03, c - .02, .08)]      # its ribs
def canopy(m, a, c, z=3.68):
    """Big smooth white canopy, bowed out in plan, three bands that step out one over the other, small lamps under it (187, 1292)."""
    ys = np.linspace(a, c, 17); u = (ys - (a + c) / 2) / ((c - a) / 2); f = .70 + .95 * (1 - u * u); P = [(-.46, .02), (-.46, .07), (-.42, .09), (-.38, .30), (-.24, .36), (-.24, .41), (-.20, .43), (-.16, .64), (-.02, .70), (-.02, .75), (.02, .77), (.06, 1.00), (.10, 1.04), (.10, 1.10)]; P = [(d, .02 + .7 * (h - .02)) for d, h in P]
    R = [[(q + d, y, z + h) for q, y in zip(f, ys)] for d, h in P]; [strip(m, p, q, 'snow') for p, q in zip(R, R[1:])]; strip(m, [(0, y, z + .02) for y in ys], R[0], 'snow'); strip(m, R[-1], [(0, y, z + .776) for y in ys], 'snow'); strip(m, *[[(q + .013, y, z + h) for q, y in zip(f + P[9][0], ys)] for h in (P[9][1] - .03, P[9][1] + .008)], 'matte', False, (.30, .28, .25))
    for i, g in ((0, 1), (-1, -1)): e = [(0, ys[i], z + .02)] + [r[i] for r in R] + [(0, ys[i], z + .776)]; m.add(e, [list(range(len(e)))[::g]], 'snow')
    for y, k in list(zip(ys, f))[2:-2:2]: m.add([(k - .75 + p, y + q, z + .012) for p, q in ((-.06, -.06), (-.06, .06), (.06, .06), (.06, -.06))], [[0, 1, 2, 3], [3, 2, 1, 0]], 'cove')
def marquee(m, a, c, piers):
    """Black iron and glass canopy on scrolled brackets (84, 1293)."""
    out, z0, z1 = 1.55, 4.36, 4.58; T = lambda *p, r=.014: tube(m, p, r, 'iron', 3)
    box(m, .04, .12, a, c, z1 - .05, z1 + .07, 'black'); box(m, out - .05, out + .03, a, c, z0 - .20, z0 + .06, 'black', .01, True); box(m, out - .08, out + .06, a - .02, c + .02, z0 + .06, z0 + .09, 'black'); [box(m, .04, out, y - .025, y + .025, z0 - .16, z0 + .03, 'black', 0, True) for y in (a + .025, c - .025)]
    m.add([(.10, a, z1), (out, a, z0 + .05), (out, c, z0 + .05), (.10, c, z1)], [[0, 1, 2, 3]], 'oldglass'); n = round((c - a) / .62); [tube(m, [(.08, a + (c - a) * i / n, z1 - .01), (out, a + (c - a) * i / n, z0 + .04)], .018, 'iron', 3) for i in range(1, n)]; tube(m, [(.82, a, z0 + .13), (.82, c, z0 + .13)], .020, 'iron', 4)
    for y in piers:
        T((.05, y, 3.05), (.05, y, z1), r=.022); T((.05, y, 3.12), (.22, y, 3.42), (.52, y, 3.78), (.95, y, 4.02), (1.48, y, 4.20), r=.020); T((.05, y, z0 + .06), (1.5, y, z0 - .02), r=.016)
        for o, z, r, g in ((.24, 3.86, .17, 1), (.60, 4.08, .12, -1), (.95, 4.19, .075, 1), (.13, 3.40, .07, -1)): T(*[(o + r * (1 - q / 17) * math.cos(g * q * .8), y, z + r * (1 - q / 17) * math.sin(g * q * .8)) for q in np.arange(0, 11.1, .75)], r=.010)
def line(m, y0, y1, z, words, o, font, tint, back):
    """One even line of heavy raised letters from y0 to y1; words: lists of (letters, size), so that initials can stand taller."""
    import bpy; at, parts = 0., []
    for word in words:
        for s, size in word:
            c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.font = bpy.data.fonts.load('/System/Library/Fonts/Supplemental/' + font, check_existing=True); c.size = size; c.resolution_u = 1; c.offset = size * .018; c.extrude = .0175; c.space_character = 1.06; ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            v = np.array([q.co for q in me.vertices]); f = [list(q.vertices) for q in me.polygons]; bpy.data.objects.remove(ob); bpy.data.curves.remove(c); v[:, 0] += at - v[:, 0].min(); at = v[:, 0].max() + .035; parts.append((v, f, size))
        at += .13
    k = (y1 - y0) / (at - .165); assert .8 < k < 1.25, k; gold = (.60, .36, .08); j = len(m.f)
    for v, f, size in parts: m.add([(o + .0175 + q[2], y0 + q[0] * k, z + q[1]) for q in v], f, 'matte', tint=[back if q[2] < 0 else tuple(a + (b - a) * min(1, max(0, q[1] / size * 2.6 - .75)) for a, b in zip(tint, gold)) for q in v])
    oneside(m, j)
def relief(m, s, y, z, size, o, font, tint, back, space=1., depth=.035):
    """Cut-out letters with a painted face, gold above and red below, and dark edges."""
    n, k = len(m.v), len(m.f); text(m, s, y, z, size, o, 'matte', font, depth, 1, space=space); oneside(m, k); gold = (.60, .36, .08)
    for i in range(n, len(m.v)): v = m.v[i]; k = min(1, max(0, (v[2] - z) / size * 2.6 - .75)); m.t[i] = back if v[0] < o + depth / 2 else tuple(a + (b - a) * k for a, b in zip(tint, gold))
SIDE = dict(leather='shop', sardines=None, souvenirs='shop', tobacco='shop', exchange='shop', cafe='cafe', snack='cafe', gelato='cafe', coffee='cafe', bar='bar', tavern='tavern', clothes='shop')      # what hangs on the side walls; the other kinds have shelves there
STOCK = dict(sardines_green=lambda *q: sardines(*q, green=True), bar=bar, coffee=coffee, tavern=tavern, books=books, optics=optics, perfume=perfume, gelato=gelato, sardines=sardines, souvenirs=souvenir_shop, tobacco=tobacco, exchange=exchange, cafe=cafe, snack=lambda *a: cafe(*a, goods='cakes'), clothes=clothes)

def case(m, s, rnd):
    """Timber show case fixed to the wall: carcass, cornice, posters behind narrow glass (12)."""
    (a, c), (z0, z1), o, t = s['y'], s['z'], s.get('out', .20), s['board']; box(m, .02, o, a, c, z0, z1 - .10, 'gloss', .012, True, t); box(m, .02, o + .05, a - .04, c + .04, z1 - .22, z1 - .15, 'gloss', .015, True, t); box(m, .02, o + .14, a - .10, c + .10, z1 - .15, z1 - .03, 'gloss', .03, True, t); box(m, .02, o + .17, a - .12, c + .12, z1 - .03, z1, 'gloss', .006, True, tuple(v * .7 for v in t)); box(m, .02, o + .04, a - .03, c + .03, z0, z0 + .10, 'gloss', .015, True, t)
    for p, q, r, u, base, band, words, slips in s['posters']:
        x, y = place(q - p, u - r); PRINTS.append((x, y, q - p, u - r, base, band, tuple((w, z - r, k, col) for w, z, k, col in words), tuple((z - r, w, col) for z, w, col in slips))); W, H = 2048 / PRINT, 1024 / PRINT; m.add([(o + .014, p, r), (o + .014, q, r), (o + .014, q, u), (o + .014, p, u)], [[0, 1, 2, 3]], 'prints', uv=[(a / W, b / H) for a, b in ((x, y), (x + q - p, y), (x + q - p, y + u - r), (x, y + u - r))])
        w = .03; [box(m, o, o + .028, *e, 'gloss', .005, True, t) for e in ((p - w, p, r - w, u + w), (q, q + w, r - w, u + w), (p, q, u, u + w), (p, q, r - w, r))]
def flat_window(m, a, c, z0, z1, f, rnd):
    """Barred ground-floor window of a side street, set on the wall: stone frame, white joinery, one pane that shows a room of the upper-window picture, iron bars."""
    w = .16; [box(m, f - .02, f + .05, *q, 'stone', 0, tint=(.86, .83, .76)) for q in ((a - w, a, z0, z1), (c, c + w, z0, z1), (a - w, c + w, z1, z1 + w))]; box(m, f - .02, f + .10, a - w - .05, c + w + .05, z0 - .12, z0, 'stone', 0, tint=(.80, .77, .70))
    i = rnd.choice((1, 4, 13)); m.add([(f + .006, a, z0), (f + .006, c, z0), (f + .006, c, z1), (f + .006, a, z1)], [[0, 1, 2, 3]], 'glass', uv=[((i % 4 + x) / 4, (i // 4 + y) / 4) for x, y in ((.03, .02), (.97, .02), (.97, .98), (.03, .98))])
    y = (a + c) / 2; [fronts.quad(m, f + .016, *q, 'white') for q in ((a, a + .06, z0, z1), (c - .06, c, z0, z1), (y - .04, y + .04, z0, z1), (a, c, z0, z0 + .06), (a, c, z1 - .06, z1), (a, c, z0 + (z1 - z0) * .66, z0 + (z1 - z0) * .66 + .04))]
    [tube(m, [(f + .045, p, z0), (f + .045, p, z1)], .009, 'iron', 3) for p in np.linspace(a + .12, c - .12, 7)]
PRINTS, _col = [], [0., 0., 0.]
def place(w, h):
    """Next free spot in the shared picture of posters, stacked in columns."""
    if _col[1] + h > 1024 / PRINT or w > _col[2] + .001: _col[:] = [_col[0] + _col[2] + (_col[2] > 0) * .01, 0., w]
    x, y = _col[:2]; _col[1] += h + .01; assert x + w <= 2048 / PRINT, 'posters: the shared picture is full'; return x, y
def half_shutter(m, a, c, z, z1, bar):
    """Roller shutter, let down part of the way, with its bottom rail."""
    n = max(1, round((z1 - z) / .085)); [m.add([(-.17, a, z + i * .085), (-.17, c, z + i * .085), (-.182, c, z + i * .085 + .072), (-.182, a, z + i * .085 + .072), (-.19, c, z + i * .085 + .085), (-.19, a, z + i * .085 + .085)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'matte', tint=[(.085,) * 3] * 4 + [(.02,) * 3] * 2) for i in range(n)]; box(m, -.20, -.14, a, c, z - .09, z, bar, .008)

def disc(m, y, z, o, text):
    """Round sign on an arm, facing along the street."""
    t = Mesh(); lathe(t, [(0, -.03), (.30, -.03), (.31, 0), (.30, .03), (0, .03)], (0, 0, 0), 'matte', 24, (.62, .60, .55)); t.v = [(q, a, b) for a, b, q in t.v]; lettering(t, text, 0, -.05, .15, .032, 'matte', 'Arial Bold.ttf', (.20, .12, .06)); m.add([(o + .3 - b, y + a, z + c) for a, b, c in t.v], t.f, 'matte', tint=t.t); tube(m, [(0, y, z + .1), (o, y, z + .1)], .015, 'iron', 5)
def shop(m, key, s, front, seed, brands):
    """brand: this shop belongs to a chain; its lettering goes to brands[name], an object of its own."""
    sg = brands.setdefault(s['brand'], Mesh()) if 'brand' in s else m; to = lambda word, other: brands.setdefault(REAL[word], Mesh()) if word in REAL else other
    rnd = random.Random(seed); fronts.q.seed(seed)
    k, (a, c), sp, f = s['kind'], s.get('y', (0, 0)), front['sp'], front.get('o', .04); t = s.get('top', sp)
    if k == 'case': return case(m, s, rnd)
    if k == 'window': return flat_window(m, a, c, *s['z'], f, rnd)
    if k == 'column': return column(m, a, s['z'])
    if k == 'brick': return brick(m, key, a, c, *s['z'])
    if k == 'pilaster':                         # pale moulded pilaster (1293): foot, shaft with a raised frame, head
        w = (.90, .88, .83); [box(m, f - .01, f + d, a - e, c + e, *q, 'stone', .008, True, w) for d, e, q in ((.09, .02, (G, .62)), (.045, 0, (.62, s['z'] - .22)), (.08, .015, (s['z'] - .22, s['z'] - .12)), (.13, .045, (s['z'] - .12, s['z'])))]
        for q in ((a + .03, a + .09, .74, s['z'] - .32), (c - .09, c - .03, .74, s['z'] - .32), (a + .09, c - .09, .74, .80), (a + .09, c - .09, s['z'] - .38, s['z'] - .32)): box(m, f + .045, f + .07, *q, 'stone', 0, tint=w)
        return
    if k == 'canopy': return canopy(m, a, c)
    if k == 'marquee': return marquee(m, a, c, s['piers'])
    if k == 'surround': w = s.get('w', .28); [fronts.stone(m, key, *q, f + .035, s['rgb'], .012) for q in ((a - w, a, G, t), (c, c + w, G, t), (a - w, c + w, t, t + w))]; return
    if k == 'fairground': return fairground(m, a, c, *s['z'], f + .055, rnd)
    if k == 'blade': (z, w), d = s['z'], s['out']; box(m, f, f + d, a, c, z, w, 'matte', .008, tint=s['board']); [m.add([(f + d * g, y + e, h) for g, h in ((.5, z + .16), (.78, (z + w) / 2), (.5, w - .16), (.22, (z + w) / 2))], [[0, 1, 2, 3][::q]], 'matte', tint=(.55, .20, .08)) for y, e, q in ((a, -.004, 1), (c, .004, -1))]; return
    if k == 'disc': return disc(m, a, s['z'], s['out'], s['text'])
    if k in ('letters', 'panel', 'band'):
        if k != 'letters': d = f + (.12 if k == 'band' else .04); box(m, f, d, a, c, *s['z'], 'matte', .008, tint=s['board']); f = d
        if 'line' in s: line(sg, *s['line'][:4], f, *s['line'][4:])
        for word, y, z, size, tint, font, edge, *sp_ in s.get('sign', []): relief(to(word, m), word, y, z, size, f, font, tint, edge, *sp_) if edge else lettering(to(word, sg), word, y, z, size, f, 'matte', font, tint, .02 if size > RAISED else 0)
        return
    if s['kind'] == 'shutter': return shutter(m, a, c, t)
    if s['kind'] == 'door': return house_door(m, a, c, t, s.get('frame', 'wood'))
    z0 = s.get('sill', G); z1 = s.get('glass', t - s.get('arch', 0)); posts = s.get('posts', ()); door = s.get('door'); o = s.get('proud', .03); D = s.get('depth', 4.6)
    if s.get('arch'):                           # fan light over the transom: a lettered pane
        hi = arc(a + .05, c - .05, z1, s['arch'] - .05, 24); m.add([(-.235, *p) for p in [(a + .05, z1), (c - .05, z1)] + hi[1:-1][::-1]], [list(range(len(hi)))], 'matte', tint=s['board']); lo, up = [(-.21, *p) for p in hi], [(-.21, *p) for p in arc(a, c, z1, s['arch'], 24)]; strip(m, lo, up, s['frame']); strip(m, [(-.24, *p[1:]) for p in lo], lo, s['frame']); o = -.232
    elif z1 < t and 'board' in s:
        box(m, -.14, o, a, c, z1, t, 'matte', .008, tint=s['board']); [box(m, .0, o + .006, a, c, z, z + .018, s['frame'], .003) for z in (z1, t - .018)]
    for text, y, z, size, tint, font, edge, *so in s.get('sign', []):
        w = so[0] if so else o
        if edge: lettering(to(text, sg), text, y, z, size, w, 'matte', font, edge, .020, size * .035)
        lettering(to(text, sg), text, y, z, size, w + (.022 if edge else 0), 'matte', font, tint, .022 if size > RAISED else 0)
    if s.get('open'): box(m, -.36, .012, a, c, G, G + .035, 'stone', .008, tint=(.60, .57, .53)); [box(m, -.28, -.18, *q, s['frame'], .006) for q in ((a, a + .05, G, z1), (c - .05, c, G, z1), (a, c, z1 - .05, z1))]      # stands wide open, no glass
    else: glazing(m, a, c, z0 + .02, z1, -.24, s['frame'], posts=posts, rail=s.get('rail'), door=door, w=s.get('bar', .05), kick=s.get('kick', 0), swing=s.get('swing', 0), side=s.get('side', 1))
    sa, sc = s.get('spread', (.22, .22)); j = len(m.f); room(m, a - sa, c + sc, z1 + .02, -.31, D, *s['room'], mat='room', light=s.get('light', 'cove') if s.get('lit') else None, strip=.2); i, n = ROOMS.index(s['room']), len(m.f)
    for f_, k_, q in zip(range(n - 5, n), (0, 0, 0, 1, 2), (((0, 0), (1, 0), (1, 1), (0, 1)),) * 3 + (((0, 0), (1, 0), (1, 1), (0, 1)), ((0, 1), (1, 1), (1, 0), (0, 0)))): assert m.m[f_] == 'room'; m.uv[f_] = [((k_ + .03 + .94 * u) / 4, (i + .03 + .94 * v) / 8) for u, v in q]; m.t[-20:] = [(1, 1, 1)] * 20      # back, sides, floor, ceiling
    m.m[j:n - 5] = ['black' if q == 'grey' else q for q in m.m[j:n - 5]]      # the board that hides the light strip: pale, it stood out over every dark shop
    LIT[0] = s.get('lit', False); LAMP[0] = s.get('lamp', '_lit' if LIT[0] else ''); m.m[n - 5:n] = ['room' + LAMP[0]] * 5
    if SIDE.get(k): [wallpic(m, SIDE[k], *[(-.33, y), (-D - .30, y)][::g], z1, rnd.random()) for g, y in ((-1, a - sa + .012), (1, c + sc - .012))]
    STOCK[s['kind']](m, a, c, z0, z1, D, rnd) if s['kind'] in STOCK else stock(m, s['kind'], a, c, posts, door, z1, rnd, D, (sa, sc))
    k = {'': rnd.uniform(.85, 1.15), '_mid': 1.35, '_lit': 1.6}[LAMP[0]]      # goods stand in the light of their own shop: no two windows are equally bright
    for i in {i for f_, q in zip(m.f[n:], m.m[n:]) if q in ('matte', 'gloss') for i in f_}: m.t[i] = tuple(v * min(k, max(1, .80 / max(*m.t[i], .01))) for v in m.t[i])
    if s.get('bulbs'): bulbs(m, a + .09, c - .09, z0 + .1, z1 - .09, -.33)
    if 'half' in s: half_shutter(m, a, c, s['half'], z1, 'wood')
    if 'poster' in s: poster(m, *s['poster'])
    if 'dome' in s: dome(m, a, c, *s['dome'], s.get('dome_tint', (.022, .022, .024)))
    if 'awning' in s: z, out, drop, tint, val = s['awning']; awning(m, a - .05, c + .05, z, out, drop, tint, val, s.get('scallop', False))
    for y in s.get('spots', []): z = t + .10; tube(m, [(f, y, z + .03), (f + .20, y, z + .05), (f + .26, y, z + .02)], .010, 'grey', 4); lathe(m, [(.11, 0), (.085, .035), (.03, .06), (.0, .065)], (f + .26, y, z - .04), 'grey', 8)      # flat dishes under the sign, over the glass (15)
    for text, y, z, size in s.get('decal', []): lettering(m, text, y, z, size, -.236, 'white', 'Arial.ttf')
