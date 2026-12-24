# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the two churches, painted by code (nothing copied from photos): pale limestone, lime plaster with rain, worn steps, blue and white tile pictures.
uv run -q --with numpy --with pillow python parts/alfama/church_paint.py [stone plaster step tiles]      writes tex/church_*.webp. Row 0 of the arrays is the bottom."""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
TEX = pathlib.Path(__file__).resolve().parent / 'tex'
SIZE = dict(stone=6., plaster=5., step=3.)                      # metres per sheet
def hexc(s): return np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def save(a, name, q=82): Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype('u1')).save(TEX / f'church_{name}.webp', quality=q, method=6)
def noise(r, h, w, beta, lo=1, kx=1., ky=1.):
    """Repeating cloud noise, mean 0 and spread 1; kx, ky stretch it."""
    fy, fx = np.fft.fftfreq(h)[:, None] * h * ky, np.fft.rfftfreq(w)[None] * w * kx; f = np.hypot(fy, fx); f[0, 0] = 1; a = np.where(f < lo, 0, f ** -beta); a[0, 0] = 0; n = np.fft.irfft2(a * np.exp(2j * np.pi * r.random(f.shape)), (h, w)).astype(np.float32); return (n - n.mean()) / n.std()
def normal(h, size): k = h.shape[0] / size / 2; g = [np.clip((np.roll(h, -1, a) - np.roll(h, 1, a)) * k, -1.5, 1.5) for a in (1, 0)]; n = np.stack([-g[0], -g[1], np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def mix(c, col, k): return c + k[..., None] * (hexc(col) - c)
def stone():
    """Sawn limestone (lioz): blocks 60 cm high, thin tight joints, every block its own tone, a few fossils and grey rain shadows."""
    n, S = 2048, SIZE['stone']; r = np.random.default_rng(11); y, x = (np.mgrid[0:n, 0:n] + .5) * S / n; rows = 10; row = np.floor(y / .6).astype(int) % rows; dz = np.minimum(y % .6, .6 - y % .6); dx = np.zeros_like(y); block = np.zeros(y.shape, int); k = 0
    for i in range(rows):
        q = row == i; w = r.uniform(.6, 1.4, 6); c = np.r_[0, np.cumsum(w / w.sum())] * S; u = (x[q] + r.uniform(0, S)) % S; j = np.clip(np.searchsorted(c, u) - 1, 0, 5); dx[q] = np.minimum(u - c[j], c[j + 1] - u); block[q] = k + j; k += 6
    a, b, f, g, s = noise(r, n, n, 1.8), noise(r, n, n, 1.2, 12), noise(r, n, n, .7, 80), noise(r, n, n, 1.5, 5), noise(r, n, n, 1.3, 3, 6, 1); t, hue = r.normal(0, 1, k)[block], r.normal(0, 1, k)[block]; d = np.minimum(dz, dx); joint = smooth(.0045, .0015, d + .0008 * b)
    c = hexc('d8d1c4') * (1 + .030 * t + .015 * a + .014 * b + .012 * f)[..., None]; c[..., 0] *= 1 + .008 * hue; c[..., 2] *= 1 - .014 * hue; c = mix(c, 'b7a589', .28 * smooth(.6, 2.2, g + .4 * hue)); c = mix(c, '8f8c84', .24 * smooth(.5, 2.4, s + .4 * a)); c = mix(c, '9a9384', .25 * smooth(1.7, 2.6, f + .4 * b)); c = mix(c, '6d675c', .42 * joint * np.clip(.7 + .3 * g, .2, 1)); c = mix(c, '857d6f', .16 * smooth(.03, 0, d) * smooth(-.4, 1.4, b))
    save(c, 'stone_c'); h = .0012 * r.normal(0, 1, k)[block] + .0003 * b + .00025 * f - .0035 * joint - .0010 * smooth(1.7, 2.5, f); save(normal(h, S)[::2, ::2], 'stone_n', 74)
def plaster():
    """Lime wash, near white (the colour comes from the corners of the mesh): clouds, runs of rain, hair cracks, small repairs."""
    n, S = 1024, SIZE['plaster']; r = np.random.default_rng(21); a, b, f, g = noise(r, n, n, 1.7), noise(r, n, n, 1.2, 9), noise(r, n, n, .7, 60), noise(r, n, n, 1.6, 4); s, s2 = noise(r, n, n, 1.2, 4, 1, 9), noise(r, n, n, 1.1, 20, 1, 14)
    c = np.full((n, n, 3), .97, np.float32) * (1 + .010 * a + .004 * b + .004 * f)[..., None]; c = mix(c, 'a7a193', .035 * smooth(.5, 2.4, s + .35 * s2)); c = mix(c, 'c3b79e', .03 * smooth(.7, 2.0, g)); crack = smooth(.018, .004, np.abs(noise(r, n, n, 1.9, 5))) * smooth(.9, 1.8, a - .4 * g); c = mix(c, '877f70', .22 * crack); patch = smooth(1.7, 1.8, noise(r, n, n, 2.4, 3) + .05 * f); c *= 1 - (.015 * patch)[..., None]
    save(c, 'plaster_c'); save(normal(.0011 * b + .0006 * noise(r, n, n, 1.0, 25) + .00035 * f - .0012 * crack + .0008 * patch, S)[::2, ::2], 'plaster_n', 80)
def step():
    """Worn limestone treads: grey traffic, darker towards the joints, chipped."""
    n, S = 512, SIZE['step']; r = np.random.default_rng(31); a, b, f, g = noise(r, n, n, 1.7), noise(r, n, n, 1.2, 8), noise(r, n, n, .7, 50), noise(r, n, n, 1.5, 4); x = (np.mgrid[0:n, 0:n][1] + .5) * S / n; d = np.minimum(x % 1.5, 1.5 - x % 1.5) + .002 * b; joint = smooth(.007, .002, d)
    c = hexc('c2baab') * (1 + .035 * a + .03 * b + .03 * f)[..., None]; c = mix(c, '827b6e', .42 * smooth(-.2, 2.0, g + .3 * b)); c = mix(c, '5e574c', .5 * joint); c = mix(c, '6f6858', .35 * smooth(1.4, 2.4, f + .4 * b)); save(c, 'step_c'); save(normal(.0009 * b + .0007 * f - .004 * joint, S), 'step_n', 74)
class Sketch:
    """Blue brush drawing in metres (origin bottom left); every value is how much blue lies there, 0 white to 1 darkest."""
    def __init__(s, w, h, px, bg=.05): s.w, s.h, s.px = w, h, px; s.im = Image.new('L', (round(w * px), round(h * px)), int(bg * 255)); s.d = ImageDraw.Draw(s.im)
    def P(s, pts): return [(x * s.px, (s.h - y) * s.px) for x, y in pts]
    def fill(s, pts, v, line=None, w=.008):
        s.d.polygon(s.P(pts), fill=int(v * 255))
        if line is not None: s.line([*pts, pts[0]], line, w)
    def line(s, pts, v, w=.008): s.d.line(s.P(pts), fill=int(v * 255), width=max(1, round(w * s.px)), joint='curve')
    def oval(s, x, y, rx, ry, v, line=None, w=.008): a = np.linspace(0, math.tau, 28)[:-1]; s.fill([(x + rx * math.cos(t), y + ry * math.sin(t)) for t in a], v, line, w)
    def scroll(s, x, y, r, turn, side=1, v=.9, w=.02, n=1.4, start=0.):
        """Leafy C of the rocaille frames: thick stroke that rolls in, pale stroke beside it."""
        a = np.linspace(0, n * math.tau, 40); q = r * (1 - .80 * a / a[-1]); pts = [(x + b * math.cos(side * t + turn), y + b * math.sin(side * t + turn)) for b, t in zip(q, a)]; s.line(pts, v, w * 1.9); s.line(pts, .30, w * .7); s.oval(*pts[-1], w * 1.3, w * 1.3, v)
    def hatch(s, pts, v, gap=.02, slope=.6, w=.004):
        """Shading strokes clipped to an outline."""
        m = Image.new('1', s.im.size); ImageDraw.Draw(m).polygon(s.P(pts), fill=1); t = Image.new('L', s.im.size, 0); d = ImageDraw.Draw(t); x0, x1, y0, y1 = min(p[0] for p in pts), max(p[0] for p in pts), min(p[1] for p in pts), max(p[1] for p in pts)
        for k in np.arange(x0 - (y1 - y0) * slope, x1, gap): d.line(s.P([(k, y0), (k + (y1 - y0) * slope, y1)]), fill=255, width=max(1, round(w * s.px)))
        a = np.asarray(m) & (np.asarray(t) > 0); b = np.asarray(s.im).copy(); b[a] = np.maximum(b[a], int(v * 255)); s.im = Image.fromarray(b); s.d = ImageDraw.Draw(s.im)
    def cloud(s, x, y, r, rng, v=.22):
        for _ in range(16): a, k = rng.uniform(0, math.tau), rng.uniform(.2, 1); q = r * rng.uniform(.16, .42); cx, cy = x + r * 1.7 * k * math.cos(a), y + r * .55 * k * math.sin(a); s.oval(cx, cy, q, q * .8, v * rng.uniform(.4, 1.1)); t = np.linspace(.3, 2.9, 9); s.line([(cx + q * math.cos(b), cy + q * .8 * math.sin(b)) for b in t], v * 1.9, .005)
    def text(s, x, y, t, size, v=.95):
        f = None
        for n in ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', '/System/Library/Fonts/Times.ttc'):
            if pathlib.Path(n).exists(): from PIL import ImageFont; f = ImageFont.truetype(n, round(size * s.px)); break
        if f: s.d.text((x * s.px, (s.h - y) * s.px), t, fill=int(v * 255), font=f, anchor='mm')
def face(s, x, y, k):
    """Brows, half-closed eyes, nose, mouth and one shaded cheek for a head about 13 cm high."""
    for d in (-1, 1): s.line([(x + d * (.012 + .009 * i) * k, y + (.018 + q) * k) for i, q in enumerate((0, .004, 0))], .85, .004); s.line([(x + d * (.010 + .011 * i) * k, y + (.031 + q) * k) for i, q in enumerate((0, .005, .001))], .5, .003)
    s.line([(x + .002 * k, y + .022 * k), (x + .006 * k, y - .006 * k), (x - .002 * k, y - .008 * k)], .5, .003); s.line([(x - .011 * k, y - .021 * k), (x, y - .024 * k), (x + .012 * k, y - .020 * k)], .75, .004); [s.line([(x + (.036 + .005 * i) * k, y + .02 * k), (x + (.022 + .005 * i) * k, y - .035 * k)], .32, .003) for i in range(3)]
def person(s, x, y, h, r, v=.75):
    """Small walker with cloak and hat."""
    w = h * r.uniform(.13, .2); s.fill([(x - w, y), (x + w, y), (x + w * .55, y + h * .8), (x - w * .55, y + h * .8)], v * r.uniform(.6, 1.1) % 1); s.oval(x, y + h * .88, h * .085, h * .10, .35, v); s.line([(x - h * .13, y + h * .95), (x + h * .13, y + h * .95)], v, h * .05); s.line([(x, y), (x + h * .55, y - h * .06)], .28, h * .05)
def coach(s, x, y, k, r):
    s.fill([(x - .16 * k, y + .10 * k), (x + .16 * k, y + .10 * k), (x + .20 * k, y + .34 * k), (x - .20 * k, y + .34 * k)], .55, .95, .008); s.fill([(x - .07 * k, y + .18 * k), (x + .07 * k, y + .18 * k), (x + .07 * k, y + .30 * k), (x - .07 * k, y + .30 * k)], .12, .9, .005)
    for d in (-.17, .17): s.oval(x + d * k, y + .06 * k, .07 * k, .07 * k, .15, .95, .012)
    for d in (.42, .60): s.fill([(x + (d - .09) * k, y + .10 * k), (x + (d + .08) * k, y + .10 * k), (x + (d + .13) * k, y + .24 * k), (x + (d + .06) * k, y + .20 * k), (x + (d - .09) * k, y + .19 * k)], .6, .95, .006); [s.line([(x + (d + q) * k, y + .12 * k), (x + (d + q * 1.2) * k, y)], .9, .01 * k) for q in (-.08, -.03, .04, .08)]
def ship(s, x, y, k, big=True):
    s.fill([(x - .34 * k, y + .13 * k), (x - .26 * k, y), (x + .24 * k, y), (x + .36 * k, y + .18 * k), (x + .22 * k, y + .10 * k), (x - .2 * k, y + .09 * k)], .72, .98, .009 * k)
    for d, h, w in ((-.14, .60, .13), (.05, .78, .17), (.21, .55, .10)): s.line([(x + d * k, y + .08 * k), (x + d * k, y + h * k)], .95, .011 * k); s.fill([(x + (d - w) * k, y + h * .42 * k), (x + (d + w) * k, y + h * .42 * k), (x + (d + w * .8) * k, y + h * .9 * k), (x + (d - w * .8) * k, y + h * .9 * k)], .13, .7, .006 * k); s.hatch([(x + d * k, y + h * .42 * k), (x + (d + w) * k, y + h * .42 * k), (x + (d + w * .8) * k, y + h * .9 * k), (x + d * k, y + h * .9 * k)], .42, .022 * k)
    s.line([(x + .05 * k, y + .78 * k), (x + .16 * k, y + .80 * k)], .9, .02 * k)
    for i in range(3): s.line([(x + (-.4 + .1 * i) * k, y - (.03 + .03 * i) * k), (x + (.4 - .06 * i) * k, y - (.03 + .03 * i) * k)], .38, .006 * k)
def water(s, x0, x1, y0, y1, r, v=.30):
    s.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v)
    for _ in range(int((x1 - x0) * (y1 - y0) * 170)): x, y, w = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(.05, .25); s.line([(x, y), (x + w * .5, y + .006), (min(x + w, x1), y)], r.choice([.10, .5, .6]), .006)
def houses(s, x0, x1, y, h, r, v=.35):
    """Row of small gabled houses with windows, back to front."""
    x = x0
    while x < x1:
        w, t = r.uniform(.12, .30), h * r.uniform(.6, 1.15); q = v * r.uniform(.4, 1.1); s.fill([(x, y), (x + w, y), (x + w, y + t), (x, y + t)], q, .8, .006); s.fill([(x - .015, y + t), (x + w + .015, y + t), (x + w * .8, y + t * 1.25), (x + w * .2, y + t * 1.25)], min(.8, q + .28), .85, .006)
        for i in range(max(1, int(w / .06))):
            for j in range(max(1, int(t / .085))): a, b = x + .022 + i * .058, y + .03 + j * .08; s.fill([(a, b), (a + .024, b), (a + .024, b + .04), (a, b + .04)], .85)
        x += w * r.uniform(.8, 1.0)
def surround(s, w, h, top, half, title, sub):
    """Painted frame of the big panels: cornice, curtains drawn aside, scrolled crown, foot with a name shield, an angel at each end."""
    c = w / 2; s.fill([(0, h - .20), (w, h - .20), (w, h + .15), (0, h + .15)], .52)
    for y, v, t in ((h - .02, .95, .02), (h - .06, .30, .018), (h - .09, .85, .012), (h - .135, .42, .03), (h - .17, .95, .016), (h - .20, .35, .012)): s.line([(0, y), (w, y)], v, t)
    s.fill([(0, 0), (w, 0), (w, .15), (0, .15)], .50); [s.line([(0, y), (w, y)], v, t) for y, v, t in ((.012, .95, .02), (.045, .3, .012), (.13, .92, .016), (.10, .35, .010))]
    for x in np.arange(.1, w, .22): s.scroll(x, .075, .04, 0, 1, .92, .008)
    for m in (0, 1):                                              # curtains: long folds from the cornice, gathered low at the side
        X = lambda x: w - x if m else x; s.fill([(X(0), h - .18), (X(1.62), h - .19), (X(1.35), h - .34), (X(.95), h - .46), (X(.62), h - .72), (X(.50), h - 1.05), (X(.44), .15), (X(0), .15)], .48, .97, .014)
        for i in range(11): t = i / 10; s.line([(X(.10 + 1.4 * t), h - .20), (X(.10 + 1.0 * t), h - .36 - .05 * t), (X(.08 + .52 * t), h - .74 + .06 * t), (X(.06 + .38 * t), h - 1.1), (X(.05 + .36 * t), .16)], (.96, .34, .55)[i % 3], .016)
        s.line([(X(.02), h - 1.02), (X(.30), h - 1.10), (X(.54), h - 1.0)], .15, .03); s.line([(X(.02), h - 1.02), (X(.30), h - 1.10), (X(.54), h - 1.0)], .95, .010)
        for x, y in ((.62, .70), (.96, .42)): s.line([(X(x), h - y + .02), (X(x), h - y - .10)], .9, .008); s.fill([(X(x - .025), h - y - .16), (X(x + .025), h - y - .16), (X(x), h - y - .09)], .85)
        a = X(.28); y = h + .0; s.fill([(a - .07, y - .02), (a + .07, y - .02), (a + .15, y - .12), (a + .05, y - .16), (a, y - .26), (a - .05, y - .16), (a - .15, y - .12)], .30, .92, .010); [s.line([(a + q, y - .05), (a + q * 1.6, y - .14)], .75, .006) for q in (-.045, -.015, .02, .05)]; [s.fill([(a + d * .07, y - .03), (a + d * .26, y + .10), (a + d * .22, y - .02), (a + d * .17, y - .12), (a + d * .07, y - .14)], .35, .95, .009) or [s.line([(a + d * .08, y - .05 - .02 * i), (a + d * (.23 - .02 * i), y + .05 - .035 * i)], .85, .005) for i in range(4)] for d in (-1, 1)]; s.oval(a, y + .03, .062, .075, .10, .92, .009); s.line([(a - .06, y + .06), (a, y + .10), (a + .06, y + .06)], .85, .025); face(s, a, y + .02, 1.); [s.oval(a + .062 * math.cos(q), y + .045 + .062 * math.sin(q), .020, .018, .62, .92, .005) for q in np.linspace(-.1, math.pi + .1, 8)]
    s.fill([(c - half - .75, h - .16), (c + half + .75, h - .16), (c + half + .6, h + .15), (c + half, h + .15), (c + half * .7, top), (c - half * .7, top), (c - half, h + .15), (c - half - .6, h + .15)], .50)
    for d in (-1, 1):
        for x, y, r, t in ((half * .92, h - .02, .17, .4), (half * .55, h + .10, .19, .2), (half * .20, h + .16, .16, 1.0), (half * 1.35, h + .02, .11, .2), (half * .70, h - .14, .12, 3.6), (half * .25, h - .10, .13, 4.2)): s.scroll(c + d * x, y, r, t if d > 0 else math.pi - t, d, .97, .022)
        for x, y in ((half * .80, h + .10), (half * .42, h + .02), (half * .62, h - .04), (half * 1.1, h - .06), (.18, h + .30), (.30, h - .02)): [s.fill([(c + d * x, y), (c + d * (x + .10 * math.cos(q) - .02 * math.sin(q)), y + .10 * math.sin(q) + .02 * math.cos(q)), (c + d * (x + .13 * math.cos(q)), y + .13 * math.sin(q)), (c + d * (x + .08 * math.cos(q) + .02 * math.sin(q)), y + .08 * math.sin(q) - .02 * math.cos(q))], .38, .97, .006) for q in (-.5, .1, .7, 1.3)]        # acanthus leaves
        for i in range(7): q = i / 6; s.line([(c + d * (.06 + .10 * i), h - .15 - .02 * (i % 2)), (c + d * (.10 + .10 * i), h - .24 + .05 * q)], .93, .02)
        s.fill([(c + d * (half + .1), h - .20), (c + d * (half + 1.2), h - .20), (c + d * (half + .9), h - .27), (c + d * (half + .5), h - .25)], .5)
    s.oval(c, h + .12, .12, .15, .12, .97, .016); s.fill([(c - .06, h + .05), (c + .06, h + .05), (c + .06, h + .19), (c - .06, h + .19)], .35, .9, .008); s.fill([(c - .58, .02), (c + .58, .02), (c + .66, .12), (c + .5, .22), (c - .5, .22), (c - .66, .12)], .07, .97, .016); s.text(c, .145, title, .072); s.text(c, .075, sub, .040)
    for d in (-1, 1): s.scroll(c + d * .72, .12, .10, 0 if d > 0 else math.pi, d, .97, .016)
def paco(px):
    """Palace square before 1755 seen from the river: our own drawing of it."""
    w, h, top, r = 7.4, 1.62, 2.02, np.random.default_rng(1755); s = Sketch(w, top, px, .10); hill = [(x, .98 + .20 * math.sin(x * .9 + .5) + .07 * math.sin(x * 2.7)) for x in np.linspace(.4, 7.4, 60)]
    for x, y, k in ((2.9, 1.32, .16), (4.6, 1.30, .22), (5.6, 1.24, .15), (6.3, 1.32, .14)): s.cloud(x, y, k, r, .20)
    s.fill([*hill, (7.4, .6), (.4, .6)], .24, .55); [houses(s, 2.9, 6.9, y, .10, r, v) for y, v in ((.99, .22), (.91, .28), (.83, .34))]; s.fill([(4.55, 1.12), (5.0, 1.12), (5.0, 1.27), (4.55, 1.27)], .34, .85); [s.fill([(4.55 + .1 * i, 1.27), (4.61 + .1 * i, 1.27), (4.61 + .1 * i, 1.30), (4.55 + .1 * i, 1.30)], .5) for i in range(5)]; s.fill([(4.70, 1.12), (4.80, 1.12), (4.80, 1.39), (4.70, 1.39)], .42, .9)
    s.fill([(.4, .52), (1.7, .56), (1.7, .72), (1.2, .70), (.8, .76), (.4, .72)], .22, .5); s.fill([(.4, .30), (7.2, .30), (7.2, .80), (2.6, .80), (1.7, .56), (.4, .52)], .08); houses(s, 3.55, 6.7, .74, .19, r, .30)
    a, b = (2.5, .52), (4.1, .73); up = lambda t, k: ((a[0] + (b[0] - a[0]) * t), (a[1] + (b[1] - a[1]) * t) + k * (.44 - .21 * t))          # long wing of the palace in perspective, two rows of windows over arches
    s.fill([up(0, 0), up(1, 0), up(1, 1), up(0, 1)], .26, .95, .01); s.fill([up(0, 1), up(1, 1), up(1, 1.22), up(0, 1.22)], .62, .95, .008)
    for i in range(22):
        t0, t1 = i / 22, (i + .55) / 22; [s.fill([up(t0 + .01, k0), up(t1, k0), up(t1, k1), up(t0 + .01, k1)], .82) for k0, k1 in ((.02, .30), (.44, .62), (.74, .90))]
    s.line([up(0, .36), up(1, .36)], .9, .010); s.line([up(0, .68), up(1, .68)], .7, .006); x0, x1, y = 1.62, 2.55, .42              # the corner tower with its dome
    s.fill([(x0, y), (x1, y), (x1, 1.0), (x0, 1.0)], .22, .97, .014); s.hatch([(x0, y), (x0 + .28, y), (x0 + .28, 1.0), (x0, 1.0)], .55, .022)
    for j, (z, q) in enumerate(((.46, .14), (.66, .13), (.84, .11))):
        for i in range(5): u = x0 + .075 + i * .175; s.fill([(u, z), (u + .085, z), (u + .085, z + q), (u + .042, z + q + .02), (u, z + q)], .85); s.line([(u - .012, z - .01), (u + .1, z - .01)], .9, .010)
        s.line([(x0 - .02, z - .035), (x1 + .02, z - .035)], .95, .014)
    s.fill([(x0 - .05, 1.0), (x1 + .05, 1.0), (x1 + .02, 1.05), (x0 - .02, 1.05)], .5, .97); d = [(x0 + .02, 1.05), (x1 - .02, 1.05), (x1 - .10, 1.15), (x1 - .27, 1.23), (2.085, 1.26), (x0 + .27, 1.23), (x0 + .10, 1.15)]; s.fill(d, .52, .97, .012); [s.line([(x0 + .06 + .16 * i, 1.05), (2.085 + (x0 + .06 + .16 * i - 2.085) * .5, 1.23)], .92, .008) for i in range(6)]
    for _ in range(46): x = r.uniform(2.2, 6.4); y = r.uniform(.40, .70); person(s, x, y, .055 + (.72 - y) * .30, r)
    for i in range(18): person(s, 4.3 + .055 * i + .02 * (i % 2), .60 - .012 * (i % 3), .10, r, .85)
    for x, y, k in ((3.1, .47, .62), (5.3, .45, .7), (5.9, .60, .42), (4.4, .69, .34)): coach(s, x, y, k, r)
    water(s, .4, 7.0, .14, .33, r, .42); s.fill([(2.7, .33), (4.9, .33), (4.9, .37), (2.7, .37)], .25, .9, .008); [ship(s, x, .19, k) for x, k in ((2.0, .34), (5.6, .36), (6.35, .30))]
    for x in (3.0, 3.5, 4.1, 4.6): s.fill([(x - .10, .22), (x + .10, .22), (x + .14, .26), (x - .14, .26)], .75, .97, .008); [person(s, x + q, .25, .10, r) for q in (-.05, .04)]
    surround(s, w, h, top, 1.05, 'TERREIRO DO PAÇO', 'NO PRINCIPIO DO SECVLO XVIII'); return s
def soldier(s, x, y, k, r, face=1, arm='spear', v=.55):
    """Man in mail with helmet, tunic and shield, about k metres tall; drawn simply, in our own way."""
    X = lambda a, b: (x + face * a * k, y + b * k); L_ = lambda pts, q, w: s.line([X(*p) for p in pts], q, w * k); lean = r.uniform(-.02, .06); st = r.uniform(.10, .17)
    for d, q in ((-st, .62), (st * 1.15, .50)): s.fill([X(d - .035, 0), X(d + .055, 0), X(d * .4 + .055, .42), X(d * .4 - .05, .42)], q, .95, .008 * k); s.fill([X(d - .035, 0), X(d + .11, 0), X(d + .06, .045), X(d - .03, .045)], .8)
    s.line([X(-.2, -.012), X(.5, -.02)], .35, .03 * k); t = [X(-.17, .34), X(.17, .34), X(.13 + lean, .62), X(.14 + lean, .79), X(-.10 + lean, .80), X(-.12, .60)]; s.fill(t, v * .5, .97, .011 * k); s.hatch([X(-.17, .34), X(-.02, .34), X(.0 + lean, .80), X(-.10 + lean, .80)], .75, .022 * k, .3 * face, .008 * k); [s.line([X(q, .35), X(q * .7 + lean * .5, .56)], .8, .007 * k) for q in (-.1, -.03, .05, .11)]; L_([(-.125, .585), (.135, .60)], .97, .03)
    hx = lean + .02; s.oval(*X(hx, .875), .055 * k, .068 * k, .10, .95, .008 * k); s.fill([X(hx - .072, .885), X(hx + .072, .885), X(hx + .052, .96), X(hx, 1.0), X(hx - .052, .96)], .60, .98, .009 * k); L_([(hx + .02, .885), (hx + .025, .85)], .95, .012); s.fill([X(hx - .06, .83), X(hx + .05, .82), X(hx + .09, .78), X(hx - .09, .78)], .55, .9, .006 * k)
    if arm == 'bow': L_([(lean, .74), (.17, .73), (.36, .76)], .85, .055); L_([(lean, .74), (-.13, .72), (.04, .775)], .85, .05); b = [(.34 + .06 * math.cos(q), .76 + .24 * math.sin(q)) for q in np.linspace(-1.5, 1.5, 11)]; L_(b, .97, .016); L_([b[0], (.05, .775), b[-1]], .8, .006); L_([(.02, .775), (.50, .765)], .95, .009)
    elif arm == 'sword': L_([(lean, .75), (.17, .84), (.25, .97)], .85, .06); L_([(.235, .95), (.40, 1.32)], .97, .024); L_([(.237, .96), (.40, 1.31)], .2, .008); L_([(.18, 1.0), (.31, .94)], .97, .018)
    elif arm == 'flag': L_([(.18, .05), (.22, 1.55)], .95, .02); s.fill([X(.22, 1.52), X(.62, 1.48), X(.58, 1.30), X(.64, 1.12), X(.22, 1.14)], .10, .95, .010 * k); L_([(.42, 1.50), (.42, 1.13)], .8, .05); L_([(.22, 1.32), (.60, 1.31)], .8, .05); L_([(lean, .74), (.2, .72)], .85, .055)
    else: L_([(lean, .74), (.12, .62), (.22, .70)], .85, .055); L_([(.05, .30), (.42, 1.38)], .95, .014); s.fill([X(.40, 1.33), X(.45, 1.36), X(.47, 1.50)], .85)
    if arm != 'bow': c = -.13; s.fill([X(c - .11, .76), X(c, .80), X(c + .11, .76), X(c + .09, .52), X(c, .38), X(c - .09, .52)], .34, .98, .013 * k); L_([(c, .78), (c, .41)], .85, .02); L_([(c - .10, .66), (c + .10, .66)], .85, .02)
def castle(px):
    """The siege of 1147: ships on the river, men with ladders and bows before the walls. Simple scene of our own."""
    w, h, top, r = 7.7, 1.72, 2.10, np.random.default_rng(1147); s = Sketch(w, top, px, .07)
    for x, y, k in ((1.9, 1.28, .20), (3.1, 1.22, .24), (4.3, 1.30, .20)): s.cloud(x, y, k, r, .26)
    s.fill([(.4, .92), (1.1, 1.02), (2.0, .98), (2.9, 1.05), (3.9, .96), (4.9, .93), (4.9, .8), (.4, .8)], .36, .6); water(s, .4, 5.0, .62, .90, r, .26); [ship(s, x, y, k) for x, y, k in ((1.25, .72, .50), (2.15, .78, .36), (3.0, .74, .44), (3.75, .80, .28))]
    s.fill([(.4, .15), (7.3, .15), (7.3, .62), (5.0, .66), (4.0, .58), (2.6, .62), (1.4, .56), (.4, .60)], .10, .5)
    for _ in range(60): x, y = r.uniform(.6, 7), r.uniform(.17, .52); q = r.uniform(.1, .4); s.line([(x, y), (x + q * .5, y + .015), (x + q, y)], r.uniform(.25, .5), .008)
    def tower(x0, x1, y0, y1, v):
        s.fill([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], v, .97, .014); n = max(3, round((x1 - x0) / .13)); q = (x1 - x0) / n; [s.fill([(x0 + i * q, y1), (x0 + (i + .58) * q, y1), (x0 + (i + .58) * q, y1 + .08), (x0 + i * q, y1 + .08)], v + .06, .95, .008) for i in range(n)]
        for j, y in enumerate(np.arange(y0 + .085, y1, .085)): s.line([(x0, y), (x1, y)], .62, .006); [s.line([(x, y - .085), (x, y)], .62, .006) for x in np.arange(x0 + .06 + .07 * (j % 2), x1, .15)]
        s.hatch([(x0, y0), (x0 + (x1 - x0) * .3, y0), (x0 + (x1 - x0) * .3, y1), (x0, y1)], .72, .024)
    tower(5.35, 7.3, .50, 1.12, .20); tower(4.95, 5.45, .46, 1.30, .28); tower(6.35, 6.95, .46, 1.36, .28); s.fill([(5.72, .50), (6.08, .50), (6.08, .82), (5.90, .93), (5.72, .82)], .90, .97, .014); [s.line([(5.72 + .09 * i, .50), (5.72 + .09 * i, .86)], .5, .008) for i in range(1, 4)]
    for x in (5.15, 6.6): s.fill([(x, .95), (x + .06, .95), (x + .06, 1.12), (x, 1.12)], .92)
    for x, y in ((5.55, 1.13), (5.95, 1.13), (6.2, 1.13), (5.12, 1.32), (6.55, 1.38)): soldier(s, x, y - .12, .30, r, -1, r.choice(['spear', 'bow'])); s.fill([(x - .08, y - .13), (x + .08, y - .13), (x + .08, y + .0), (x - .08, y + .0)], .26)
    for x, d in ((4.72, .30), (6.02, .22)): [s.line([(x + q, .36), (x + q + d, 1.20)], .95, .014) for q in (0, .11)]; [s.line([(x + d * t, .36 + .84 * t), (x + d * t + .11, .36 + .84 * t)], .9, .010) for t in np.linspace(.06, .95, 12)]
    soldier(s, 4.86, .66, .34, r, 1, 'sword'); soldier(s, 6.14, .60, .32, r, 1, 'spear')
    for i in range(16): soldier(s, .75 + .17 * i + r.uniform(-.03, .03), .47 + .03 * (i % 3), .30, r, 1, r.choice(['spear', 'spear', 'flag', 'sword']), .7)
    for x, y, k, a in ((1.05, .24, .62, 'spear'), (1.62, .20, .70, 'flag'), (2.25, .22, .66, 'bow'), (2.85, .20, .72, 'spear'), (3.42, .23, .64, 'bow'), (4.15, .19, .86, 'sword'), (5.2, .22, .60, 'spear'), (5.75, .20, .62, 'bow')): soldier(s, x, y, k, r, 1, a)
    s.fill([(6.3, .24), (6.95, .22), (7.0, .32), (6.7, .38), (6.4, .34)], .5, .95, .012); s.oval(6.24, .30, .05, .05, .3, .95); s.oval(6.75, .20, .16, .06, .45, .95, .012)
    surround(s, w, h, top, 1.1, 'CONQVISTA DE LISBOA', 'EM 1147'); return s
def oval(px):
    """Saint Lucy with palm and dish in a scrolled frame."""
    w, h, r = 1.44, 2.34, np.random.default_rng(13); s = Sketch(w, h, px, .48); c, m = w / 2, h / 2; a = np.linspace(0, math.tau, 48)[:-1]; s.fill([(c + .47 * math.cos(t), m + .10 + .74 * math.sin(t)) for t in a], .10, .97, .03); s.cloud(c - .15, m + .55, .17, r, .24); s.cloud(c + .2, m + .3, .15, r, .20); s.cloud(c, m - .35, .24, r, .30)
    X = lambda x, y: (c + x, m - .52 + y); s.fill([X(-.20, 0), X(.20, 0), X(.16, .45), X(.10, .82), X(-.10, .82), X(-.17, .45)], .20, .95, .014); s.hatch([X(-.20, 0), X(-.04, 0), X(-.03, .82), X(-.10, .82), X(-.17, .45)], .72, .022, .15)
    for q in np.linspace(-.15, .16, 7): s.line([X(q, .01), X(q * .75 + .01, .40), X(q * .5, .60)], .75, .009)
    s.fill([X(.02, .82), X(.13, .80), X(.27, .45), X(.25, .05), X(.17, .02), X(.13, .50)], .62, .97, .012); s.line([X(-.09, .56), X(.11, .58)], .95, .022); s.oval(*X(0, .95), .062, .08, .07, .95, .009); s.fill([X(-.08, .93), X(-.075, 1.02), X(0, 1.06), X(.075, 1.02), X(.09, .84), X(.055, .90), X(.05, 1.0), X(-.05, 1.0)], .62, .95, .008); face(s, c, m + .43, 1.1)
    t = np.linspace(0, math.tau, 24); s.line([X(.13 * math.cos(b), .98 + .13 * math.sin(b)) for b in t], .55, .010); s.line([X(.08, .74), X(.20, .60), X(.05, .62)], .30, .045); s.oval(*X(.02, .645), .075, .022, .15, .95, .010); [s.oval(*X(.02 + d, .655), .014, .011, .05, .95, .005) for d in (-.025, .025)]; s.line([X(-.09, .74), X(-.19, .58), X(-.22, .70)], .30, .042); s.line([X(-.22, .52), X(-.27, 1.12)], .9, .012); [s.line([X(-.25 - .003 * i, .74 + .055 * i), X(-.25 + d * (.09 - .008 * i), .82 + .055 * i)], .85, .010) for i in range(7) for d in (-1, 1)]
    for d in (-1, 1):
        for x, y, q, t_ in ((.52, .62, .15, .5), (.58, .22, .13, 1.2), (.56, -.18, .15, 5.6), (.50, -.52, .17, 5.2), (.30, .92, .16, 1.2), (.28, -.86, .15, 4.6), (.10, 1.02, .10, 1.6), (.13, -1.0, .09, 4.4), (.60, .45, .08, 3), (.60, -.02, .08, 3.4)): s.scroll(c + d * x, m + y, q, t_ if d > 0 else math.pi - t_, d, .97, .021)
    s.fill([(c - .24, m - .94), (c + .24, m - .94), (c + .27, m - .78), (c - .27, m - .78)], .08, .97, .014); s.text(c, m - .86, 'S. LVZIA', .085); return s
def small(px):
    """Small street picture: boats on the river in a plain leafy border."""
    w, h, r = 1.96, 1.40, np.random.default_rng(5); s = Sketch(w, h, px, .6); s.fill([(.16, .16), (w - .16, .16), (w - .16, h - .16), (.16, h - .16)], .08, .97, .02); s.cloud(.7, 1.05, .15, r); s.cloud(1.4, 1.0, .12, r); s.fill([(.16, .70), (.6, .80), (1.1, .74), (1.8, .82), (1.8, .6), (.16, .6)], .35, .6); houses(s, .9, 1.75, .70, .08, r); water(s, .165, w - .165, .165, .66, r, .28); ship(s, .62, .34, .62); ship(s, 1.35, .44, .42)
    for x in np.arange(.08, w, .15): [s.scroll(x, y, .05, 0, 1, .95, .009) for y in (.08, h - .08)]
    for y in np.arange(.2, h - .1, .15): [s.scroll(x, y, .05, 1.5, 1, .95, .009) for x in (.08, w - .08)]
    return s
def glaze(s, W_, H_, seed, cell=.14):
    """Brush drawing to fired tiles: uneven lines, cobalt that pools, every tile fired and laid a little differently, pale joints, chips down to the clay."""
    r = np.random.default_rng(seed); W_, H_ = 2 * W_, 2 * H_; im = s.im.resize((W_, H_), Image.LANCZOS); a = np.asarray(im, np.float32)[::-1] / 255; h, w = a.shape; ny, nx = max(1, round(s.h / cell)), max(1, round(s.w / cell)); y, x = np.mgrid[0:h, 0:w]; ty, tx = np.minimum(y * ny // h, ny - 1), np.minimum(x * nx // w, nx - 1); jit = r.integers(-2, 3, (2, ny, nx)); n1, n2, n3 = noise(r, h, w, 1.5, 8), noise(r, h, w, 1.5, 8), noise(r, h, w, 1.1, 10)
    a = a[np.clip(y + jit[0][ty, tx] + (1.1 * n1).astype(int), 0, h - 1), np.clip(x + jit[1][ty, tx] + (1.1 * n2).astype(int), 0, w - 1)]; a = np.clip(a * (1 + .16 * n3 + .10 * noise(r, h, w, .9, 30, 1, 3)) * r.normal(1, .06, (ny, nx))[ty, tx] + .010 * n3, 0, 1)
    stops = [0, .12, .35, .65, 1.]; cols = np.array([hexc(c) for c in ('e6e4dc', 'c6d2e2', '86a5d9', '4470bd', '213d8a')]); c = np.stack([np.interp(a, stops, cols[:, k]) for k in range(3)], 2) * r.normal(1, .018, (ny, nx))[ty, tx][..., None]; fy, fx = (y + .5) * ny / h % 1, (x + .5) * nx / w % 1; d = np.minimum(np.minimum(fy, 1 - fy) * s.h / ny, np.minimum(fx, 1 - fx) * s.w / nx) + .0006 * n1
    chip = smooth(.012, .009, d + .004 * np.abs(n3)) * smooth(2.0, 2.3, noise(r, h, w, 1.6, 6)); c = mix(c, 'b39a78', .8 * chip); joint = smooth(.0032, .0016, d); c = mix(c, 'c8c4b8', .80 * joint * np.clip(.75 + .25 * n1, .2, 1)); craze = smooth(1.9, 2.5, noise(r, h, w, .8, 60)); c = mix(c, '9c9383', .16 * craze); hgt = -.0016 * joint - .0015 * chip + (fy - .5) * r.normal(0, .0007, (ny, nx))[ty, tx] + (fx - .5) * r.normal(0, .0007, (ny, nx))[ty, tx]; half = lambda q: (q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]) / 4; return half(c), half(hgt)        # painted at double size, so brush lines keep soft edges
def tiles():
    N = 2048; sheet, H = np.full((N, N, 3), .8, np.float32), np.zeros((N, N), np.float32)
    for f, (s0, s1, t0, t1), seed in ((paco, (0, 1, .72, 1), 1), (castle, (0, 1, .44, .72), 2), (oval, (0, .22, 0, .42), 3), (small, (.25, .55, .10, .42), 4)):   # the same places as SHEET in church.py
        x0, x1, y0, y1 = (round(v * N) for v in (s0, s1, t0, t1)); s = f(560); c, h = glaze(s, x1 - x0, y1 - y0, seed); sheet[y0:y1, x0:x1], H[y0:y1, x0:x1] = c, h
    save(sheet, 'azulejo_c', 86); save(normal(H, 7.4), 'azulejo_n', 72)
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True)
    for f in sys.argv[1:] or ('stone', 'plaster', 'step', 'tiles'): globals()[f](); print('painted', f)
