# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture maps of the former Condes cinema, painted with numpy; nothing comes from a photo. Row 0 is the bottom."""
import numpy as np
import paint
from paint import nor
from tex import fbm, smooth, hexc
from obelisk_paint import save
paint.SIZE.update(condes_plaster=6.)
def plaster():
    """Terracotta lime plaster, repainted often: soft clouds, trowel marks, a hairline joint every third of the sheet, thin pale runs."""
    n = 1024; a, b, f, g = fbm(n, n, 1.7, 3), fbm(n, n, 1.2, 14), fbm(n, n, .6, 90), fbm(n, n, 1.2, 40); z = np.arange(n)[:, None] / n * 6.; run = smooth(1.1, 2.6, np.roll(b, 300, 0) + .5 * fbm(n, n, 1.3, 2).mean(0)[None])
    c = hexc('a9584b') * (1 + .022 * a + .020 * b + .016 * f)[..., None]; c += (.07 * smooth(.9, 2.4, a - .4 * b))[..., None] * (hexc('c58670') - c); c += (.10 * run)[..., None] * (hexc('8a4a3b') - c)
    j = np.exp(-((((z + .02 * a + .75) % 2.) - 1) / .010) ** 2) * smooth(-.6, .6, b); c *= (1 - .10 * j)[..., None]; h = .0016 * b + .0011 * f + .0010 * g - .0012 * j
    save('condes_plaster_c', c); save('condes_plaster_n', nor(h, 6. / n)); save('condes_plaster_r', np.repeat((.84 + .05 * np.clip(a, -1, 1))[..., None], 3, 2))
def panes():
    """8 x 8 window panes: dark rooms with a trace of sky, some with a blind or a curtain."""
    n = 512; q = n // 8; r = np.random.default_rng(9); c = np.zeros((n, n, 3)); u, v = np.meshgrid(np.arange(q) / q, np.arange(q) / q)
    for i in range(64):
        k = r.uniform(.7, 1.3); p = np.ones((q, q, 3)) * hexc('1c2224') * k + (.16 * smooth(.2, 1.1, v + .3 * u + r.uniform(-.3, .2)))[..., None] * hexc('8fa3ae')
        if i % 5 == 1: p = np.where((v > r.uniform(.3, .75))[..., None], hexc('8f948f') * (.75 + .06 * np.sin(v * q * 1.2))[..., None], p)
        if i % 7 == 3: p = np.where((u < r.uniform(.25, .6))[..., None], hexc('78807c') * (.65 + .20 * np.sin(u * 40))[..., None], p)
        c[i // 8 * q:(i // 8 + 1) * q, i % 8 * q:(i % 8 + 1) * q] = p
    save('condes_pane_c', np.clip(c, 0, 1))
def paint_all(): plaster(); panes()
if __name__ == '__main__': import sys, pathlib, obelisk_paint; obelisk_paint.OUT = pathlib.Path(sys.argv[1]); paint_all()
