# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the riverside ground: smaller copies of parts/cais_do_sodre/tex (512 points), and two of our own: bank (irregular pale slabs with dark joints) and track (ballast with sleepers).      ./run.sh tex.py"""
import pathlib, numpy as np
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
HERE = pathlib.Path(__file__).resolve().parent; SRC = HERE.parent/'cais_do_sodre/tex'; OUT = HERE/'tex'; OUT.mkdir(exist_ok=True)
def save(name, rgb, h=None, strength=2., q=82):
    Image.fromarray(np.clip(rgb*255, 0, 255).astype('u1')).save(OUT/f'{name}_b.webp', quality=q, method=6)
    if h is not None: gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*strength; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0))*strength; n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n*.5 + .5)*255).astype('u1')).save(OUT/f'{name}_n.webp', quality=q, method=6)
def soft(n, s, seed, k=1): r = np.random.default_rng(seed); a = gaussian_filter(r.normal(size=(n, n)), s, mode='wrap'); return a/a.std()*k
def cells(n, k, seed, jitter=.42):      # wrapping cells: distance to the border between two stones (points), number of the stone
    r = np.random.default_rng(seed); g = (np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + .5 + r.uniform(-jitter, jitter, (k*k, 2)))*n/k; p = np.concatenate([g + [i*n, j*n] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    y, x = np.mgrid[:n, :n]; q = np.c_[x.ravel(), y.ravel()] + np.c_[soft(n, 7, seed + 1, 1.6).ravel(), soft(n, 7, seed + 2, 1.6).ravel()]; d, i = cKDTree(p).query(q, 2); a, b = p[i[:, 0]], p[i[:, 1]]; e = np.abs(((q - (a + b)/2)*(b - a)).sum(1))/np.linalg.norm(b - a, axis=1); return e.reshape(n, n), (i[:, 0] % (k*k)).reshape(n, n)
def bank(n=1024, k=6):      # 4.2 m
    e, i = cells(n, k, 5); r = np.random.default_rng(9); tone = r.uniform(.78, 1.08, k*k)[i]; warm = r.uniform(-.02, .03, k*k)[i]; stone = .70*tone*(1 + .05*soft(n, 2, 3) + .06*soft(n, 22, 4)); joint = np.clip((e - 5 - 2*soft(n, 5, 6))/7, 0, 1)
    rgb = np.stack([stone + warm*.5 + .01, stone, stone - warm*.6 - .03], -1); dark = np.array([.13, .125, .11]); rgb = dark + (rgb - dark)*joint[..., None]; save('bank', rgb, gaussian_filter(np.clip(e/22, 0, 1)**.5*7 + .8*soft(n, 3, 7), 1.2), .55)
def track(n=1024):      # 3.6 m along (6 sleepers of 0.6 m), 3.6 m across; the sleeper is 2.6 m long; along = up in the picture
    e, i = cells(n, 62, 21, .48); r = np.random.default_rng(3); tone = r.uniform(.45, 1.15, 62*62)[i]; s = .30*tone*np.clip(.35 + e/7, 0, 1); rgb = np.stack([s*1.08 + .02, s, s*.9], -1); h = np.clip(e/8, 0, 1)*2.4*tone
    y, x = np.mgrid[:n, :n]/n*3.6; d = np.abs((y % .6) - .3); a = np.abs(x - 1.8); wob = .012*soft(n, 9, 8); on = np.clip((.125 + wob - d)/.02, 0, 1)*np.clip((1.3 + wob - a)/.02, 0, 1)
    c = (.47 + .035*soft(n, 3, 11) + .03*soft(n, 30, 12)); sl = np.stack([c*1.02, c*.99, c*.93], -1); rust = np.exp(-((a - .834)/.17)**2)[..., None]; rgb = rgb*(1 - on[..., None]) + sl*on[..., None]; rgb = rgb*(1 - .45*rust) + np.array([.23, .15, .10])*.45*rust
    save('track', rgb, gaussian_filter(h*(1 - on) + 5*on, .8), .5)
def fence(w=512, h=384):      # 2.5 x 1.9 m: post at the left edge, three rails, thin mesh between
    X, Y = np.meshgrid((np.arange(w) + .5)/w*2.5, (np.arange(h) + .5)/h*1.9); post = (X < .035) | (X > 2.465); rail = np.minimum(np.abs(Y - .06), np.minimum(np.abs(Y - .98), np.abs(Y - 1.84))) < .024; wire = (np.abs(X/.1 % 1 - .5) > .455) | (np.abs(Y/.1 % 1 - .5) > .455)
    im = np.zeros((h, w, 4), 'u1'); im[..., :3] = np.where((post | rail)[..., None], 132, 118); im[..., 3] = np.where(post | rail, 255, np.where(wire, 200, 0)); Image.fromarray(im).save(OUT/'fence_b.webp', lossless=True, exact=True)
def ribs(n=128):      # container side: four ribs in 1.12 m, a little dirt
    x = np.arange(n)/n*4 % 1; h = np.clip((np.abs(x - .5) - .14)/.1, 0, 1); h = np.repeat(h[None], n, 0); c = .80 + .12*h + .035*soft(n, 4, 2); save('ribs', np.stack([c, c*.995, c*.985], -1), h*4, .8)
def yard(n=1024):      # concrete yard, 16 m: 16 slabs of 4 m, each poured in its own tone, dark joints, a few oil marks
    c = np.asarray(Image.open(SRC/'concrete_c.webp').convert('L').resize((n//4, n//4), Image.LANCZOS))/255.; c = np.tile(c/c.mean(), (4, 4)); r = np.random.default_rng(4); y, x = np.mgrid[:n, :n]/(n/4); k = (y.astype(int)*4 + x.astype(int)); e = np.minimum(np.abs(x - np.round(x)), np.abs(y - np.round(y)))*4
    v = .86*c*r.uniform(.93, 1.05, 16)[k]*(1 + .025*soft(n, 40, 5) + .012*soft(n, 6, 6))*(1 - .10*np.exp(-(e/.10)**2)); v *= 1 - .20*np.clip(soft(n, 14, 7) - 2.1, 0, 1); v = np.where(e < .018, v*.45, v); save('yard', np.stack([v, v*.995, v*.975], -1), gaussian_filter(np.where(e < .02, 0., 2.) + .25*soft(n, 1.2, 8), .7), .45)
def plaster(n=512):      # painted plaster: the picture of parts/buildings made white and without its clouds (they repeat as diamonds every 4 m on a long front), the colour comes from the house
    P = HERE.parent/'buildings/tex'; c = np.asarray(Image.open(P/'plaster_c.webp').convert('RGB').resize((n, n), Image.LANCZOS))/255.; g = (c/gaussian_filter(c, (14, 14, 0), mode='wrap')).mean(2); c = (.965*(1 + .5*(g - 1)))[..., None].repeat(3, 2); save('plaster', c); Image.open(P/'plaster_n.webp').convert('RGB').resize((n, n), Image.LANCZOS).save(OUT/'plaster_n.webp', quality=78, method=6)
if __name__ == '__main__':
    for f in ('asphalt', 'concrete', 'gravel', 'grass', 'slabs', 'cobble'):
        for a, b in (('c', 'b'), ('n', 'n')): Image.open(SRC/f'{f}_{a}.webp').convert('RGB').resize((512, 512), Image.LANCZOS).save(OUT/f'{f}_{b}.webp', quality=78, method=6)
    for a, b in (('color', 'b'), ('normal', 'n')): Image.open(HERE.parent/f'calcada_square/tex/field_{a}.webp').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(OUT/f'paving_{b}.webp', quality=74, method=6)          # small limestone paving of Rossio, 7.2 m
    for a, b in (('c', 'b'), ('n', 'n')): Image.open(HERE.parent/f'maat/tex/brick_{a}.webp').convert('RGB').resize((512, 512), Image.LANCZOS).save(OUT/f'brick_{b}.webp', quality=74, method=6)          # 1.44 m
    bank(); track(); fence(); ribs(); yard(); plaster()
    print({p.name: round(p.stat().st_size/1e3) for p in sorted(OUT.glob('*.webp'))})
