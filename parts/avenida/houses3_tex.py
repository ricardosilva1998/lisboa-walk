# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Iron of no157.py and no141.py, drawn with pillow after the photos (nothing copied from them): tex/no157_rail_c (grey-painted cast iron: bowls between lyres), tex/no141_rail_c (dark cast balusters). Each picture is 1.2 m wide, .85 m high and repeats sideways; alpha = iron.
uv run -q --with numpy --with pillow python parts/avenida/houses3_tex.py"""
import math
import numpy as np
from PIL import Image
from houses2_tex import N, T, Pen, bend
def bowls(p):
    """Photo 157-02: in every .4 m a bowl on a stem between two lyres, thin upright bars on both sides."""
    p.line([(0, .02), (1.2, .02)], .010); p.line([(0, .825), (1.2, .825)], .016); p.line([(0, .10), (1.2, .10)], .005)
    for i in range(3):
        c = .2 + .4 * i; p.line([(c - .2, .02), (c - .2, .82)], .009); p.line([(c, .02), (c, .30)], .008); p.line([(c, .50), (c, .82)], .007); p.dot(c, .62, .016)
        p.line([(c + .085 * math.cos(a), .44 + .13 * math.sin(a)) for a in np.linspace(math.pi, math.tau, 16)], .010); p.line([(c - .10, .44), (c + .10, .44)], .013); p.line([(c - .06, .39), (c + .06, .39)], .009); p.dot(c, .50, .022)
        for s in (-1, 1):
            f = lambda a: a if s > 0 else 180 - a; k = lambda q: q * s
            p.curl(c + s * .085, .73, .062, f(200), k(-430), .0085); p.curl(c + s * .085, .57, .042, f(150), k(420), .0075); p.curl(c + s * .085, .19, .060, f(160), k(430), .0085); p.line(bend([(c + s * u, z) for u, z in ((.02, .66), (.12, .60), (.145, .44), (.12, .29), (.03, .25))]), .0075); p.line([(c + s * .155, .10), (c + s * .155, .82)], .0055)
def posts(p):
    """Photo 141-02: heavy cast balusters, 9 on 1.2 m, a band of rings under the hand rail."""
    p.line([(0, .025), (1.2, .025)], .016); p.line([(0, .82), (1.2, .82)], .022); p.line([(0, .70), (1.2, .70)], .008); p.line([(0, .12), (1.2, .12)], .008)
    for i in range(9):
        x = 1.2 / 9 * (i + .5); p.line([(x, .02), (x, .82)], .010); [p.line([(x, a), (x, b)], r) for a, b, r in ((.16, .34, .024), (.34, .44, .018), (.50, .64, .016))]; [p.dot(x, z, r) for z, r in ((.14, .026), (.46, .030), (.66, .024))]
        p.line([(x + .040 * math.cos(a) + .066, .76 + .034 * math.sin(a)) for a in np.linspace(0, math.tau, 14)], .007); [p.line([(x, .24), (x + s * .050, .30)], .009) for s in (-1, 1)]
def save(name, a, col): out = np.zeros((*a.shape, 4)); out[..., :3] = col; out[..., 3] = a; f = T / f'{name}_c.webp'; Image.fromarray((out * 255 + .5).astype('u1')).save(f, quality=88, method=6, exact=True); print(f.name, a.shape, f.stat().st_size // 1024, 'kB; iron', round(float(a.mean()), 2))
if __name__ == '__main__':
    a, b = Pen(1.2, .85, True), Pen(1.2, .85, True); a.fat = b.fat = 1.; bowls(a); posts(b); save('no157_rail', a.done((512, 256)), (.60, .61, .63)); save('no141_rail', b.done((512, 256)), (.13, .13, .13))
