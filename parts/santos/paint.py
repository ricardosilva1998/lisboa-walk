# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Own pictures -> tex/.   ./run.sh paint.py     coping: pinkish white limestone, pitted, with long cracks and dirt (looks of photos 184, 196; painted by noise)"""
import numpy as np
from PIL import Image
from study import HERE
N = 1024; R = np.random.default_rng(12); fx, fy = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.fftfreq(N)*N)
def cloud(p, lo=1, ax=1., ay=1.):      # noise that repeats at the border; ax, ay stretch it
    f = np.hypot(fx*ax, fy*ay); a = np.where(f >= lo, 1/np.maximum(f, 1)**p, 0); n = np.fft.ifft2(np.fft.fft2(R.standard_normal((N, N)))*a).real; return (n - n.mean())/n.std()
st = lambda a, b, x: np.clip((x - a)/(b - a), 0, 1)**2*(3 - 2*np.clip((x - a)/(b - a), 0, 1))
def save(c, h, name, strong=2.2):
    (HERE / 'tex').mkdir(exist_ok=True); Image.fromarray((np.clip(c, 0, 1)*255).astype('u1')).save(HERE / f'tex/{name}_c.webp', quality=86); gx, gy = ((np.roll(h, -1, a) - np.roll(h, 1, a))*strong for a in (1, 0)); n = np.stack([-gx, gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=2)[..., None]; Image.fromarray(((n*.5 + .5)*255).astype('u1')).save(HERE / f'tex/{name}_n.webp', quality=88)
def coping():
    big, mid, fine = cloud(1.6, 2), cloud(1.3, 8), cloud(.7, 60); crack = np.abs(cloud(1.5, 3, .35, 1.6) + .25*mid); vein = 1 - st(.0, .06, crack); vein *= st(-.2, .9, cloud(1.4, 2)); pit = st(1.75, 2.4, cloud(.55, 45)); dirt = st(-.1, 1.5, big*.6 + mid*.7 + fine*.35)
    c = np.array((226, 217, 210))/255*(1 + .022*mid + .022*fine)[..., None]; c = c*(1 - .5*st(-.3, 1.6, cloud(1.8, 1))[..., None]*(1 - np.array((.985, .93, .885)))*2); c += (np.array((134, 126, 114))/255 - c)*(dirt*.72)[..., None]; c += (np.array((84, 74, 62))/255 - c)*np.clip(vein*.75 + pit*.6, 0, 1)[..., None]; save(c, .06*mid + .05*fine - 1.3*vein - .9*pit, 'coping', .9)
def earth():      # 2.4 m of trodden grey earth with small stones, thicker in some places (looks of photo 184)
    from scipy.spatial import cKDTree
    r = np.random.default_rng(84); P = r.random((26000, 2))*N; big, mid, fine = cloud(1.5, 2), cloud(1.2, 9), cloud(.5, 70); P = P[r.random(len(P)) < .30 + .28*np.clip(big[tuple(P.astype(int).T)], -1, 1)]; size = np.clip(r.lognormal(.95, .38, len(P)), 1.5, 7); tone = r.normal(1, .09, len(P)); warm = r.normal(0, .035, len(P))
    d, i = cKDTree(P, boxsize=N).query(np.stack(np.mgrid[:N, :N], -1).reshape(-1, 2), k=4); q = d/size[i]; k = q.argmin(1); q, i = (np.take_along_axis(a, k[:, None], 1).reshape(N, N) for a in (q, i)); q = q + .10*fine + .20*cloud(.4, 90); stone = st(1.05, .80, q)*.92; dome = np.sqrt(np.clip(1 - q*q, 0, 1))*size[i]
    c = np.array((163, 155, 141))/255*(1 + .035*big + .05*mid + .075*fine)[..., None]; c *= 1 - .30*(st(1.6, 1.0, q)*(1 - stone))[..., None]; c += (np.array((174, 168, 157))/255*(tone[i][..., None]*(1 + warm[i][..., None]*(1, 0, -1))) - c)*stone[..., None]; save(c, .30*dome + .10*fine + .25*mid, 'earth', 1.1)
def marking():      # thick white road paint, worn down to the black grain
    grain = cloud(.35, 90); wear = st(.55, 1.7, cloud(1.3, 4, 2.2, .5)*.8 + grain*.7) ; c = np.array((228, 228, 222))/255*(1 + .03*grain + .02*cloud(1.4, 3))[..., None]; c += (np.array((74, 74, 76))/255 - c)*(wear*.8)[..., None]; save(c, .25*grain - .2*wear, 'marking', .6)
def brick(n=1024):      # 2 m of red brick, 23 x 7 cm with mortar, no picture behind it
    r = np.random.default_rng(12); y, x = np.mgrid[:n, :n]/n; rows, cols = 28, 8; v = y*rows; j = np.floor(v).astype(int); u = (x*cols + .5*(j % 2)) % cols; i = np.floor(u).astype(int); fu, fv = u - i, v - j; d = np.minimum(np.minimum(fu, 1 - fu)*250, np.minimum(fv, 1 - fv)*71)      # mm to the joint
    from scipy.ndimage import gaussian_filter as G; soft = lambda s: (lambda a: (a - a.mean())/a.std())(G(r.normal(size=(n, n)), s, mode='wrap')); d = d + 1.6*soft(3); face = np.clip((d - 4)/2.5, 0, 1); t = r.normal(0, 1, (rows, cols))[j % rows, i % cols]; k = r.random((rows, cols))[j % rows, i % cols]
    b = np.stack([148 + 15*t, 74 + 10*t + 14*k, 54 + 8*t + 12*k], -1) + (6*soft(2) + 7*soft(40))[..., None]; b[k > .93] *= .72; mortar = np.stack([150 + 8*soft(3), 138 + 8*soft(3), 122 + 7*soft(3)], -1); c = mortar*(1 - face[..., None]) + b*face[..., None]; h = face*5 + .5*soft(1.5)*face; gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*.35, (np.roll(h, -1, 0) - np.roll(h, 1, 0))*.35; q = np.stack([-gx, gy, np.ones_like(gx)], -1); q /= np.linalg.norm(q, axis=-1, keepdims=True)
    Image.fromarray(np.clip(c[::-1], 0, 255).astype('u1')).save(HERE / 'tex/brick_c.webp', quality=86, method=6); Image.fromarray(np.clip(q[::-1]*(1, -1, 1)*127.5 + 127.5, 0, 255).astype('u1')).save(HERE / 'tex/brick_n.webp', quality=86, method=6)
def tags():      # own invented painted names, 8 big pieces and 8 quick tags, cut out -> tex/tags_c.webp, 4 x 4 cells
    from PIL import ImageDraw, ImageFont, ImageFilter
    r = np.random.default_rng(31); S = '/System/Library/Fonts/Supplemental/'; W = Image.new('RGBA', (2048, 1024), (128, 128, 128, 0)); big = ['MARE', 'ONDA', 'SAL7', 'TEJO', 'RIOZ', 'LODO', 'VELA', 'NOZ']; quick = ['mare', 'sal7', 'rioz', 'vento', 'onda', 'cais', 'noz', 'lodo']; fill = [(214, 214, 210), (92, 148, 196), (222, 176, 52), (206, 84, 120), (110, 168, 104), (226, 226, 220), (232, 120, 56), (150, 118, 186)]
    for k, w in enumerate(big + quick):
        c = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); x = 26; fat = k < 8; f = ImageFont.truetype(S + ('Arial Rounded Bold.ttf' if fat else 'Bradley Hand Bold.ttf'), 178 if fat else 130); step = 460/len(w) if fat else 74
        for ch in w:      # each letter leans and swells on its own
            g = Image.new('L', (300, 256), 0); ImageDraw.Draw(g).text((150, 128), ch, 255, font=f, anchor='mm', stroke_width=7 if fat else 4); g = g.rotate(r.uniform(-14, 14), Image.BICUBIC); s = r.uniform(.86, 1.14); g = g.resize((int(300*min(1.4, step/100) if fat else 330), int(256*s*(1.12 if fat else 1)))); p = (int(x + step/2 - g.width/2), int(128 - g.height/2 + r.uniform(-14, 14)))
            if fat: o = g.filter(ImageFilter.MaxFilter(13)); c.paste((18, 18, 22, 255), p, o.point(lambda v: 255*(v > 110))); a = np.asarray(g); h = np.linspace(1.12, .72, a.shape[0])[:, None, None]; c.paste(Image.fromarray(np.dstack([np.clip(np.broadcast_to(np.array(fill[k]), a.shape + (3,))*h, 0, 255), np.full(a.shape, 255)]).astype('u1')), p, g.point(lambda v: 255*(v > 128)))
            else: c.paste(((20, 20, 24, 255), (190, 40, 46, 255), (36, 60, 140, 255), (225, 225, 222, 255))[k % 4], p, g.point(lambda v: 255*(v > 120)))
            x += step
        sh = .22 if fat else .5; c = c.transform(c.size, Image.AFFINE, (1, sh, -128*sh, 0, 1, 0), Image.BICUBIC)
        W.paste(c, (512*(k % 4), 256*(k//4)))
    a = np.asarray(W).astype(float); from scipy.ndimage import gaussian_filter as G; n = G(r.normal(size=(1024, 2048)), 5); n /= n.std(); v = G(r.normal(size=(1024, 2048)), (40, 2)); v /= v.std(); a[..., :3] = np.clip(a[..., :3]*.86 + (9*n + 8*v)[..., None] + r.normal(0, 4, (1024, 2048, 1)), 0, 255); a[..., 3] = np.where(a[..., 3] > 128, 255*(n + .5*v < 2.1), 0); Image.fromarray(a.astype('u1')).save(HERE / 'tex/tags_c.webp', quality=82, method=6)
def small():      # half-size copies for the light version
    P = HERE.parent
    for f, n in ((P / 'alfama/tex/cubes', 'cubes'), (HERE / 'tex/coping', 'coping')):
        for k in 'cn': Image.open(f'{f}_{k}.webp').convert('RGB').resize((512, 512), Image.LANCZOS).save(HERE / f'tex/{n}5_{k}.webp', quality=58, method=6)
if __name__ == '__main__': coping(); earth(); marking(); brick(); tags(); small(); a = np.asarray(Image.open(HERE / 'tex/coping_c.webp'), float); assert abs(a[:, 0] - a[:, -1]).mean() < 14, 'repeats without a line'; print('mean', a.mean((0, 1)).round())
