# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures by rule, no photo pixels -> tex/*.webp.   $U parts/cebolas/paint.py [square lawn tile bicos]"""
import importlib.util, sys
import numpy as np
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; TEX = HERE / 'tex'
_s = importlib.util.spec_from_file_location('castle_paint', HERE.parent / 'castle/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
nd, step, rgb = P.nd, P.step, P.rgb
def save(name, a, q=80): im = Image.fromarray((np.clip(a, 0, 1)[::-1]*255 + .5).astype('u1')); im.save(TEX / f'{name}.webp', quality=q, method=4); print(name, im.size, (TEX / f'{name}.webp').stat().st_size//1000, 'kB mean', (a.reshape(-1, a.shape[-1]).mean(0)[:3]*255).round())
def both(name, c, z, k, strength=1.): save(name + '_c', P.shade(c, z, k)); n = P.slopes(z.astype('f4'), k, strength); save(name + '_n', (n[::2, ::2] + n[1::2, ::2] + n[::2, 1::2] + n[1::2, 1::2])/4, 80)
def field(N, r, s): a = nd.gaussian_filter(r.normal(size=(N, N)).astype('f4'), s, mode='wrap'); return (a - a.mean())/a.std()
def square():
    """The square of 2018, 6 x 6 m (ceb-a1427): rosy stone slabs with pale ones strewn in, rows 50 cm, joints of a few mm, each slab its own tone."""
    N, S = 1536, 6.; k = N/S; r = np.random.default_rng(61); y, x = (np.mgrid[0:N, 0:N] + .5)/k; row = (y/.5).astype(int); off = r.uniform(0, 1., 12)[row]; L = 1.; i = np.floor((x + off)/L).astype(int) % 6; fx = (x + off) % L; e = np.minimum(np.minimum(fx, L - fx), np.minimum(y % .5, .5 - y % .5)); idn = row*6 + i
    tone = r.normal(0, .045, 72)[idn][..., None]; warm = r.normal(0, .010, 72)[idn][..., None]; g, s, b = field(N, r, 1.1), field(N, r, 7), field(N, r, 90); pale = (r.random(72) < .24)[idn][..., None]; c = np.where(pale, rgb('cdc7ba'), rgb('b5a393'))*(1 + tone + .035*g[..., None] + .03*s[..., None])*(1 + warm*np.array([1, 0, -1])); d = np.clip(.16*step(b, .1, 1.6) + .35*step(.03 - e + .008*s, 0, .03), 0, .6)[..., None]; c = c*(1 - d) + c*rgb('8a806f')*1.2*d
    j = step(.005 + .001*s - e, 0, .002)[..., None]; both('square', c*(1 - j) + rgb('5d564a')*j, r.normal(0, .0008, 72)[idn] + .0004*g - .003*j[..., 0], k)
def setts():
    """Comercio's setts in rows (3.2 m), their few very dark and very pale stones calmed so that the picture does not repeat: pale worn grey for the square (a1434), mid grey for the road (c997)."""
    a = np.asarray(Image.open(HERE.parent / 'comercio/tex/sett_c.webp').convert('RGB'), 'f4')[::-1]/255; g = a.mean(-1); soft = nd.gaussian_filter(g, 14, mode='wrap'); joint = step(.20 - g, 0, .08)[..., None]
    for name, to, keep in (('pale', '8d8b86', .5), ('road', '716f6b', .6)): c = rgb(to)*(1 + ((g - soft)/g.mean()*keep + (soft/g.mean() - 1)*.35)[..., None]); save(name + '_c', c*(1 - .45*joint), 84)
def lawn():
    """Mown grass, 3 x 3 m, blades of many greens, a few dry spots."""
    N, S = 1024, 3.; r = np.random.default_rng(62); n = 60000; c = np.zeros((N, N, 3), 'f4') + rgb('2f3d1c'); from PIL import ImageDraw; im = Image.fromarray((c*255).astype('u1')); d = ImageDraw.Draw(im); G = ['4d6429', '5b7431', '6a8239', '435a24', '7a8a45', '8c8f55']
    dry = field(N, r, 60)
    for q in range(n):
        x, y = r.uniform(0, N, 2); a = r.uniform(0, 6.28); L = r.uniform(6, 16); f = .5 + .65*q/n; w = r.integers(0, 6) if dry[int(y), int(x)] > .9 else r.integers(0, 5) if r.random() < .3 else r.integers(0, 4); h = G[w]; col = tuple(int(int(h[i:i + 2], 16)*f) for i in (0, 2, 4))
        for ox in ((0, N, -N) if not 20 < x < N - 20 else (0,)):
            for oy in ((0, N, -N) if not 20 < y < N - 20 else (0,)): d.line([x + ox, y + oy, x + ox + L*np.cos(a), y + oy + L*np.sin(a)], fill=col, width=2)
    a = np.asarray(im, 'f4')/255*(1 + .05*field(N, r, 40))[..., None]; save('lawn_c', a, 76); save('lawn_n', P.slopes(nd.gaussian_filter(a.mean(-1), 1.2, mode='wrap').astype('f4')*.03, N/S)[::2, ::2], 76)
def tile():
    """Roof of clay tiles, 2 x 2 m: rolls 20 cm wide run along v, rows of 33 cm overlap."""
    N, S = 768, 2.; k = N/S; r = np.random.default_rng(63); y, x = (np.mgrid[0:N, 0:N] + .5)/k; u, v = (x/.2) % 1, (y/(1/3)) % 1; i, j = (x/.2).astype(int), (y/(1/3)).astype(int); z = .035*np.abs(np.sin(np.pi*u)) + .018*(1 - v); t = r.normal(0, .10, (6, 10))[j % 6, i % 10][..., None]; old = step(field(N, r, 22), .2, 1.5)[..., None]
    c = rgb('a2694c')*(1 + t + .06*field(N, r, 2)[..., None]); c = c*(1 - .45*old) + rgb('6d6152')*.45*old; dark = np.clip(1 - 2.6*np.abs(np.sin(np.pi*u)), 0, 1)[..., None]*.55 + step(.10 - v, 0, .06)[..., None]*.45; both('tile', c*(1 - np.clip(dark, 0, .75)), z, k)
def bicos():
    """Weathered limestone of the points, 2.4 x 2.4 m: fine pits, grey lichen, no joints (each point is a stone)."""
    N, S = 768, 2.4; r = np.random.default_rng(64); g, s, b = field(N, r, .9), field(N, r, 5), field(N, r, 40); pit = step(field(N, r, 1.6), 1.7, 2.4); d = np.clip(.45*step(b, .3, 1.8) + .15*step(s, .6, 1.8), 0, .6)[..., None]
    c = rgb('c0b2a4')*(1 + .04*g[..., None] + .05*s[..., None]); c = c*(1 - d) + rgb('85806f')*d; both('bicos', c*(1 - .35*pit[..., None]), .0009*g + .0016*s - .004*pit, N/S)
def carve():
    """Carved leaf work, 1.6 x 1.6 m: four mirrored bands of 40 cm with curling stems and leaves, dark in the hollows."""
    N, S = 1024, 1.6; r = np.random.default_rng(65); n = N//8; y, x = np.mgrid[0:N, 0:n]/float(N); z = np.zeros((N, n), 'f4')
    for k in range(13):      # curls: a spiral of round knobs on each side of the middle stem, ending in a leaf
        cy, side, R = (k + .5)/13, .062, .034
        for i in range(26): a = i*.42 + (k % 2)*3.1; q = R*(1 - i/30); d = np.hypot(x - side - q*np.cos(a), ((y - cy - q*np.sin(a)*1.05 + .5) % 1) - .5); z = np.maximum(z, np.clip(1 - (d/(.0085 + .004*(i % 5 == 0)))**2, 0, 1)*(.7 + .3*(i % 5 == 0)))
        for a in np.linspace(.2, 2.9, 5): d = np.hypot(x - .02 - .03*np.sin(a), ((y - cy - .035*np.cos(a) + .5) % 1) - .5); z = np.maximum(z, .75*np.clip(1 - (d/.010)**2, 0, 1))
    z = np.maximum(z, np.clip(1 - (x/.010)**2, 0, 1)); z = np.maximum(z, np.where(x > .114, .9, 0)); z = np.concatenate([z[:, ::-1], z], 1); z = np.tile(z, (1, 4)); z = nd.gaussian_filter(z.astype('f4'), 1.6, mode='wrap')*(1 + .12*field(N, r, 5)) + .06*field(N, r, 3); g = field(N, r, 1.2)
    h = np.clip(z, 0, 1)[..., None]; c = rgb('cbc3b7')*(.60 + .47*h**.7)*(1 + .05*g[..., None])*(1 + .10*field(N, r, 30)[..., None]*(1 - h)); both('carve', c, z*.030, N/S)
def church():
    """Old cream limestone of the church front (ceb-c973), 4.2 x 4.2 m: courses of 30 to 42 cm, stones of uneven length, joints mostly worn shut, warm and grey stones mixed."""
    N, S = 1024, 4.2; r = np.random.default_rng(66); yy, xx = np.mgrid[0:N, 0:N]*S/N; w = .005*field(N, r, 26); y, x = yy + w, xx + .005*field(N, r, 30); h = r.uniform(.30, .42, 12); h *= S/h.sum(); top = np.r_[0, np.cumsum(h)]
    tone, warm, edge = np.zeros((N, N)), np.zeros((N, N)), np.full((N, N), 9.)
    for k in range(12):
        L = r.uniform(.45, 1.15, 5); L *= S/L.sum(); c = np.r_[0, np.cumsum(L)]; o = r.uniform(0, S); m = (y % S >= top[k]) & (y % S < top[k + 1]); q = (x[m] + o) % S; i = np.clip(np.searchsorted(c, q, 'right') - 1, 0, 4)
        tone[m], warm[m] = r.normal(0, .028, 5)[i], r.normal(0, .5, 5)[i]; edge[m] = np.minimum(np.minimum(q - c[i], c[i + 1] - q), np.minimum(y[m] % S - top[k], top[k + 1] - y[m] % S))
    g, f, b = field(N, r, 1.), field(N, r, 7), field(N, r, 60); open_ = step(field(N, r, 22), -.2, 1.6); joint = np.clip(1 - edge/.009, 0, 1)*(.25 + .75*open_); pit = step(field(N, r, 1.8), 2.5, 3.1)
    c = rgb('dbd0bc')*(1 + tone + .018*g + .012*f + .04*b)[..., None]*(1 + warm[..., None]*np.array([.010, 0, -.028])); d = np.clip(.16*step(b + .25*f, .8, 2.4), 0, .4)[..., None]; c = c*(1 - d) + rgb('a59b87')*d
    both('church', c*(1 - .30*joint - .25*pit)[..., None], .0004*g + .0003*f + .0008*tone/.028 - .0030*joint - .003*pit, N/S)
if __name__ == '__main__': TEX.mkdir(exist_ok=True); [globals()[k]() for k in sys.argv[1:] or ('square', 'setts', 'lawn', 'tile', 'bicos', 'carve', 'church')]
