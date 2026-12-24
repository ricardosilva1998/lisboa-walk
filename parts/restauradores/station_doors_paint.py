# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two pictures for the station's street level, painted with numpy; nothing comes from a photo. Row 0 is the bottom. station_shop: what is seen dimly behind the side windows (412, 414, 478).
station_marble: grey-white marble with pink-brown veins for the foot of the station's great doors (photo 446), painted with numpy.
Station.py paints them when they are missing. Without Blender: uv run --with numpy --with pillow python station_doors_paint.py"""
import math, sys
import numpy as np
if __name__ == '__main__': import dry          # noqa: F401 (stand-ins for Blender's modules)
import paint, tex
from tex import fbm, smooth, hexc
paint.SIZE.update(station_marble=2.6)
def station_marble():
    n, S = 1024, 2.6; tex.R = np.random.default_rng(446); a, b, f, g, w, e = fbm(n, n, 2.0, 1), fbm(n, n, 1.4, 7), fbm(n, n, .7, 60), fbm(n, n, 2.5, 2), fbm(n, n, 3.0, 2), fbm(n, n, 2.9, 3)
    y, x = np.mgrid[0:n, 0:n] / n; bed = np.sin(math.tau * (2 * y + x) + 1.5 * w + .25 * a); line = lambda h, d: np.exp(-(h / d) ** 2)                     # beds that run slantwise through the stone
    vein = line(bed - .35, .07) * smooth(-.8, .8, g) + .7 * line(e + .10 * b, .035) + .5 * line(w - .9 + .08 * b, .03)
    c = hexc('d9d3c8') * (1 + .030 * a + .022 * b + .020 * f)[..., None]; mix = lambda c, k, h: c + np.clip(k, 0, 1)[..., None] * (hexc(h) - c)
    c = mix(c, .46 * smooth(-.4, 1.8, g + .6 * bed + .15 * b), 'c0a497'); c = mix(c, .50 * smooth(.5, 2.2, a - .6 * g), 'ebe8e1'); c = mix(c, .55 * smooth(.6, 2.2, b + .4 * w), 'b0a698'); c = mix(c, .40 * vein, 'a08274'); c = mix(c, .30 * smooth(1.9, 2.9, f + .3 * b), '80766c')
    tex.save(c, 'station_marble_c', 86); tex.save(paint.nor(.0008 * b + .0005 * f - .0006 * vein, S / n), 'station_marble_n', 50)
def station_shop():
    """Left half: a shop with card racks and shelves. Right half: a coffee counter with lamps. Each 2.66 m wide and 4.45 m high; no word can be read. Dim, as behind glass by day."""
    H, W, w, h = 1024, 640, 2.66, 4.45; r = np.random.default_rng(478); tex.R = np.random.default_rng(479); out = []
    for cafe in (False, True):
        z, x = (np.mgrid[0:H, 0:W] + .5) / np.array([H / h, W / w])[:, None, None]; c = np.ones((H, W, 3)) * hexc('2c2622' if cafe else '35322d')
        def put(x0, x1, z0, z1, col, k=1.): m = (x > x0) & (x < x1) & (z > z0) & (z < z1); c[m] = c[m] * (1 - k) + np.asarray(col if not isinstance(col, str) else hexc(col)) * k
        def glow(x0, z0, a, b, col, k): e = np.exp(-((x - x0) / a) ** 2 - ((z - z0) / b) ** 2)[..., None] * k; c[:] = c + (hexc(col) - c) * e
        any_ = lambda *q: hexc(q[r.integers(len(q))]) * r.uniform(.55, 1.05)
        def shelf(x0, x1, z0, hi, *q):
            put(x0, x1, z0 - .03, z0, '57493a'); put(x0, x1, z0, z0 + hi + .06, '1b1815', .55); a = x0 + .02
            while a < x1 - .06: b = a + r.uniform(.04, .16); r.random() < .86 and put(a, min(b, x1), z0, z0 + hi * r.uniform(.45, 1.), any_(*q)); a = b + r.uniform(.004, .03)
        put(0, w, 0, .30, '4a4038'); put(0, w, .30, .36, '1d1a17')                                      # floor far back
        if not cafe:
            put(1.86, 2.40, .30, 2.45, '8d9492'); put(1.90, 2.36, .32, 2.40, '77807f'); put(1.90, 2.10, .32, 2.40, '5d6463')                               # way to a bright back room
            for i in range(6): shelf(.10, 1.74, .75 + .36 * i, .27, '6b4a35', '3e5b6b', '8a7c62', '7d3a2c', '42583f', '9a9385', '2d3d55', 'a08a4a')
            for a in (.16, .66):                                                                         # two card racks
                put(a - .02, a + .42, .42, 2.05, '1a1a1c')
                for i in range(9):
                    for j in range(3): put(a + .015 + j * .135, a + .125 + j * .135, .48 + i * .172, .615 + i * .172, any_('7d97a8', 'a99a7a', 'b5b0a4', '6f8560', '9b5a40', 'c3b98f')); put(a + .02 + j * .135, a + .12 + j * .135, .49 + i * .172, .53 + i * .172, any_('4d6473', '6b5a40', '50623f'), .7)
            put(1.20, 2.66, .30, 1.12, '7f7b72'); put(1.20, 2.66, 1.09, 1.14, 'a39d90'); [put(q, q + .02, .34, 1.08, '5f5b53') for q in (1.55, 1.92, 2.29)]; put(1.42, 1.70, 1.14, 1.40, '1e2023'); put(2.0, 2.3, 1.14, 1.26, '8b6a45')      # counter with till
            for a, b in ((1.98, 2.02), (2.42, 1.55)): put(a, a + .20, b, b + .28, 'b3afa4'); [put(a + .03, a + .17 - .04 * (i % 2), b + .22 - i * .045, b + .235 - i * .045, '6a6860') for i in range(4)]                               # papers on the wall
            for a, b in ((.45, 3.30), (1.35, 3.42), (2.2, 3.30)): glow(a, b, .55, .60, '8d8468', .40); glow(a, b, .055, .040, 'fff3d2', 1.)
        else:
            put(0, w, 1.2, 3.0, '2b2d28'); [put(q, q + .012, 1.2, 3.0, '191a17') for q in np.arange(.19, w, .19)]
            for a in (.18, .98, 1.78): put(a, a + .70, 2.15, 2.86, '14130f'); put(a + .05, a + .40, 2.74, 2.79, '8f8874'); [put(a + .05, a + .05 + r.uniform(.22, .42), 2.64 - i * .07, 2.655 - i * .07, '77715f', .8) or put(a + .56, a + .64, 2.64 - i * .07, 2.655 - i * .07, '77715f', .8) for i in range(7)]       # three boards
            for i in range(2): shelf(.15, 2.5, 1.45 + .32 * i, .20, '8d8778', '4a2f20', 'a59f92', '6b4a30', '2c4a3a')
            put(.05, 2.66, .30, 1.18, '4a3423'); [put(q, q + .015, .34, 1.12, '2c1f15') for q in np.arange(.05, 2.6, .13)]; put(.02, 2.66, 1.14, 1.19, '9a8c76'); put(.10, 1.18, .52, 1.42, '1f1a14'); glow(.64, 1.0, .60, .34, 'c79a58', .55)      # counter, lit cake case
            for i in range(3): put(.13, 1.15, .60 + .27 * i, .615 + .27 * i, 'a8987c'); [put(q, q + r.uniform(.05, .09), .615 + .27 * i, .615 + .27 * i + r.uniform(.04, .09), any_('a86d3a', 'c99b5e', '6d3f22', 'd8c4a0')) for q in np.arange(.17, 1.05, .115)]
            put(1.50, 2.12, 1.19, 1.58, '8c8f90'); put(1.54, 2.08, 1.24, 1.36, '2b2d2f'); put(1.50, 2.12, 1.50, 1.58, 'b4b6b5'); put(2.28, 2.46, 1.19, 1.66, '303234')                               # coffee machine, grinder
            for a, b in ((.52, 2.02), (1.32, 2.08), (2.12, 2.02)): put(a - .006, a + .006, b, h, '0e0d0c'); glow(a, b, .42, .42, 'b98a4c', .45); glow(a, b, .085, .070, 'ffe3a8', 1.)
            for a in (.35, 1.75): put(a, a + .34, .02, .50, '1b1714'); put(a + .04, a + .07, 0, .42, '3a2c1f')
        c *= (1 - .62 * smooth(2.6, 4.2, z) - .10 * smooth(1.2, 0, np.minimum(x, w - x) / .35))[..., None]; c *= 1 + .035 * fbm(H, W, 1.3, 4)[..., None]
        for _ in range(3): c = (c + np.roll(c, 1, 0) + np.roll(c, -1, 0) + np.roll(c, 1, 1) + np.roll(c, -1, 1)) / 5
        out.append(c * np.array([.97, 1., 1.0]))
    tex.save(np.concatenate(out, 1), 'station_shop_c', 84)
paint.ALL += [station_marble, station_shop]
if __name__ == '__main__':
    from PIL import Image
    tex.TEX = paint.TEX; tex.save = lambda a, name, q=88: Image.fromarray((np.clip(a, 0, 1)[::-1] * 255).astype('u1')).save(paint.TEX / f'{name}.webp', quality=q); [f() for f in (station_marble, station_shop) if f.__name__ in sys.argv[1:] or not sys.argv[1:]]; print('painted')
