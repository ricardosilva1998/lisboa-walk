# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Carved bronze that is not a figure, sculpted with the same kit as the figures (sdf.py, figures.py are used as they are, not changed).
console: what stands against the pier between two seated figures. Photo 171 shows a fan-shaped shell curling out under the cornice, a volute either side of it, a long hanging leaf below and a strand
of fruit down each side; the scroll at the foot is behind the figures' rope and anchor. beast: the head that spouts water, four large ones on the finial, sixteen small ones round the upper bowl (1292, 231)."""
import math
import numpy as np
import figures
from figures import Sculpt, strands
from sdf import V, unit

def console(h=.006):
    """Own metres, back against the shaft at y = 0, facing -Y, foot on z = 0, 1.4 m tall. Below 0.98 m nothing may come out further than the old bracket did: the seated figures lean against it."""
    b = Sculpt((-.36, -.46, -.02), (.36, .10, 1.46), h, 1.); yz = lambda y, z: V(0, y, z)
    b.t([yz(.02, 0), yz(.02, .6), yz(.02, 1.2)], [.15, .12, .14], [.05, .04, .05], V(0, 1, 0), k=.02)                                  # back plate
    # a band down the front that rolls outwards into a volute at the foot
    a = np.linspace(0, 1, 9); foot = [yz(-.19 + (.03 + .1 * t) * math.cos(math.pi * .5 + 7.2 * (1 - t)), .15 + (.03 + .1 * t) * math.sin(math.pi * .5 + 7.2 * (1 - t))) for t in a]
    band = foot + [yz(-.075, .42), yz(-.06, .62), yz(-.07, .80)]; nr = [unit(np.cross(V(1, 0, 0), q1 - q0)) for q0, q1 in zip(band, band[1:])]; nr.append(nr[-1])
    b.t(band, [.06] * 3 + [.085] * 6 + [.09, .08, .07], .022, np.array(nr), k=.012, n=5, disp=strands(9, 0, .004))
    b.e(yz(-.19, .15), (.11, .035, .035), None, .01)                                                                                    # the volute's eye, a bar across
    b.t([yz(-.10, .56), yz(-.14, .44), yz(-.20, .36), yz(-.27, .33), yz(-.31, .36)], [.05, .085, .08, .05, .02], [.02, .018, .014, .01, .006], V(0, -1, .4), k=.012, n=5, disp=strands(8, 0, .005))      # leaf on the band
    # the long hanging leaf: a midrib with five pairs of lobes that lift at their tips
    b.t([yz(-.07, 1.04), yz(-.10, .92), yz(-.105, .78), yz(-.09, .64), yz(-.085, .55)], [.05, .075, .07, .045, .012], [.02, .022, .02, .015, .008], V(0, -1, 0), k=.015, n=5, disp=strands(7, 0, .004))
    for i in range(5):
        z, w = .98 - .085 * i, .115 - .014 * i
        for sx in (1, -1): b.t([V(sx * .02, -.10, z), V(sx * w * .7, -.105, z - .035), V(sx * w, -.13, z - .085)], [.022, .026, .007], [.012, .012, .006], V(0, -1, 0), k=.010, n=4)
    # the shell under the cornice: eleven ribs from one root, tips curling outwards
    c = yz(-.05, 1.06)
    for t in np.linspace(-1.35, 1.35, 11):
        d, l = V(math.sin(t), 0, math.cos(t)), .27 + .05 * math.cos(t); b.t([c, c + d * l * .45 + yz(-.045, 0), c + d * l * .85 + yz(-.085, 0), c + d * l + yz(-.15, 0), c + d * l * .97 + yz(-.185, -.02)], [.016, .030, .042, .036, .018], [.014, .02, .02, .016, .012], V(0, -1, 0), k=.008, n=5)
    b.e(c + yz(-.055, .0), (.05, .035, .045), None, .02)
    for sx in (1, -1):      # a volute either side of its root
        p = [c + V(sx * (.15 + (.018 + .052 * t) * math.cos(8.5 * (1 - t) + 2.2)), -.055, -.055 + (.018 + .052 * t) * math.sin(8.5 * (1 - t) + 2.2)) for t in np.linspace(0, 1, 12)]; b.t(p, .013, .028, V(0, -1, 0), k=.006, n=4); b.e(p[0], (.018, .035, .018), None, .006)
    rng = np.random.default_rng(4)
    for sx in (1, -1):      # a strand of fruit and leaves down each side
        for i, t in enumerate(np.linspace(0, 1, 9)):
            q = V(sx * (.175 + .02 * math.sin(3 * t)), -.045 - .02 * math.sin(3 * t), .94 - .38 * t); b.e(q + rng.normal(0, .007, 3), .020 + .014 * math.sin(math.pi * min(t + .15, 1)) + .006 * rng.random(), None, .006)
            if i % 2: b.t([q, q + V(sx * .03, -.012, -.03), q + V(sx * .045, -.01, -.075)], [.012, .02, .005], [.008, .008, .004], V(0, -1, 0), k=.006, n=4)
    return b

def beast(h=.003):
    """A sea beast's head, neck root at the origin, reaching 0.2 m out (-Y) and drooping, jaws open: brow, eyes, ribbed snout with a curled lip, leaf-like fins swept back."""
    b = Sculpt((-.13, -.25, -.20), (.13, .07, .13), h, 1.); yz = lambda y, z: V(0, y, z)
    b.t([yz(.04, .02), yz(-.03, .015), yz(-.08, -.005)], [.075, .068, .058], [.07, .062, .05], V(0, 0, 1), k=.02)                           # neck and skull
    b.t([yz(-.07, .0), yz(-.115, -.03), yz(-.16, -.066), yz(-.188, -.072), yz(-.198, -.058)], [.05, .040, .036, .028, .012], [.036, .027, .018, .012, .008], V(0, .5, .85), k=.015, n=6, disp=lambda X, Y, Z, U: .0025 * np.sin(U[0] * 230))      # upper jaw, wrinkled, its lip curling up
    b.t([yz(-.06, -.045), yz(-.10, -.085), yz(-.135, -.122), yz(-.15, -.118)], [.038, .032, .024, .010], [.018, .013, .010, .007], V(0, .7, .7), k=.012)      # lower jaw
    b.e(yz(-.11, -.066), (.022, .035, .012), figures.frame(V(0, -.75, -.66), V(0, -.6, .75)), .010, sub=True)                              # the mouth's hollow
    for sx in (1, -1):
        b.e(V(sx * .040, -.092, .022), (.013, .013, .012), None, .004); b.t([V(sx * .060, -.055, .040), V(sx * .044, -.088, .044), V(sx * .018, -.108, .020)], [.012, .014, .008], k=.010)                       # eye under a heavy brow
        b.e(V(sx * .016, -.176, -.052), (.010, .012, .008), None, .006); b.e(V(sx * .017, -.187, -.051), .0055, None, .004, sub=True)                                                                       # nostrils
        for i, (z0, x1, z1) in enumerate(((.05, .085, .105), (.02, .118, .055), (-.02, .115, -.02), (-.045, .085, -.08))):      # fins or leaves behind the cheek
            b.t([V(sx * .045, -.03, z0), V(sx * (.045 + x1) * .55, -.012, (z0 + z1) * .55), V(sx * x1, .012 - .02 * (i % 2), z1)], [.018, .024, .005], [.010, .009, .004], V(sx * .5, -1, .2), k=.008, n=4, disp=strands(6, 0, .002))
    b.t([yz(-.06, .06), yz(-.02, .09), yz(.03, .10)], [.012, .024, .008], [.012, .010, .005], V(1, 0, 0), k=.010)                         # crest
    return b

figures.console, figures.beast = console, beast      # sculpt.run looks its figure up in the figures module
PIECES = {'console': (.005, 6000, 1024), 'beast': (.0025, 1000, 512)}      # voxel, triangles, picture

def make(name, q=1.):
    """Sculpt, decimate and bake one piece with the bowl's green patina (cache/<name>.npz, tex/<name>*.webp)."""
    import sculpt, tex
    h, tris, px = PIECES[name]; plain = tex.patina; tex.patina = tex.teal
    try: sculpt.run(name, h, tris, int(px * q), .35)
    finally: tex.patina = plain
