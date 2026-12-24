# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sizes and small shapes shared by station.py, station_doors.py and station_top.py. Sizes are pixels of photo 412: X(px) metres along the front from its left wall edge, Z(py) our height."""
import math, pathlib, sys, time
import bpy, bmesh, numpy as np
from mathutils import Vector, noise
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import paint, place, work
from shapes import *          # noqa: F403
from shapes import FAR, L, Mesh
import mesh as K
X = lambda px: (px - 62) / 39.5
Z = lambda py: 23.2 - (py - 372) / 39.0
SILL = 1.35; END = X(1852); PALE = (1.03, 1.02, 1.0); DARK = (.80, .77, .73)
ground = lambda y: place.STATION['ground'][0] + (place.STATION['ground'][1] - place.STATION['ground'][0]) * min(max(y / END, 0), 1)
BUTT = (657, 1265); GROUND = [226, 387, 541, 1391, 1537, 1685]; FIRST = [236, 388, 540, 1387, 1535, 1684]; MID = [836, 964, 1091]; TOP = [223, 378, 532, 834, 964, 1092, 1391, 1542, 1694]; DOORS = [837, 1093]

def rect(y0, y1, z0, z1): return [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]
def round_path(c, r, zs, z0, n=22): return [(c + r, z0)] + [(c + r * math.cos(t), zs + r * math.sin(t)) for t in np.linspace(0, math.pi, L(n, 8) + 1)] + [(c - r, z0)]
def horseshoe(c, z0=SILL, n=30):
    """Outline of a great door, lower right to lower left, read from photo 446: widest 3.3 m above the sill."""
    half = [(0, 1.86), (.72, 1.99), (1.78, 2.18), (2.53, 2.26), (3.30, 2.275)]; h = np.linspace(0, 3.3, L(12, 4)); w = np.interp(h, *zip(*half)); w = np.convolve(np.pad(w, 1, 'edge'), [.25, .5, .25], 'valid'); w[0], w[-1] = 1.86, 2.275
    side = [(c + a, z0 + b) for a, b in zip(w, h)]; return side + [(c + 2.275 * math.cos(t), z0 + 3.3 + 2.275 * math.sin(t)) for t in np.linspace(0, math.pi, L(n, 9) + 1)[1:-1]] + [(2 * c - a, b) for a, b in side[::-1]]
def capital(m, o, y, z, r, h=.26, leaves=4):
    """Leafy capital under a square slab."""
    spin(m, o, y, [(r * 1.0, z), (r * 1.25, z + .03), (r * 1.0, z + .05), (r * 1.15, z + h * .5), (r * 1.7, z + h * .85)]); box(m, o - r * 1.75, o + r * 1.75, y - r * 1.75, y + r * 1.75, z + h * .85, z + h, 'dressed', .015, True)
    if not FAR:
        for a in np.linspace(-1.2, 1.2, leaves):
            for q, k in ((a, 1.), (a + .3, .7)): dx, dy = math.cos(q), math.sin(q); m.add([(o + dx * r * u - dy * s * r * .42 * w, y + dy * r * u + dx * s * r * .42 * w, z + h * v) for u, v, w in ((1.05, .2, .6), (1.45, .55 * k + .1, 1.), (2.05, .84 * k, .5)) for s in (-1, 1)], [[0, 1, 3, 2], [2, 3, 5, 4]], 'dressed', True)
def finial(m, y, z, s, o=.12):
    """Cross flower on a stalk, the usual top of a small gable: s high."""
    spin(m, o, y, [(s * .07, z), (s * .05, z + s * .25), (s * .10, z + s * .30), (s * .05, z + s * .36), (s * .04, z + s * .6), (s * .07, z + s * .66), (0, z + s)], n=6)
    for h, w in ((.46, .24), (.74, .16)):
        for a in ((1, 0), (-1, 0), (0, 1)): ball(m, (o + a[1] * s * w * .7, y + a[0] * s * w * .7, z + s * h), (s * .07, s * .085, s * .07), 'dressed', L(6, 4), L(4, 3))
def scroll(m, y, z, s, a, flip=False, o=.10):
    """Curled leaf that sits on the back of an arch, standing in direction a."""
    if FAR: return
    g = -1 if flip else 1; n = (math.cos(a), math.sin(a)); t = (-n[1] * g, n[0] * g); P = lambda u, v: (y + n[0] * v * s + t[0] * u * s, z + n[1] * v * s + t[1] * u * s)
    c = [(-.75, 0), (-.45, .28), (-.05, .55)] + [(.12 + r * math.cos(w), .34 + r * math.sin(w)) for w, r in zip(np.linspace(2.3, -5.2, 11), np.linspace(.30, .07, 11))]; tube(m, [(o, *P(u, v)) for u, v in c], [s * .09, s * .13, s * .14] + [s * .11] * 8 + [s * .10] * 3, 'dressed', 6, up=(1, 0, 0))
    ball(m, (o + s * .05, *P(.12, .34)), s * .13, 'dressed', 6, 5)
    for u, v, r in ((-.55, .30, .11), (-.30, .55, .12), (.02, .74, .11), (.38, .62, .10)): ball(m, (o - .01, *P(u, v)), (s * .10, s * r, s * r), 'dressed', 6, 4)
def bold(m, ch):
    """One letter, fattened and rounded like the carved ones."""
    if not hasattr(bpy, 'context'): return m.add([(0, -.14, 0), (0, .14, 0), (0, .14, .4), (0, -.14, .4)], [[0, 1, 2, 3]], 'dressed', tint=PALE)       # look without Blender
    c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.font = bpy.data.fonts.load(K.SUP + 'Luminari.ttf', check_existing=True); c.size = .5; c.resolution_u = 3; c.offset = .014; c.extrude = .035; c.bevel_depth = .014; c.bevel_resolution = 1
    ob = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.add([(v.co.z + .04, v.co.x, v.co.y) for v in me.vertices], [list(p.vertices) for p in me.polygons], 'dressed', False, PALE); bpy.data.objects.remove(ob); bpy.data.curves.remove(c)
def windowed(m, path, o, mat='glass'): pane(m, path, [], o, mat, tint=(1, 1, 1))
def sash(iron, glass, c, z0, zs, r, o, ribs=True):
    """First floor: round-headed window in wine red iron."""
    f = round_path(c, r, zs, z0); windowed(glass, f, o); fr = lambda p, w: bar(iron, p, w, 'wine', o + .03, 4)
    sweep(iron, round_path(c, r, zs, z0), [(-.09, o), (.02, o), (.02, o + .09), (-.09, o + .09)], 'wine'); box(iron, o, o + .10, c - r, c + r, zs - .06, zs + .05, 'wine'); box(iron, o, o + .10, c - r, c + r, z0, z0 + .12, 'wine')
    for d, w in ((-.62, .035), (0, .05), (.62, .035)): box(iron, o, o + .08, c + d - w, c + d + w, z0, zs, 'wine')
    if not ribs or FAR: return
    fr(circle(c, zs, .62, 14, 0, math.pi), .025); fr(circle(c, zs, .20, 8, 0, math.pi), .018)
    for a in np.linspace(0, math.pi, 11)[1:-1]: k = .62 if round(a / math.pi * 10) % 2 else .20; fr([(c + k * math.cos(a), zs + k * math.sin(a)), (c + (r - .05) * math.cos(a), zs + (r - .05) * math.sin(a))], .013)
    for d in (-.88, .88):
        for z in (z0 + .45, zs - .30): fr([(c + d - .24, z), (c + d + .24, z)], .012); 
        fr([(c + d, z0 + .1), (c + d, zs)], .012)
def rail(m, c, z0, z1, w=1.30, o=.16):
    """Pierced stone balustrade: a row of little ogee loops."""
    box(m, o - .07, o + .09, c - w, c + w, z1 - .10, z1, 'dressed', .02, True); box(m, o - .07, o + .09, c - w, c + w, z0, z0 + .08, 'dressed', .02, True); k = 7; s = 2 * w / k
    for y in (c - w, c + w): levels(m, y, [(z0, .20, .32), (z1, .20, .32), (z1 + .03, .27, .36), (z1 + .07, .27, .36), (z1 + .24, .03, .18)], .03)
    if FAR: return box(m, o - .02, o + .03, c - w, c + w, z0 + .08, z1 - .10, 'dressed', 0, True, DARK)
    h = z1 - z0 - .18; b = z0 + .08
    for i in range(k):
        y = c - w + (i + .5) * s
        for g in (1, -1): tube(m, [(o, y + g * s * u, b + h * v) for u, v in ((0, 1), (.10, .86), (.38, .68), (.42, .48), (.24, .34), (.10, .20), (.30, .04))], .032, 'dressed', 5, up=(1, 0, 0))
        tube(m, [(o, y + s * .5, b), (o, y + s * .5, b + h * .35)], .03, 'dressed', 5); ball(m, (o, y, b + h * .5), .035, 'dressed', 5, 4)
def pillar(m, y, z0, z1, top, w=.34, o=.0):
    """Slim square shaft on a corbel with a crocketed top, between two windows."""
    levels(m, y, [(z0 - .42, .06, .05), (z0 - .22, w * .8, .16), (z0 - .08, w * 1.05, .24), (z0, w * 1.05, .24), (z0 + .05, w * .7, .18), (z1, w * .62, .16), (z1 + .06, w, .22), (z1 + .14, w, .22), (z1 + .30, w * .55, .15), (top - .35, w * .42, .12)], .03)
    for k, h in enumerate(np.linspace(z1 + .32, top - .45, L(3, 0))): [ball(m, (.12, y + g * w * .36, h), (.05, .07, .05), 'dressed', 5, 4) for g in (1, -1)]
    finial(m, y, top - .45, .62, .10)
