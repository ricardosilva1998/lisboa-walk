# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the near version, all computed with a fixed seed (no photo is used).
uv run -q --with numpy --with scipy --with pillow python parts/docas/tex.py [name...]      writes tex/<name>_c.webp (colour), _n.webp (normal), _r.webp (roughness in green)
SIZE: metres that one picture covers; near.py reads it."""
import pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE/'tex'; N = 1024
SIZE = dict(brick=2., paint=2., tile=3.44, rubble=5., plank=2.4, paving=2.4, concrete=3., steel=1.6, rust=1., cloth=1.2, gel=2.4)
if __name__ == '__main__':
    sys.path.insert(0, str(HERE.parent/'statues')); import cap
    import numpy as np
    from PIL import Image
    from scipy.spatial import cKDTree
def srgb(c): c = np.clip(c, 0, 1); return np.where(c < .0031308, 12.92*c, 1.055*c**(1/2.4) - .055)
def cloud(r, lo, hi, p=1., n=N, ax=1.):
    """Tiling noise with waves between lo and hi per picture, mean 0, spread 1. ax > 1: stretched along the picture's width."""
    f = np.fft.fftfreq(n)*n; q = np.hypot(f[None]*ax, f[:, None]); a = np.where((q >= lo) & (q <= hi), 1/np.maximum(q, 1)**p, 0); g = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n)))*a).real; return (g - g.mean())/g.std()
def step(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def save(name, col, h=None, rough=None, q=(86, 76), size=None):
    """col linear 0..1, h height in metres, rough 0..1 (saved at half size)."""
    TEX.mkdir(exist_ok=True); Image.fromarray((srgb(col[..., :3])*255 + .5).astype(np.uint8)).save(TEX/f'{name}_c.webp', quality=q[0], method=6)
    if h is not None: d = 2*(size or SIZE[name])/h.shape[0]; n = np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1))/d, (np.roll(h, -1, 0) - np.roll(h, 1, 0))/d, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n*.5 + .5)*255 + .5).astype(np.uint8)).save(TEX/f'{name}_n.webp', quality=q[1], method=6)
    if rough is not None: g = np.clip(rough, .04, 1)[::2, ::2]; Image.fromarray((np.stack([g*0 + 1, g, g*0], -1)*255).astype(np.uint8)).save(TEX/f'{name}_r.webp', quality=70, method=6)
    print(name, 'mean', (col[..., :3].reshape(-1, 3).mean(0)).round(3), [round((TEX/f'{name}_{s}.webp').stat().st_size/1e3) for s in 'cnr' if (TEX/f'{name}_{s}.webp').exists()], 'KB')
def rows(r, heights, lengths, warp=0.):
    """Courses of blocks. heights: course heights (sum 1); lengths(i): joints of course i in 0..1. Number of the block, distance to the nearest joint, both 0..1."""
    y, x = np.meshgrid((np.arange(N) + .5)/N, (np.arange(N) + .5)/N, indexing='ij'); x = (x + cloud(r, 8, 60)*warp) % 1; y = (y + cloud(r, 8, 60)*warp) % 1; e = np.r_[0, np.cumsum(heights)]; e /= e[-1]; c = np.clip(np.searchsorted(e, y, 'right') - 1, 0, len(heights) - 1)
    dy = np.minimum(y - e[c], e[c + 1] - y); num = np.zeros((N, N), int); dx = np.ones((N, N)); k = 0; along = np.zeros((N, N))
    for i in range(len(heights)):
        j = np.sort(np.asarray(lengths(i)) % 1); q = c == i; s = np.searchsorted(j, x[q], 'right'); a = np.r_[j[-1] - 1, j, j[0] + 1]; num[q] = k + s % len(j); dx[q] = np.minimum(x[q] - a[s], a[s + 1] - x[q]); along[q] = x[q] - a[s]; k += len(j)
    return num, dx, dy, k, along
V3 = lambda *c: np.array(c)
_brick = {}
def _bricks(r):
    """Shared by raw and painted brick: 25 courses, stretchers and headers in turn."""
    if not _brick: q = np.random.default_rng(5); _brick['a'] = rows(q, np.ones(25), lambda i: (np.arange(8)/8 + q.normal(0, .0016, 8) + .0625*(i % 4 == 2)) if i % 2 == 0 else np.arange(16)/16 + .031 + q.normal(0, .0014, 16), .0006)
    n, dx, dy, k, _ = _brick['a']; return n, np.minimum(dx, dy)*2., k
def brick(r):
    """Red-brown, sooty, a few burnt or replaced; mortar mostly level with the face."""
    n, d, k = _bricks(r); d = d + cloud(r, 60, 300, .6)*.0008; inb = step(.0035, .0068, d); t, hue = r.normal(0, 1, k), r.normal(0, 1, k); u = r.random(k); b = V3(.300, .098, .050)*(1 + .15*np.clip(t, -2, 2)[:, None])*(1 + np.outer(np.clip(hue, -2, 2), (.02, .13, .18)))
    b[u < .07] *= V3(.48, .5, .6); b[u > .95] *= V3(1.25, 1.5, 1.6); g, s, m = cloud(r, 50, 420, .6), cloud(r, 4, 50), cloud(r, 1, 8); soot = step(.2, 2.4, m + .5*s)[..., None]
    col = b[n]*(1 + .10*g + .07*s)[..., None]; mort = V3(.27, .215, .165)*(1 + .15*g + .16*s)[..., None]; c = (mort*(1 - inb[..., None]) + col*inb[..., None])*(1 - .34*soot); chip = step(2.1, 2.7, cloud(r, 20, 160, .7))[..., None]; c = c*(1 - chip) + V3(.40, .19, .12)*chip
    save('brick', c, inb*.0042*(1 + .3*t[n]*.5) + g*.0004 - chip[..., 0]*.003, .88 + .05*g*.5)
def paint(r):
    """Painted brick, white: the colour comes from the vertex tint. Joints half filled, paint thin on edges, flaked in places."""
    n, d, k = _bricks(r); inb = step(.002, .0085, d); g, s, m = cloud(r, 50, 420, .6), cloud(r, 5, 60), cloud(r, 1, 9); t = r.normal(0, 1, k); flake = step(1.9, 2.15, cloud(r, 10, 130, .9) + .25*m)[..., None]; dirt = step(-.5, 3.2, m + .7*s + .35*g)
    c = V3(.86, .85, .83)*((.90 + .10*inb)*(1 + .025*t[n] + .02*g)*(1 - .15*dirt))[..., None]; c = c*(1 - flake) + V3(.50, .36, .28)*(1 + .15*g)[..., None]*flake; save('paint', c, inb*.0026 + g*.0003 - flake[..., 0]*.0012, .72 + .12*flake[..., 0] + .04*s, size=2.)
def tile(r):
    for s in 'cn': shutil.copy(HERE.parent/f'maat/tex/rooftile_{s}.webp', TEX/f'tile_{s}.webp')
    print('tile copied from parts/maat')
def rubble(r):
    """Quay wall: rough limestone lumps of 15 to 60 cm, laid flat, in brown mortar that fills half of the gap."""
    pts = []; tries = r.random((9000, 2)); size = r.uniform(.5, 1.7, 9000)
    for p, z in zip(tries, size):       # each stone keeps its own distance, so big and small lie mixed
        if all(np.hypot((abs(p[0] - q[0]) - round(abs(p[0] - q[0])))*.62, abs(p[1] - q[1]) - round(abs(p[1] - q[1]))) > .034*(z + w)/2*1.42 for q, w in pts): pts.append((p, z))
    P = np.array([p for p, _ in pts]); w = np.array([z for _, z in pts]); y, x = np.meshgrid((np.arange(N) + .5)/N, (np.arange(N) + .5)/N, indexing='ij'); x = x + cloud(r, 6, 50)*.0055; y = y + cloud(r, 6, 50)*.004; al = np.vstack([P + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)])*(.62, 1); ids = np.tile(np.arange(len(P)), 9)
    d, i = cKDTree(al).query(np.c_[(x*.62).ravel(), y.ravel()], 3); W = w[ids[i]]*.015; e = d - W; o = np.argsort(e, 1); e = np.take_along_axis(e, o, 1); num = ids[np.take_along_axis(i, o, 1)[:, 0]].reshape(N, N); gap = ((e[:, 1] - e[:, 0])*5).reshape(N, N)
    g, f, m, s = cloud(r, 60, 460, .5), cloud(r, 14, 160, .9), cloud(r, 5, 40), cloud(r, 1, 6); inb = step(.012, .05, gap + .010*f); k = len(P); t, u = np.clip(r.normal(0, 1, k), -2, 2), np.clip(r.normal(0, 1, k), -2, 2)
    b = V3(.53, .485, .41)*(1 + .19*t[:, None])*(1 + np.outer(u, (.012, 0, -.03))); rust = r.random(k) > .94; b[rust] *= V3(.95, .84, .70)
    c = b[num]*(1 + .10*f + .07*g + .06*m)[..., None]*(1 - .32*step(.7, 2.4, f - .3*m))[..., None]; mort = V3(.205, .168, .122)*(1 + .15*g + .2*m)[..., None]; c = (c*inb[..., None] + mort*(1 - inb[..., None]))*(1 - .18*step(0, 2.5, s + .4*m))[..., None]
    print('stones', k); save('rubble', c, step(0, .16, gap)*.032*(1 + .35*t[num]) + f*.0042 + g*.0010, .9 + .05*f, q=(86, 72))
def plank(r):
    """Deck boards of 12 cm along the picture's width, silver-brown, grooved, screwed every 60 cm in pairs, worn unevenly."""
    n, dx, dy, k, _ = rows(r, np.ones(20), lambda i: [(.125 + .25*r.integers(4)), ]); y, x = np.meshgrid((np.arange(N) + .5)/N, (np.arange(N) + .5)/N, indexing='ij'); dx, dy = dx*2.4, dy*2.4 + cloud(r, 2, 40, 1.)*.0007
    gap = step(.0022, .0050, dy)*step(.0010, .0030, dx); t, u = np.clip(r.normal(0, 1, k), -2, 2), np.clip(r.normal(0, 1, k), -2, 2); grain = cloud(r, 14, 460, .55, ax=9); g, m, s = cloud(r, 60, 460, .5), cloud(r, 4, 40), cloud(r, 1, 7)
    b = V3(.268, .222, .180)*(1 + .17*t[:, None])*(1 + np.outer(u, (.05, 0, -.06))); b[r.random(k) < .08] *= V3(1.32, 1.18, .98)          # a few newer boards
    bow = ((y*20) % 1 - .5); groove = .5 + .5*np.cos((y*20 % 1)*math_tau*9); wear = step(-.8, 1.6, m + .8*s); c = b[n]*(1 + .16*grain + .05*g + .07*m)[..., None]*(1 - .10*groove*(1 - wear))[..., None]; crack = step(2.2, 2.6, grain + .35*m)*gap; c = c*(1 - .55*crack[..., None])
    sx = ((x*4 - .5) % 1 - .5)*.6; sy = (np.abs(bow) - .30)*.12; rr = np.hypot(sx + ((n*7919) % 13 - 6)*.0007, sy); lost = ((n*31 + (x*4 - .0).astype(int)*17) % 11) == 0; screw = step(.0052, .0040, rr)*~lost; hole = step(.0052, .0035, rr)*lost; halo = np.exp(-(rr/.016)**2); drip = np.exp(-(sy/.006)**2)*np.exp(-np.abs(sx)/.05)
    c = c*(1 - .38*halo - .16*drip)[..., None]; c = c*(1 - screw[..., None]) + V3(.21, .19, .17)*screw[..., None]; c = c*(1 - .8*hole)[..., None]; lich = step(1.7, 2.3, cloud(r, 8, 120, .8) + .5*s)[..., None]; c = c*(1 - .35*lich) + V3(.34, .34, .27)*.35*lich
    c = c*(.10 + .90*gap)[..., None]; save('plank', c, gap*.0075 - groove*.0009*(1 - .7*wear) + grain*.00035 - crack*.0014 - screw*.0008 - hole*.002, .80 - .10*wear*.5 + .04*g)
math_tau = 6.283185307
def paving(r):
    """Promenade: concrete blocks 20 x 10 cm in running bond, brick-red and grey mixed, sand in the joints."""
    n, dx, dy, k, _ = rows(r, np.ones(24), lambda i: np.arange(12)/12 + (i % 2)/24 + r.normal(0, .0006, 12), .0004); d = np.minimum(dx, dy)*2.4; inb = step(.0016, .0052, d + cloud(r, 60, 300, .5)*.0005); t = np.clip(r.normal(0, 1, k), -2, 2); u = r.random(k); g, m, s, f = cloud(r, 90, 500, .3), cloud(r, 5, 50), cloud(r, 1, 7), cloud(r, 30, 200, .6)
    b = np.where(u[:, None] < .74, V3(.285, .185, .145), V3(.255, .225, .195))*(1 + .10*t[:, None]); b[u > .97] *= .72; c = b[n]*(1 + .13*g + .06*m)[..., None]*(1 - .26*step(0, 2.6, s + .6*m))[..., None]; gum = step(3.1, 3.3, cloud(r, 20, 70, .2))[..., None]; c = c*(1 - .45*gum)
    j = V3(.185, .160, .130)*(1 + .15*f)[..., None]; j = np.where((cloud(r, 6, 50) > 1.5)[..., None], V3(.10, .115, .055), j); save('paving', c*inb[..., None] + j*(1 - inb[..., None]), inb*.0035 + t[n]*.0006 + g*.0004, .86 + .05*f)
def concrete(r):
    """Grey-beige cast concrete, neutral enough to be tinted: stains, pits, hair cracks, cloudy."""
    g, f, m, s = cloud(r, 90, 500, .3), cloud(r, 20, 200, .7), cloud(r, 4, 40), cloud(r, 1, 6); pit = step(2.3, 2.9, cloud(r, 60, 260, .2)); y, x = np.mgrid[0:N, 0:N]/N; p = r.random((26, 2)); al = np.vstack([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); d, _ = cKDTree(al).query(np.c_[(x + cloud(r, 5, 80)*.012).ravel(), (y + cloud(r, 5, 80)*.012).ravel()], 2); cr = step(.0016, .0004, (d[:, 1] - d[:, 0]).reshape(N, N))*step(.4, 1.4, cloud(r, 1, 5))
    c = V3(.66, .635, .59)*(1 + .05*g + .05*f + .05*m)[..., None]*(1 - .30*step(-.2, 2.8, s + .6*m + .25*f))[..., None]*(1 - .45*pit - .5*cr)[..., None]; save('concrete', c, f*.0008 + g*.0005 - pit*.003 - cr*.002, .86 + .04*f)
def steel(r):
    """Painted metal, white: tinted per part. Chalky patches, scratches, a few rust freckles."""
    g, f, m, s = cloud(r, 90, 500, .3), cloud(r, 20, 200, .7), cloud(r, 4, 40), cloud(r, 1, 6); fr = step(2.75, 3.2, cloud(r, 20, 240, .6) + .3*s)[..., None]; halo = step(2.0, 3.2, cloud(r, 12, 80, .8))[..., None]; scr = step(2.9, 3.3, cloud(r, 60, 500, .3, ax=.07))
    c = V3(.88, .875, .86)*(1 + .018*g + .02*f)[..., None]*(1 - .17*step(-.4, 2.8, m + .7*s))[..., None]*(1 - .22*scr)[..., None]; c = c*(1 - .25*halo*V3(.5, .9, 1.2)); c = c*(1 - fr) + V3(.27, .115, .05)*fr; save('steel', c, f*.00025 + fr[..., 0]*.0006 - scr*.0002, .45 + .10*step(-1, 2, m) + .35*fr[..., 0], q=(84, 60))
def gel(r):
    """Painted plastic of boats, white: tinted. Chalky clouds, thin dirt that ran down, fine scratches along."""
    m, s, f = cloud(r, 3, 30), cloud(r, 1, 5), cloud(r, 40, 400, .5); run = step(.5, 2.8, cloud(r, 8, 220, .4, ax=.055).T); scr = step(2.8, 3.4, cloud(r, 60, 500, .3, ax=.05)); c = V3(.94, .935, .92)*(1 + .012*f + .018*m)[..., None]*(1 - .20*step(-.3, 2.6, s + .6*m))[..., None]; c = c*(1 - (.34*run)[..., None]*V3(.7, .9, 1.25))*(1 - .24*scr)[..., None]
    save('gel', c, f*.00004 + m*.0006, .22 + .10*step(-1, 2, m) + .25*scr + .12*run, q=(82, 60))
def rust(r):
    """Old iron: scale in dark brown and orange."""
    g, f, m, s = cloud(r, 90, 500, .3), cloud(r, 20, 200, .7), cloud(r, 4, 40), cloud(r, 1, 6); a, b = step(-1.2, 1.4, f + .5*m)[..., None], step(.6, 2., m + .4*f)[..., None]; c = V3(.085, .040, .028)*(1 - a) + V3(.215, .085, .035)*a; c = c*(1 - b) + V3(.33, .145, .055)*b; save('rust', c*(1 + .14*g)[..., None], f*.0012 + g*.0005, .9 + .05*f)
def cloth(r):
    """Awning and umbrella cloth, white: tinted. Weave, soft creases, water marks."""
    y, x = np.mgrid[0:N, 0:N]/N; w = np.sin(x*math_tau*256)*np.sin(y*math_tau*256); g, f, m, s = cloud(r, 90, 500, .3), cloud(r, 6, 60, 1.2), cloud(r, 4, 30), cloud(r, 1, 6); ring = np.exp(-((m - 1.1)/.10)**2)
    c = V3(.86, .85, .82)*(1 + .035*w + .02*g)[..., None]*(1 - .15*step(-.3, 2.6, s + .6*m) - .07*ring)[..., None]; save('cloth', c, f*.00035 + g*.00015 + w*.00006, .9 + .02*f, q=(82, 62))
def stain(r):
    """Transparent marks, 4 x 2 fields of 256 x 512: three dark rain runs, contact dirt / two rust runs, white bird lime, algae."""
    H, W = 512, 256; out = np.zeros((2*H, 4*W, 4)); y, x = np.mgrid[0:H, 0:W]; y, x = y/H, x/W; side = step(0, .16, x)*step(1, .84, x)
    def runs(k, seed):
        q = np.random.default_rng(seed); a = np.zeros((H, W))
        for _ in range(k): c, w, l, z = q.uniform(.1, .9), q.uniform(.008, .05), q.uniform(.25, .97), q.uniform(.25, .9); xx = x - c - .02*np.sin(y*9 + z*20)*y; a = np.maximum(a, z*np.exp(-(xx/w)**2)*step(l, l*.25, y)*step(0, .03, y))
        n = cloud(q, 6, 200, .7)[:H, :W]; return np.clip(a*(1 + .3*n), 0, 1)
    n1, n2 = cloud(r, 6, 120, .9)[:H, :W], cloud(r, 3, 40)[:H, :W]; soft = step(1, .05, y)
    F = [(runs(26, 1)*.75 + .35*soft*step(-1, 2, n2), (.035, .030, .024)), (runs(16, 2)*.8, (.040, .034, .026)), (runs(34, 3)*.6 + .2*soft, (.03, .027, .022)), (step(0, 1, y)**2*step(-1.6, 1.4, n1)*.75, (.045, .038, .028)),
        (runs(9, 4)*.95 + step(.9, 2., n1 + 1.6*step(.35, 0, y))*.8*step(.5, .1, y), (.24, .085, .03)), (step(.5, 1.6, n1 + 1.9*np.exp(-((x - .5)/.3)**2 - ((y - .4)/.32)**2) - .7), (.20, .075, .032)), (runs(7, 6)*.85, (.62, .60, .55)), (step(.1, 1.5, n1 + 2.4*y - 1.1)*.85, (.050, .062, .028))]
    for i, (a, c) in enumerate(F): j, k = divmod(i, 4); edge = side*(step(0, .02, y) if i != 3 else 1)*(step(1, .93, y) if i not in (3, 7) else 1); out[j*H:(j + 1)*H, k*W:(k + 1)*W] = np.dstack([np.broadcast_to(V3(*c), (H, W, 3))*(1 + .25*n1)[..., None], np.clip(a*edge, 0, 1)*(.5 if i < 3 else 1)])
    Image.fromarray((np.dstack([srgb(out[..., :3]), out[..., 3]])*255 + .5).astype(np.uint8)).save(TEX/'stain_c.webp', quality=85, method=6, exact=True); print('stain', round((TEX/'stain_c.webp').stat().st_size/1e3), 'KB')
def room(r):
    """Back walls of the restaurants behind the glass, 4 strips of 10.5 x 2.6 m (1024 x 256): bar with bottles, brick with pictures, panels with kitchen hatch, blackboard and shelves. Warm lamps are painted in."""
    out = np.zeros((1024, 1024, 3)); W, H = 1024, 256; y, x = np.mgrid[0:H, 0:W]; g, m = cloud(r, 30, 300, .6), cloud(r, 2, 20)
    def rect(im, x0, x1, y0, y1, c): im[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] = c
    base = [(.20, .135, .085), (.26, .12, .07), (.33, .29, .22), (.12, .14, .13)]
    for k, b in enumerate(base):
        im = np.ones((H, W, 3))*V3(*b)*(1 + .06*g[:H] + .10*m[:H])[..., None]
        if k == 1: im *= (1 - .3*((y % 9 < 1.5) | ((x + (y//9 % 2)*11) % 22 < 1.5)))[..., None]
        if k in (0, 2): im *= (1 - .22*((x % (46 if k else 92)) < 2))[..., None]
        if k in (0, 3):                         # shelves with bottles and glasses behind a counter
            for z in (52, 92, 132):
                a0, a1 = (150, 760) if k == 0 else (420, 980); rect(im, a0, a1, z + 26, z + 30, V3(.30, .20, .11)); q = a0 + 4
                while q < a1 - 8:
                    w = r.integers(4, 8); h = r.integers(11, 25)
                    if r.random() < .86: rect(im, q, q + w, z + 26 - h, z + 26, V3(*[(.05, .16, .06), (.30, .13, .03), (.42, .40, .33), (.22, .03, .03), (.05, .07, .12), (.45, .33, .08)][r.integers(6)])*r.uniform(.6, 1.3)); rect(im, q + w//2 - 1, q + w//2 + 1, z + 21 - h, z + 26 - h, V3(.2, .16, .1))
                    q += w + r.integers(1, 5)
            rect(im, 100, 820, 176, 256, V3(.17, .095, .05)); rect(im, 95, 825, 170, 177, V3(.36, .33, .28))
        if k == 1:
            for q in (70, 210, 330, 520, 660, 850): w, h = r.integers(40, 90), r.integers(36, 70); z = 60 + r.integers(-8, 20); rect(im, q, q + w, z, z + h, V3(.05, .035, .025)); im[z + 4:z + h - 4, q + 4:q + w - 4] = np.clip(V3(*r.uniform(.25, .45)*r.uniform(.75, 1.25, 3))*(1 + .5*cloud(r, 2, 14, n=N)[:h - 8, :w - 8, None]), .02, .8)
        if k == 2: rect(im, 330, 640, 70, 165, V3(.55, .54, .50)); rect(im, 340, 630, 78, 157, V3(.30, .31, .30)); [rect(im, 350 + i*36, 372 + i*36, 95 + (i % 3)*6, 157, V3(.42, .43, .42)*r.uniform(.6, 1.1)) for i in range(8)]; rect(im, 800, 880, 60, 256, V3(.20, .10, .05)); rect(im, 60, 230, 80, 170, V3(.045, .05, .045)); [rect(im, 74, 74 + r.integers(50, 140), 92 + i*11, 94 + i*11, V3(.5, .5, .46)) for i in range(7)]
        for q in range(60, 1024, 170 + 13*k): im *= (1 + 1.5*np.exp(-(((x - q)/70)**2 + ((y - 40)/70)**2)))[..., None]*V3(1.02, 1, .97)
        out[k*H:(k + 1)*H] = im*(1 - .45*step(.55, 1, y/H))[..., None]
    save('room', np.clip(out, 0, 1), q=(84, 0))
def leaf(r):
    """One spray of narrow leaves (bamboo and oleander in the tubs), transparent round it."""
    n = 512; c, a = np.zeros((n, n, 3)), np.zeros((n, n)); y, x = np.mgrid[0:n, 0:n]/n
    for i in range(46):
        t = r.random(); ox, oy = .5 + r.normal(0, .035), .98 - .9*t; ang = r.uniform(.25, 1.25)*(-1 if i % 2 else 1); L = r.uniform(.20, .38)*(1 - .3*t); dx, dy = np.sin(ang), -np.cos(ang); u = (x - ox)*dx + (y - oy)*dy; w = (x - ox)*-dy + (y - oy)*dx + .22*u*u*(1 if i % 2 else -1); s = u/L; b = (s > 0) & (s < 1) & (np.abs(w) < .024*np.sin(np.clip(s, 0, 1)**.7*3.1416))
        k = V3(.060, .105, .030)*r.uniform(.6, 1.7)*V3(r.uniform(.8, 1.7), 1, r.uniform(.6, 1.1)); c[b] = (k*(1 - .35*(np.abs(w) < .0022))[..., None]*(1 + .3*s)[..., None])[b]; a[b] = 1
    b = np.abs(x - .5) < .006; b &= y > .1; c[b & (a == 0)] = (.10, .075, .04); a[b] = 1; c[a == 0] = c[a == 1].mean(0); Image.fromarray((np.dstack([srgb(c), a])*255 + .5).astype(np.uint8)).save(TEX/'leaf_c.webp', quality=86, method=6, exact=True); print('leaf cover', a.mean().round(2))
ALL = ['brick', 'paint', 'tile', 'rubble', 'plank', 'paving', 'concrete', 'steel', 'rust', 'cloth', 'gel', 'stain', 'room', 'leaf']
if __name__ == '__main__':
    TEX.mkdir(exist_ok=True)
    for k in sys.argv[1:] or ALL: globals()[k](np.random.default_rng(len(k)*101 + ord(k[0])))
