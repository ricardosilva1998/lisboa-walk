# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the King José monument, painted with numpy; no photo and no scan in them.
uv run -q --with numpy --with pillow python parts/king_jose/paint.py [name ...]
Sheets (steed rider east west front pedestal): from cache/<name>.npz (sculpt.py): place, direction, bumps and shade of every pixel. Every noise hangs on the place in space, so nothing repeats and no seam shows.
Tiles (stone iron steps): repeat; build.py shifts them stone by stone. tex/<name>_c colour, _n bumps, _r (green = roughness, blue = metal). Row 0 of an array = bottom of the sheet. FAST=2 in front: sheets at half size, for looking."""
import os, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard      # ends itself before it takes too much memory; full size: through tools/slot.py
try: from PIL import Image, ImageDraw, ImageFont
except ImportError: pass      # Blender has no Pillow; stones.py only borrows noise there
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; CACHE = HERE / 'cache'; sys.dont_write_bytecode = True
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); C = lambda *c: np.array(c, 'f4'); lerp = lambda a, b, t: a + (b - a) * t[..., None]      # colours: linear albedo

_V = {}
def lump(seed, n=48):
    """A box of random numbers that repeats, smooth between its points."""
    if seed not in _V: _V[seed] = np.random.default_rng(seed).normal(size=(n, n, n)).astype('f4')
    return _V[seed]
def noise(p, size, oct=3, seed=0, stretch=1., gain=.55):
    """Cloud noise at points p (n, 3), mean 0, spread about 1; size: metres of its largest lumps; stretch: how much longer they are upright."""
    p = np.asarray(p, 'f4'); out = np.zeros(len(p), 'f4'); a = 1.; tot = 0.; rot = np.linalg.qr(np.random.default_rng(seed + 99).normal(size=(3, 3)))[0].astype('f4') if stretch == 1 else np.eye(3, dtype='f4')
    for o in range(oct):
        V = lump((seed + o) % 7); n = V.shape[0]; q = (p @ rot) / size * 2 ** o + (seed * 7.3 + o * 5.1); q = np.stack([q[:, 0], q[:, 1], q[:, 2] / stretch], 1); i = np.floor(q); f = (q - i).astype('f4'); i = i.astype('i4') % n; f = f * f * (3 - 2 * f); r = 0
        for c in range(8):
            d = (c & 1, c >> 1 & 1, c >> 2); w = 1
            for k in range(3): w = w * (f[:, k] if d[k] else 1 - f[:, k])
            r = r + w * V[(i[:, 0] + d[0]) % n, (i[:, 1] + d[1]) % n, (i[:, 2] + d[2]) % n]
        out += a * r; tot += (a * .55) ** 2; a *= gain
    return out / np.sqrt(tot)

def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def save(name, a, q=88, half=False):
    TEX.mkdir(exist_ok=True); im = Image.fromarray((np.clip(a[::-1], 0, 1) * 255 + .5).astype('u1')); (im.resize((im.width // 2, im.height // 2), Image.BOX) if half else im).save(TEX / f'{name}.webp', quality=q, method=6)
def spread(a, used, n=10):
    """Colours run a few pixels over the edges of the pieces, so that no dark line shows at a seam."""
    a = a.copy(); u = used.copy()
    for _ in range(n):
        s = np.zeros_like(a); c = np.zeros(u.shape, 'f4')
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): v = np.roll(u, (dx, dy), (0, 1)); s += np.roll(a, (dx, dy), (0, 1)) * v[..., None]; c += v
        new = ~u & (c > 0); a[new] = s[new] / c[new][:, None]; u |= new
    return a

class Sheet:
    def __init__(s, name):
        z = np.load(CACHE / f'{name}.npz'); s.name = name; q = int(os.environ.get('FAST', 1)); P = z['pos'][::q, ::q]; s.R = P.shape[0]; n = z['nor'][::q, ::q].astype('f4'); u = np.linalg.norm(n, axis=2) > .02
        s.used = u & (sum((np.linalg.norm(P - np.roll(P, d, a), axis=2) < .03 * q) for a in (0, 1) for d in (1, -1)) >= 3); s.p = P[s.used]; n = n[s.used]      # where islands end or touch, the bake mixes far places: a pixel must lie near its neighbours, else they fill it
        s.n = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-6)
        sh = z['shade'].astype('f4'); i = (np.arange(s.R) * sh.shape[0] / s.R).astype(int); sh = sh[i][:, i][s.used]; s.ao, s.small, s.sky = np.clip(sh, 0, 1).T; s.tan = z['tan'][::q, ::q].astype('f4') if z['tan'].size else None; uv, f, v = z['uv'], z['f'], z['v']
        s.px = float(np.sqrt(np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / np.abs(np.linalg.det(uv[:, 1:3] - uv[:, :1])).sum()) / s.R)      # metres a pixel
    def each(s, fn, n=400000):
        """fn(points) -> arrays, in portions (memory), three at a time."""
        cut = [slice(i, i + n) for i in range(0, len(s.p), n)]; part = lambda c: SimpleNamespace(**{k: getattr(s, k)[c] for k in ('p', 'n', 'ao', 'small', 'sky')})
        with ThreadPoolExecutor(3) as T: R = list(T.map(lambda c: fn(part(c)), cut))
        return [np.concatenate(r).astype('f4') for r in zip(*R)]
    def grid(s, a, fill=0.): g = np.full((s.R, s.R) + a.shape[1:], fill, 'f4'); g[s.used] = a; return g
    def write(s, col, rough, metal, h):
        """h: height of the painted bumps in metres."""
        col = col * shade(s)[:, None]
        H = s.grid(h); u = s.used; d = []
        for ax in (1, 0): f, b = np.roll(H, -1, ax), np.roll(H, 1, ax); fu, bu = np.roll(u, -1, ax), np.roll(u, 1, ax); d.append(np.where(fu & bu, (f - b) / 2, 0) / s.px)
        t = s.tan * 2 - 1 if s.tan is not None else np.dstack([np.zeros((s.R, s.R, 2), 'f4'), np.ones((s.R, s.R), 'f4')]); t[t[..., 2] < .15] = (0, 0, 1); z = np.maximum(t[..., 2], .2); N = np.stack([t[..., 0] / z - d[0], t[..., 1] / z - d[1], np.ones_like(z)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); N[~u] = (0, 0, 1)
        c = spread(s.grid(srgb(col)), u); m = c[u].mean(0); c[(c.sum(-1) == 0)] = m; save(s.name + '_c', c, 80); save(s.name + '_n', N * .5 + .5, 66)
        r = spread(np.stack([np.ones_like(H), s.grid(rough), s.grid(metal)], -1), u); r[~u & (r[..., 1] == 0)] = (1, .85, 0); save(s.name + '_r', r, 80, True); print(s.name, 'mean colour', np.round(srgb(col.mean(0)) * 255), round(sum((TEX / f'{s.name}_{k}.webp').stat().st_size for k in 'cnr') / 1e6, 2), 'MB', flush=True)

_G = {}
def crowd(names, cell=.05):
    """How much other pieces fill the space, 0 to 1, on a grid over the monument: their surface points, spread over about 35 cm."""
    if names not in _G:
        lo = np.array([-4.6, -3.2, -5.0], 'f4'); g = np.zeros((184, 128, 360), 'f4')
        for k in names: z = np.load(CACHE / f'{k}.npz'); q = 3 if z['pos'].shape[0] <= 2048 else 2; P, n = z['pos'][::q, ::q], z['nor'][::q, ::q]; P = P[np.linalg.norm(n, axis=2) > .5]; i = ((P - lo) / cell).astype(int); i = i[((i >= 0) & (i < g.shape)).all(1)]; g[tuple(i.T)] = 1
        for ax in (0, 1, 2) * 2: w = 5; c = np.cumsum(np.pad(g, [(w // 2 + 1, w // 2) if a == ax else (0, 0) for a in range(3)]), ax, dtype='f4'); g = (np.take(c, range(w, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - w), ax)) / w
        _G[names] = lo, g
    return _G[names]
def edges(s):
    """Grooves dark, worn ridges pale, read from the baked bumps: soft sky light alone hides feathers and folds."""
    if s.tan is None: return 1
    t = (s.tan[..., :2] * 2 - 1).astype('f4'); c = np.zeros((s.R, s.R), 'f4'); u = s.used
    for w, k in ((1, .5), (3, .5)):
        for ax, i in ((1, 0), (0, 1)): a, b = np.roll(t[..., i], -w, ax), np.roll(t[..., i], w, ax); c += k * np.where(np.roll(u, -w, ax) & np.roll(u, w, ax), a - b, 0)
    c = c[u]; return 1 - dict(front=.28, north=.80).get(s.name, .50) * ss(.06, .8, -c) + .10 * ss(.10, .9, c)

def shade(s):
    """Soft shade painted into the colour, for the browser's flat light: hollows of the piece itself, and where another piece stands close (crest on the column, groups on the wall)."""
    own = edges(s) * (1 - (.30 if s.name == 'front' else .42) * (1 - s.ao)) * (1 - .22 * (1 - s.small)); near = dict(pedestal=('front', 'east', 'west', 'north'), east=('pedestal',), west=('pedestal',)).get(s.name)
    if s.name in ('pedestal', 'east', 'west', 'front', 'north'): own = own ** 2.1      # the walk has no light bounced between surfaces: hollows of pale stone must be darker than in Blender
    if not near or not all((CACHE / f'{k}.npz').exists() for k in near): return own
    lo, g = crowd(near); d = np.zeros(len(own), 'f4')
    for a in range(0, len(d), 400000):      # in portions; smooth between the cells
        k = slice(a, a + 400000); x = ((s.p[k] + s.n[k] * .13 - lo) / .05 - .5).astype('f4'); i = np.floor(x).astype('i4'); t = x - i; i = np.clip(i, 0, np.array(g.shape) - 2)
        for q in range(8): j = np.array([q & 1, q >> 1 & 1, q >> 2]); d[k] += g[tuple((i + j).T)] * np.prod(np.where(j, t, 1 - t), 1)
    return own * (1 - .55 * ss(.03, .24, d))

def lioz(p, n, ao, small, sky, dirt=1., tone=0.):
    """Pale lioz that has stood outside for 250 years: cream, faint grey and rose clouds, thin veins, pits; grey crust where rain does not wash, dark in the hollows, grey-green on ledges, thin runs."""
    big, mid, sm, gr = noise(p, .9, 3, 1), noise(p, .28, 4, 2), noise(p, .055, 3, 3), noise(p, .010, 2, 4); up = n[:, 2]; wall = ss(.75, .35, np.abs(up))
    col = C(.615, .557, .453) * (1 + tone + .035 * big + .030 * mid + .022 * sm + .030 * gr)[:, None]; col = lerp(col, C(.545, .515, .448), .5 * ss(0, 1.6, noise(p, .6, 3, 5))); col = lerp(col, C(.57, .485, .375), .24 * ss(.6, 2., noise(p, .45, 3, 6)))
    v = np.abs(noise(p * C(1, 1, 2.6), .45, 4, 7)); vein = ss(.045, .0, v) * ss(-.2, .9, noise(p, .5, 2, 8)); col = lerp(col, C(.33, .28, .24), .45 * vein); pit = ss(1.9, 2.5, noise(p, .018, 2, 9)) * ss(-.5, 1., mid)
    st, fine = noise(p, .16, 3, 10, 9.), noise(p, .045, 3, 11, 14.)
    shelter = ss(.42, .10, sky) * ss(1., .55, ao + .08 * mid); crust = np.clip(shelter * ss(-.9, .9, mid + .5 * st) * .75 + .30 * ss(.7, 2., st + .5 * big) * wall, 0, 1) * dirt; col = lerp(col, C(.285, .262, .225), .72 * np.clip(crust, 0, 1))
    hollow = ss(.80, .25, small + .05 * sm) * ss(1.02, .5, ao + .1 * mid); col = lerp(col, C(.115, .102, .084), np.clip(.80 * hollow * dirt, 0, 1))
    flat = ss(.55, .85, up) * ss(-.9, .9, mid + .4 * sm); col = lerp(col, C(.245, .232, .195), np.clip(.62 * flat * dirt, 0, 1)); col = lerp(col, C(.20, .195, .13), .18 * ss(.6, .9, up) * ss(1.0, 2., noise(p, .12, 4, 12)))
    run = ss(1.0, 1.9, fine + .5 * st) * wall * ss(-.4, .8, big); col = lerp(col, C(.30, .275, .235), np.clip(.35 * run * dirt, 0, 1))
    return col * (1 - .35 * pit)[:, None], .86 + .04 * sm - .05 * crust, .0010 * mid * .3 + .0007 * sm + .00028 * gr - .0016 * pit - .0004 * vein

def bronze(p, n, ao, small, sky, dark=0., old=0.):
    """Old bronze: blue-green skin where rain falls, dark brown-green metal where it does not or where water runs, pale lines on the ridges, black in the hollows; large soft patches of bare brown metal and of bright pale green (photos 20, 21). dark: deep brown parts; old: more or fewer brown patches there."""
    big, mid, sm, gr = noise(p, .8, 3, 21), noise(p, .20, 4, 22), noise(p, .045, 3, 23), noise(p, .012, 2, 24); up = n[:, 2]; st, fine = noise(p, .13, 3, 25, 8.), noise(p, .035, 3, 26, 16.)
    wash = .16 + .50 * up + .95 * (sky - .5) + .10 * big + .06 * mid + .12 * st + .06 * fine; green = ss(-.45, .30, wash); col = lerp(np.broadcast_to(C(.058, .076, .068), p.shape) * (1 + .10 * mid + .08 * sm)[:, None], C(.122, .240, .228) * (1 + .06 * mid + .06 * sm + .04 * gr)[:, None], green)
    pale = ss(.35, 1.1, wash + .22 * sm); col = lerp(col, C(.205, .345, .330), .50 * pale); col = lerp(col, C(.115, .105, .060), .35 * ss(.8, 2., noise(p, .3, 4, 27)) * (1 - pale))
    f = noise(p, .62, 4, 28) + .10 * sm + .55 * old - .35 * up + .30 * ss(-.4, .8, p[:, 0]) - .15; bare = ss(.55, 1.15, f); col = lerp(col, C(.076, .090, .076) * (1 + .12 * mid + .08 * gr)[:, None], .78 * bare); g = noise(p, .50, 4, 29) + .10 * sm - .6 * old + .35 * up; fresh = ss(.60, 1.3, g) * (1 - bare); col = lerp(col, C(.215, .385, .350) * (1 + .07 * mid + .05 * gr)[:, None], .48 * fresh)
    run = ss(1.35, 2.1, .8 * fine + .6 * st) * ss(.75, .2, np.abs(up)); col = lerp(col, C(.045, .060, .052), .40 * run); hollow = ss(.85, .25, small + .05 * sm); col = lerp(col, C(.018, .022, .019), .85 * hollow); ridge = ss(.96, 1., small) * ss(.3, 1.4, mid + .5 * gr); col = lerp(col, C(.30, .40, .345), .16 * ridge)
    col = col * (1 - np.asarray(dark, 'f4').reshape(-1, 1) * C(.52, .60, .62))
    return col, np.clip(.62 + .22 * green - .10 * run + .04 * sm, .4, .95), .35 * (1 - green) * (1 - hollow), .0006 * sm + .0002 * gr

def figure(name):
    S = Sheet(name); S.write(*S.each(lambda s: figure_at(name, s)))
def figure_at(name, s):
    p, n = s.p, s.n
    if name in ('steed', 'rider'): 
        x, y, z = p.T; dark = ss(1.93, 2.06, y) * ss(8.0, 7.85, z) if name == 'steed' else .75 * ss(.15, .45, y) * ss(8.75, 9.0, z) * ss(10.35, 10.15, z)      # tail and cloak are much darker than the rest (photos 70, 71)
        old = 1.0 * ss(7.75, 7.05, z) * ss(-.9, -.3, y) - .7 * ss(-.7, -1.3, y) * ss(7.3, 7.9, z) if name == 'steed' else .75 * ss(-.05, .3, y)      # brown belly and hind legs, pale neck and chest
        c, r, m, h = bronze(p, n, s.ao, s.small, s.sky, dark, old)
    else:
        c, r, h = lioz(p, n, s.ao, np.clip(1 - (3.5 if name == 'north' else 1.8) * (1 - s.small), 0, 1), s.sky, .45 if name == 'front' else .8); m = np.zeros(len(p), 'f4')
        if name == 'front':
            k = bronze_at(p); cb, rb, mb, hb = bronze(p[k], n[k], s.ao[k], s.small[k], s.sky[k]); q = p[k]; medal = q[:, 2] > -.5
            far = ss(.05, .11, np.hypot(q[:, 0], q[:, 1] + 1.21) - 1.41); left = ss(.05, -.15, q[:, 0] + .5 * (q[:, 2] - .62)); ground = np.broadcast_to(C(.050, .190, .165), q.shape) * (1 + .15 * noise(q, .10, 3, 41))[:, None]
            cb = lerp(cb, ground, .75 * (1 - far) * (1 - .55 * left) * medal); cb = lerp(cb, lerp(np.broadcast_to(C(.062, .054, .037), q.shape), C(.170, .165, .100), ss(.1, .9, n[k][:, 2] + .25 * noise(q, .06, 3, 42))), .72 * far * medal)      # the medal: green ground, brown bust with yellow-green where rain lies
            c[k], r[k], m[k], h[k] = cb, rb, mb, hb
        if name == 'west': k = (p[:, 0] < -2.95) & (p[:, 1] < -1.10) & (p[:, 2] > .02) & (p[:, 2] < .95) & (s.small < 2) & rein(p); cb, rb, mb, hb = bronze(p[k], n[k], s.ao[k], s.small[k], s.sky[k]); c[k], r[k], m[k], h[k] = cb, rb, mb, hb
    return c, r, m, h
def rein(p): return np.zeros(len(p), bool)
def bronze_at(p):
    """Portrait medal and wreath on the south front."""
    south = p[:, 1] < -C_Y; u = p[:, 0]; z = p[:, 2]; return south & (((u / .47) ** 2 + ((z - MEDAL[0]) / MEDAL[1]) ** 2 < 1) & ~((np.abs(u) < .17) & (z > 1.04) & (np.hypot(u, p[:, 1] + 1.21) > 1.50)) | ((np.abs(u) < .45) & (z < -.75)))
C_Y, MEDAL = 2.0, (.62, .55)

# ---- the pedestal: courses, joints, letters
TEXT = [('JOSEPHO . I', .95), ('AUGUSTO . PIO . FELICI . PATRI . PATRIAE', 1.70), ('QUOD . REGIIS . JURIBUS . ADSERTIS . LEGIBUS . EMENDATIS', 2.45), ('COMMERCIO . PROPAGATO . MILITIA . ET . BONIS . ARTIBUS . RESTITUTIS', 3.05), ('URBEM . FUNDITUS . EVERSAM . TERRAEMOTU . ELEGANTIOREM . RESTAURAVERIT', 3.35),
        ('AUSPICE . ADMINISTRO . EJUS . MARCHIONE . POMBALIO . ET . COLLEGIO . NEGOTIATORUM . CURANTE', 4.15), ('S . P . Q . O', .48), ('BENEFICIORUM . MEMOR', .98), ('A . MDCCLXXV', .62), ('P', .05)]
def letters(u, v, lines, px=700):
    """1 where a letter is; u to the right, v up, in metres; lines: [(text, width, middle u, foot v, height)]."""
    out = np.zeros(len(u), 'f4'); path = next(q for q in ('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', '/System/Library/Fonts/Times.ttc') if pathlib.Path(q).exists())
    for t, w, cu, cv, h in lines:
        f = ImageFont.truetype(path, int(h * px * 1.45)); k_ = max(1, int(h * px * .035)); b = f.getbbox(t, stroke_width=k_); im = Image.new('L', (b[2] - b[0] + 8, b[3] - b[1] + 8)); ImageDraw.Draw(im).text((4 - b[0], 4 - b[1]), t, 255, f, stroke_width=k_); a = np.asarray(im, 'f4') / 255
        x = ((u - cu) / w + .5) * a.shape[1]; y = a.shape[0] - (v - cv) / h * a.shape[0]; k = (x > 1) & (x < a.shape[1] - 2) & (y > 1) & (y < a.shape[0] - 2); X, Y = x[k], y[k]; i, j = X.astype(int), Y.astype(int); fx, fy = X - i, Y - j
        out[k] = np.maximum(out[k], (a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy)
    return out
def pedestal():
    S = Sheet('pedestal'); S.write(*S.each(pedestal_at))
def pedestal_at(s):
    p, n = s.p, s.n; z = p[:, 2]; th = np.arctan2(n[:, 1], n[:, 0]); wall = np.abs(n[:, 2]) < .5; r = np.random.default_rng(4)
    along = np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), p[:, 1], p[:, 0]); rnd = (np.abs(np.abs(n[:, 0]) - 1) > .02) & (np.abs(np.abs(n[:, 1]) - 1) > .02); along = np.where(rnd | (np.abs(p[:, 1]) > 2.4) & (z > -2.2), 1.41 * np.arctan2(p[:, 0], np.abs(p[:, 1]) - 1.21), along); side = np.round(np.arctan2(p[:, 1], p[:, 0]) / (np.pi / 2)) % 4
    # courses of big stones; upright joints at uneven places
    Z = np.array([-4.36, -3.79, -2.60, -2.18, -1.60, -.90, -.285, .70, 1.75, 2.72, 3.19, 3.65, 4.15]); k = np.searchsorted(Z, z); dz = np.abs(z[:, None] - Z[None]).min(1); W = r.uniform(1.15, 1.75, len(Z) + 1)[k]; cell = np.floor(along / W + .37 * k); fr = along / W + .37 * k - cell; H = lambda a: np.modf(np.abs(np.sin(a * 12.9898) * 43758.5453))[0]
    pos = .5 + .5 * (H(cell + 7 * k + 31 * side) - .5); nxt = cell + (fr > pos); tone = H(nxt * 1.7 + 11 * k + 5 * side) - .5; wob = .0012 * noise(p, .05, 2, 31); dv = np.abs(fr - pos) * W; panel = (np.abs(p[:, 0]) > 1.55) & (np.abs(p[:, 1]) < .95) & (z > -.05) & (z < 2.5) | (p[:, 1] < -2) & (np.abs(p[:, 0]) < 1.76) & (z > -3.75) & (z < -2.72)
    joint = np.maximum(ss(.0042, .0018, dz + wob), ss(.0040, .0016, dv + wob) * wall * ~panel) * ss(-1.6, .2, noise(p, .3, 3, 32))
    c, rr, h = lioz(p, n, s.ao, s.small, s.sky, .50 + .55 * ss(-.15, -.5, z) - .28 * ss(3.3, 3.6, z), .040 * tone)
    # black under the cornice, long runs from the ledges, and the dark foot of the relief (photos 71, 268, 287)
    st, fine, mid = noise(p, .17, 3, 33, 7.), noise(p, .05, 3, 34, 14.), noise(p, .3, 4, 35); north = .22 + .78 * ss(-.4, .7, n[:, 1]); soot = ss(3.60, 3.68, z) * ss(4.10, 4.06, z) * ss(-.5, .9, mid + .5 * st + .5); c = lerp(c, C(.085, .074, .056), .88 * soot * (.58 + .25 * north))
    for zt, ln, a in ((3.62, 1.5, .46 + .20 * north), (4.12, .35, .58), (-.30, .55, .45), (-.90, .5, .40), (-1.60, .5, .40), (-2.20, .42, .65), (-1.84, .3, .4)): reach = ln * ss(.1, 1.9, st + .5 * fine); d = zt - z; c = lerp(c, C(.150, .130, .102), a * wall * (d > 0) * ss(1, 0, d / (reach + .01)) * ss(.0, .8, fine + .7 * st))
    foot = (p[:, 1] > 2) * ss(.35, .0, np.abs(z + .20)) * ss(.8, .1, np.abs(p[:, 0] + .1)) * ss(-.6, .7, mid + .4 * st); c = lerp(c, C(.12, .108, .09), .6 * foot); c = lerp(c, C(.125, .110, .090), .62 * joint); h = h - .0022 * joint
    chip = ss(.02, .004, np.minimum(dz, dv)) * ss(1.6, 2.4, noise(p, .06, 3, 36)); c = lerp(c, C(.36, .32, .27), .5 * chip); h -= .002 * chip
    crack = ss(.012, .003, np.abs(p[:, 0] - (.12 if 1 else 0) + .10 * noise(p, .5, 4, 37, .6))) * (p[:, 1] > 2) * ss(2.9, 3.1, z) * ss(4.3, 4.1, z); c = lerp(c, C(.09, .08, .065), .8 * crack); h -= .002 * crack
    bias = np.where(n[:, 1] > .5, .75, np.where(n[:, 0] < -.5, .25, np.where(n[:, 0] > .5, .0, -.9))); blot = noise(p, .42, 4, 51, 1.6); tear = noise(p, .10, 3, 52, 5.); slab = ss(-2.17, -2.13, z) * ss(-1.60, -1.66, z) * (np.abs(p[:, 0]) > 1.3) * wall
    c = lerp(c, C(.060, .054, .044), .72 * slab * ss(-1.0, .35, (z + 1.60) / .55 + .55 * tear + .5 * fine + .35 * blot + .5 * bias + .5 * tone) * ss(-.5, .7, tear + .7 * blot + .8 * bias)); ledge = ss(-2.62, -2.50, z) * ss(-2.15, -2.24, z) * wall; c = lerp(c, C(.085, .076, .060), .60 * ledge * ss(-.3, 1.3, blot * .5 + .7 * tear + .3 * fine + .9 * bias))
    die = ss(-4.72, -4.60, z) * ss(-2.52, -2.62, z) * wall; edge = ss(.45, .05, np.abs(np.abs(p[:, 0]) - 1.87)) * (n[:, 1] > .5) + ss(.30, .0, dv * W) * .4; patch = .8 * blot + .8 * noise(p, 1.1, 2, 53) + .35 * bias + .8 * edge - .25; lich = ss(.95, 1.6, noise(p, .013, 3, 54, 1.4) + .5 * noise(p, .05, 2, 55) + .30 * np.clip(patch, -2, 1.8)) * np.where((n[:, 1] < -.5) & (np.abs(p[:, 0]) < 1.8), .25, 1); drip = ss(.35, 1.5, .7 * fine + .7 * st + .6 * patch + 1.0 * edge - .2) * ss(0., .5, bias)
    c = lerp(c, C(.20, .180, .145), .40 * die * ss(.2, 1.6, patch + .6 * tear)); c = lerp(c, C(.052, .049, .040), .72 * die * lich * ss(.2, 1.0, patch)); c = lerp(c, C(.075, .068, .054), .75 * die * drip); h = h + .0006 * die * lich
    # inscription of 1775 on the south die and the date of 1833: bronze letters, nearly black
    f = (n[:, 1] < -.9) & (z < -2.7) & (z > -4.3); q = np.where(f)[0]; L = [(t, w * .755, 0, -2.945 - i * .0786, .056) for i, (t, w) in enumerate(TEXT)]      # heights and widths from photo 21
    L += [('JOACHIMUS . MACHADIUS . DE . CASTRO . INVENIT . ET . SCULPSIT', 1.43, -1.02, -3.715, .036), ('BARTHOLOMAEUS . DACOSTA . STATUAM . EQUESTREM . EX . AERE . FUDIT', 1.68, .80, -3.715, .036)]
    rim = np.minimum(np.abs(np.abs(p[:, 0]) - 1.76) + 9 * (np.abs(z + 3.235) > .515), np.abs(np.abs(z + 3.235) - .515) + 9 * (np.abs(p[:, 0]) > 1.76)); rim = ss(.012, .004, rim) * f; c = lerp(c, C(.16, .14, .115), .7 * rim); h -= .006 * rim      # edge of the sunk panel
    ink = np.zeros(len(p), 'f4'); ink[q] = letters(p[q, 0], z[q], L); q = np.where((p[:, 1] < -1.5) & (z > -.52) & (z < -.29) & wall)[0]; a = 1.432 * np.arctan2(p[q, 0], -(p[q, 1] + 1.21)); ink[q] = np.maximum(ink[q], letters(a, z[q], [('* 12 DE OUTUBRO DE 1833 *', 1.52, 0, -.452, .082)]))
    c = lerp(c, C(.030, .033, .028), .93 * ink); h = h + .0035 * ink; return c, np.where(ink > .5, .55, rr), 0 * h, h

# ---- tiles
def flat(n, m):
    """Points of a flat tile of m metres laid on a ring in 4D would repeat; here the noise box itself repeats: sizes are whole parts of the tile."""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n; return x, y
def cloud(n, beta, lo=0, seed=0, up=1.):
    r = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(n)[:, None] * n * up, np.fft.rfftfreq(n)[None] * n); a = np.fft.irfft2(np.where(f > max(lo, .5), 1 / np.maximum(f, 1) ** beta, 0) * np.exp(1j * r.uniform(0, 2 * np.pi, f.shape)), (n, n)); return (a / a.std()).astype('f4')
def bumps(h, m): dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * m); dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * m); q = np.stack([-dx, -dy, np.ones_like(h)], 2); return q / np.linalg.norm(q, axis=2, keepdims=True) * .5 + .5
def stone(n=2048, m=2.4):
    """Lioz for steps, kerb, wall and pillars (2.4 m a tile): clouds, veins, shell flecks, pits, bush-hammer grain, stains."""
    big, mid, sm, gr = cloud(n, 1.7, 0, 1), cloud(n, 1.2, 6, 2), cloud(n, 1.0, 30, 3), cloud(n, .5, 150, 4); a = np.ones((n, n, 3), 'f4') * C(.655, .598, .480); a *= (1 + .030 * big + .028 * mid + .024 * sm + .032 * gr)[..., None]; a = lerp(a, C(.50, .470, .408), .45 * ss(.2, 2.2, cloud(n, 1.5, 2, 5))); a = lerp(a, C(.56, .475, .39), .20 * ss(.8, 2.4, cloud(n, 1.4, 3, 6)))
    v = ss(.050, .0, np.abs(cloud(n, 1.6, 1, 7, 2.2))) * ss(-.2, 1., cloud(n, 1.4, 2, 8)); a = lerp(a, C(.34, .29, .24), .42 * v); fl = ss(1.8, 2.6, cloud(n, .9, 40, 9)); a *= (1 + .10 * fl)[..., None]; pit = ss(2.1, 2.9, cloud(n, .75, 60, 10)) * ss(-.6, .8, mid); a *= (1 - .38 * pit)[..., None]; dk = ss(1.1, 2.6, cloud(n, 1.3, 5, 11)); a = lerp(a, C(.33, .30, .255), .40 * dk)
    h = .0008 * mid * .5 + .00035 * sm + .00022 * gr - .0018 * pit - .0004 * v; save('stone_c', srgb(a), 88); save('stone_n', bumps(h, m / n), 55); r = np.clip(.82 + .04 * mid + .03 * sm - .05 * dk, 0, 1); save('stone_r', np.stack([0 * r + 1, r, 0 * r], 2), 78, True)
def steps(n=2048, m=2.4):
    """One step, 2.4 m wide and 1.2 m high: riser below, nose at 0.4, tread above (photos 70, 71): dark dirty risers with a black line under the nose, worn pale edge with chips, tread grey at the back."""
    k = n // 2; pick = lambda *a: cloud(n, *a)[:k]; mid, sm, gr = pick(1.2, 6, 62), pick(1., 30, 63), pick(.5, 150, 64); wide = cloud(n, 1.5, 1, 65)[k // 2][None] * np.ones((k, 1), 'f4'); fine = (lambda a: a / a.std())(cloud(n, 1.05, 10, 66, 7.)[:k]); h = ((np.arange(k) + .5) / k - .4)[:, None] * 1.2 + .006 * mid * 1.; blot = pick(1.5, 3, 67)
    a = np.ones((k, n, 3), 'f4') * C(.622, .568, .458); a *= (1 + .035 * mid + .028 * sm + .035 * gr)[..., None]; v = ss(.05, 0, np.abs(pick(1.6, 2, 68))) * ss(-.2, 1., blot); a = lerp(a, C(.34, .29, .24), .4 * v)
    riser = ss(-.030, -.050, h); under = np.exp(-np.clip(-.044 - h, 0, 9) / (.030 + .022 * np.clip(fine + .5 * wide, -.8, 2.5))) * riser; a = lerp(a, C(.330, .292, .235), .45 * riser * ss(-2.4, 1.6, blot + .7 * fine + .4 * sm)); a = lerp(a, C(.085, .075, .060), np.clip(under * ss(-1.3, .8, fine + .7 * blot + .4 * wide), 0, .70))
    a = lerp(a, C(.10, .088, .070), .45 * riser * ss(.9, 1.8, fine + .6 * blot)); foot = ss(-.150, -.205, h); a = lerp(a, C(.16, .14, .11), .55 * foot * ss(-2.6, 2.0, mid + .5 * blot + .5 * sm)); spot = ss(1.7, 2.2, sm + .5 * blot) * riser; a = lerp(a, C(.07, .064, .054), .4 * spot)
    tread = ss(.01, .05, h); a = lerp(a, C(.430, .390, .328), .55 * tread * ss(-2.2, 2.6, blot + .6 * mid + .6 * sm)); back = ss(.20, .33, h); a = lerp(a, C(.225, .200, .160), .55 * back * ss(-2.4, 2.4, blot + .5 * sm + .5 * mid)); nose = np.exp(-((h - .004) / .026) ** 2); a = lerp(a, C(.690, .630, .540), .55 * nose * ss(-1.4, .8, mid))
    chip = ss(1.35, 1.75, pick(1.25, 14, 69) + .35 * nose) * np.exp(-((h + .004) / .024) ** 2); a = lerp(a, C(.50, .44, .355), .7 * chip); pit = ss(2.0, 2.8, pick(.75, 60, 70)); a *= (1 - .42 * pit)[..., None]
    b = .0005 * mid + .0004 * sm + .00024 * gr - .0018 * pit - .0050 * chip; save('steps_c', srgb(a), 86); save('steps_n', bumps(b, m / n), 48); r = np.clip(.84 - .22 * nose * tread + .03 * sm + .03 * mid, 0, 1); save('steps_r', np.stack([0 * r + 1, r, 0 * r], 2), 74, True)
def iron(n=512, m=.5):
    """Thick dark green paint on cast iron (half a metre a tile): brush and rust specks, dust."""
    mid, sm, gr = cloud(n, 1.3, 2, 41), cloud(n, 1., 14, 42), cloud(n, .5, 60, 43); a = np.ones((n, n, 3), 'f4') * C(.022, .046, .036) * (1 + .14 * mid + .10 * sm)[..., None]; a = lerp(a, C(.060, .105, .085), .55 * ss(.4, 2.2, cloud(n, 1.3, 3, 44))); a = lerp(a, C(.10, .055, .030), .7 * ss(2.0, 2.6, cloud(n, 1., 12, 45))); save('iron_c', srgb(a), 86); save('iron_n', bumps(.00020 * mid + .00012 * sm + .00004 * gr, m / n), 82)
    r = np.clip(.50 + .07 * mid + .05 * sm, 0, 1); save('iron_r', np.stack([0 * r + 1, r, 0 * r], 2), 78, True)

def tone(name):
    """The walk's sky light is blue: the king's own stone is warmed and his bronze darkened for it (judged in the square beside photos 19 and 71). Only here, not in lioz() or bronze(): three other parts import those."""
    return dict(iron_c=C(1, 1, 1), steed_c=C(.60, .52, .45), rider_c=C(.60, .52, .45)).get(name, C(1, .91, .79))

if __name__ == '__main__':
    save_ = save; save = lambda name, a, *k, **kw: save_(name, srgb(np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) * tone(name)) if name.endswith('_c') else a, *k, **kw)
    for k in sys.argv[1:] or ['stone', 'steps', 'iron', 'pedestal', 'steed', 'rider', 'east', 'west', 'front', 'north']: globals()[k]() if k in ('stone', 'steps', 'iron', 'pedestal') else figure(k)
