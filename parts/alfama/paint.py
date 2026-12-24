# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the ground and the viewpoints, painted by rule, no photo pixels -> tex/<name>_c.webp, _n.webp.   $U parts/alfama/paint.py [sett cubes brick azulejo leaves water]
sett 4 x 4 m dark basalt, rows across u (u = along the street); cubes 3 x 3 m limestone at 45 degrees; brick 2 x 2 m;
azulejo 8 x 8 tiles of 14 cm (1.12 m): rows from below 0-4 pattern, 5 border, 6-7 band with sun flowers; leaves: left vine, right bougainvillea, alpha"""
import importlib.util, sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
HERE = Path(__file__).resolve().parent; TEX = HERE / 'tex'
_s = importlib.util.spec_from_file_location('castle_paint', HERE.parent / 'castle/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
noise, step, rgb = P.noise, P.step, P.rgb
def save(name, a, q=78):
    im = Image.fromarray((np.clip(a, 0, 1)[::-1]*255 + .5).astype('u1')); im.save(TEX / f'{name}.webp', quality=q, method=4); print(name, im.size, (TEX / f'{name}.webp').stat().st_size//1000, 'kB mean', (a.reshape(-1, a.shape[-1]).mean(0)[:3]*255).round())
def both(name, c, z, k, half=True, strength=1.): save(name + '_c', P.shade(c, z, k)); n = P.slopes(z, k, strength); save(name + '_n', (n[::2, ::2] + n[1::2, ::2] + n[::2, 1::2] + n[1::2, 1::2])/4 if half else n, 80)
def sett():
    k, S = 512, 4; r = np.random.default_rng(28); i, d, _, n = P.courses(S, S, r, (.105, .125), (.10, .17), (.012, .004), 0, k=k, corner=.03)
    c, z = P.stones(i, d, n, r, .011, '5a544a', ['55565a', '616164', '4a4c51', '6b6862', '595b60', '747069', '504f4f'], k=k, relief=.011, var=.10, face=.0025, calm=1.); h, w = d.shape
    wear = step(noise(h, w, 1.2*k, r, 4), -.2, 1.4)[..., None]; c = c*(1 + .14*wear*step(d, .01, .04)[..., None]); dust = step(noise(h, w, .7*k, r, 4), .3, 1.5)[..., None]*step(.02 - d, 0, .02)[..., None]; c = c*(1 - .6*dust) + rgb('857a68')*.6*dust; both('sett', c.transpose(1, 0, 2), z.T, k)      # courses run across the street
def cubes():
    k, S = 640, 3; r = np.random.default_rng(31); a = .088; m = round(S/(a*2**.5)); a = S/m/2**.5; h = w = round(S*k); y, x = (np.mgrid[0:h, 0:w] + .5)/k; wx, wy = (noise(h, w, .5*k, r, 3)*.008 + noise(h, w, .06*k, r, 2)*.0035 for _ in 'ab'); u, v = (x + wx + y + wy)/2**.5/a, (x + wx - y - wy)/2**.5/a; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - iu, v - iv
    X, Y = (iu + iv) % (2*m), (iu - iv) % (2*m); ident = X*2*m + Y; n = (2*m)**2; size = r.uniform(.0, .05, n)[ident]; ox, oy = r.normal(0, .02, n)[ident], r.normal(0, .02, n)[ident]; dx, dy = (np.minimum(f + o, 1 - f - o) - s for f, o, s in ((fu, ox, size), (fv, oy, size))); q = .30; dd = np.where((dx < q) & (dy < q), q - np.hypot(np.maximum(q - dx, 0), np.maximum(q - dy, 0)), np.minimum(dx, dy))*a
    c, z = P.stones(ident, dd.astype(np.float32), n, r, .006, '948a79', ['b9b2a4', 'c6bfb0', 'aaa396', 'd0c9ba', 'b3a893', '9f9a90', 'c2b8a2'], k=k, relief=.008, var=.07, face=.002, calm=.95); g = noise(h, w, 1.*k, r, 4)[..., None]; c = c*(1 + .05*g); gum = step(noise(h, w, .05*k, r, 2), 2.1, 2.5)[..., None]; both('cubes', c*(1 - .35*gum), z, k)
def brick():
    k, S = 512, 2; r = np.random.default_rng(33); i, d, _, n = P.courses(S, S, r, (.098, .102), (.195, .205), (.002, .001), 0, k=k, corner=.006); c, z = P.stones(i, d, n, r, .005, '6d6255', ['8a5a4c', '95614f', '7f5146', '9c6a57'], k=k, relief=.004, var=.07, face=.0008); both('brick', c, z, k)
def curve(d, pts, fill, w=0):
    d.polygon(pts, fill=fill) if not w else d.line(pts, fill=fill, width=w, joint='curve')
def azulejo():
    """Blue on white, own drawing: four-pointed leaves round a flower, a border and a band of sunflowers."""
    n, S = 256, 4; r = np.random.default_rng(35); N = n*8; q = n*S; blue, light, white = (44, 72, 142), (120, 146, 196), (226, 228, 222); T = lambda f: f(np.linspace(0, 1, 40))
    def tile(kind):
        im = Image.new('RGB', (q, q), white); d = ImageDraw.Draw(im); c = q/2
        def petal(cx, cy, a, L, W, col, w=0): t = np.linspace(0, np.pi, 24); x, y = np.r_[L*(1 - np.cos(t))/2, L*(1 - np.cos(t[::-1]))/2], np.r_[W*np.sin(t)**1.3, -W*np.sin(t[::-1])**1.3]; curve(d, [(cx + X*np.cos(a) - Y*np.sin(a), cy + X*np.sin(a) + Y*np.cos(a)) for X, Y in zip(x, y)], col, w)
        if kind == 'field':
            for j, (cx, cy) in enumerate(((0, 0), (q, 0), (0, q), (q, q))): d.ellipse([cx - .30*q, cy - .30*q, cx + .30*q, cy + .30*q], outline=blue, width=int(.022*q)); d.ellipse([cx - .13*q, cy - .13*q, cx + .13*q, cy + .13*q], fill=blue)
            for k in range(4): a = np.pi/4 + k*np.pi/2; petal(c + .05*q*np.cos(a), c + .05*q*np.sin(a), a, .40*q, .10*q, blue); petal(c + .12*q*np.cos(a), c + .12*q*np.sin(a), a, .24*q, .045*q, light)
            for k in range(4): a = k*np.pi/2; petal(c + .06*q*np.cos(a), c + .06*q*np.sin(a), a, .42*q, .055*q, light); petal(c + .06*q*np.cos(a), c + .06*q*np.sin(a), a, .42*q, .055*q, blue, int(.012*q))
            d.ellipse([c - .07*q, c - .07*q, c + .07*q, c + .07*q], fill=white, outline=blue, width=int(.02*q))
        elif kind == 'border':
            d.rectangle([0, 0, q, .10*q], fill=blue); d.rectangle([0, .90*q, q, q], fill=blue); x = np.linspace(0, 1, 60)
            for s in (0, 1): curve(d, [(X*q, (.5 + (.22 if s == 0 else -.22)*np.sin(2*np.pi*X))*q) for X in x], blue, int(.045*q))
            for cx in (.25, .75): d.ellipse([(cx - .08)*q, .42*q, (cx + .08)*q, .58*q], fill=light, outline=blue, width=int(.015*q))
        else:
            for k in range(12): petal(c + .12*q*np.cos(k*np.pi/6), c + .12*q*np.sin(k*np.pi/6), k*np.pi/6, .27*q, .06*q, blue if k % 2 else light)
            d.ellipse([c - .12*q, c - .12*q, c + .12*q, c + .12*q], fill=blue); d.line([0, .02*q, q, .02*q], fill=blue, width=int(.04*q)); d.line([0, .98*q, q, .98*q], fill=blue, width=int(.04*q))
        return np.asarray(im.filter(ImageFilter.GaussianBlur(q*.004)).resize((n, n), Image.LANCZOS), np.float32)[::-1]/255
    K = {k: tile(k) for k in ('field', 'border', 'band')}; C = np.zeros((N, N, 3), np.float32); k = n/.14; h = np.zeros((N, N), np.float32); yy, xx = (np.mgrid[0:n, 0:n] + .5)/n; e = np.minimum(np.minimum(xx, 1 - xx), np.minimum(yy, 1 - yy))
    for j in range(8):
        for i in range(8):
            t = np.roll(K['field' if j < 5 else 'border' if j == 5 else 'band'], tuple(r.integers(-3, 4, 2)), (0, 1))*(1 + r.normal(0, .022))*(1 + r.normal(0, .010, 3)); C[j*n:(j+1)*n, i*n:(i+1)*n] = t; h[j*n:(j+1)*n, i*n:(i+1)*n] = xx*r.normal(0, .0012) + yy*r.normal(0, .0012)
    f = noise(N, N, .3*k, r, 4)[..., None]; g = noise(N, N, .012*k, r, 2)[..., None]; C *= 1 + .025*f + .012*g; E = np.tile(e, (8, 8)); chip = (E < .022 + .04*np.maximum(noise(N, N, .05*k, r, 3) - 1.1, 0))[..., None]*step(noise(N, N, .10*k, r, 3), .75, .95)[..., None]; C = C*(1 - chip) + rgb('b89f7e')*chip      # chipped rims show the clay
    j = step(.012 - E, 0, .006)[..., None]; C = C*(1 - j) + rgb('8f8878')*j; z = h - .0012*j[..., 0] - .0010*chip[..., 0]; save('azulejo_c', C, 84); nn = P.slopes(z.astype(np.float32), k); save('azulejo_n', (nn[::2, ::2] + nn[1::2, 1::2])/2, 82)
def leaves():
    """Two cards of 0.5 x 0.5 m side by side: a vine twig, a bougainvillea twig."""
    N = 1024; r = np.random.default_rng(37); im = Image.new('RGBA', (N*2, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def vine(x, y, s, a, col):
        t = np.linspace(-np.pi, np.pi, 41); R = s*(.62 + .20*np.abs(np.cos(2.5*t)) + .22*np.cos(t)*(np.cos(t) > 0)); R[np.abs(np.abs(t) - np.pi) < .25] *= .55; p = [(x + q*np.cos(a + w), y + q*np.sin(a + w)) for q, w in zip(R, t)]; d.polygon(p, fill=(*col, 255)); v = tuple(int(c*1.25) for c in col)
        for w in (-1.2, -.6, 0, .6, 1.2): d.line([x - .3*s*np.cos(a), y - .3*s*np.sin(a), x + .75*s*np.cos(a + w), y + .75*s*np.sin(a + w)], fill=(*v, 255), width=3)
    for part, count in ((0, 34), (1, 210)):
        pts = [(N*.5 + N*part, N*.03)]
        for _ in range(7): pts.append((pts[-1][0] + r.normal(0, 40), pts[-1][1] + N*.12))
        d.line(pts, fill=(88, 70, 46, 255), width=9)
        for i in range(count):
            q = pts[r.integers(0, len(pts))]; a = r.uniform(0, 6.28); L = r.uniform(.0, .40)*N; x, y = np.clip(q[0] + L*np.cos(a), 95 + N*part, N*(part + 1) - 95), np.clip(q[1] + .6*L*np.sin(a), 95, N - 95); d.line([q, (x, y)], fill=(94, 78, 50, 255), width=4) if i % 3 == 0 else None; f = r.uniform(.7, 1.15)
            if part == 0: col = [(92, 122, 44), (112, 138, 50), (74, 102, 40), (150, 150, 58)][r.integers(0, 4)]; vine(x, y, r.uniform(62, 92), r.uniform(0, 6.28), tuple(int(c*f) for c in col))
            elif i % 4 == 0: a = r.uniform(0, 6.28); s = r.uniform(26, 38); u = np.linspace(0, 2*np.pi, 14); d.polygon([(x + s*np.cos(w)*np.cos(a) - .55*s*np.sin(w)*np.sin(a), y + s*np.cos(w)*np.sin(a) + .55*s*np.sin(w)*np.cos(a)) for w in u], fill=(int(82*f), int(104*f), int(44*f), 255))
            else:
                b = r.uniform(0, 6.28)
                for j in range(3): w = b + j*2.09; s = r.uniform(24, 34); d.polygon([(x, y), (x + s*np.cos(w - .55), y + s*np.sin(w - .55)), (x + 1.45*s*np.cos(w), y + 1.45*s*np.sin(w)), (x + s*np.cos(w + .55), y + s*np.sin(w + .55))], fill=(min(255, int(200*f)), int((14 + 9*j)*f), int(132*f), 255))
    a = np.asarray(im, np.float32)/255; m = a[..., 3:]; blur = np.asarray(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(24)), np.float32)/255; fill = np.where(blur[..., 3:] > .02, blur[..., :3]/np.maximum(blur[..., 3:], .02), .3).clip(0, 1); im = Image.fromarray((np.dstack([a[..., :3]*m + fill*(1 - m), m])*255 + .5).astype('u1')); im.save(TEX / 'leaves_c.webp', quality=82, method=4, exact=True); print('leaves', im.size)
def hedge():
    """hedge 1 x 1 m, box leaves over dark depth, repeats; twigs: left green box twig, right the same with red roses, alpha."""
    N, r = 1024, np.random.default_rng(39); im = Image.new('RGB', (N, N), (16, 20, 10)); d = ImageDraw.Draw(im); G = [(52, 70, 30), (66, 88, 38), (84, 106, 48), (44, 60, 28), (98, 112, 56)]
    def leaf(d, x, y, s, a, col, wrap=True):
        u = np.linspace(0, 2*np.pi, 9)
        for ox in ((0, N, -N) if wrap else (0,)):
            for oy in ((0, N, -N) if wrap else (0,)): d.polygon([(x + ox + s*np.cos(w)*np.cos(a) - .55*s*np.sin(w)*np.sin(a), y + oy + s*np.cos(w)*np.sin(a) + .55*s*np.sin(w)*np.cos(a)) for w in u], fill=col)
    for i in range(9000): f = .35 + .75*i/9000; leaf(d, *r.uniform(0, N, 2), r.uniform(9, 15), r.uniform(0, 6.28), tuple(int(c*f*r.uniform(.85, 1.15)) for c in G[r.integers(0, 5)]))
    a = np.asarray(im, np.float32)/255; save('hedge_c', a, 74); z = P.nd.gaussian_filter(a.mean(-1), 1.5, mode='wrap')*.05; save('hedge_n', P.slopes(z, N/1.)[::2, ::2], 76)
    im = Image.new('RGBA', (N, N//2), (40, 54, 24, 0)); d = ImageDraw.Draw(im)
    for part in (0, 1):
        for k in range(9):
            a = -np.pi/2 + r.normal(0, .55); L = r.uniform(180, 390); x0 = 256 + part*512
            for t in np.linspace(.1, 1, 26): x, y = x0 + L*t*np.cos(a), 505 + L*t*np.sin(a); f = r.uniform(.7, 1.2); leaf(d, float(np.clip(x + r.normal(0, 13), 14 + part*512, 498 + part*512)), float(np.clip(y + r.normal(0, 13), 14, 498)), r.uniform(9, 14), r.uniform(0, 6.28), (*[int(c*f) for c in G[r.integers(0, 5)]], 255), False)
            if part and k % 2 == 0:
                x, y = np.clip(x0 + L*np.cos(a), 560, 980), np.clip(505 + L*np.sin(a), 40, 470)
                for q in range(16): f = r.uniform(.6, 1.15); leaf(d, x + r.normal(0, 10), y + r.normal(0, 10), r.uniform(9, 16), r.uniform(0, 6.28), (int(168*f), int(26*f), int(34*f), 255), False)
    a = np.asarray(im).copy(); a[a[..., 3] == 0] = (48, 62, 28, 0); Image.fromarray(a).save(TEX / 'twigs_c.webp', quality=82, method=4, exact=True)
def blocks():
    """The Sé's own stone blocks, smaller, for the tower house at Portas do Sol."""
    for k in 'cn': Image.open(TEX / f'se_blocks_{k}.webp').convert('RGB').resize((768, 768), Image.LANCZOS).save(TEX / f'blocks_{k}.webp', quality=76, method=4)
def slabs():
    """Terrace floor, 4.8 x 4.8 m: concrete slabs of 60 cm with open joints, every slab a little different, damp and dirt in patches."""
    N, S, n = 1024, 4.8, 8; k = N/S; r = np.random.default_rng(41); y, x = (np.mgrid[0:N, 0:N] + .5)/k; iu, iv = (x/.6).astype(int), (y/.6).astype(int); f = lambda s: (lambda a: (a - a.mean())/a.std())(P.nd.gaussian_filter(r.normal(size=(N, N)).astype('f4'), s, mode='wrap'))
    e = np.minimum(np.minimum(x % .6, .6 - x % .6), np.minimum(y % .6, .6 - y % .6)); tone = r.normal(0, .032, (n, n))[iv, iu][..., None]; warm = r.normal(0, .006, (n, n))[iv, iu][..., None]; grain, spot, big = f(1.2), f(9), f(70)
    c = rgb('b3ada1')*(1 + tone + .035*grain[..., None] + .035*spot[..., None])*(1 + warm*np.array([1, 0, -1])); dirt = np.clip(.30*step(big, .2, 1.6) + .40*step(.05 - e + .012*spot, 0, .05) + .5*step(spot, 2.2, 2.7), 0, .7)[..., None]; c = c*(1 - dirt) + c*rgb('7d7464')*1.15*dirt
    j = step(.006 + .0015*spot - e, 0, .002)[..., None]; c = c*(1 - j) + rgb('4b463c')*j; lift = r.normal(0, .0012, (n, n))[iv, iu]; both('slabs', c, (lift + .0004*grain - .004*j[..., 0]).astype('f4'), k)
def pool():
    """Water of the long basin, 9 x 9 m: painted floor under it, faded and patchy, darker where leaves lie (photos 1111, 1115)."""
    r = np.random.default_rng(8); N = 768; f = lambda s: (lambda a: (a - a.mean())/a.std())(P.nd.gaussian_filter(r.normal(size=(N, N)).astype('f4'), s, mode='wrap')); a, b, c = f(60), f(16), f(4); k = np.clip(.5 + .16*a + .13*b + .05*c, 0, 1)[..., None]
    col = np.array([.03, .38, .43])*(1 - k) + np.array([.08, .58, .61])*k; dirt = np.clip((f(30) + .8*b - 1.35)*.8, 0, .75)[..., None]; col = col*(1 - dirt) + np.array([.10, .24, .20])*dirt; save('pool_c', col, 80); z = .0045*f(16) + .0012*f(6); save('pool_n', P.slopes(z.astype('f4'), N/9), 82)      # low ripples, so that the sky breaks up on it
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True); [globals()[k]() for k in sys.argv[1:] or ('sett', 'cubes', 'brick', 'azulejo', 'leaves', 'hedge', 'pool', 'slabs', 'blocks')]
