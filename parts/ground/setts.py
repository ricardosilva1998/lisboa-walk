# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Setts drawn by rule, no photo in them; _c or _b = colour (sRGB), _n = bumps (y up). One tile is 3 m x 3 m, rows run across the picture.
  tex/worn_c, worn_n: old, large and uneven, grey-brown, for lanes, yards, between rails: set a darker material colour there.   tex/basalt_b, basalt_n: small even cubes of about 11 cm, dark blue-grey, for the narrow streets of the Baixa and gutters (photos baixa-grid 503, 504, 928)
  tex/pale_c, pale_n: small pale limestone cubes of about 9 cm laid diagonally, thin sunken dark joints, for promenades and squares (photos riverside 1558, 1804)
  tex/square_c, square_n: small, nearly square stones of about 9 cm in rows, warm yellow-cream with single brown ones (photos cais-do-sodre 24, 27)
  tex/mixed_c, mixed_n: uneven rounded stones of about 12 cm, two thirds black, one third cream and brown, sandy joints, for the lanes of Mouraria (photo martim-moniz 403)
Run and self-check: uv run -q --with numpy --with scipy --with pillow python parts/ground/setts.py [name ...]"""
import pathlib, sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
OUT = pathlib.Path(__file__).resolve().parent/'tex'; N, SIZE = 1024, 3.
# rows, uneven height, uneven length, length to height, gap in m, colours (linear) with their shares, change of tone, moss, rounding in m
KIND = dict(worn=(22, (.72, 1.3), (.62, 1.45), 1.12, (.002, .007), ((.205, .190, .168), (.180, .150, .118), (.12, .118, .115), (.31, .28, .235)), (.46, .37, .11, .06), (.74, 1.24), 1., .030),
            basalt=(27, (.92, 1.08), (.82, 1.2), 1.0, (.001, .005), ((.066, .072, .082), (.090, .094, .101), (.052, .055, .062), (.150, .146, .138)), (.50, .32, .15, .03), (.80, 1.22), .15, .022),
            pale=(23, (.92, 1.08), (.88, 1.14), 1.0, (0, .0025), ((.44, .38, .305), (.39, .34, .27), (.48, .43, .355), (.31, .265, .21)), (.42, .30, .18, .10), (.90, 1.10), .25, .012),
            square=(32, (.88, 1.12), (.74, 1.3), 1.1, (0, .0022), ((.60, .455, .285), (.53, .375, .215), (.66, .535, .37), (.34, .215, .115)), (.46, .29, .17, .08), (.82, 1.16), .12, .014),
            mixed=(24, (.75, 1.25), (.6, 1.5), 1.1, (.002, .009), ((.042, .046, .056), (.33, .275, .20), (.155, .128, .10), (.075, .076, .082)), (.46, .24, .13, .17), (.78, 1.25), .5, .030))
SQUARE, DIRT = {'pale': 7, 'square': 8, 'mixed': 3}, {'pale': (.135, .105, .075), 'square': (.165, .115, .068), 'mixed': (.115, .092, .066)}      # sharper corners than 4; sand in the joints instead of dark earth
SLANT = {'pale'}      # rows run corner to corner; the picture still repeats, because the rows do so every 3 m / 1.414
def soft(s, seed): a = gaussian_filter(np.random.default_rng(seed).normal(size=(N, N)), s, mode='wrap'); return a/a.std()
def stones(R, ROWS, high, long, shape):      # (centre x, y, half width, half height) in parts of the tile; rows of uneven height, stones of uneven length
    h = R.uniform(*high, ROWS); h /= h.sum(); y = np.cumsum(h) - h/2; out = []
    for k in range(ROWS):
        w = R.uniform(*long, round(1/(h[k]*shape))); w /= w.sum(); x = (np.cumsum(w) - w/2 + R.random()) % 1
        out += [(a, (y[k] + R.normal(0, .05)*h[k]) % 1, b/2, h[k]/2) for a, b in zip(x, w)]
    return np.array(out)
def draw(name):
    ROWS, high, long, shape, wide, colours, shares, change, moss, bend = KIND[name]; R = np.random.default_rng(7); S = stones(R, ROWS, high, long, shape); n = len(S); yy, xx = (np.mgrid[:N, :N] + .5)/N; xx = xx + .0014*soft(9, 1) + .0004*soft(3, 5); yy = yy + .0014*soft(9, 2) + .0004*soft(3, 6); size, e = SIZE, SQUARE.get(name, 4)
    if name in SLANT: xx, yy, size = xx + yy, xx - yy, SIZE/2**.5
    a = np.full((N, N), 9.); b = a.copy(); who = np.zeros((N, N), int); turn = R.normal(0, .07, n)
    for i, (x, y, w, h) in enumerate(S):      # rounded box: 1 on the outline between two stones
        u, v = (xx - x + .5) % 1 - .5, (yy - y + .5) % 1 - .5; near = (np.abs(u) < 2*w + .01) & (np.abs(v) < 2*h + .01); p, q = u[near], v[near]; d = ((np.abs(p + q*turn[i])/w)**e + (np.abs(q - p*turn[i])/h)**e)**(1/e); A, B = a[near], b[near]; W = who[near]
        first = d < A; b[near] = np.where(first, A, np.minimum(B, d)); W[first] = i; who[near] = W; a[near] = np.minimum(A, d)
    edge = np.minimum((b - a)/2, 1.02 - a)*np.minimum(S[who, 2], S[who, 3])*size      # metres to the edge of the stone
    gap = R.uniform(*wide, n)[who]; top = np.clip((edge - gap)/.006, 0, 1); round_ = np.clip((edge - gap)/bend, 0, 1); round_ = np.sqrt(1 - (1 - round_)**2)
    kind = R.choice(4, n, p=shares); base = np.array(colours)[kind]*R.uniform(*change, (n, 1))      # grey, brown, basalt, a pale repair
    c = base[who]*(1 + .10*soft(1.2, 3) + .10*soft(5, 4))[..., None]*(.70 + .30*round_)[..., None]; dirt = np.array(DIRT.get(name, (.050, .043, .034)))*(1 + .25*soft(4, 8))[..., None]; green = moss*np.clip(soft(45, 9) - .7, 0, 1)[..., None]*np.clip(.5 + .5*soft(5, 10), 0, 1)[..., None]
    dirt = dirt*(1 - green) + np.array((.055, .075, .022))*green; c = dirt*(1 - top[..., None]) + c*top[..., None]; c *= (1 + .07*soft(60, 11))[..., None]
    z = (round_*.016 + R.normal(0, .0035, n)[who]*top + .0007*soft(1.6, 12)*top + .0012*soft(9, 13)*top); z = gaussian_filter(z, .8, mode='wrap'); s = N/SIZE*.8; gx, gy = [(np.roll(z, -1, k) - np.roll(z, 1, k))/2*s for k in (1, 0)]; nn = np.stack([-gx, gy, np.ones_like(z)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    return np.clip(c, 0, 1), nn, top
if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name, b in (('worn', 'c'), ('basalt', 'b'), ('pale', 'c'), ('mixed', 'c'), ('square', 'c')):
        if sys.argv[1:] and name not in sys.argv[1:]: continue
        c, n, top = draw(name); srgb = np.where(c < .0031, c*12.92, 1.055*np.maximum(c, 1e-6)**(1/2.4) - .055)
        for f, a in ((b, srgb), ('n', n*.5 + .5)): Image.fromarray((a*255).round().astype('u1')).save(OUT/f'{name}_{f}.webp', quality=84, method=6)
        side = [np.abs(srgb[0] - srgb[-1]).mean(), np.abs(srgb[:, 0] - srgb[:, -1]).mean()]; inner = np.abs(np.diff(srgb, axis=0)).mean(); assert max(side) < 3*inner, (side, inner)      # repeats without a seam
        print('SETTS OK', name, f'mean linear {c.mean((0, 1)).round(3)}, stone {top.mean():.2f} of the area', [f'{f.name} {f.stat().st_size//1000} kB' for f in sorted(OUT.glob(name + '_*'))])
