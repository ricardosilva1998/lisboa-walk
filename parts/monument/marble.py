# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two marble tiles of the base, painted with numpy (no photo in them): uv run --with numpy --with scipy --with pillow python parts/monument/marble.py [size] -> cache/marble_<a|b>.npz, step `tex` writes the WebP.
a: nearly parallel streaks along u, folded gently (plinths, S-courses, slabs: 259, 203). b: lower half calm and dark with torn white spots and pits (pier shafts), upper half broken, with white
fragments and thin cracks (the big slabs behind: 204, 259). Both repeat in u and v; every block takes its own turn and place (sheets.marble_uv), dirt and tone sit in the vertex colours."""
import sys; sys.path.insert(0, 'tools'); import guard
import pathlib
import numpy as np
from scipy import ndimage as nd
CACHE = pathlib.Path(__file__).resolve().parent / 'cache'; SIZE = dict(a=2.0, b=1.9)      # metres one tile covers

def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Tile:
    def __init__(self, n, metres, seed): self.n, self.m, self.rng = n, metres, np.random.RandomState(seed); f = np.fft.fftfreq(n, metres / n).astype('f4'); self.fu, self.fv = np.fft.rfftfreq(n, metres / n).astype('f4')[None], f[:, None]; g = (np.arange(n, dtype='f4') + .5) / n * metres; self.u, self.v = np.meshgrid(g, g)
    def noise(self, lu, lv, fall=1.6, sharp=4096):
        """Repeating noise, mean 0, spread 1: lu, lv = size of its largest forms in metres along u and v; fall: how fast finer ones fade (1.2 rough, 3 smooth)."""
        w = self.rng.normal(size=(1024, 1024) if self.n < 1024 else (self.n, self.n)).astype('f4')[:self.n, :self.n]; k = np.hypot(self.fu * lu, self.fv * lv); a = (1 + k ** 2) ** (-fall / 2 - .5); a[0, 0] = 0; x = np.fft.irfft2(np.fft.rfft2(w) * a, s=(self.n, self.n)).astype('f4'); return x / x.std()
    def at(self, img, u, v): return nd.map_coordinates(img, [v / self.m * self.n - .5, u / self.m * self.n - .5], order=1, mode='grid-wrap')
    def cells(self, count, su=1.):
        """Distance to the edge between random cells (metres) and a random number per cell; su > 1: cells drawn out along u."""
        from scipy.spatial import cKDTree
        p = self.rng.rand(count, 2) * self.m; val = self.rng.rand(count); q = np.concatenate([p + [i * self.m, j * self.m] for i in (-1, 0, 1) for j in (-1, 0, 1)]); vals = np.tile(val, 9); t = cKDTree(q / [su, 1])
        return lambda u, v: (lambda d, i: ((d[:, 1] - d[:, 0]).reshape(u.shape).astype('f4') / 2, vals[i[:, 0]].reshape(u.shape).astype('f4')))(*t.query(np.column_stack([u.ravel() / su, v.ravel()]), 2))

LV = np.array([(.052, .060, .073), (.105, .124, .150), (.165, .192, .227), (.232, .268, .312), (.365, .408, .455)], 'f4') * np.array([1.33, 1.34, 1.28], 'f4')      # ink, dark, middle, light, white; linear. The factor: brightness measured in the page against 204 and 203 (marble .58 to .74 of the limestone); tint from review 4 (blue / red against the limestone in shade: photos 1.29 to 1.58; 1.44 for blue gave 1.97)
def ramp(t):      # 0..4 -> colour
    t = np.clip(t, 0, 3.999); i = t.astype(int); f = (t - i)[..., None].astype('f4'); return LV[i] * (1 - f) + LV[i + 1] * f
def lay(t, target, w): return t + (target - t) * np.clip(w, 0, 1)

def streaks(n):
    T = Tile(n, SIZE['a'], 11); u, v = T.u, T.v
    w = v + .034 * T.noise(1.1, .6, 3.4) + .0075 * T.noise(.26, .16, 2.8) + .0016 * T.noise(.05, .020, 1.6)      # folds, ripples, torn edges
    S = lambda lu, lv, fall: T.at(T.noise(lu, lv, fall), u, w)
    broad, mid, thin, hair = S(1.4, .060, 2.2), S(.70, .022, 1.7), S(.34, .0085, 1.5), S(.16, .0035, 1.3); field = T.noise(.55, .35, 2.6); field2 = T.noise(.40, .22, 2.4); grain = T.noise(.006, .004, 1.2)
    soft = T.noise(.8, .5, 2.4); live = .62 + .38 * np.tanh(1.5 * soft); t = 1.90 + .36 * np.tanh(1.5 * broad) + live * (.42 * np.tanh(1.7 * mid) + .34 * np.tanh(1.6 * thin) + .22 * hair) + .16 * T.noise(.09, .06, 1.3)
    t = lay(t, 3.45, step(.95, 1.75, mid * .50 + thin * .70 + hair * .22 + field * .55) * .80)      # white streaks
    lens = S(.13, .020, 1.6); t = lay(t, 3.75, step(1.35, 1.75, lens + .65 * field2 + .2 * hair) * .8)      # short torn lenses, in fields
    dark = S(.9, .013, 1.5); t = lay(t, .45, step(1.15, 1.6, dark - .35 * field2) * .85)      # dark bands of a centimetre
    line = S(1.1, .050, 2.0); t = lay(t, .15, step(.028, .010, np.abs(line - .35)) * step(.3, 1.1, field2) * .85); t = lay(t, .25, step(.022, .008, np.abs(line + .7)) * step(-.4, -1.1, field) * .7)      # long hairlines
    d, _ = T.cells(26, 1.6)(u + .010 * T.noise(.3, .3, 3.), v + .010 * T.noise(.3, .3, 3.)); crack = step(.0010, .0004, d) * step(.9, 1.5, T.noise(.35, .35, 2.)); t = lay(t, .1, crack * .9)
    pit = step(2.5, 2.8, T.noise(.022, .010, 2.2) + .35 * field); t = lay(t, .15, pit)
    return finish(T, t, grain, crack, pit, field)

def broken(n):
    T = Tile(n, SIZE['b'], 23); u, v = T.u, T.v; top = step(-.25, .25, .15 * T.noise(.3, .2, 2.) - np.sin(2 * np.pi * v / SIZE['b'])); grain = T.noise(.006, .005, 1.2)      # top: 1 in the half v > .95 m
    w = v + .022 * T.noise(.6, .5, 3.) + .005 * T.noise(.12, .10, 2.4) + .0018 * T.noise(.03, .025, 1.6); uu = u + .018 * T.noise(.4, .4, 2.8)
    F = lambda lu, lv, fall: T.at(T.noise(lu, lv, fall), uu, w); cloud, mott, flake, wisp = F(.30, .16, 2.), F(.07, .045, 1.5), F(.030, .014, 1.5), F(.35, .012, 1.5); field = T.noise(.40, .30, 2.4)
    calm = 1.35 + .28 * cloud + .22 * mott + .16 * flake + .10 * wisp; calm = lay(calm, 3.0, step(1.35, 1.75, .5 * mott + .35 * flake + .95 * cloud) * .75); line = F(.5, .12, 2.); calm = lay(calm, .5, step(.022, .008, np.abs(line - .2)) * step(.5, 1.2, field) * .7)
    big, small = T.cells(260, 1.7), T.cells(1500, 1.4); d1, c1 = big(uu, w); d2, c2 = small(uu, w)
    br = 1.75 + .35 * cloud + .28 * mott + .20 * flake + .30 * np.tanh(2 * wisp) + .35 * (c1 - .5); br = lay(br, 3.6, step(.86, 1.0, c1 + .10 * mott + .07 * flake + .10 * field) * step(.0, .010, d1 + .004 * flake) * .85); br = lay(br, 3.3, step(.84, .92, c2 + .07 * flake + .06 * field) * step(.0, .004, d2) * .6)
    t = calm * (1 - top) + br * top; crack = step(.0014, .0005, d1) * step(.4, 1.1, T.noise(.3, .3, 2.)) * (.25 + .75 * top); pale = step(.0017, .0005, d2) * step(.1, .7, T.noise(.25, .25, 2.)) * top
    t = lay(t, .2, crack * .85); t = lay(t, 3.2, pale * .5)
    pit = step(3.1, 3.35, T.noise(.030, .020, 2.4) + .95 * field * (1 - top)); t = lay(t, .05, pit)
    return finish(T, t, grain, crack, pit, field)

def finish(T, t, grain, crack, pit, field):
    t = t + .10 * grain; c = ramp(t); warm = step(.8, 2., T.noise(.5, .3, 2.2))[..., None] * .22; c = c * (1 - warm) + c * np.array([1.16, 1.02, .86], 'f4') * warm; h = .00016 * grain - .0011 * crack - .0022 * nd.gaussian_filter(pit, T.n / 2048, mode='wrap') + .00012 * t; return c, h.astype('f4')
FN = dict(a=streaks, b=broken)

if __name__ == '__main__':
    from PIL import Image
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1536
    for k, fn in FN.items():
        c, h = fn(n); assert np.isfinite(c).all(); px = SIZE[k] / n
        for ax in (0, 1): e = np.abs(np.take(c, 0, ax) - np.take(c, -1, ax)).mean(); i = np.abs(np.take(c, n // 2, ax) - np.take(c, n // 2 - 1, ax)).mean(); assert e < 2.5 * i + .01, ('seam', k, ax, e, i)
        g = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / (2 * px) for a in (1, 0)]; N = np.dstack([-g[0], g[1], np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)      # row 0 is v = 0, flipped when saved
        np.savez(CACHE / f'marble_{k}.npz', c=c.astype('f2'), n=N.astype('f2')); s = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); print(k, 'mean', c.mean((0, 1)).round(3), 'sRGB', (s.mean((0, 1)) * 255).round()); Image.fromarray((np.clip(s, 0, 1) * 255).astype('u1')[::-1]).save(CACHE / f'marble_{k}.png')
