# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Simple outlines of the three figures on the pediment, only for the light far version (far.py); near by stand the real ones of parts/statues: outline first, for 60 m and more (307, 308, 309).
To remove them: delete this file and the word 'standins' in SECTIONS of build.py and in far.py.
Local metres: x to the right as seen from the square, y away from the viewer, z up, feet at 0. Forms are plain bodies laid into each other, melted into one skin, then thinned out."""
import math, numpy as np
import bpy
from mesh import Mesh
from sizes import *
from skin import hollows, normals
def ball(m, c, r, n=12):
    k = 8; m.add([(c[0] + r[0] * math.sin(p) * math.cos(t), c[1] + r[1] * math.sin(p) * math.sin(t), c[2] + r[2] * math.cos(p)) for p in np.linspace(.02, math.pi - .02, k) for t in np.arange(n) * math.tau / n], [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(k - 1) for j in range(n)] + [list(range(n)), list(range((k - 1) * n, k * n))[::-1]], 'stone')
def limb(m, pts, rad, flat=1.):
    """Round member through points with a radius at each; flat < 1 squeezes it from front to back."""
    pts = [np.array(p, float) for p in pts]
    for p, q, a, b in zip(pts, pts[1:], rad, rad[1:]):
        for t in np.linspace(0, 1, max(2, int(np.linalg.norm(q - p) / (.5 * min(a, b))) + 1)): r = a + (b - a) * t; ball(m, p + (q - p) * t, (r, r * flat, r), 10)
def loft(m, rows, folds=0, amp=0., twist=0., n=72):
    """Closed form of oval sections (z, x, y, half width, half depth) from top to bottom; folds deepen downwards."""
    k = len(rows); v = []
    for i, (z, x, y, a, b) in enumerate(rows):
        d = amp * i / (k - 1)
        for t in np.arange(n) * math.tau / n: s = 1 + d / max(a, .08) * (math.sin(folds * t + twist * i) + .5 * math.sin(folds * 1.7 // 1 * t + 1 + twist * i * 2)); v.append((x + a * s * math.cos(t), y + b * s * math.sin(t), z))
    m.add(v, [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j][::-1] for i in range(k - 1) for j in range(n)] + [list(range(n)), list(range((k - 1) * n, k * n))[::-1]], 'stone')
def ring(m, c, R, r):
    for t in np.arange(20) * math.tau / 20: ball(m, (c[0] + R * math.cos(t), c[1], c[2] + R * math.sin(t)), (r, r, r), 8)

def apex():
    """Poet in doublet and puffed breeches, short beard, cloak behind; rolled paper forward in the right hand, left hand on the hip (309). 2.7 m."""
    m = Mesh(); loft(m, [(2.19, -.02, .02, .16, .14), (2.13, -.02, .02, .33, .19), (2.04, -.02, .02, .45, .21), (1.90, -.02, .0, .40, .23), (1.66, -.02, .0, .33, .21), (1.46, -.02, .0, .30, .19)]); loft(m, [(1.47, -.02, 0, .31, .20), (1.36, -.03, 0, .38, .25), (1.20, -.03, 0, .385, .26), (1.10, -.03, 0, .33, .22)], 18, .016)
    ball(m, (-.04, -.02, 2.44), (.125, .15, .185)); ball(m, (-.04, .035, 2.51), (.17, .175, .165)); limb(m, [(-.17, .03, 2.45), (-.185, .04, 2.33)], [.06, .05]); limb(m, [(.10, .03, 2.45), (.115, .04, 2.33)], [.06, .05]); ball(m, (-.04, -.10, 2.285), (.075, .075, .085)); limb(m, [(-.04, .0, 2.30), (-.03, .02, 2.12)], [.095, .11])
    for s, x in ((-1, -.43), (1, .39)): ball(m, (x, .01, 2.02), (.135, .14, .16)); limb(m, [(s * .05 + x * .3, -.10, 2.15), (x * .82, -.20, 1.80), (x * .95, -.17, 1.45)], [.06, .055, .06], .6)
    limb(m, [(-.45, .0, 1.98), (-.53, .02, 1.64)], [.105, .09]); limb(m, [(-.53, .02, 1.64), (-.60, -.32, 1.45)], [.09, .055]); ball(m, (-.61, -.36, 1.43), (.07, .07, .06)); limb(m, [(-.86, -.40, 1.41), (-.42, -.38, 1.45)], [.062, .05])
    limb(m, [(.41, .0, 1.98), (.60, .04, 1.63)], [.105, .088]); limb(m, [(.60, .04, 1.63), (.30, -.19, 1.46)], [.088, .055]); ball(m, (.25, -.21, 1.45), (.08, .05, .05))
    limb(m, [(-.20, .0, 1.16), (-.18, -.05, .64), (-.13, -.0, .40), (-.08, .02, .10)], [.145, .095, .098, .058]); limb(m, [(.15, .0, 1.16), (.25, -.03, .64), (.33, .02, .40), (.40, .02, .10)], [.145, .095, .098, .058]); limb(m, [(-.08, .02, .06), (-.10, -.24, .045)], [.06, .05]); limb(m, [(.40, .02, .06), (.50, -.20, .045)], [.06, .05])
    loft(m, [(2.12, -.02, .13, .36, .10), (1.75, -.04, .20, .47, .10), (1.35, -.06, .22, .54, .10), (.98, -.08, .23, .57, .11), (.74, -.08, .22, .50, .10)], 9, .05, .15)
    loft(m, [(.72, .06, .24, .20, .10), (0, .10, .24, .24, .13)], 5, .02); loft(m, [(.66, -.36, .16, .10, .07), (0, -.34, .14, .15, .09)], 7, .015); limb(m, [(-.50, .10, .66), (-.60, .08, .50), (-.62, .08, .28), (-.52, .08, .06)], [.035, .045, .045, .05]); loft(m, [(.05, 0, .02, .62, .36), (0, 0, .02, .64, .38)]); return m
def left():
    """Tragedy: long robe, mantle drawn across the breast, shallow cup lifted in the left hand, dagger low in the right (307). 2.5 m."""
    m = Mesh(); loft(m, [(2.03, -.04, .02, .13, .12), (1.96, -.03, .02, .30, .17), (1.86, -.02, .01, .36, .20), (1.70, -.02, -.02, .31, .22), (1.56, -.01, .0, .26, .19)]); loft(m, [(1.57, -.01, 0, .265, .19), (1.30, -.01, 0, .33, .23), (1.05, 0, 0, .37, .25), (.92, .0, 0, .39, .26)], 13, .03, .3); loft(m, [(.98, 0, .0, .34, .23), (.60, .0, .0, .37, .26), (.25, .02, .0, .40, .29), (0, .03, .0, .43, .33)], 15, .045, .2)
    ball(m, (-.07, -.02, 2.27), (.115, .14, .165)); ball(m, (-.08, .03, 2.335), (.15, .165, .14)); ball(m, (-.21, .10, 2.31), (.075, .08, .075)); limb(m, [(-.06, .01, 2.15), (-.04, .02, 1.98)], [.075, .10])
    limb(m, [(.31, .0, 1.88), (.38, .0, 1.60)], [.105, .095]); limb(m, [(.38, .0, 1.60), (.18, -.29, 1.66)], [.085, .055]); ball(m, (.165, -.31, 1.68), (.06, .06, .07)); limb(m, [(.165, -.32, 1.64), (.165, -.32, 1.88)], [.045, .03]); ball(m, (.165, -.32, 1.93), (.165, .165, .05))
    limb(m, [(-.33, .0, 1.86), (-.49, .0, 1.53), (-.60, -.14, 1.20)], [.11, .10, .06]); ball(m, (-.61, -.17, 1.16), (.07, .065, .065)); limb(m, [(-.60, -.18, 1.13), (-.42, -.16, .80)], [.035, .02])
    limb(m, [(.33, -.04, 1.90), (.10, -.19, 1.80), (-.20, -.20, 1.62), (-.48, -.08, 1.34)], [.09, .10, .12, .13], .75); loft(m, [(1.80, -.36, .06, .13, .12), (1.40, -.46, .07, .19, .13), (.95, -.50, .08, .17, .12), (.55, -.45, .09, .13, .10), (.34, -.40, .1, .06, .06)], 6, .04, .5); loft(m, [(1.88, .30, .07, .14, .13), (1.45, .39, .06, .12, .13), (1.0, .40, .07, .11, .12), (.62, .37, .08, .06, .08)], 5, .04, .6); loft(m, [(1.9, 0, .13, .30, .10), (1.0, -.02, .17, .42, .13), (.12, .02, .17, .40, .16)], 9, .04, .2); loft(m, [(.05, 0, 0, .46, .35), (0, 0, 0, .47, .36)]); return m
def right():
    """Comedy: belted short overdress, long skirt with one leg forward, mask held up at the left shoulder, wreath low in the right hand (308). 2.4 m."""
    m = Mesh(); loft(m, [(1.98, -.02, .02, .11, .11), (1.90, -.02, .02, .27, .15), (1.80, -.01, .0, .28, .18), (1.69, -.01, -.03, .25, .20), (1.57, .0, .0, .205, .16)]); loft(m, [(1.58, 0, 0, .21, .165), (1.42, .0, 0, .28, .21), (1.25, .01, 0, .31, .23), (1.10, .01, 0, .335, .25)], 17, .022, .2); loft(m, [(1.18, 0, 0, .27, .20), (.80, -.03, .0, .30, .23), (.40, -.06, .02, .33, .26), (0, -.09, .03, .38, .30)], 11, .055, .45)
    ball(m, (-.04, -.02, 2.19), (.11, .135, .155)); ball(m, (-.01, .03, 2.255), (.145, .155, .135)); ball(m, (.12, .09, 2.22), (.075, .075, .07)); limb(m, [(-.02, .0, 2.08), (-.01, .02, 1.92)], [.07, .09]); ball(m, (-.10, -.14, 1.73), (.095, .08, .085)); ball(m, (.09, -.14, 1.73), (.095, .08, .085))
    limb(m, [(.27, .0, 1.85), (.40, .0, 1.52)], [.095, .085]); limb(m, [(.40, .0, 1.52), (.39, -.13, 1.96)], [.085, .05]); ball(m, (.38, -.14, 2.01), (.06, .055, .075)); ball(m, (.31, -.20, 1.74), (.10, .06, .165)); limb(m, [(.33, -.16, 1.92), (.25, -.13, 2.13), (.29, -.12, 2.27), (.36, -.11, 2.18)], [.04, .06, .065, .04])
    limb(m, [(-.28, .0, 1.85), (-.38, .02, 1.44)], [.092, .08]); limb(m, [(-.38, .02, 1.44), (-.32, -.17, 1.15)], [.08, .048]); ball(m, (-.32, -.19, 1.11), (.055, .055, .065)); ring(m, (-.34, -.20, .98), .105, .034)
    limb(m, [(.10, -.02, 1.05), (.10, -.21, .62), (.05, -.14, .10)], [.14, .10, .07]); limb(m, [(.05, -.14, .05), (.03, -.33, .04)], [.05, .04]); loft(m, [(1.52, .43, .05, .06, .08), (1.15, .46, .05, .09, .07), (.80, .45, .05, .07, .06), (.64, .43, .05, .03, .03)], 5, .03, .6); loft(m, [(.9, -.22, .06, .14, .12), (.4, -.32, .08, .16, .14), (0, -.44, .10, .14, .14)], 6, .035, .4); loft(m, [(.05, 0, 0, .47, .36), (0, 0, 0, .48, .37)]); return m

def melt(m, faces):
    """One skin round all the bodies, about so many triangles."""
    me = bpy.data.meshes.new('t'); me.from_pydata(m.v, [], m.f); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob); r = ob.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = .017; s = ob.modifiers.new('s', 'SMOOTH'); s.iterations = 2; s.factor = .5
    n = len(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons); d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = faces / (2 * n); e = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); e.validate(); e.calc_loop_triangles(); out = Mesh()
    out.add([(-v.co.y, v.co.x, v.co.z) for v in e.vertices], [list(t.vertices) for t in e.loop_triangles], 'stone', True); bpy.data.objects.remove(ob); return out
def weather(m):
    """Weathered stone: dark hollows, black on what looks up, grey runs, paler where rain hits the breast."""
    n = normals(m); up = np.zeros(len(m.v)); [up.__setitem__(a, max(up[a], n[i][2])) for i, f in enumerate(m.f) for a in f]
    m.t = [tuple(c * (.54 - .30 * max(0, up[a] - .45) + .10 * math.sin(p[1] * 23 + 3 * math.sin(p[2] * 3)) * math.sin(p[1] * 9 + p[2] * 2) - .10 * math.exp(-p[2] / .25)) for c in (.93, .905, .865)) for a, p in enumerate(m.v)]; return hollows(m, .20, .85, 24)
def build(faces=1950):
    return [('standin_' + k, weather(melt(f(), faces)), 'front', [(WALL - (STATUE_BLOCKS[i][2] + STATUE_BLOCKS[i][3]) / 2, (STATUE_BLOCKS[i][0] + STATUE_BLOCKS[i][1]) / 2, STATUE_BLOCKS[i][4] - .01)]) for k, f, i in (('apex', apex, 1), ('left', left, 5), ('right', right, 3))]
