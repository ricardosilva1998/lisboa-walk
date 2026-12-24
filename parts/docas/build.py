# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Doca de Santo Amaro: warehouse row, terraces, quay walls, pontoons, boats, canopy. Measures: measure.py, mapdata.py (map.json), NOTES.md.
blender -b --factory-startup -P parts/docas/build.py -- --far      far version: far.blend, far.glb (plain colours, at most 30,000 triangles with all boats)
blender -b --factory-startup -P parts/docas/build.py               near version: part.blend, part.glb (near.py; then pack.py). It imports this file for all measures."""""
import json, math, pathlib, random, sys
import bpy, numpy as np
from mathutils import Matrix
from mathutils.geometry import tessellate_polygon
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'buildings'))
from mesh import Mesh, box, strip, tube, lathe, build
MAP = json.loads((HERE/'map.json').read_text()); rnd = random.Random(25)
# ---------- measures: row frame as in the kit, o = out of the front towards the water, y = along the row to the east, z = project height
TURN = math.radians(5.7248); O = np.array((-3778.63, -436.114)); U = np.array((math.cos(TURN), math.sin(TURN))); V = np.array((-U[1], U[0]))
WATER, GROUND, FOOT = -10., -6.4, -7.3                           # river of parts/river/, pavement in front, depth of the walls
BAYS = [1.4, 10.7, 20.4, 30.4, 43.5, 53.1, 63.5, 74.1, 84.5, 95.1, 105.7, 116.1, 136.8, 148.2, 158.4, 169.0, 179.5, 190.0, 200.5, 211.2, 221.4]
ZR, ZE, BACK = 2.45, -.3, 14.7                                   # ridge, valley, depth of the row
BAND, LOW = (-2.55, -.6), (-6.35, -3.55)                         # window band of the upper floor, openings of the ground floor
GLASS = [227.6, 238.1, 248.6]; GR, GE = 2.7, .1                  # the two glass gables at the east end; their back side runs in: 13.3, 10.1, 6.9 m deep
DECK = (20.5, 249.0, 9., 14.7, -6.6)                             # terrace over the slope: from, to, inner and outer edge, level
STAND, SIGHT, PILE = (-3680.9, -492.05), (.769, .639), (-3673.6, -491.1)     # photo 37 was taken from here in this direction, past this pile: its view stays free
LAMPS = [32.8, 46.5, 62., 78., 95., 111.5, 128.5, 144.5, 160., 176.2, 192.6, 209.2, 225.8, 240.3]
SHADES = [(20.5, 31), (36, 75), (122, 159), (170, 179.5), (190, 227), (230.5, 247)]       # where the laser of 2024 sees umbrellas on the deck
FRONTS = [(17, 30), (31, 43), (54, 74), (117, 136), (138, 158), (170, 179), (194, 220), (229, 237)]              # and roofs of canvas along the house fronts

# colours, linear
C = dict(brick=(.235, .085, .05), brick2=(.30, .105, .058), paint=(.46, .165, .075), pink=(.43, .165, .125), tile=(.40, .125, .058), tile2=(.27, .10, .06), slate=(.17, .155, .14), rust=(.20, .085, .06), steel=(.085, .10, .105), pale=(.36, .37, .36), white=(.66, .65, .61),
    glass=(.028, .042, .048), pane=(.10, .16, .17), canvas=(.60, .565, .49), grey=(.19, .20, .21), red=(.42, .05, .03), wood=(.235, .19, .145), float_=(.33, .31, .27), stone=(.40, .365, .30), kerb=(.47, .44, .38), paving=(.33, .275, .24), black=(.018, .018, .018), yellow=(.70, .42, .02),
    globe=(.75, .70, .55), hull=(.72, .72, .69), navy=(.018, .03, .075), blue=(.02, .06, .22), green=(.02, .13, .09), alu=(.42, .43, .44), cream=(.62, .55, .40), charcoal=(.085, .095, .105), sky=(.27, .39, .48), wine=(.27, .03, .025), sheet=(.62, .61, .57), sign=(.03, .16, .36), plant=(.05, .085, .03))
TWO = {'canvas', 'grey', 'red', 'sheet', 'pale', 'alu', 'sign', 'steel', 'blue'}      # thin sheets, seen from both sides

# ---------- helpers ----------
def poly(m, pts, mat, back=False):
    """Flat polygon, seen from the side where the points run counter-clockwise."""
    n = len(pts); f = [list(range(n))]
    if n > 4: P = np.array(pts, float); a = np.abs(sum(np.cross(P[i], P[(i + 1) % n]) for i in range(n))); k = int(a.argmax()); f = [list(t) for t in tessellate_polygon([[tuple(np.delete(p, k)) + (0,) for p in P]])]; nn = sum(np.cross(P[i] - P[0], P[(i + 1) % n] - P[0]) for i in range(n)); f = [t if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) @ nn > 0 else t[::-1] for t in f]
    m.add(pts, [t[::-1] for t in f] if back else f, mat)
def front(m, o, y0, y1, z0, z1, mat): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[0, 1, 2, 3]], mat)
def rear(m, o, y0, y1, z0, z1, mat): m.add([(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], [[3, 2, 1, 0]], mat)
def bars(m, o, y0, y1, z0, z1, n, mat='steel', w=.12, mid=True):
    """Posts and one rail in front of a glass front."""
    for y in np.linspace(y0, y1, n + 1): front(m, o, y - w/2, y + w/2, z0, z1, mat)
    if mid: z = (z0 + z1)/2; front(m, o, y0, y1, z - .05, z + .05, mat)
def rod(m, a, b, w, mat, n=3): tube(m, [a, b], w/2, mat, n, up=(1, .2, .1) if abs(b[2] - a[2]) > .8*np.linalg.norm(np.subtract(b, a)) else None)
def rail(m, pts, z, h=1.05, every=2.6, mat='pale'):
    """Railing along points in plan: posts and three rails as thin sheets."""
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); ln = np.hypot(*(q - p)); d = (q - p)/ln
        for zz, w in ((h, .07), (h*.62, .04), (h*.3, .04)): m.add([(*p, z + zz - w), (*q, z + zz - w), (*q, z + zz), (*p, z + zz)], [[0, 1, 2, 3]], mat)
        for s in np.arange(0, ln + .01, ln/max(1, round(ln/every))): a = p + d*(s - .035); b = p + d*(s + .035); m.add([(*a, z), (*b, z), (*b, z + h), (*a, z + h)], [[0, 1, 2, 3]], mat)
def shade(m, o, y, z, r, mat, foot):
    """Big umbrella: four-sided, the canvas hangs in a soft curve."""
    a, h = [(o + s*r, y + t*r, z) for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))], r*.36; b = [(o + s*r*.45, y + t*r*.45, z + h*.38) for s, t in ((1, -1), (1, 1), (-1, 1), (-1, -1))]; m.add(a + b + [(o, y, z + h)], [[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i] for i in range(4)] + [[4 + i, 4 + (i + 1) % 4, 8] for i in range(4)], mat); rod(m, (o, y, foot), (o, y, z + h*.9), .1, 'pale')
def lamp(m, o, y, z): rod(m, (o, y, z), (o, y, z + 3.35), .13, 'black'); lathe(m, [(.02, -.3), (.27, -.12), (.27, .12), (.02, .3)], (o, y, z + 3.6), 'globe', 6)
def world(m):
    """Row frame to project metres."""
    for i, (o, y, z) in enumerate(m.v): p = O + U*y - V*o; m.v[i] = (p[0], p[1], z)
    return m
def row(p): d = np.asarray(p, float) - O; return float(-(d @ V)), float(d @ U)

# ---------- the row ----------
def roof(m, y0, ym, y1, z0, z1, zr, o0, o1, mat, edge='steel', back=None):
    """Two slopes from the front edge o0 to the back o1, with the dark edge boards. back: other depth on the two sides (slanting back wall)."""
    a, c = back or (o1, o1); b = (a + c)/2
    m.add([(o0, y0, z0), (o0, ym, zr), (b, ym, zr), (a, y0, z0)], [[0, 1, 2, 3]], mat); m.add([(o0, ym, zr), (o0, y1, z1), (c, y1, z1), (b, ym, zr)], [[0, 1, 2, 3]], mat)
    for o, g in ((o0, 1), (None, -1)):
        for (y, z, e), (yy, zz, ee) in (((y0, z0, a), (ym, zr, b)), ((ym, zr, b), (y1, z1, c))): p, q = (e, ee) if o is None else (o, o); v = [(p, y, z - .28), (q, yy, zz - .28), (q, yy, zz + .03), (p, y, z + .03)]; m.add(v, [[0, 1, 2, 3][::g]], edge)
def house(m, i, y0, y1, wall, tile, low, glass='glass', trim='steel', gable=None, eye=False, awn=None, zr=ZR, z0=ZE, z1=ZE, back='brick', pinkish=0., louvre=False):
    """One bay: brick gable, window band above, openings below."""
    ym = (y0 + y1)/2; w = y1 - y0; poly(m, [(0, y0, FOOT), (0, y1, FOOT), (0, y1, z1), (0, ym, zr), (0, y0, z0)], wall); B = -BACK
    roof(m, y0, ym, y1, z0, z1, zr, .35, B - .3, tile, trim if trim == 'white' else 'steel')
    front(m, .07, y0 + .35, y1 - .35, *BAND, glass); bars(m, .12, y0 + .35, y1 - .35, *BAND, max(3, round(w/1.5)), trim)
    front(m, .07, y0 + .5 + low*w, y1 - .5 - (.12 - low)*w, *LOW, 'glass'); bars(m, .12, y0 + .5 + low*w, y1 - .5 - (.12 - low)*w, *LOW, max(2, round(w/2.4)), trim, .16)
    front(m, .12, y0 - .12, y0 + .12, FOOT, z0, trim)
    if gable: h = (zr - z0)/(w/2); g = 3.9; poly(m, [(.08, ym - g, z0 + .1), (.08, ym + g, z0 + .1), (.08, ym + g, zr - g*h - .35), (.08, ym, zr - .35), (.08, ym - g, zr - g*h - .35)], gable)
    if eye: m.add([(.08, ym + .42*math.cos(a), .75 + .5*math.sin(a)) for a in np.arange(8)*math.tau/8], [list(range(8))], 'glass')
    if awn: a = [(.1, y0 + .6, BAND[1] + .1), (1.25, y0 + .6, BAND[1] - .55), (1.25, y1 - .6, BAND[1] - .55), (.1, y1 - .6, BAND[1] + .1)]; m.add(a, [[0, 1, 2, 3]], awn)
    # back: brick, its lower part or all of it painted pink, windows under the eaves
    poly(m, [(B, y0, FOOT), (B, y1, FOOT), (B, y1, z1), (B, ym, zr), (B, y0, z0)], back, True)
    if pinkish: rear(m, B - .05, y0, y1, FOOT, FOOT + pinkish, 'pink')
    if louvre: h = (zr - z0)/(w/2); g = w*.3; poly(m, [(B - .08, ym - g, z0 - .5), (B - .08, ym + g, z0 - .5), (B - .08, ym + g, zr - g*h - .3), (B - .08, ym, zr - .3), (B - .08, ym - g, zr - g*h - .3)], 'steel', True)
    rear(m, B - .08, ym - w*.3, ym + w*.3, -2.4, -.95, 'glass')
def butterfly(m, y0, y1):
    """The bay with the upturned roof (photos 5, 30): glass from floor to roof, a heavy brown edge."""
    ym = 36.6; lo, hi = 1.6, 2.75; B = -BACK; thick = lambda z: .45 if z == hi else 1.4;          # the edge is much deeper in the middle (photo 5)
    poly(m, [(0, y0, FOOT), (0, y1, FOOT), (0, y1, hi - .2), (0, ym, lo - 1.2), (0, y0, hi - .2)], 'glass'); poly(m, [(B, y0, FOOT), (B, y1, FOOT), (B, y1, hi - .2), (B, ym, lo - 1.2), (B, y0, hi - .2)], 'brick', True); rear(m, B - .08, y0 + .4, y1 - .4, -2.4, -.3, 'glass')
    for y, g in ((y0, 1), (y1, -1)): m.add([(0, y, -1), (B, y, -1), (B, y, hi - .2), (0, y, hi - .2)], [[0, 1, 2, 3][::g]], 'brick')
    e = [(y0 - .5, hi), (ym, lo), (y1 + .5, hi)]
    for (a, za), (b, zb) in zip(e, e[1:]):
        m.add([(1.5, a, za), (1.5, b, zb), (B - 1, b, zb), (B - 1, a, za)], [[0, 1, 2, 3]], 'rust'); m.add([(1.5, a, za - thick(za)), (1.5, b, zb - thick(zb)), (B - 1, b, zb - thick(zb)), (B - 1, a, za - thick(za))], [[3, 2, 1, 0]], 'rust')
        for o, g in ((1.5, 1), (B - 1, -1)): m.add([(o, a, za - thick(za)), (o, b, zb - thick(zb)), (o, b, zb), (o, a, za)], [[0, 1, 2, 3][::g]], 'rust')
    for y, z, g in ((e[0][0], hi, -1), (e[2][0], hi, 1)): m.add([(1.5, y, z - .45), (B - 1, y, z - .45), (B - 1, y, z), (1.5, y, z)], [[0, 1, 2, 3][::g]], 'rust')
    for z in (-3.2, -.9): front(m, .08, y0, y1, z - .1, z + .1, 'steel')
    bars(m, .1, y0, y1, FOOT, .3, 7, mid=False)
def white_house(m, y0, y1):
    """Three white gables on one front, small, large, small (photos 28, 37)."""
    a, b = y0 + 5.2, y1 - 5.2; house(m, 0, y0, a, 'white', 'tile', .06, 'pane', 'white', zr=1.05, pinkish=2.4); house(m, 0, a, b, 'white', 'tile', .06, 'pane', 'white', pinkish=2.4); house(m, 0, b, y1, 'white', 'tile', .06, 'pane', 'white', zr=1.05, pinkish=2.4)
    m.add([(.15, y0, -3.35), (1.5, y0, -4.05), (1.5, y1, -4.05), (.15, y1, -3.35)], [[0, 1, 2, 3]], 'canvas')
def east_end(m):
    """Round stair tower, low link, two glass gables with their trusses (photos 11, 18, 21)."""
    lathe(m, [(2., FOOT), (2., 1.45)], (-1., 221.8, 0), 'glass', 10); lathe(m, [(2.3, 1.4), (.02, 2.85)], (-1., 221.8, 0), 'pale', 10)
    for z in (-4.6, -2.9, -1.2, .4, 1.3): lathe(m, [(2.06, -.07), (2.06, .07)], (-1., 221.8, z), 'steel', 10)
    box(m, -9, -.9, 223.4, GLASS[0], FOOT, -1.6, 'grey', 0, True); front(m, -.82, 224.4, 227.2, -6.3, -4, 'glass')
    dep = [13.3, 10.1, 6.9]
    for k in (0, 1):
        y0, y1 = GLASS[k:k + 2]; ym = (y0 + y1)/2; a, c = -dep[k], -dep[k + 1]; b = (a + c)/2
        poly(m, [(-.6, y0, FOOT), (-.6, y1, FOOT), (-.6, y1, GE), (-.6, ym, GR), (-.6, y0, GE)], 'pane'); poly(m, [(a, y0, FOOT), (c, y1, FOOT), (c, y1, GE), (b, ym, GR), (a, y0, GE)], 'brick', True)
        roof(m, y0, ym, y1, GE, GE, GR, -2.4, 0, 'tile', back=(a - .3, c - .3)); roof(m, y0, ym, y1, GE - .06, GE - .06, GR - .06, 1.3, -2.5, 'pale', 'pale')
        for z, w in ((-3.35, .3), (-1.3, .14)): front(m, -.5, y0, y1, z - w/2, z + w/2, 'steel')
        for t in np.linspace(0, 1, 5)[k:]: y = y0 + (y1 - y0)*t; h = GE + (GR - GE)*(1 - abs(2*t - 1)); rod(m, (.0, y, FOOT), (1.0, y, GE), .2, 'pale', 4); rod(m, (1.15, y, GE - .1), (1.15, y, h - .1), .12, 'steel') if h > GE + .3 else None
        q = [(1.15, y0, GE), (1.15, ym, GE), (1.15, y1, GE)]; rod(m, q[0], q[2], .16, 'steel')
        for s in (-1, 1): rod(m, (1.15, ym, GE), (1.15, ym + s*2.6, GE + 1.25), .12, 'steel'); rod(m, (1.15, ym + s*2.6, GE), (1.15, ym, GR - .1), .1, 'steel')
        front(m, 1.02, y0 + .3, y1 - .3, -1.55, -.75, 'wood') if k == 0 else None
    box(m, -.6, 1.6, GLASS[0] - 3, GLASS[2] + 5, -3.4, -3.2, 'pale', 0, True); rail(m, [(1.5, GLASS[0] - 3), (1.5, GLASS[2] + 5)], -3.2, mat='steel')
    y = GLASS[2]; m.add([(-.6, y, FOOT), (-6.9, y, FOOT), (-6.9, y, GE), (-.6, y, GE)], [[0, 1, 2, 3]], 'brick2'); m.add([(-5.5, y + .1, -.6), (-5.5, y + 6.5, -5.6), (-5.5, y + 6.5, FOOT), (-5.5, y + .1, FOOT)], [[0, 1, 2, 3]], 'brick2'); box(m, -5.4, -.7, y, y + 5, FOOT, -3.4, 'grey', 0, True)
def warehouses():
    m = Mesh(); b = BAYS
    S = [dict(wall='brick', pinkish=4.2, awn='grey'), dict(wall='brick', pinkish=3.2, louvre=True), dict(wall='brick2', pinkish=3.2, louvre=True, awn='canvas'), None, dict(wall='brick'), dict(wall='brick', awn='steel', back='pink', louvre=True), dict(wall='brick2', trim='pale', glass='pane', back='pink'),
        dict(wall='brick2', back='pink', louvre=True), dict(wall='brick', eye=True, back='pink'), dict(wall='brick', eye=True, back='pink', tile='tile2'), dict(wall='brick2', trim='pale', awn='canvas', pinkish=5), None, dict(wall='brick', gable='pane', trim='steel', pinkish=3), dict(wall='brick2', pinkish=3),
        dict(wall='paint', trim='white', glass='pane', pinkish=3), dict(wall='brick2', trim='white', glass='pane', pinkish=3), dict(wall='paint', trim='pale', eye=True, awn='canvas'), dict(wall='paint', gable=None, awn='grey', louvre=True), dict(wall='paint', tile='slate', gable='grey', glass='pane'), dict(wall='paint', eye=True, awn='canvas')]
    for i, s in enumerate(S):
        if i == 3: butterfly(m, b[3], b[4])
        elif i == 11: white_house(m, b[11], b[12])
        else: s = {'tile': 'tile' if i % 3 else 'tile2', **s}; house(m, i, b[i], b[i + 1], low=(0, .06, .12)[i % 3], **s)
    m.add([(0, b[0], FOOT), (-BACK, b[0], FOOT), (-BACK, b[0], ZE), (0, b[0], ZE)], [[3, 2, 1, 0]], 'brick2'); y = b[-1]; m.add([(0, y, FOOT), (-BACK, y, FOOT), (-BACK, y, ZE), (0, y, ZE)], [[0, 1, 2, 3]], 'paint')
    east_end(m); return world(m)

# ---------- terraces ----------
def terraces():
    m = Mesh(); y0, y1, a, b, z = DECK; box(m, a - .3, b, y0, y1, z - .5, z, 'steel', 0, True); m.add([(a - .3, y0, z + .03), (b - .1, y0, z + .03), (b - .1, y1, z + .03), (a - .3, y1, z + .03)], [[0, 1, 2, 3]], 'wood')
    for y in range(-6, 262, 67): m.add([(-.6, y, -6.37), (8.7, y, -6.60), (8.7, y + 67, -6.60), (-.6, y + 67, -6.37)], [[0, 1, 2, 3]], 'paving')          # the promenade: the simple city's ground ends at place.json
    m.add([(8.7, y1, -6.6), (9.7, y1, -6.6), (9.7, 262, -6.6), (8.7, 262, -6.6)], [[0, 1, 2, 3]], 'paving')
    rail(m, [(a, y0 + .1), (b - .1, y0 + .1), (b - .1, y1 - .1), (a, y1 - .1)], z)
    for y in np.arange(y0 + 2.5, y1, 5.25): rod(m, (b - .9, y, z - .4), (b - 3.4, y, z - 2.7), .34, 'pale', 4)
    for k, (p, q) in enumerate(SHADES):
        n = max(1, round((q - p)/5.3)); w = (q - p)/n
        for i in range(n): shade(m, 11.9, p + w*(i + .5), -4.15 + .12*((i*7) % 3), min(w*.5, 2.65) - .05, ('canvas', 'canvas', 'canvas', 'canvas', 'grey', 'canvas')[k] if i % 4 else 'canvas', z)
        for i in range(n): c = p + w*(i + .5); box(m, a + .1, a + .6, c - w*.36, c + w*.36, z, z + 1.25, 'plant', 0, True) if (i + k) % 3 else None        # hedges in tubs along the walk
    for k, (p, q) in enumerate(FRONTS):
        n = max(1, round((q - p)/4.6)); w = (q - p)/n
        for i in range(n): shade(m, 3., p + w*(i + .5), -4.3, w*.48, ('canvas', 'grey', 'canvas', 'canvas')[(i + k) % 4], GROUND)
    for y in LAMPS: lamp(m, 8.75, y, -6.65)
    return world(m)

# ---------- quay walls ----------
def offset(p, d):
    """Polyline moved to its right by d[i] at every corner (land lies there)."""
    t = np.diff(p, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[t[:, 1], -t[:, 0]]; a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]]); h = a + b; return p + h*(d/np.maximum((h*a).sum(1), .7))[:, None]
def quay_line():
    """Foot line of the walls round the basin and both moles, how far inland each slope passes half height, height of its top. From the laser (map.json, edge)."""
    q = np.array(MAP['quay']); e = np.array(MAP['edge']); i0 = next(i for i, p in enumerate(q) if abs(p[0] + 3535.9) < .3 and abs(p[1] + 593.4) < .3); i1 = next(i for i, p in enumerate(q) if abs(p[0] + 3789.5) < .3); p = q[i0:i1 + 1]; e = e[i0:i1]
    e[e[:, 2] < -7.15, 2] = -7.; w = e[:, 0]; mid = np.r_[e[0, 1], (e[:-1, 1]*w[:-1] + e[1:, 1]*w[1:])/(w[:-1] + w[1:]), e[-1, 1]]; top = np.r_[e[0, 2], (e[:-1, 2]*w[:-1] + e[1:, 2]*w[1:])/(w[:-1] + w[1:]), e[-1, 2]] + .06
    return p, mid, top
def quays():
    """Sloping rubble walls, 3 m of paving behind them."""
    p, mid, top = quay_line(); m = Mesh(); at = lambda d, z: [(*a, float(b)) for a, b in zip(offset(p, mid + d), np.broadcast_to(z, len(p)))]
    foot, edge, cope, land = at(-2.2, WATER - 2), at(1.35, top), at(1.85, top), at(4.4, top); strip(m, foot, edge, 'stone'); strip(m, edge, cope, 'kerb'); strip(m, cope, land, 'paving')
    m2, n = offset(p, mid + 1.6), 0                                # bollards on the edge, ladders down the wall, the railing east of the deck
    for a, b, c, z, w in zip(m2, m2[1:], offset(p, mid + .2), top, top[1:]):
        ln = np.hypot(*(b - a)); d = (b - a)/ln
        for s in np.arange(6, ln - 3, 17.):
            q = a + d*s; o, y = row(q); h = z + (w - z)*s/ln
            if 9 < o < 14.8 and 16 < y < 252: continue
            lathe(m, [(.22, h), (.19, h + .42), (.24, h + .6), (.02, h + .64)], (*q, 0), 'yellow', 5); n += 1
            if n % 4 == 0: e = q + d*2; g = np.array((d[1], -d[0])); [m.add([(*(e + d*k - g*2.2), WATER), (*(e + d*(k + .07) - g*2.2), WATER), (*(e + d*(k + .07)), h + .7), (*(e + d*k), h + .7)], [[0, 1, 2, 3]], 'pale') for k in (0, .45)]
    i = [k for k in range(len(p)) if row(m2[k])[1] > 250.5 and row(m2[k])[0] < 26]
    if len(i) > 1: rail(m, [m2[k] for k in i], float(top[i[0]]))
    return m, p, offset(p, mid + 1.35), top

# ---------- pontoons ----------
TOP = WATER + .55
def beam(m, p, q, w, fl=3.8, mat='wood'):
    """Floating walkway from p to q: deck with pale edges on concrete floats."""
    p, q = np.array(p, float), np.array(q, float); ln = np.hypot(*(q - p)); d = (q - p)/ln; n = np.array((-d[1], d[0]))
    def block(s0, s1, h, z0, z1, mat, under=False): c = [p + d*s + n*g*h for s, g in ((s0, -1), (s1, -1), (s1, 1), (s0, 1))]; m.add([(*a, z0) for a in c] + [(*a, z1) for a in c], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]][:4 if under else 5], mat)
    block(0, ln, w/2, TOP - .22, TOP, mat)
    k = max(1, round(ln/fl))
    for i in range(k): s = (i + .5)*ln/k; block(s - .8, s + .8, w/2 - .1, WATER - .3, TOP - .2, 'float_', True)
def pile(m, p, top=-5.7): lathe(m, [(.33, WATER - 1.5), (.33, top)], (*p, 0), 'black', 6); lathe(m, [(.36, top), (.36, top + .65), (.02, top + .85)], (*p, 0), 'yellow', 6)
def bridge(m, a, b, za, zb, w=1.5):
    """Gangway: floor and two side panels."""
    a, b = np.array(a, float), np.array(b, float); d = (b - a)/np.hypot(*(b - a)); n = np.array((-d[1], d[0]))*w/2; P = lambda c, g, z: (*(c + n*g), z)
    m.add([P(a, -1, za), P(b, -1, zb), P(b, 1, zb), P(a, 1, za)], [[0, 1, 2, 3]], 'pale')
    for g in (-1, 1): m.add([P(a, g, za), P(b, g, zb), P(b, g, zb + 1.), P(a, g, za + 1.)], [[0, 1, 2, 3]], 'sign'); m.add([P(a, g, za + 1.02), P(b, g, zb + 1.02), P(b, g, zb + 1.15), P(a, g, za + 1.15)], [[0, 1, 2, 3]], 'pale')
def pontoons():
    P = {k: np.array(v) for k, v in MAP['pontoons'].items()}; m = Mesh(); ring = P['155480894']; lines = [(a, b, 2.4) for a, b in zip(ring, ring[1:]) if np.hypot(*(b - a)) > 1]; lines += [(P['155480896'][0], P['155480896'][-1], 2.4), (P['155480898'][0], P['155480898'][-1], 2.4), (P['155480903'][0], P['155480903'][-1], 2.4), (P['155480907'][2], P['155480907'][3], 2.6)]
    for a, b, w in lines: beam(m, a, b, w)
    for p, _ in piles(lines): pile(m, p)
    for g in bridges(): bridge(m, *g)
    return m, lines
def piles(lines):
    """Place of every pile and the direction of its pontoon."""
    out = []
    for a, b, w in lines:
        n = max(1, round(np.hypot(*(b - a))/26)); d = (b - a)/np.hypot(*(b - a))
        for i in range(n):
            p = a + (b - a)*(i + .5)/n + np.array((-d[1], d[0]))*(w/2 + .4)
            if np.hypot(*(p - O - U*15.8 + V*40.3)) > 6: out.append((np.array(PILE) if np.hypot(*(p - STAND)) < 4 else p, d))          # photo 5 was taken there: no pile before the lens
    return out
def bridges():
    """Gangways: from the quay, to the pontoon, both heights."""
    P = {k: np.array(v) for k, v in MAP['pontoons'].items()}; return [(P['155480901'][1], P['155480901'][0], -6.6, TOP + .1), (P['155480900'][0], P['155480900'][1], -7., TOP + .1), (P['155480907'][0], P['155480907'][2], -6.7, TOP + .1), (np.array((-3524.6, -508.4)), np.array((-3536.5, -504.2)), -6.7, TOP + .1)]

# ---------- boats: bow to +y, middle at 0, 0, water at z 0 ----------
def hull(m, l, b, h, mat, deck='hull', n=5):
    """Hull from sections: narrower to the stern, pointed at the bow, the sheer rises forward."""
    S = [(-.5, .74, .92), (-.2, .98, .9), (.12, .96, .95), (.36, .58, 1.08), (.5, .03, 1.22)]; v = []
    for s, w, r in S: v += [(-b/2*w, l*s, h*r), (-b/2*w*.72, l*(s - .05*(s > .3)), -.3), (b/2*w*.72, l*(s - .05*(s > .3)), -.3), (b/2*w, l*s, h*r)]
    k = len(S); m.add(v, [f for i in range(k - 1) for f in ([4*i, 4*i + 1, 4*i + 5, 4*i + 4][::-1], [4*i + 2, 4*i + 3, 4*i + 7, 4*i + 6][::-1])] + [[0, 3, 2, 1][::-1]], mat); m.add([v[4*i + j] for i in range(k) for j in (0, 3)], [[2*i, 2*i + 1, 2*i + 3, 2*i + 2] for i in range(k - 1)], deck)
def hood(m, y0, y1, w0, w1, z0, z1, mat, a=.0, b=.0, t=.75):
    """Cabin or cover: a block whose front and back lean in by b and a."""
    v = [(-w0, y0, z0), (w0, y0, z0), (w1, y1, z0), (-w1, y1, z0), (-w0*t, y0 + a, z1), (w0*t, y0 + a, z1), (w1*t, y1 - b, z1), (-w1*t, y1 - b, z1)]; m.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], mat)
def sail(l, b, mat='hull', cover='blue', mast=1.28):
    m = Mesh(); h = .1*l + .05; hull(m, l, b, h, mat); hood(m, -.12*l, .24*l, b*.33, b*.2, h*.9, h + .42, 'hull', .1, .7); hood(m, -.08*l, .1*l, b*.335, b*.28, h + .1, h + .3, 'glass', 0, 0, .9); y = .1*l; T = h + mast*l
    tube(m, [(0, y, h), (0, y, T)], [.085, .06], 'alu', 4); tube(m, [(0, y - .1, h + 1.25), (0, y - .4*l, h + 1.2)], [.2, .11], cover, 4, True); tube(m, [(0, .47*l, h*1.2 + .2), (0, y + .1, T - .5)], [.055, .03], 'hull' if cover != 'blue' else 'blue', 3); z = h + .62*mast*l; m.add([(-b*.3, y, z), (b*.3, y, z), (b*.3, y, z + .09), (-b*.3, y, z + .09)], [[0, 1, 2, 3]], 'alu'); m.add([(-.03, -.48*l, h), (.03, -.48*l, h), (.03, y, T), (-.03, y, T)], [[0, 1, 2, 3]], 'steel'); return m
def motor(l, b, cover=None, mat='hull'):
    m = Mesh(); h = .13*l; hull(m, l, b, h, mat)
    if cover: hood(m, -.44*l, .3*l, b*.44, b*.26, h*.9, h + .75, cover, .5, 1.6, .5)
    else: hood(m, -.12*l, .3*l, b*.4, b*.24, h*.9, h + .35, 'hull', 0, .9); hood(m, -.16*l, .14*l, b*.38, b*.3, h + .33, h + 1., 'glass', .1, .8, .8); hood(m, -.2*l, .06*l, b*.34, b*.29, h + 1., h + 1.1, 'hull')
    box(m, -.22, .22, -.5*l - .55, -.5*l + .02, .1, h + .45, 'black', 0, True); return m
def cruiser(l=17., b=5.6):
    """The white tour boats and catamarans by the west pontoon."""
    m = Mesh(); hull(m, l, b, 1.7, 'hull'); hood(m, -.42*l, .28*l, b*.44, b*.34, 1.6, 3.5, 'hull', .2, 1.8, .92); hood(m, -.4*l, .26*l, b*.445, b*.35, 2.3, 3.05, 'glass', .2, 1.3, .96); hood(m, -.36*l, .1*l, b*.36, b*.3, 3.5, 5.3, 'glass', .2, 1.2, .9); hood(m, -.4*l, .08*l, b*.38, b*.33, 5.3, 5.5, 'hull'); return m
def berths(lines, wall):
    """Where every boat lies: bow or stern to the pontoon, a finger between pairs, never touching wall, pontoon or another boat. Which kind where: photos 11, 18, 21, 27, 32 to 38, 42."""
    r = random.Random(4); out, fing = [], []
    def rect(c, d, l, b): n = np.array((-d[1], d[0])); return np.array([c + d*l/2*s + n*b/2*t for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    def hit(A, B):
        for R in (A, B):
            for i in (0, 1):
                e = R[i + 1] - R[i]; a, b = A @ (-e[1], e[0]), B @ (-e[1], e[0])
                if a.max() <= b.min() or b.max() <= a.min(): return False
        return True
    def inside(R): return all(sum((a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0])*(q[1] - a[1])/(b[1] - a[1]) + a[0] for a, b in zip(wall, np.roll(wall, -1, 0))) % 2 for q in R)
    used = [rect(np.array(STAND) + np.array(SIGHT)*6, np.array(SIGHT), 14, 5)]; base = [rect((a + b)/2, (b - a)/np.hypot(*(b - a)), np.hypot(*(b - a)), w) for a, b, w in [*lines, *((np.array(a), np.array(b), 2.2) for a, b, _, _ in bridges())]]          # nor lying across a gangway
    for _, sides in moorings(lines):
        for a, b, w, s, kinds, pitch in sides:
            ln = np.hypot(*(b - a)); d = (b - a)/ln; n = np.array((-d[1], d[0]))*s; k = int((ln - 3)/pitch)
            for i in range(k):
                c = a + d*(1.5 + pitch*(i + .5)); kind = kinds[r.randrange(len(kinds))]; l, bb = SIZE[kind]
                if i % 2 == 0:
                    f = a + d*(1.5 + pitch*i); fl = min(.62*l, 7.); R = rect(f + n*(w/2 + fl/2), n, fl, .6)
                    if inside(R) and not any(hit(R, q) for q in used) and not any(hit(rect(f + n*(w/2 + fl/2 + .1), n, fl, .6), q) for q in base): used.append(R); fing.append((f + n*w/2, f + n*(w/2 + fl)))
                if r.random() < .14: continue
                g = 1 if r.random() < .55 else -1; q = c + n*(w/2 + .5 + l/2 + r.random()*.8 + (.6 if 'motor' in kind and g > 0 else 0)); R = rect(q, n, l + .3, bb + .12)
                if inside(R) and not any(hit(R, e) for e in used + base): used.append(R); out.append((kind, q, math.atan2(g*n[1], g*n[0]) - math.pi/2 + r.uniform(-.035, .035), r.uniform(-.03, .03)))
    return out, fing
SIZE = dict(sail_a=(11.5, 3.6), sail_b=(12.5, 3.8), sail_c=(9.5, 3.1), sail_d=(10.5, 3.3), sail_e=(7.6, 2.6), motor_a=(7., 2.6), motor_b=(5.8, 2.2), motor_c=(6.4, 2.4), cruiser=(17., 5.6))
def moorings(lines):
    """Sides of every pontoon with their kinds of boat and the space for each. Order of the lines as in pontoons()."""
    big, mid, small = ['sail_a', 'sail_b', 'sail_c', 'sail_a', 'sail_d'], ['sail_c', 'sail_e', 'sail_d', 'motor_a', 'sail_e'], ['motor_a', 'motor_b', 'motor_c', 'motor_b', 'motor_c', 'motor_a', 'sail_e']; out = []
    for a, b, w in lines:
        ln = np.hypot(*(b - a)); mx, my = (a + b)/2; left = np.array((a[1] - b[1], b[0] - a[0])); s = 1 if left @ (np.array((-3625., -490.)) - (a + b)/2) > 0 else -1
        if ln < 34 and mx > -3520: continue                       # the short piece at the east end stays empty (photo 18)
        if w > 2.5: out.append((0, [(a, b, w, 1, ['sail_b', 'sail_b', 'sail_a'], 4.6), (a, b, w, -1, ['cruiser', 'sail_b', 'sail_a', 'sail_a'], 5.4)]))
        elif my > -450: out.append((3, [(a, b, w, s, small, 3.4)]))
        elif mx > -3600 and my > -475 and ln > 100: out.append((1, [(a, b, w, 1, big, 4.5), (a, b, w, -1, big, 4.5)]))
        elif my > -505 and ln > 100: out.append((1, [(a, b, w, 1, big, 4.5), (a, b, w, -1, mid, 4.)]))
        elif my < -540 and mx > -3650: out.append((5, [(a, b, w, s, mid, 4.), (a, b, w, -s, small, 3.6)]))
        elif ln > 90: out.append((2, [(a, b, w, s, small, 3.5), (a, b, w, -s, mid, 4.)]))
        else: out.append((4, [(a, b, w, s, mid, 4.)]))
    return sorted(out, key=lambda t: t[0])

# ---------- canopy beside the west quay, "Pala da Doca de Santo Amaro" ----------
def roofs():
    """Both roofs as tables of points: the big one (seven arches from west to east), the small one in the north."""
    W = [(-3820.5, -548.5), (-3821.9, -541.), (-3821.9, -527.), (-3820.6, -512.4), (-3818.2, -497.), (-3815., -483.), (-3811.9, -471.2)]; E = [(-3793.5, -553.), (-3787.6, -544.2), (-3779.3, -528.6), (-3773.3, -511.), (-3768.6, -496.5), (-3766.2, -483.), (-3773.9, -475.)]
    edge = [9.5, 16.5, 14., 9.8, 6.6, 3., 1.8]; crown = [10., 21., 22.5, 20.8, 17.2, 11.8, 7.5]; s = np.linspace(-1, 1, 7); grid = [[(*(np.array(w)*(1 - t)/2 + np.array(e)*(1 + t)/2), a + (c - a)*(1 - t*t)) for t in s] for w, e, a, c in zip(W, E, edge, crown)]
    N = [(-3815.9, -455.3), (-3813.5, -451.5), (-3804.2, -447.2), (-3792.8, -442.7), (-3781.4, -440.7), (-3773.7, -441.1), (-3767., -446.)]; S = [(-3815.5, -456.5), (-3810.8, -454.), (-3801.7, -453.4), (-3792., -454.6), (-3782., -455.8), (-3772.4, -457.), (-3766., -456.)]; rim = [10.5, 9.8, 9.2, 9., 9.2, 10., 11.2]; dip = [.2, 2.8, 4.6, 5.2, 4.6, 2.8, .2]; t = np.linspace(0, 1, 5)
    g2 = [[(*(np.array(n)*(1 - q) + np.array(k)*q), r - d*4*q*(1 - q)) for q in t] for n, k, r, d in zip(N, S, rim, dip)]
    return grid, g2
def canopy():
    """Two curved roofs of white sheet on leaning columns under the bridge, one on each side of its pillar 6. Outline from the map, heights from photo 21 (1 to 2 m)."""
    m = Mesh(); grid, g2 = roofs()
    for a, b in zip(grid, grid[1:]): strip(m, b, a, 'sheet', True)
    def truss(line, up=1.5, mat='pale'):
        line = np.array(line); top = line + (0, 0, up); tube(m, line, .2, mat, 4); tube(m, top, .16, mat, 4); [rod(m, *((line[i], top[i + 1]) if i % 2 else (top[i], line[i + 1])), .2, mat) for i in range(len(line) - 1)]
    fine = lambda p: [tuple(np.array(a)*(1 - t) + np.array(b)*t) for a, b in zip(p, p[1:]) for t in (0, .5)] + [p[-1]]
    truss(fine([g[0] for g in grid][1:])); truss(fine([g[-1] for g in grid][1:]))
    for a, b in zip(g2, g2[1:]): strip(m, a, b, 'sheet', True)
    tube(m, [g[0] for g in g2], .2, 'pale', 4); tube(m, [g[-1] for g in g2], .2, 'pale', 4); tube(m, [grid[-2][-1], (-3764.8, -468., 7.5), g2[-1][-1]], .22, 'pale', 4)
    for q, p in props(grid, g2): tube(m, [q, p], [.42, .3], 'pale', 6)
    return m
def props(grid, g2):
    """The leaning columns: foot, head."""
    mid = np.array((-3796., -505.)); return [((*(np.array(p[:2]) + (mid - np.array(p[:2]))*k), -7.3), p) for p, k in ((grid[1][0], .16), (grid[1][-1], .22), (grid[3][0], .12), (grid[3][-1], .14), (grid[5][0], .1), (grid[5][-1], .1), (g2[1][0], .05), (g2[2][-1], -.1), (g2[4][0], .1), (g2[5][-1], -.05))]
MASTS = [O + U*74 + V*-131, np.array((-3652. + 40, -570.))]
def masts(m):
    """The two tall light masts on the moles (photos 27, 28, 29); the east one is mirrored, its place is a guess."""
    for x, y in MASTS: lathe(m, [(.34, -7.), (.2, 10.5)], (x, y, 0), 'pale', 6); tube(m, [(x - 1.4, y, 10.5), (x, y, 10.2), (x + 1.4, y, 10.5)], .22, 'pale', 4)

# ---------- all together ----------
def materials():
    k = {}
    for n, c in C.items():
        m = bpy.data.materials.new('docas_' + n); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (*c, 1); p.inputs['Roughness'].default_value = .15 if n in ('glass', 'pane') else .75; m.use_backface_culling = n not in TWO; m['tint'] = False; k[n] = m
    return k
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); top = bpy.data.collections.new('docas'); bpy.context.scene.collection.children.link(top); mats = materials(); plain = lambda mat: lambda co, n: co[:, :2]*0; put = lambda m, n: build(m, n, top, mats, plain, lightmap=False); tri = lambda ob: sum(len(p.vertices) - 2 for p in ob.data.polygons); count = {}
    wall, line, edge, _ = quays(); pon, lines = pontoons(); inner = offset(line, np.full(len(line), -1.2)); boats, fing = berths(lines, inner)
    for a, b in fing: beam(pon, a, b, .7, 9)
    masts(wall)
    for n, m in (('docas_row', warehouses()), ('docas_terraces', terraces()), ('docas_quay', wall), ('docas_pontoons', pon), ('docas_canopy', canopy())): count[n] = tri(put(m, n))
    kinds = dict(sail_a=sail(*SIZE['sail_a']), sail_b=sail(*SIZE['sail_b'], 'navy', 'navy', 1.35), sail_c=sail(*SIZE['sail_c'], 'cream', 'canvas'), sail_d=sail(*SIZE['sail_d'], 'charcoal', 'red', 1.2), sail_e=sail(*SIZE['sail_e'], 'sky', 'blue'), motor_a=motor(*SIZE['motor_a']), motor_b=motor(*SIZE['motor_b'], 'blue', 'wine'), motor_c=motor(*SIZE['motor_c'], 'grey', 'green'), cruiser=cruiser()); first = {}
    for i, (k, p, a, roll) in enumerate(boats):
        if k not in first: ob = first[k] = put(kinds[k], 'docas_' + k)
        else: ob = bpy.data.objects.new(f'docas_{k}_{i:03d}', first[k].data); top.objects.link(ob)
        ob.matrix_world = Matrix.Translation((*p, WATER)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(roll, 4, 'Y'); count['boats'] = count.get('boats', 0) + tri(ob)
    print('TRIANGLES', count, 'all', sum(count.values()), 'boats', len(boats), {k: sum(b[0] == k for b in boats) for k in kinds}, 'fingers', len(fing)); assert sum(count.values()) <= 30000, 'over the budget'
    assert len(boats) > 120, 'berths empty'
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE/'far.blend')); bpy.ops.export_scene.gltf(filepath=str(HERE/'far.glb'), export_format='GLB', export_yup=True, export_texcoords=False, export_apply=True)
    print('SIZE', round((HERE/'far.glb').stat().st_size/1e6, 2), 'MB')
if __name__ == '__main__':
    if '--far' in sys.argv: main()
    else: import near; near.main()
