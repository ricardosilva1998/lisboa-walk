# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Surface pictures of Cristo Rei, all calculated or drawn here, no photos.
uv run -q --with numpy --with scipy --with pillow python parts/cristo_rei/tex.py [name ...]        writes tex/<name>_{base,normal,orm}.webp
Row 0 is the top. 'stone', 'plain', 'slabs', 'brick', 'ground', 'grass', 'cobble' and 'blocks' repeat without a seam; 'tiles' and 'bronze' are sheets, their fields are in SHEET."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, zoom
from scipy.spatial import cKDTree
TEX = pathlib.Path(__file__).resolve().parent/'tex'; FONTS = '/System/Library/Fonts/Supplemental/'
def noise(h, w, seed, lo, hi, sx=1., sy=1.):
    """Seamless noise with features between lo and hi pixels, spread 1."""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((h, w))); k = np.hypot(np.fft.fftfreq(h)[:, None]*sy, np.fft.rfftfreq(w)[None]*sx)
    f *= np.where((k > 1/hi) & (k < 1/lo), 1/np.maximum(k, 1e-6), 0); a = np.fft.irfft2(f, (h, w)).astype(np.float32); return a/a.std()
def sm(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def lin(h): v = np.array([int(h[i:i + 2], 16)/255 for i in (0, 2, 4)]); return np.where(v < .04045, v/12.92, ((v + .055)/1.055)**2.4).astype(np.float32)
def mix(c, col, a): return c*(1 - a[..., None]) + np.asarray(col, np.float32)*a[..., None]
def save(name, col, height, px, rough, metal=0., q=80):
    """col linear, height in metres, px metres per pixel."""
    put = lambda kind, a, q: Image.fromarray((np.clip(a, 0, 1)*255 + .5).astype(np.uint8)).save(TEX/f'{name}_{kind}.webp', quality=q, method=5)
    c = np.clip(col, 0, 1); put('base', np.where(c < .0031308, c*12.92, 1.055*c**(1/2.4) - .055), q); height = np.asarray(height, np.float32)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1))/(2*px); gy = (np.roll(height, 1, 0) - np.roll(height, -1, 0))/(2*px); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put('normal', n*.5 + .5, 80)
    r, m = (np.broadcast_to(np.asarray(v, np.float32), height.shape)[::2, ::2] for v in (rough, metal)); put('orm', np.stack([np.ones_like(r), r, m], -1), 72); print(name, 'mean', c.mean((0, 1)).round(3))
def pebbles(n, size, seed, keep=1.):
    """Stones of about `size` pixels: number of the nearest one, 0 at its rim to 1 in the middle."""
    r = np.random.default_rng(seed); k = int(n/size); g = np.stack(np.meshgrid(np.arange(k), np.arange(k)), -1).reshape(-1, 2) + r.uniform(0, 1, (k*k, 2)); p = (g*n/k) % n
    y, x = np.mgrid[0:n, 0:n]; warp = noise(n, n, seed + 1, 6, 40)*size*.05; d, i = cKDTree(p, boxsize=n).query(np.stack([(x + warp) % n, (y + .7*np.roll(warp, 99, 0)) % n], -1).reshape(-1, 2), k=2, workers=4)
    d = d.reshape(n, n, 2); i = i.reshape(n, n, 2)[..., 0]; R = r.uniform(.42, .8, k*k)[i]*size; return i, np.clip(np.minimum((d[..., 1] - d[..., 0])/(size*.55), (R - d[..., 0])/(size*.42)), 0, 1), r

def stone():
    """Washed concrete with pale pebbles, 4 m tile, four pours of about a metre."""
    n = 2048; px = 4/n; i, e, r = pebbles(n, 15, 3); dome = np.sqrt(sm(.04, .75, e)); shade = r.standard_normal(i.max() + 1)[i]; kind = r.uniform(size=i.max() + 1)[i]
    big, mid, fine, run = noise(n, n, 5, 200, 1500), noise(n, n, 6, 24, 200), noise(n, n, 7, 2, 8), noise(n, n, 8, 8, 1200, 1, 18)
    c = np.ones((n, n, 3), np.float32)*lin('b9b1a2'); c = mix(c, lin('d8d4ca'), (kind > .62)*1.); c = mix(c, lin('8f8a80'), (kind < .13)*1.); c = mix(c, lin('b5a182'), ((kind > .13) & (kind < .22))*1.); c *= (1 + .09*shade + .05*fine)[..., None]
    c = mix(lin('7d766a')*(1 + .06*fine)[..., None], c, sm(.12, .5, dome)); c *= (1 + .035*big + .05*mid + .035*run)[..., None]
    y = np.arange(n)*px; h = .012*dome + .0012*mid; rag = noise(n, n, 9, 5, 60); wave = noise(n, n, 10, 60, 900)*.006; keep = noise(n, n, 11, 30, 500)
    for at in (.04, .52, 1.03, 1.49, 1.96, 2.5, 3.05, 3.53):
        d = (y[:, None] - at - wave + 2) % 4 - 2; s = np.exp(-(d/(.010 + .004*rag))**2)*sm(-1.1, .5, keep); s = s*(1 if at in (.04, 1.03, 1.96, 3.05) else .5); c *= (1 - .56*s)[..., None]; yellow = .45*s*sm(.6, 1.6, rag); c = c*(1 - yellow[..., None]) + lin('a8903c')*yellow[..., None]; h -= .012*s; c *= (1 - .13*np.exp(-np.maximum(d, 0)/.16)*(d > 0)*sm(-.4, 1.4, run))[..., None]
    save('stone', c, h, px, .88 + .03*fine, q=78)
def plain():
    """Smooth stone or painted concrete, nearly white, the shape brings its colour. 2 m tile."""
    n = 1024; big, mid, fine, run = noise(n, n, 21, 100, 900), noise(n, n, 22, 12, 100), noise(n, n, 23, 2, 9), noise(n, n, 24, 4, 700, 1, 16); pit = sm(2.1, 3, fine*.8 + mid*.5); v = .86 + .02*big + .022*mid + .012*fine + .018*run - .22*pit
    save('plain', v[..., None]*np.array([1, .99, .97], np.float32), .0002*mid + .0002*fine - .0016*pit, 2/n, .62 + .04*mid + .2*pit)
def slabs():
    """Beige limestone slabs 60 x 40 cm in rows, 2.4 m tile."""
    n = 1024; px = 2.4/n; y, x = np.mgrid[0:n, 0:n]*px; row = (y//.4).astype(int); u = (x + row*.23) % 2.4; col = (u//.6).astype(int); r = np.random.default_rng(31); tone = r.standard_normal((6, 4, 2)); t = tone[row, col]; warp = noise(n, n, 32, 20, 200)*.0008
    d = np.minimum(np.minimum(u % .6, .6 - u % .6), np.minimum(y % .4, .4 - y % .4)) + warp; big, mid, fine = noise(n, n, 33, 150, 900), noise(n, n, 34, 14, 120), noise(n, n, 35, 2, 9); joint = 1 - sm(.0012, .0045, d); dirt = np.exp(-d/.02)*sm(-.8, 1.2, mid); pit = sm(2, 2.8, fine*.7 + mid*.6)
    c = lin('bfae9c')*(1 + .05*t[..., :1] + .03*mid[..., None] + .02*fine[..., None] + .04*big[..., None]); c = mix(c, lin('a58f7d'), .4*sm(0, 2, t[..., 1])); c = mix(c, lin('6d655b'), .75*joint + .22*dirt + .35*pit + .2*sm(1.1, 2.4, big + .5*mid))
    save('slabs', c, -.004*joint - .0015*pit + .0004*mid, px, .7 + .05*mid)
def brick():
    """Red concrete pavers 20 x 10 cm, crosswise in pairs, 1.6 m tile."""
    n = 1024; px = 1.6/n; y, x = np.mgrid[0:n, 0:n]*px; a, b = (x//.2).astype(int), (y//.2).astype(int); lay = (a + b) % 2 == 0; fx, fy = x % .2, y % .2; s = np.where(lay, fy, fx); half = (s//.1).astype(int); s = s % .1; l = np.where(lay, fx, fy); d = np.minimum(np.minimum(s, .1 - s), np.minimum(l, .2 - l))
    t = np.random.default_rng(41).standard_normal((8, 8, 2, 2))[b, a, half]; mid, fine, big = noise(n, n, 42, 10, 90), noise(n, n, 43, 2, 7), noise(n, n, 44, 120, 900); joint = 1 - sm(.002, .006, d + .0006*mid)
    c = lin('935f55')*(1 + .09*t[..., :1] + .05*fine[..., None] + .04*big[..., None]); c = mix(c, lin('a8877c'), .35*sm(0, 2, t[..., 1] + .5*big)); c = mix(c, lin('5d5148'), .8*joint); save('brick', c, .004*sm(0, .01, d) + .0005*fine, px, .85)
def ground():
    """Old asphalt with loose gravel, stains and weeds round the base, 3 m tile, photos 65 and 302."""
    n = 1024; px = 3/n; i, e, r = pebbles(n, 5, 51); k = r.standard_normal(i.max() + 1)[i]; big, mid, fine = noise(n, n, 52, 120, 900), noise(n, n, 53, 14, 120), noise(n, n, 54, 2, 7); bare = sm(.3, 1.6, big*.8 + mid*.5)
    c = np.ones((n, n, 3), np.float32)*lin('6f6962')*(1 + .26*k + .05*mid)[..., None]; c = mix(c, lin('a09483'), .7*bare); c *= (.68 + .32*sm(.05, .4, e))[..., None]
    q, f, r = pebbles(n, 13, 55); loose = sm(.25, .5, f)*(r.uniform(size=q.max() + 1)[q] < .10 + .34*bare); tone = r.uniform(.75, 1.25, q.max() + 1)[q]; c = mix(c, lin('b5ab9b'), .85*loose)*(1 + (tone - 1)*loose)[..., None]; under = np.roll(loose, (2, 2), (0, 1))*(1 - loose); c *= (1 - .45*under)[..., None]
    stain = sm(1.0, 2.2, noise(n, n, 56, 60, 260)); c *= (1 - .35*stain)[..., None]; weed = sm(1.7, 2.6, noise(n, n, 57, 30, 140) + .5*fine); c = mix(c, lin('5d6a34')*(1 + .3*fine)[..., None], .75*weed); save('ground', c, .003*np.sqrt(e) + .002*mid + .006*np.sqrt(np.clip(f, 0, 1))*loose, px, .92)
def cobble():
    """Small white limestone blocks round the lawn of the cross, 1.2 m tile, photo 21."""
    n = 1024; px = 1.2/n; r = np.random.default_rng(401); g = 15; q = (np.stack(np.meshgrid(np.arange(g), np.arange(g)), -1).reshape(-1, 2) + .5 + r.uniform(-.2, .2, (g*g, 2)))*n/g; mid, fine = noise(n, n, 402, 14, 120), noise(n, n, 403, 2, 8); y, x = np.mgrid[0:n, 0:n]; d, i = cKDTree(q, boxsize=n).query(np.stack([(x + 1.5*mid) % n, (y + 1.5*np.roll(mid, 99, 0)) % n], -1).reshape(-1, 2), k=2, workers=4)
    d = d.reshape(n, n, 2); i = i.reshape(n, n, 2)[..., 0]; k = r.standard_normal(g*g)[i]; top = sm(3, 11, d[..., 1] - d[..., 0] + 1.2*fine)
    c = np.ones((n, n, 3), np.float32)*lin('cfcac0')*(1 + .10*k + .04*mid + .03*fine)[..., None]; c = mix(lin('6f675a')*(1 + .12*fine)[..., None], c, top); save('cobble', c, .012*top + .0012*mid, px, .85)
def blocks():
    """Pale marble of the portals in slabs of 80 x 60 cm with thin joints, 2.4 m tile, photo 291."""
    n = 1024; px = 2.4/n; y, x = np.mgrid[0:n, 0:n]*px; row = (y//.6).astype(int); u = (x + (row % 2)*.4) % 2.4; col = (u//.8).astype(int); tone = np.random.default_rng(411).standard_normal((4, 3))[row, col]; mid, fine, vein = noise(n, n, 412, 14, 140), noise(n, n, 413, 2, 8), noise(n, n, 414, 30, 500, 1, 3)
    d = np.minimum(np.minimum(u % .8, .8 - u % .8), np.minimum(y % .6, .6 - y % .6)); joint = 1 - sm(.0012, .0042, d); c = np.ones((n, n, 3), np.float32)*lin('ece6db')*(1 + .025*tone + .012*mid + .008*fine)[..., None]; c = mix(c, lin('d8c9b2'), .35*sm(.6, 2.2, vein)); c = mix(c, lin('8f877a'), .8*joint); c *= (1 - .05*np.exp(-d/.03)*sm(-.5, 1, mid))[..., None]; save('blocks', c, -.002*joint, px, .5 + .03*mid)
def grass():
    """Mown lawn with dry patches, 3 m tile."""
    n = 1024; r = np.random.default_rng(61); h, w = noise(n, n, 62, 2, 14, 1.4, .7), noise(n, n, 63, 2, 14, .7, 1.4); blade = np.maximum(h, w); big, mid = noise(n, n, 64, 100, 900), noise(n, n, 65, 12, 90); dry = sm(.2, 2, big*.7 + mid*.6)
    c = np.ones((n, n, 3), np.float32)*lin('586d2e')*(1 + .30*blade[..., None]/2 + .10*mid[..., None]); c = mix(c, lin('87884a')*(1 + .2*blade[..., None]/2), .32*dry); c *= (.62 + .38*sm(-1.2, .8, blade))[..., None]; save('grass', c, .012*blade/2 + .004*mid, 3/n, .95)

# fields of the two sheets: x0, y0, x1, y1 in pixels of 2048
SHEET = {'tiles': {'table0': (0, 0, 2048, 430), 'table1': (0, 430, 2048, 860), 'desk': (0, 1420, 1024, 1700)},
         'rail': {f'low{i}': (0, 256*i, 2048, 256*(i + 1)) for i in range(8)},      # each painting in two halves, left and right: the walk shows no picture wider than 2048
         'bronze': {'edge0': (0, 0, 2048, 84), 'edge1': (0, 84, 2048, 168), 'edge2': (0, 168, 2048, 252), 'edge3': (0, 252, 2048, 336), 'oval': (0, 340, 1200, 1156), 'lintel_n': (1208, 340, 2044, 640), 'lintel_s': (1208, 648, 2044, 948), 'leaf0': (0, 1164, 330, 1840), 'leaf1': (336, 1164, 666, 1840), 'post': (672, 1164, 900, 1980), 
                    **{f'plaque{i}': (1208 + 210*(i % 4), 960 + 210*(i//4), 1410 + 210*(i % 4), 1162 + 210*(i//4)) for i in range(16)}}}
def flow(h, w, seed, swirls, turn=0., size=.5):
    """Direction field with eddies, as (dx, dy)."""
    r = np.random.default_rng(seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32); a = turn + .5*noise(h, w, seed, max(h, w)/3, 4*max(h, w)); u, v = np.cos(a), np.sin(a)
    for _ in range(swirls):
        cx, cy, R, s = r.uniform(.03, .97)*w, r.uniform(.2, .8)*h, h*r.uniform(.6, 1.3)*size, r.choice([-1, 1]); dx, dy = x - cx, y - cy; d = np.hypot(dx, dy) + 1; k = 2.6*np.exp(-(d/R)**2); u += s*k*(-dy/d) - .25*k*dx/d; v += s*k*dx/d - .25*k*dy/d
    m = np.hypot(u, v) + 1e-6; return u/m, v/m
def strokes(h, w, seed, f, long=40, grain=2.2):
    """Noise drawn out along the field: brush strokes, folds, hair."""
    n = gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), grain); y, x = np.mgrid[0:h, 0:w].astype(np.float32); out = n.copy()
    for s in (1, -1):
        px, py = x.copy(), y.copy()
        for _ in range(long//2): u, v = (map_coordinates(q, (py, px), order=1, mode='nearest') for q in f); px += s*2*u; py += s*2*v; out += map_coordinates(n, (py, px), order=1, mode='nearest')
    return out/out.std()
def written(h, w, text, size, x, y, font='Georgia Bold.ttf', gap=0):
    """Letters as a mask; y is their middle, x their left end (or None for centred)."""
    im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONTS + font, size); L = sum(d.textlength(t, f) + gap for t in text) - gap; x = (w - L)/2 if x is None else x
    for t in text: d.text((x, y), t, font=f, fill=255, anchor='lm'); x += d.textlength(t, f) + gap
    return np.asarray(im, np.float32)/255
VERSE = ('O ESPÍRITO DO SENHOR ESTÁ SOBRE MIM PORQUE ME UNGIU', 'A PROCLAMAR A LIBERTAÇÃO AOS CATIVOS')
def tiles():
    """Painted tiles of the platform: own strokes in olive, ochre and blue on white, tiles of 14 cm."""
    N = 2048; c = np.ones((N, N, 3), np.float32)*lin('d9d9cf'); hgt = np.zeros((N, N), np.float32); rough = np.full((N, N), .22, np.float32)
    for k, (name, (x0, y0, x1, y1)) in enumerate(SHEET['tiles'].items()):
        h, w = y1 - y0, x1 - x0; m = {'t': 7.4/2048, 'd': 4.4/1024}[name[0]]; k = 6 if name == 'desk' else k; f = flow(h, w, 70 + k, 24, .1); a = strokes(h, w, 90 + k, f, 34, 2.0); b = strokes(h, w, 120 + k, f, 50, 3.5)
        big, tone = noise(h, w, 150 + k, h*.4, h*3), noise(h, w, 180 + k, h*.5, h*4); cover = sm(-.2, 1.2, a*.55 + b*.75 + big*.75); dry = strokes(h, w, 160 + k, f, 110, .9); line = sm(.55, 1.5, dry)*sm(-.6, .7, big + .4*b); cover = np.clip(cover*(.62 + .30*sm(-1, 1, dry)), 0, 1); p = np.ones((h, w, 3), np.float32)*lin('dcdcd2')*(1 + .02*b[..., None])
        pig = np.ones((h, w, 3), np.float32)*lin('65702f'); pig = mix(pig, lin('9c7a3c'), sm(.2, 1.1, tone)*.5); pig = mix(pig, lin('2b519c'), sm(-.1, -.9, tone)); p = p*(1 - .80*cover[..., None]) + pig*.80*cover[..., None]; p = mix(p, pig*.42, .8*line)
        if name in ('table0', 'table1'): t = written(h, w, [VERSE[int(name[-1])]], 64, None, 52 if name == 'table0' else h - 76, 'Herculanum.ttf' if pathlib.Path(FONTS + 'Herculanum.ttf').exists() else 'Georgia.ttf'); wob = noise(h, w, 170 + k, 50, 400); yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); t = map_coordinates(t, (yy + 5*wob, xx + 4*np.roll(wob, 60, 1)), order=1)*(.6 + .4*sm(-2, -.4, dry)); p = mix(p, lin('3f3a22'), np.clip(1.15*t, 0, 1))
        y, x = np.mgrid[0:h, 0:w]*m; d = np.minimum(np.minimum(x % .14, .14 - x % .14), np.minimum(y % .14, .14 - y % .14)); j = 1 - sm(.001, .001 + 1.2*m, d); tint = np.random.default_rng(210 + k).standard_normal((int(h*m/.14) + 1, int(w*m/.14) + 1))[(y//.14).astype(int), (x//.14).astype(int)]
        p *= (1 + .035*tint)[..., None]; p = mix(p, lin('8b8676'), .7*j); c[y0:y1, x0:x1] = p; hgt[y0:y1, x0:x1] = -.0012*j; rough[y0:y1, x0:x1] = .2 + .5*j
    save('tiles', c, hgt, .0036, rough, q=84)
GODISLOVE = (('DEUS É AMOR', 'DIOS ES AMOR', 'DIO È AMORE', 'DIEU EST AMOUR'), ('GOD IS LOVE', 'GOTT IST LIEBE', 'BÓG JEST MIŁOŚCIĄ', 'GOD IS LIEFDE'), ('БОГ ЕСТЬ ЛЮБОВЬ', 'GUD ÄR KÄRLEK', 'Ο ΘΕΟΣ ΑΓΑΠΗ ΕΣΤΙΝ', 'BŮH JE LÁSKA'), ('ISTEN A SZERETET', 'IS É DIA AN GRÁ', 'DUMNEZEU ESTE IUBIRE', 'DEUS CARITAS EST'))
def rail():
    """The low painted wall inside the railing, four fields of 7.98 x .77 m: people stand a step away from it, so 2 mm a dot. Loaded with deck.glb only."""
    H, W = 2048, 4096; h, w = H//4, W; mx, my = 7.98/w, .77/h; C, J = np.empty((H, W, 3), np.float32), np.empty((H, W), np.float32); up = lambda q: zoom(q, 2, order=1)
    for k in range(4):
        half = flow(h//2, w//2, 72 + k, 26, .1); f = tuple(up(q) for q in half); a, b = up(strokes(h//2, w//2, 92 + k, half, 50, 2.4)), up(strokes(h//2, w//2, 122 + k, half, 110, 4.5)); hair = strokes(h, w, 162 + k, f, 70, 1.)
        big, tone = up(noise(h//2, w//2, 152 + k, h*.2, h*1.5)), up(noise(h//2, w//2, 182 + k, h*.25, h*2)); edge = a*.55 + b*.75 + big*.75 + .16*hair; cover = sm(.12, .42, edge)*(.55 + .38*sm(-1, 1, hair)); rim = np.exp(-((edge - .3)/.10)**2)      # paint gathers along the edge of a stroke
        line = sm(.9, 1.5, strokes(h, w, 202 + k, f, 90, 1.6))*sm(-.6, .7, big + .4*b); p = np.ones((h, w, 3), np.float32)*lin('dcdcd2')*(1 + .015*b[..., None]); pig = np.ones((h, w, 3), np.float32)*lin('65702f'); pig = mix(pig, lin('9c7a3c'), sm(.2, .8, tone)*.9); pig = mix(pig, lin('2b519c'), sm(-.1, -.6, tone))
        p = p*(1 - .85*cover[..., None]) + pig*.85*cover[..., None]; p = mix(p, pig*.6, .35*rim); p = mix(p, pig*.42, .85*line)
        y, x = np.mgrid[0:h, 0:w].astype(np.float32); y *= my; x *= mx; d = np.minimum(np.minimum(x % .14, .14 - x % .14), np.minimum(y % .14, .14 - y % .14)); j = 1 - sm(.0008, .0026, d); tint = np.random.default_rng(212 + k).standard_normal((7, 59))[(y//.14).astype(int), (x//.14).astype(int)]
        p *= (1 + .035*tint)[..., None]; s = slice(k*h, (k + 1)*h); C[s] = mix(p, lin('8b8676'), .7*j); J[s] = j
    cut = lambda q: (lambda a: (a[:, ::2] + a[:, 1::2])/2)(np.moveaxis(q.reshape(4, h, 2, w//2, -1), 2, 1).reshape(8, h, w//2, -1)).reshape(H, w//2, -1); C, J = cut(C), cut(J)[..., 0]
    save('rail', C, -.0012*J, mx, .2 + .5*J, q=80); [Image.open(TEX/f'rail_{q}.webp').resize((n, n), Image.LANCZOS).save(TEX/f'rail_{q}.webp', quality=78, method=5) for q, n in (('normal', 1024), ('orm', 512))]
def relief(h, w, seed, people, swirls=5):
    """An own scene in shallow relief: flowing ground, small robed figures without faces. Metres times 0.05."""
    r = np.random.default_rng(seed); f = flow(h, w, seed, swirls); hatch = strokes(h, w, seed + 1, f, 90, 1.); a = .20*np.tanh(1.6*hatch) + .16*strokes(h, w, seed + 2, f, 70, 5); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    lump = np.zeros((h, w), np.float32); big = min(h, w); ridge = lambda q: np.sqrt(np.clip(1 - q**2, 0, 1)); spots = []
    for _ in range(people):                                                       # bent robed figures with a head and two arms, half sunk in the ground
        for _ in range(40):
            s = big*(r.uniform(.24, .32) if people < 4 else r.uniform(.13, .20)); cx, cy = r.uniform(.14, .86)*w, r.uniform(.24, .76)*h
            if all(np.hypot(cx - a_, cy - b_) > .95*(s + q)*.75 for a_, b_, q in spots): break
        spots.append((cx, cy, s)); t, bend, side = r.uniform(-.8, .8), r.uniform(-.45, .45), r.choice([-1, 1]); u, v = (x - cx)*np.cos(t) + (y - cy)*np.sin(t), -(x - cx)*np.sin(t) + (y - cy)*np.cos(t); u = u - bend*(v + .5*s)**2/s
        W = s*(.27 + .36*sm(-s*.6, s*1.2, v)); body = ridge(u/W)*sm(-s*.66, -s*.45, v)*sm(s*1.25, s*.7, v)*(1 + .20*np.sin(u/W*7 + v/s*2 + 1.2*np.sin(v/s*3))*sm(-s*.3, s*.2, v)); man = np.maximum(body, 1.1*ridge(np.hypot(u/(s*.15), (v + .78*s)/(s*.19))))
        for k, (a1, a2, l1, l2) in ((1, (r.uniform(.1, 1.1), r.uniform(-1.4, .2), .45, .42)), (-1, (r.uniform(.1, 1.1), r.uniform(-1.2, .4), .45, .42))):          # shoulder, elbow, hand
            P = np.array((k*s*.16, -s*.48)); E = P + s*l1*np.array((k*np.cos(a1), np.sin(a1))); H = E + s*l2*np.array((k*np.cos(a2)*.8, np.sin(a2)))
            for A, C, w0, w1 in ((P, E, .10, .075), (E, H, .072, .045)): d = C - A; q = np.clip(((u - A[0])*d[0] + (v - A[1])*d[1])/(d@d), 0, 1); man = np.maximum(man, .95*ridge(np.hypot(u - A[0] - q*d[0], v - A[1] - q*d[1])/(s*(w0 + (w1 - w0)*q))))
        lump = np.maximum(lump, man)
    soft = gaussian_filter(lump, 4.); wisp = strokes(h, w, seed + 3, f, 40, 2.); lump = gaussian_filter(lump, 1.6)*np.clip(.92 + .22*wisp, .4, 1.25); return a*(1 - .5*sm(.1, .5, soft)) + 1.15*lump + .18*np.tanh(2*hatch)*sm(.1, .6, soft)        # figures swim in the lines, photo 64
def bronze():
    """Dark bronze: the edge of the platform's table with 'God is love', the oval over the north door, plaques and door leaves."""
    N = 2048; a = np.zeros((N, N), np.float32); d = .5*noise(N, N, 301, 2, 5)
    for k, (name, (x0, y0, x1, y1)) in enumerate(SHEET['bronze'].items()):
        h, w = y1 - y0, x1 - x0
        if name.startswith('edge'):
            i, e, _ = pebbles(256, 7, 310 + k); t = '  •  '.join(GODISLOVE[int(name[-1])]) + '  •'; size = 60
            while ImageFont.truetype(FONTS + 'Georgia Bold.ttf', size).getlength(t) > w - 20: size -= 1
            m = gaussian_filter(written(h, w, [t], size, None, h/2 + 1), .8); a[y0:y1, x0:x1] = .28*np.tile(np.sqrt(e), (1, 8))[:h, :w]*(1 - m) + 1.5*m; d[y0:y1, x0:x1] += 2.4*m
        else:
            q = relief(h, w, 330 + k, {'o': 13, 'l': 4, 'p': 1}[name[0]] if not name.startswith('lintel') else 0, 9 if name[0] == 'o' else 4)
            if name == 'lintel_n': m = gaussian_filter(written(h, w, ['EU SOU A PORTA'], 92, None, h*.55, 'Georgia.ttf'), 1.2); q = q*(1 - m) + 2.2*m
            if name[0] in 'ol' and name != 'lintel_n':                                        # words scratched between the figures, photo 64
                g = np.random.default_rng(360 + k)
                for text in ('ALFA', 'NASCEU', 'SEPULTADO', 'RESSUSCITOU', 'SUBIU AOS CÉUS', 'NO BAPTISMO', 'COM ELE', 'SANTA IGREJA')[:8 if name == 'oval' else 4]: s = int(min(h, w)*g.uniform(.045, .06)); q = q - .55*gaussian_filter(written(h, w, [text], s, g.uniform(.12, .55)*w, g.uniform(.15, .85)*h, 'Georgia.ttf', 1), .6)
            rim = np.minimum(np.minimum(*np.mgrid[0:h, 0:w]), np.minimum(*np.mgrid[0:h, 0:w][:, ::-1, ::-1])); q = np.where(rim < 5, 1.2, q); a[y0:y1, x0:x1] = q
    up = .8*(a - gaussian_filter(a, 6)) + .28*(a - gaussian_filter(a, 26)); c = np.ones((N, N, 3), np.float32)*lin('66605a'); c = mix(c, lin('a08d70'), .8*sm(.05, .7, up)); c = mix(c, lin('2f2d2b'), .8*sm(-.02, -.4, up)); c = mix(c, lin('4f6259'), .16*sm(.3, 1.6, noise(N, N, 340, 20, 300))); e1 = SHEET['bronze']['edge3'][3] + 3; c[:e1] = mix(np.ones((e1, N, 3), np.float32)*lin('272d39')*(1 + .5*np.clip(up[:e1], -.5, .6))[..., None], lin('8d8a84'), sm(.5, 1.1, a[:e1])); c *= (1 + .05*d)[..., None]
    save('bronze', c, .021*a, .0045, .5 - .1*sm(.1, .8, up), .25)
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True); names = sys.argv[1:]
    for f in (stone, plain, slabs, brick, ground, grass, cobble, blocks, tiles, rail, bronze):
        if not names or f.__name__ in names: f()
