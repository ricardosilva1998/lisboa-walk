# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the near version, painted with numpy, nothing taken from photos.
uv run -q --with numpy --with pillow python parts/cordoaria/maps.py [stone clay gates rooms plaster]      the walls: dry.py --maps, because their places come from the shapes
stone: 4 x 4 m in four strips (near.BAND); clay: 16 tiles x 12 rows; gates: west left, east right; rooms: 4 x 4 cells (near.behind); plaster_n: 2 m of fine relief; walls: every wall at 84 pixels per metre."""
import math, pathlib, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE/'tex'; TEX.mkdir(exist_ok=True)
hexc = lambda s: np.array([int(s[i:i + 2], 16)/255 for i in (0, 2, 4)], np.float32)
def smooth(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def save(a, name, q=86): a = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; Image.fromarray((np.clip(a[::-1], 0, 1)*255 + .5).astype(np.uint8)).save(TEX/f'{name}.webp', quality=q, method=5); print(name, a.shape[:2], round((TEX/f'{name}.webp').stat().st_size/1e6, 2), 'MB')
def noise(h, w, beta, lo, hi, seed, stretch=1.):
    """Tileable noise, std 1, with shapes between 1/hi and 1/lo of the width; stretch > 1 draws it out upwards."""
    f = np.hypot(np.fft.fftfreq(h)[:, None]*w*stretch, np.fft.rfftfreq(w)[None]*w); a = np.where((f >= lo) & (f <= hi), 1/np.maximum(f, 1)**beta, 0); r = np.random.default_rng(seed); a = np.fft.irfft2(a*np.exp(1j*r.uniform(0, math.tau, a.shape)), (h, w)); return (a/a.std()).astype(np.float32)
def normal(h, px):
    """Normal picture of a height in metres, px pixels per metre."""
    x, y = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*px/2, (np.roll(h, -1, 0) - np.roll(h, 1, 0))*px/2; n = np.stack([-x, -y, np.ones_like(h)], 2); return n/np.linalg.norm(n, axis=2, keepdims=True)*.5 + .5
def over(c, k, to): return c + np.clip(k, 0, 1)[..., None]*(to - c)
def stone():
    n = 2048; px = n/4; N = lambda *a, **k: noise(n, n, *a, **k); big, mid, fine, spot = N(1.6, 1, 60, 1), N(1.2, 6, 300, 2), N(.4, 200, 1000, 3), N(1.3, 3, 200, 4); z = (np.arange(n) + .5)[:, None]/px
    c = hexc('d9d0be')*(1 + .010*big + .012*mid + .016*fine)[..., None]; c = c*(1 + .006*spot[..., None]*np.array([1., 0, -1.6])); pit = smooth(2.2, 3.2, N(.5, 60, 500, 5)); c *= 1 - .35*pit[..., None]; vein = np.exp(-(N(1.7, 1, 80, 6)/.03)**2)*smooth(.3, 1.5, spot); c = over(c, .30*vein, hexc('a89b86')); c = over(c, .30*smooth(.8, 2.6, mid + .5*fine), hexc('8b857a')); h = .00025*fine + .0006*mid - .0022*pit
    k = (z > 1.3) & (z < 2.4); a, b = N(.75, 50, 240, 7), N(.5, 110, 500, 8); peck = .0050*np.tanh(1.1*a) + .0016*b; cr = hexc('dcd4c3')*(1 + .03*big + .055*np.tanh(a) + .035*b + .02*fine)[..., None]; cr = over(cr, .40*smooth(-.7, -2.1, a + .35*b), hexc('6f675b')); cr = over(cr, .35*smooth(.9, 2.2, spot + .3*b), hexc('8a8274')); cr = over(cr, .25*smooth(1., 2.4, N(1.4, 2, 90, 9)), hexc('d8bfa0')); c = np.where(k[..., None], cr, c); h = np.where(k, peck, h)          # pecked face: hollows of 2 cm hold the dirt
    k = (z > 2.4) & (z < 3.2); cw = hexc('eceae3')*(1 + .012*big + .010*mid + .006*fine)[..., None]; cw = over(cw, .20*smooth(.8, 2.6, N(1.2, 3, 200, 10, stretch=4)), hexc('a9a79f')); c = np.where(k[..., None], cw, c); h = np.where(k, .0004*mid + .0002*fine, h)
    k = z > 3.2; run = N(1.1, 5, 400, 11, stretch=6); m = smooth(-.6, 2.1, .65*run + .95*spot + .5*mid + .25*fine); cd = over(hexc('d2c9b7')*(1 + .03*mid + .03*fine)[..., None], .62*m, hexc('504c45')); cd = over(cd, .5*smooth(1.1, 2., N(1., 20, 300, 12)), hexc('9a9478')); c = np.where(k[..., None], cd, c); h = np.where(k, .0008*mid + .0004*fine - .001*m, h)
    save(c, 'stone_c'); save(normal(h, px), 'stone_n', 84)
def clay():
    n = 2048; cols, rows = 16, 12; pu, pv = n/(cols*.22), n/(rows*.36); x, y = (np.arange(n) + .5)/n*cols, (np.arange(n) + .5)/n*rows; r = np.random.default_rng(3); i, j = x.astype(int), y.astype(int); f, g = x % 1, y % 1; cover = np.abs(f - .5) < .27; N = lambda *a, **k: noise(n, n, *a, **k)
    def tone(s): r = np.random.default_rng(s); base = np.stack([hexc(q) for q in ('9d6e5c', '8f6253', 'a87f6c', '82655a', 'a58d7c', '75574b', '948a80')]); return base[r.choice(7, (rows, cols), p=[.22, .16, .15, .13, .11, .08, .15])]*r.normal(1, .07, (rows, cols, 1))
    a, b = tone(1), tone(2); c = np.where(cover[None, :, None], a[j][:, i], b[j][:, (x + .5).astype(int) % cols]*.60).astype(np.float32); big, mid, fine, sp = N(1.4, 2, 60, 21), N(1., 16, 300, 22), N(.4, 200, 1000, 23), N(1.1, 8, 200, 24)
    c *= (1 + .05*mid + .05*fine)[..., None]; c = over(c, .68*smooth(.2, 1.9, sp + .5*big + .3*fine), hexc('8a857b')); c = over(c, .45*smooth(1.2, 2.2, N(1., 30, 400, 25) + .4*big), hexc('b7ae93')); c = over(c, .55*smooth(.4, 2.2, big + .5*mid), hexc('4f463d')); c = over(c, .40*smooth(2., 2.6, N(1.2, 20, 200, 26)), hexc('c08a30'))
    edge = smooth(.13, .0, g)[:, None]*cover[None]; c = over(c, .55*edge*smooth(-1.2, .8, mid), hexc('3d342c')); c *= (1 - .55*smooth(.93, 1., g))[:, None, None]; c *= (1 - .45*np.exp(-((np.abs(f - .5) - .27)/.05)**2))[None, :, None]          # foot of each tile and the seam beside it in shade
    h = np.where(cover[None], .012*(1 - g)[:, None], .010*(1 - (g + .5) % 1)[:, None]) + .0009*mid + .0005*fine; save(c, 'clay_c', 84); save(normal(h*np.ones((n, n)), pv*.55), 'clay_n', 82)
def gates():
    w, h = 1024, 2048; px = w/2.6; pz = h/3.75; out, hs = [], []
    for s, (paintc, under, wood, amount) in enumerate(((hexc('41703f'), hexc('6f9d6a'), hexc('a89a86'), 1.), (hexc('35484f'), hexc('7fb0a6'), hexc('e6e8e2'), .75))):
        N = lambda *a, q=0, **k: noise(h, w, *a, 40 + 20*s + q, **k); grain = N(1., 20, 500, q=1, stretch=20); z = (np.arange(h) + .5)[:, None]/pz; x = (np.arange(w) + .5)[None]/px; big, fine = N(1.5, 1, 40, q=2), N(.5, 80, 500, q=3)
        c = paintc*(1 + .05*big + .035*grain + .02*fine)[..., None]; c = over(c, .22*smooth(.3, 2, big + .4*grain), paintc*1.3); c = over(c, .30*smooth(.6, 2., N(1.3, 2, 60, q=4, stretch=2.5)), paintc*.62); low = smooth(2.9, .4, z)
        m = N(1.05, 4, 260, q=5, stretch=7) + .45*N(.8, 30, 500, q=6, stretch=3.3) + .9*low - .35; peel = smooth(1.72, 1.84, m*amount + .35*(amount < 1)); edge = smooth(1.50, 1.72, m*amount + .35*(amount < 1)) - peel; c = over(c, .55*np.clip(edge, 0, 1), under); c = over(c, peel, wood*(1 + .10*grain + .05*fine)[..., None])
        c = over(c, .55*smooth(.14, .0, z + .03*big), hexc('c9c5b6')); c *= (1 - .30*smooth(1.5, 2.6, grain))[..., None]; out.append(c); hs.append(.0006*grain - .0012*peel + .0003*fine)
    save(np.concatenate(out, 1), 'gates_c', 84); save(np.concatenate([normal(q, px) for q in hs], 1), 'gates_n', 82)
def rooms():
    n = 256; y, x = (np.mgrid[0:n, 0:n] + .5)/n; r = np.random.default_rng(8); out = np.zeros((4*n, 4*n, 3), np.float32); X, Y = (x - .22)/.56, (y - .22)/.56; back = (X > 0) & (X < 1) & (Y > 0) & (Y < 1); box = lambda a, b, c, d, X=X, Y=Y: ((X > a) & (X < b) & (Y > c) & (Y < d)); soft = lambda k: noise(n, n, 1.4, 1, 60, 80 + k)
    for k in range(16):
        if k < 6 or k == 14:
            wall = hexc(('b9b2a0', 'a7a79c', 'b8a98c', '9aa3a4', 'c0bcae', 'a49a88')[k % 6]); dim = (.30, .20, .24, .16, .36, .13)[k % 6]; c = np.where(back[..., None], wall*(1 - .15*Y[..., None]), wall*.75); ceil = (Y > 1) & (np.abs(X - .5) < Y - .5); floor = (Y < 0) & (np.abs(X - .5) < .5 - Y); c = np.where(ceil[..., None], hexc('d8d4c8'), c); c = np.where(floor[..., None], hexc('7a5a3c'), c)
            q = r.integers(3); c = np.where((box(.55, .8, 0, .72) if q == 0 else box(.1, .5, 0, .85) if q == 1 else box(.15, .85, .35, .75))[..., None], hexc(('5a4a3a', '6b5540', '8a8f90')[q])*(1 + .3*(np.floor(Y*7) % 2))[..., None], c)
            for a in (.25, .6): c = np.where((ceil & (np.abs(X - .5 - (a - .42)*(Y - .5)*1.2) < .06) & ((Y - 1)*7 % 2 < 1.2))[..., None], hexc('fff8e8')*2.2, c)
            c = c*dim*(1 + .10*soft(k))[..., None]; c *= (.55 + .75*np.clip(1.15 - np.hypot(x - .5, y - .35), 0, 1))[..., None]
            if k == 14: c = np.where(back[..., None], np.where(box(.30, .70, 0, .80)[..., None], hexc('a9b29a')*(.75 + .35*Y)[..., None], hexc('5c574c')*.5), np.where(floor[..., None], hexc('8a8375')*.42*(1 + .2*soft(k))[..., None], np.where(ceil[..., None], hexc('6b665a')*.25, hexc('8d8672')*.36)))
        elif k in (6, 7, 8):                                                               # closed white inner shutters: two leaves with panels, lit from above through the panes
            c = hexc(('d9d8d0', 'cfd4d2', 'd5cdb8')[k - 6])*(.72, .80, .62)[k - 6]*np.ones((n, n, 1)); u = (x*4) % 1; d = np.minimum(np.minimum(u, 1 - u)*.25, np.minimum((y*3) % 1, 1 - (y*3) % 1)/3); c = c*(1 - .22*smooth(.030, .020, abs(d - .035)))[..., None]*(1 - .55*smooth(.008, .002, np.minimum(u, 1 - u)*.25))[..., None]*(.80 + .25*y)[..., None]
            if k == 8: c = np.where((x < .5)[..., None], hexc('1d2226')*(.6 + .5*y)[..., None], c)                  # one leaf open
        elif k in (9, 10):                                                                # curtains drawn half or whole
            f = np.sin(x*math.tau*(9 + 2*k - 18) + 1.3*np.sin(y*2 + k)) + .4*np.sin(x*math.tau*23); c = hexc(('cfc6b0', 'c3cacb')[k - 9])*(.55 + .13*f)[..., None]*(.8 + .3*y)[..., None]; gap = (abs(x - .5) < (.17 if k == 9 else .05) + .05*(1 - y)); c = np.where(gap[..., None], hexc('23262a')*.7, c)
        elif k in (12, 13):                                                               # blinds
            c = hexc(('8f988c', 'b9bbb4')[k - 12])*(.46 + .22*((y*26) % 1))[..., None]; c *= (1 - .75*smooth(.86, .97, (y*26) % 1))[..., None]; c = np.where((y < (0. if k == 12 else .35))[..., None], hexc('23282b')*.7, c)
        else: c = hexc('2a2d2e')*(.5 + .4*y)[..., None]; c = np.where((abs(x - .3) < .12)[..., None] & (y < .5)[..., None], hexc('70695a')*.5, c)      # 11: a cupboard close to the glass
        a, b = k//4, k % 4; out[a*n:(a + 1)*n, b*n:(b + 1)*n] = c
    save(out, 'rooms_c', 88)
def plaster(): n = 1024; px = n/2.; N = lambda *a, **k: noise(n, n, *a, **k); save(normal(.00030*N(1.5, 2, 30, 31) + .00010*N(.7, 30, 220, 32) + .00006*N(.2, 150, 500, 33), px), 'plaster_n', 84)
def lay(B): [B.paint.pack(p.values()) for p in B.PATCHES]
def walls(B): lay(B); B.paint.HERE = HERE; [B.paint.picture(p.values(), B.COLOUR, n, save) for p, n in zip(B.PATCHES, ('walls_c', 'walls2_c'))]
if __name__ == '__main__':
    for f in sys.argv[1:] or ('stone', 'clay', 'gates', 'rooms', 'plaster'): globals()[f]()
