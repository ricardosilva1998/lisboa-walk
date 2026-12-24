# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture map of the office tower's side wall for north.py, painted with numpy; nothing comes from a photo. Row 0 is the bottom."""
import numpy as np
import paint, tex
from paint import TEX, nor
from tex import fbm, smooth, hexc
from foz_paint import mix, blur
paint.SIZE.update(nor_concrete=9.6)
def nor_concrete():
    """Raw concrete cast in lifts of 1.2 m between boards 15 cm wide: own tone for every casting, dark lift joints, rain runs, tie holes."""
    n, S = 1024, 9.6; y, x = (np.mgrid[0:n, 0:n] + .5) * S / n; r = np.random.default_rng(162); a, b, f = fbm(n, n, 1.8, 2, 71), fbm(n, n, 1.2, 10, 72), fbm(n, n, .7, 70, 73); s = blur(np.repeat(r.normal(0, 1, (4, n)), n // 4, 0).astype(np.float32), 3); s /= s.std()
    lift = (y / 1.2).astype(int); sheet = ((x + 1.7 * (lift % 3)) % S / 2.4).astype(int); t = r.normal(0, 1, (8, 4)).astype(np.float32)[lift, sheet]; joint = smooth(.030, .006, np.abs((y + .008 * a) % 1.2 - .6) * -1 + .6); board = smooth(.012, .002, np.abs((y / .15) % 1 - .5) * -.15 + .075); seam = smooth(.018, .004, np.abs(((x + 1.7 * (lift % 3)) % 2.4) - 1.2) * -1 + 1.2)
    hole = smooth(.035, .015, np.hypot((x + .6) % 1.2 - .6, (y + .3) % 1.2 - .6)); c = np.broadcast_to(hexc('beb4a2'), (n, n, 3)) * (1 + .022 * t + .035 * a + .025 * b + .02 * f)[..., None]; c = mix(c, .30 * smooth(.3, 2.2, a + .5 * b), '948b7c'); c = mix(c, .34 * smooth(.3, 2.0, s + .5 * b), '7f776b'); c = mix(c, .22 * smooth(.7, 2.2, -a + .3 * t), 'd8c7a4')
    c = mix(c, np.clip(.26 * joint + .10 * board + .06 * seam + .30 * hole, 0, .7), '6a6258'); paint.save(c, 'nor_concrete_c', 86); paint.save(nor(.0016 * t - .006 * joint - .0012 * board - .003 * seam - .008 * hole + .0010 * b + .0006 * f, S / n), 'nor_concrete_n', 55)
def make():
    tex.TEX = TEX
    if not (TEX / 'nor_concrete_c.webp').exists(): tex.R = np.random.default_rng(37); nor_concrete(); print('painted nor_concrete', flush=True)
