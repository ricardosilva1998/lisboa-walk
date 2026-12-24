# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The scrolls under the river gods. The figures themselves are not baked into the arch: far.js loads them (figs.py, parts/arch_men/)."""
import math, numpy as np
from geo import *
import geo
def from_model(n): import model; return getattr(model, n)      # model is loaded after this file
def smooth_line(P): import relief; return relief.smooth(P, 5)
def scroll(g, f):
    """Half pediment of two scrolls under the river god, in the front frame: big scroll by the arch, small one outside."""
    m = Mesh(); n = 20 if f else 12; L = [(-.3, 1.69), (0, 1.73), (.3, 1.67), (.6, 1.51), (.9, 1.27), (1.2, 1.03), (1.6, .72), (2.0, .48), (2.3, .35), (2.6, .28)]; rolls = ((-.1, .83, .88), (3.24, .67, .47))          # measured in photo 488, mean of both sides; the river gods lie on exactly this line
    B = [*L, (3.2, .28), (3.6, .28), (3.6, -.1)]; P = [(g * a, b) for a, b in B]; Q = [(g * a, -.1) for a, _ in B]
    for o in (0, -1.1): strip(m, *(([(o, *p) for p in Q], [(o, *p) for p in P]) if (g > 0) == (o == 0) else ([(o, *p) for p in P], [(o, *p) for p in Q])), 'stone')
    a, b = [(0, *p) for p in P], [(-1.1, *p) for p in P]; strip(m, *((a, b) if g > 0 else (b, a)), 'stone', True)
    if f:                                                                 # flutes that follow the sweep, spirals and a rose in both scrolls (photo 488)
        for k in (.16, .40, .64): tube(m, [(.02, y, z * (1 - k) + .04) for y, z in smooth_line(P[:len(L)])], .055, 'stone', 6, True)
        for c, z, r in rolls: t = np.linspace(0, 1.6 * math.tau, 40); tube(m, [(.13, g * (c + (r * (.94 - .5 * a / t[-1])) * math.cos(a + 2)), z + (r * (.94 - .5 * a / t[-1])) * math.sin(a + 2)) for a in t], .05 * r / .6, 'stone', 6); from_model('rosette')(m, r * .42, .12, lambda x, y, d, c=c, z=z: (.12 + d, g * c + x, z + y), 6, 6, 32)
    for c, z, r in rolls:
        w = np.arange(n) * math.tau / n; R = [[(o, g * c + q * math.cos(t), z + q * math.sin(t)) for t in w] for o, q in ((-1.12, r), (.06, r), (.06, r * .72), (.12, r * .72))]
        if not f: R[2:] = [[(o, g * c + q * math.cos(t), z + q * math.sin(t)) for t in w] for o, q in ((.10, r * .80), (.01, r * .66), (.02, r * .46), (.12, r * .34))]          # from away: rim, sunk ring and rose in one line
        for A, B in zip(R, R[1:]): strip(m, A + A[:1], B + B[:1], 'stone', A is R[0])          # no disc behind another one: its buried edge baked black (dark rings)
        m.add(R[-1], [list(range(n))], 'stone')
    return m
def all_figures(m, f):
    for g in (-1, 1): S = Mesh(); S.join(scroll(g, f), (0, g * 12.0, 19.42)); put(m, S, (0, WV - .15, 0), 'S')
    tube(m, [(0, -4.8, 41.2), (0, -4.8, 43.1)], .02, 'iron', 3)          # lightning rod
    return m
from model import WV
