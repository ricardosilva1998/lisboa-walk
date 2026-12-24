# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Iron of no61.py, drawn with pillow after photos sx-02 and sx-08 (nothing copied from them): tex/no61_rail_c, 1.2 m wide, .85 m high, repeats sideways; alpha = iron.
uv run -q --with numpy --with pillow python parts/avenida/no61_tex.py"""
import math
import numpy as np
from houses2_tex import Pen, bend
from houses3_tex import save
def hoops(p):
    """Close upright bars, round arches between them under a band of rings, small hearts at the foot."""
    p.line([(0, .025), (1.2, .025)], .013); p.line([(0, .825), (1.2, .825)], .015); p.line([(0, .70), (1.2, .70)], .007); p.line([(0, .13), (1.2, .13)], .007)
    for i in range(8):
        x = .15 * i; c = x + .075; p.line([(x, .02), (x, .82)], .0085); p.dot(x, .42, .017); p.line([(c, .13), (c, .52)], .006)
        p.line([(c + .073 * math.cos(a), .56 + .12 * math.sin(a)) for a in np.linspace(0, math.pi, 14)], .0065); p.line([(c + .045 * math.cos(a), .762 + .045 * math.sin(a)) for a in np.linspace(0, math.tau, 18)], .0065); p.dot(c, .54, .016)
        for s in (-1, 1): p.line(bend([(c, .20), (c + s * .045, .27), (c + s * .05, .33), (c + s * .015, .37), (c, .32)]), .006); p.line([(c + s * .06, .04), (c, .115)], .006)
if __name__ == '__main__': a = Pen(1.2, .85, True); a.fat = 1.; hoops(a); save('no61_rail', a.done((512, 256)), (.055, .075, .068))
