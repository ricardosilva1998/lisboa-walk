# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""All pictures of the near version, painted by rule (no photo pixels): uv run -q --with numpy --with scipy --with pillow python parts/castle/paint.py [wall|ground|stain|grass|plants|flags] [--small]
wall.webp + wall_n.webp   one sheet for all masonry, 12.8 x 12.8 m; REGION says where each kind of stone lies
cobble, gravel (+ _n)     4 x 4 m, repeat;  stain.webp  water runs with alpha;  plants.webp  tufts and cypress with alpha;  soil.webp  earth round a foot"""
import math, sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
TEX = Path(__file__).resolve().parent/'tex'; SMALL = '--small' in sys.argv
SIDE, PX, GUT = 12.8, (1024 if SMALL else 4096), (4 if SMALL else 16); K = PX/SIDE                      # sheet in metres, pixels, gutter, pixels per metre
# name: x, y (metres from the lower left corner of the sheet), width, height, real width, real height of the picture
REGION = {'rubble': (0, 0, 8, 4), 'foot': (0, 4, 8, 4), 'slab': (8, 0, 4.8, 4.8), 'plaster': (8, 4.8, 4.8, 3.2), 'ashlar': (0, 8, 4.8, 4.8), 'blocks': (4.8, 8, 4.8, 3.2), 'merlon': (4.8, 11.2, 4.8, 1.6), 'brick': (9.6, 8, 3.2, 2.4), 'roof': (9.6, 10.4, 3.2, 1.6), 'wood': (9.6, 12, 1.6, .8), 'iron': (11.2, 12, .8, .8), 'pale': (12, 12, .8, .8)}
BLOCKS = [(.42, .3), (.52, .3), (.64, .34), (.78, .34), (.9, .36), (1.05, .36)]                          # cut stones for corners and arches: length, height; each in 'blocks' several times

def noise(h, w, cell, rnd, octaves=4, tile=True):
    """Soft noise that repeats, -1..1, cell = size of the biggest patches in pixels (or (y, x))."""
    cy, cx = (cell if np.ndim(cell) else (cell, cell)); out = np.zeros((h, w), np.float32); amp = total = 0; a = 1.
    for o in range(octaves):
        gy, gx = max(1, round(h/cy*2**o)), max(1, round(w/cx*2**o))
        if o and (gy > h or gx > w): break
        gy, gx = min(gy, h), min(gx, w)
        g = rnd.normal(size=(gy, gx)).astype(np.float32); y = (np.arange(h) + .5)/h*gy - .5; x = (np.arange(w) + .5)/w*gx - .5
        yi, xi = np.floor(y).astype(int), np.floor(x).astype(int); fy, fx = y - yi, x - xi; fy, fx = (f*f*(3 - 2*f) for f in (fy, fx)); G = lambda i, j: g[np.ix_((yi + i) % gy, (xi + j) % gx)]
        fy, fx = fy[:, None].astype(np.float32), fx[None].astype(np.float32); out += a*((G(0, 0)*(1 - fx) + G(0, 1)*fx)*(1 - fy) + (G(1, 0)*(1 - fx) + G(1, 1)*fx)*fy); total += a*a; a *= .55
    return out/np.sqrt(total)/1.1
def step(x, a, b): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def rgb(h): return (np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)/255)

def courses(W, H, rnd, rows, widths, warp, split=0., k=K, corner=.05):
    """Stones in rough courses; everything repeats at the borders. Returns stone number, distance to its edge in metres (rounded corners), stone centre height, number of stones."""
    h, w = round(H*k), round(W*k); a, b = warp
    wx = noise(h, w, .32*k, rnd, 3)*a + noise(h, w, .07*k, rnd, 2)*b; wy = noise(h, w, .45*k, rnd, 3)*a + noise(h, w, .08*k, rnd, 2)*b
    x = ((np.arange(w) + .5)/k)[None] + wx; y = ((np.arange(h) + .5)/k)[:, None] + wy
    e = [0.]
    while e[-1] < H: e.append(e[-1] + rnd.uniform(*rows))
    e = np.array(e)*H/e[-1]; n = len(e) - 1; ym = np.mod(y, H); r = np.clip(np.searchsorted(e, ym, side='right') - 1, 0, n - 1); lo, hi = e[r], e[r + 1]; ident = np.zeros((h, w), int); dist = np.zeros((h, w), np.float32); mid = np.zeros((h, w), np.float32); count = 0
    for i in range(n):
        m = r == i; c = [0.]
        while c[-1] < W: c.append(c[-1] + rnd.uniform(*widths)*(.7 + .6*(e[i + 1] - e[i])/np.mean(rows)))
        c = np.array(c)*W/c[-1]; X = np.mod(x[m] - (off := rnd.uniform(0, W)), W); j = np.clip(np.searchsorted(c, X, side='right') - 1, 0, len(c) - 2); l, g = c[j], c[j + 1]; b0, b1 = np.full(X.shape, e[i]), np.full(X.shape, e[i + 1]); Y = ym[m]
        cut = rnd.uniform(size=len(c)) < split; at = e[i] + (e[i + 1] - e[i])*rnd.uniform(.35, .65, len(c)); up = cut[j] & (Y > at[j]); dn = cut[j] & ~up; b0 = np.where(up, at[j], b0); b1 = np.where(dn, at[j], b1)
        dx, dy = np.minimum(X - l, g - X), np.minimum(Y - b0, b1 - Y); q = corner; round_ = q - np.hypot(np.maximum(q - dx, 0), np.maximum(q - dy, 0)); dist[m] = np.where((dx < q) & (dy < q), round_, np.minimum(dx, dy)); ident[m] = count + 2*j + up; mid[m] = (b0 + b1)/2; count += 2*len(c)
    return ident, dist, mid, count

def broken(W, H, rnd, rows, widths, squash=.62, loose=.24, k=K):
    """Unworked stones in rough courses: straight broken edges, sharp corners, small ones between large ones. Same results as courses()."""
    from scipy.spatial import cKDTree
    h, w = round(H*k), round(W*k); e = [0.]
    while e[-1] < H: e.append(e[-1] + rnd.uniform(*rows))
    e = np.array(e)*H/e[-1]; pts = []
    for a, b in zip(e, e[1:]):
        c = [0.]
        while c[-1] < W: c.append(c[-1] + rnd.uniform(*widths)*(.55 + .45*(b - a)/np.mean(rows)))
        c = np.array(c)*W/c[-1]; g = np.diff(c); x = c[:-1] + g*(.5 + rnd.uniform(-loose, loose, len(g))) + rnd.uniform(0, W); y = (a + b)/2 + (b - a)*rnd.uniform(-loose, loose, len(g)); pts.append(np.c_[np.mod(x, W), np.mod(y, H)])
    pts = np.concatenate(pts); n = len(pts); more = np.concatenate([pts + [i*W, j*H] for i in (-1, 0, 1) for j in (-1, 0, 1)]); num = np.tile(np.arange(n), 9); near = ((more > -1) & (more < [W + 1, H + 1])).all(1); more, num = more[near]*[squash, 1], num[near]
    wx, wy = noise(h, w, .10*k, rnd, 3)*.005, noise(h, w, .10*k, rnd, 3)*.005; q = np.stack([(((np.arange(w) + .5)/k)[None] + wx)*squash, ((np.arange(h) + .5)/k)[:, None] + wy], -1).reshape(-1, 2); dd, ii = cKDTree(more).query(q, k=2, workers=-1); gap = np.linalg.norm(more[ii[:, 0]] - more[ii[:, 1]], axis=1); d = (dd[:, 1]**2 - dd[:, 0]**2)/(2*gap)
    return num[ii[:, 0]].reshape(h, w), d.reshape(h, w).astype(np.float32), pts[num[ii[:, 0]], 1].reshape(h, w), n

WARM = ['cfb47f', 'd8c290', 'bfa470', 'dccb9e', 'c8b283', 'aa9266', 'd9caa4', 'b39c70', 'c3a164', 'd3bf90']
def stones(ident, dist, count, rnd, joint, mortar, tones, k=K, face=.006, var=.10, relief=.02, sandy=.07, calm=.62):
    """Colour and height (metres) of a wall from its stones."""
    h, w = dist.shape; pal = np.stack([rgb(c) for c in tones]); base = pal.mean(0) + (pal[rnd.integers(0, len(pal), count)] - pal.mean(0))*calm; base = base*(1 + rnd.normal(0, var*.6, (count, 1)))*(1 + rnd.normal(0, .007, (count, 3))); edge = dist + noise(h, w, .03*k, rnd, 2)*joint*.45
    on = step(edge, joint*.55, joint*1.25)[..., None]; grain = noise(h, w, .012*k, rnd, 2)[..., None]; fine = noise(h, w, .06*k, rnd, 3)[..., None]; broad = noise(h, w, .8*k, rnd, 3)[..., None]
    col = base[ident]*(1 + .07*fine + .055*grain); pits = step(noise(h, w, .022*k, rnd, 2), 1.6, 2.2)[..., None]; col = col*(1 - .22*pits)
    m = rgb(mortar)*(1 + sandy*grain + .06*fine); col = m*(1 - on) + col*on; col = col*(1 - .12*np.exp(-((edge - joint*.8)/(joint*.5 + .003))**2)[..., None])*(1 + .05*broad)
    tilt = rnd.normal(0, 1, count)[ident]; z = on[..., 0]*(relief*(.55 + .45*step(edge, 0, .05)) + relief*.22*tilt) + face*.5*fine[..., 0] + face*.28*grain[..., 0] - .004*pits[..., 0]
    return col, z.astype(np.float32)

def region_pictures(rnd):
    out = {}; R = lambda n: REGION[n][2:]; px = lambda v: round(v*K)
    # ---- rubble, and the same wall with cut blocks in its lower part
    W, H = R('rubble'); i, d, mid, n = broken(W, H, rnd, (.08, .20), (.13, .38), loose=.30); h, w = d.shape
    def buried(d, ident, count, tones, bare, soft=.045):
        """Old wall as in photos 743 and 745: lime mortar flush with the stones, which show as worn faces of any size, not as cells with an outline."""
        N = lambda cell, o=3: noise(h, w, cell*K, rnd, o); pal = np.stack([rgb(c) for c in tones]); tone = pal[rnd.integers(0, len(pal), count)]*(1 + rnd.normal(0, .06, (count, 1))); sunk = soft*np.clip(rnd.beta(1.4, 2.4, count)[ident]*1.5 - bare - .30*np.clip(N(1.3, 4), -1.2, 1.2), 0, 1.6)
        fine, grain, mid_ = N(.05), N(.011, 2), N(.22); e = d + .007*N(.05) + .004*N(.018, 2) - sunk; on = step(e, .002, .014)[..., None]; col = tone[ident]*(1 + .035*fine + .055*grain + .03*mid_)[..., None]
        lime = rgb('c9b58b')*(1 + .05*N(.7, 4) + .04*mid_ + .03*fine + .06*grain)[..., None]; sand = step(N(.016, 2), 1.5, 2.1)[..., None]; lime = lime*(1 - .16*sand)
        hole = step(N(.045, 2), 1.95, 2.3)*(1 - .7*on[..., 0]); up = np.clip(rnd.normal(.5, .8, count), -.6, 2)[ident]
        z = (on[..., 0]*(.010 + .010*up)*(.5 + .5*step(e, 0, .045)) + .0025*fine + .0020*grain + .005*mid_ - .016*hole).astype(np.float32)
        under = sum(np.clip(np.roll(z, -round(q*K), 0) - z - .3*q, 0, .03) for q in (.008, .016, .028)); under = nd.gaussian_filter(under, .004*K, mode='wrap')      # the sky lights from above: a thin shade below each stone that stands out
        return (lime*(1 - on) + col*on)*((1 - .5*hole)*(1 - np.clip(under*20, 0, .55)))[..., None], z
    FACES = ['c3ad7e', 'b8a173', 'cebb90', 'b39b6c', 'c8b384', 'bea678', 'b9ab8d', 'd2c39d', 'c2a26c', 'c9ae7e', 'bca87f', 'c6b589']*4 + ['b9946a', 'd6cbad', 'aca08a', 'cbb06f']
    col, z = buried(d, i, n, FACES, .42); out['rubble'] = col, z
    i2, d2, mid2, n2 = courses(W, H, rnd, (.24, .40), (.32, .80), (.010, .006), .16, corner=.02); c2, z2 = buried(d2, i2, n2, ['c4ae80', 'bca578', 'ccb98e', 'c0aa7c', 'b59d70', 'c6ae80', 'd0c19b'], .75, .03)
    edge = 2.0 + rnd.normal(0, .75, n2); low = mid2 < edge[i2]; keep = (low & (np.arange(h)[:, None]/K < 3.5))[..., None]; out['foot'] = np.where(keep, c2, col), np.where(keep[..., 0], z2 + .006, z)
    # ---- regular cut stone
    W, H = R('ashlar'); i, d, _, n = courses(W, H, rnd, (.30, .42), (.42, .95), (.005, .003), .10, corner=.012); out['ashlar'] = stones(i, d, n, rnd, .008, 'b9a881', WARM[:8] + ['c8a874'], relief=.014, var=.09, calm=.62, face=.010)
    # ---- walk floors: big worn flags, grey, moss in the joints
    W, H = R('slab'); i, d, _, n = courses(W, H, rnd, (.38, .75), (.45, 1.1), (.05, .010), .12, corner=.04); c, z = stones(i, d, n, rnd, .014, '7d745f', ['a49a86', 'b0a58e', '998f7c', 'aa9d85', 'a08f74'], relief=.008, var=.06); h, w = d.shape; moss = (step(noise(h, w, .5*K, rnd, 4), .4, 1.2)*step(.05 - d, 0, .04))[..., None]; out['slab'] = c*(1 - moss) + rgb('5d5f3a')*moss, z
    # ---- grey cement render of the barbican parapet, broken here and there down to the brick
    W, H = R('brick'); bi, bd, _, bn = courses(W, H, rnd, (.062, .066), (.22, .25), (.003, .003), 0, corner=.006); bc, bz = stones(bi, bd, bn, rnd, .006, 'a89878', ['95573a', '874a32', '9e6444', '7a4530', 'a5764f'], relief=.010, var=.14); out['brick'] = bc, bz
    W, H = R('plaster'); h, w = px(H), px(W); f = noise(h, w, .9*K, rnd, 5); g = noise(h, w, .02*K, rnd, 3); run = noise(h, w, (1.1*K, .34*K), rnd, 4); c = rgb('b0a58c')*(1 + .10*f + .05*g)[..., None]; dirt = step(run + .5*f, .3, 1.8)[..., None]; c = c*(1 - .30*dirt); pale = step(-f, .6, 1.2)[..., None]; c = c*(1 - .8*pale) + rgb('c2b28e')*(1 + .06*g)[..., None]*.8*pale
    pit = step(noise(h, w, .035*K, rnd, 3), 1.35, 1.75); worn = step(noise(h, w, .45*K, rnd, 5), .95, 1.10); c = c*(1 - .30*pit)[..., None]; c = c*(1 - worn)[..., None] + rgb('b9a47c')*(1 + .12*g + .08*noise(h, w, .06*K, rnd, 3))[..., None]*worn[..., None]; z = .003*g + .004*f - .006*pit - .010*worn + .003*g*worn; out['plaster'] = c, z.astype(np.float32)      # pits, and places where the top coat is gone
    # ---- single cut stones for corners and arches
    W, H = R('blocks'); h, w = px(H), px(W); c = np.ones((h, w, 3), np.float32)*rgb('9a8a6b'); z = np.zeros((h, w), np.float32); y = 0.; yy, xx = np.mgrid[0:h, 0:w]/K; F, G1, G2 = noise(h, w, .10*K, rnd, 4), noise(h, w, .012*K, rnd, 2), noise(h, w, .03*K, rnd, 2); table = []
    for row in range(9):
        x = 0.; order = rnd.permutation(6); hh = .355
        for q in order:
            L, T = BLOCKS[q]
            if x + L > W or y + T > H: continue
            wob = .004*F + .0025*G2; dx, dy = np.minimum(xx - x, x + L - xx), np.minimum(yy - y, y + T - yy); dd = np.minimum(dx, dy) + wob; m = (dx > 0) & (dy > 0); on = step(dd, .003, .011); tone = rgb(['d8c595', 'dfcfa4', 'cfb882', 'c9b88f', 'd4bd86', 'bfa878'][rnd.integers(6)])*(1 + rnd.normal(0, .05)); s = tone*(1 + .09*F + .05*G1 + .03*G2)[..., None]; s = s*(1 - .25*np.exp(-(dd/.012)**2))[..., None]
            c[m] = (c*(1 - on[..., None]) + s*on[..., None])[m]; z[m] = (on*.012 + .003*F + .0015*G1)[m]; table.append((round(x, 3), round(y, 3), L, T, int(q))); x += L
        y += hh
    out['blocks'] = c, z; out['table'] = table
    # ---- merlons: weathered dark at the top, lichen
    W, H = R('merlon'); i, d, _, n = courses(W, H, rnd, (.20, .30), (.30, .7), (.010, .004), .15, corner=.02); c, z = stones(i, d, n, rnd, .013, 'a39377', WARM[:8] + ['a89c86', '948a76'], relief=.020, var=.10, face=.012); h, w = d.shape; v = (np.arange(h)/K)[:, None]; age = step(v + .28*noise(h, w, .35*K, rnd, 4), .35, 1.5)[..., None]*.85
    grey = rgb('8b8475')*(1 + .16*noise(h, w, .05*K, rnd, 4))[..., None]; c = c*(1 - age) + (grey*.65 + c*.25)*age; lich = step(noise(h, w, .07*K, rnd, 4), 1.35, 1.6)[..., None]*age; c = c*(1 - lich) + rgb('b5ad92')*lich; out['merlon'] = c, z
    # ---- roof tiles, wood, iron
    W, H = R('roof'); h, w = px(H), px(W); yy, xx = np.mgrid[0:h, 0:w]/K; q = np.mod(xx, .2)/.2; row = np.floor(yy/.32); t = np.mod(yy, .32)/.32; wave = np.abs(q - .5)*2; id_ = (row*16 + np.floor(xx/.2)).astype(int); tone = rnd.normal(1, .08, 400)[id_]; c = rgb('a56c50')*tone[..., None]*(1 + .09*noise(h, w, .06*K, rnd, 4))[..., None]; c = c*(1 - .55*step(wave, .72, .95) - .28*step(t, .86, 1.))[..., None]; old = step(noise(h, w, .4*K, rnd, 4), .3, 1.4)[..., None]*.5; out['roof'] = c*(1 - old) + rgb('8c7f69')*old, (.05*np.sqrt(np.clip(1 - wave**2, 0, 1)) + .012*(1 - t)).astype(np.float32)
    W, H = R('wood'); h, w = px(H), px(W); q = np.mod(np.arange(w)/K, .16)/.16; gap = step(np.abs(q - .5)*2, .9, .98)[None]; g = noise(h, w, (.5*K, .012*K), rnd, 3); c = rgb('6b4a34')*(1 + .16*g)[..., None]*(1 - .7*gap)[..., None]*np.ones((h, w, 1)); out['wood'] = c, (.003*g - .008*gap).astype(np.float32)
    W, H = R('iron'); h, w = px(H), px(W); g = noise(h, w, .05*K, rnd, 4); out['iron'] = rgb('4b4d4e')*(1 + .10*g)[..., None], (.0008*g).astype(np.float32)
    W, H = R('pale'); h, w = px(H), px(W); g = noise(h, w, .25*K, rnd, 5); f = noise(h, w, .012*K, rnd, 2); pit = step(noise(h, w, .02*K, rnd, 2), 1.7, 2.2); out['pale'] = rgb('cfc8b6')*(1 + .07*g + .04*f - .18*pit)[..., None], (.0012*f + .001*g - .002*pit).astype(np.float32)
    return out

def slopes(z, k, strength=1.):
    gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1))*k/2*strength; gy = (np.roll(z, -1, 0) - np.roll(z, 1, 0))*k/2*strength; gx, gy = (g/np.sqrt(1 + (g/1.4)**2) for g in (gx, gy)); n = 1/np.sqrt(gx**2 + gy**2 + 1); return np.stack([-gx*n, -gy*n, n], -1)*.5 + .5
def shade(c, z, k):
    """Soft darkness in hollows, so that the wall keeps its relief in the shade."""
    r = .035*k; low = nd.gaussian_filter(z, r, mode='wrap') - z; return c*(1 - np.clip(low*13, -.08, .42))[..., None]
def save(name, a, q, small=1):
    im = Image.fromarray((a[::-1].clip(0, 1)*255 + .5).astype(np.uint8))                                # row 0 is the bottom, as in uv
    if small > 1: im = im.resize((im.width//small, im.height//small), Image.LANCZOS)
    TEX.mkdir(exist_ok=True); im.save(TEX/f'{name}.webp', quality=q, method=4); print(name, im.size, round((TEX/f'{name}.webp').stat().st_size/1e6, 2), 'MB', 'mean', (a.reshape(-1, a.shape[-1]).mean(0)[:3]*255).round())

def sheet():
    import json
    rnd = np.random.default_rng(11); pics = region_pictures(rnd); (TEX.parent/'blocks.json').write_text(json.dumps(pics.pop('table'))); C = np.zeros((PX, PX, 3), np.float32); N = np.zeros((PX, PX, 3), np.float32) + [.5, .5, 1]
    for name, (c, z) in pics.items():
        x, y, w, h = REGION[name]; c, n = shade(c, z, K), slopes(z, K); X, Y, W, H = (round(v*K) for v in (x, y, w, h))
        for big, small in ((C, c), (N, n)):                                                               # inside the gutter the picture is squeezed; the gutter repeats it
            q = np.asarray([nd.zoom(small[..., i], ((H - 2*GUT)/small.shape[0], (W - 2*GUT)/small.shape[1]), order=1, mode='grid-wrap', grid_mode=True) for i in range(3)]).transpose(1, 2, 0); mode = 'edge' if name in ('blocks', 'wood', 'iron', 'pale') else 'wrap'
            if name == 'foot': q = np.pad(q, ((GUT, 0), (GUT, GUT), (0, 0)), 'wrap'); q = np.concatenate([q, big[round(REGION['rubble'][1]*K) + GUT:round(REGION['rubble'][1]*K) + 2*GUT, X:X + W]], 0)       # above the foot the rubble goes on
            else: q = np.pad(q, ((GUT, GUT), (GUT, GUT), (0, 0)), mode)
            big[Y:Y + H, X:X + W] = q
    save('wall', C, 56); save('wall_n', N, 58, 2)

def ground():
    k = 128 if SMALL else 512; rnd = np.random.default_rng(23); S = 4
    i, d, _, n = broken(S, S, rnd, (.07, .15), (.08, .24), .95, .45, k=k); c, z = stones(i, d, n, rnd, .012, 'b3a37f', ['cdbf9f', 'd6c8a8', 'bfb08f', 'dacfb3', 'b5a88e', 'cfbc94', 'c6b797'], k=k, relief=.016, var=.10, face=.006, calm=.8); h, w = d.shape; dark = ((rnd.uniform(size=n) < .07)[i]*step(d, .004, .010))[..., None]; c = c*(1 - .62*dark) + rgb('6d675c')*.62*dark
    dust = step(noise(h, w, .9*k, rnd, 4), .2, 1.3)[..., None]*.55; c = c*(1 - dust*step(.045 - d, 0, .05)[..., None]) + rgb('b09c78')*dust*step(.045 - d, 0, .05)[..., None]; save('cobble', shade(c, z, k), 72); save('cobble_n', slopes(z, k), 74, 2)
    k = 64 if SMALL else 256; h = w = S*k; i = noise(h, w, .02*k, rnd, 2); f = noise(h, w, .5*k, rnd, 5); c = rgb('b7a27f')*(1 + .10*i + .07*f)[..., None]; st = noise(h, w, .035*k, rnd, 2); s = step(st, 1.1, 1.4)[..., None]; c = c*(1 - s) + rgb('c9bda4')*(1 + .1*i)[..., None]*s; z = .003*i + .006*s[..., 0] + .004*f; save('gravel', shade(c, z, k), 74); save('gravel_n', slopes(z, k), 74)
    k = 64 if SMALL else 256; i, d, _, n = courses(S, S, rnd, (.55, .85), (.8, 1.5), (.010, .008), 0, k=k, corner=.012); c, z = stones(i, d, n, rnd, .006, '8f8470', ['cfc3a8', 'c4b79b', 'd8ccb2', 'bdb096'], k=k, relief=.010, var=.05, face=.002); save('slabs', shade(c, z, k), 74); save('slabs_n', slopes(z, k), 74)      # smooth paths across the square

def grass():
    """Short park grass, blade by blade, 3 x 3 m that repeat."""
    from PIL import ImageDraw
    n = 256 if SMALL else 1536; rnd = np.random.default_rng(41); f = noise(n, n, n/4, rnd, 4); dry = step(noise(n, n, n/5, rnd, 4), .5, 1.6); base = rgb('4a5128')*(1 + .15*f)[..., None]; im = Image.fromarray((base*255).astype(np.uint8)); d = ImageDraw.Draw(im); count = 5000 if SMALL else 150000; P = rnd.uniform(0, n, (count, 2)); A = rnd.uniform(0, 6.283, count); L = rnd.uniform(.012, .05, count)*n/3; T = rnd.uniform(0, 1, count); c0, c1, c2 = rgb('55662c'), rgb('8b9a4c'), rgb('b3a468')
    for (x, y), a, l, t, i in zip(P, A, L, T, np.linspace(.45, 1.1, count)):
        q = dry[int(y), int(x)]; c = c0*(1 - t) + c1*t; c = (c*(1 - .75*q) + c2*.75*q)*i; e = (x + l*math.cos(a), y + l*math.sin(a)); col = tuple((c*255).clip(0, 255).astype(int))
        for ox in ((0, n) if e[0] < 0 else (0, -n) if e[0] > n else (0,)):
            for oy in ((0, n) if e[1] < 0 else (0, -n) if e[1] > n else (0,)): d.line([x + ox, y + oy, e[0] + ox, e[1] + oy], fill=col, width=1 if n < 1000 or t < .7 else 2)
    a = np.asarray(im, np.float32)/255; z = nd.gaussian_filter(a.mean(-1), 1.0, mode='wrap')*.045; save('grass', a, 48); save('grass_n', slopes(z, n/3, .8), 70, 2)

def plants():
    """One sheet with alpha, four cells: cypress spray (upright, foot at the bottom), closed cypress green (body of the tree), blue-green fescue tuft, wild grass tuft. Pines, olives and broad trees come from parts/props."""
    from PIL import ImageDraw
    n = 256 if SMALL else 512; k = 2; N = n*k; rnd = np.random.default_rng(51); out = Image.new('RGBA', (2*n, 2*n)); mix = lambda a, b, t: a*(1 - t) + b*t
    def cell(q, draw, lo, hi, solid=False):
        im = Image.new('RGBA', (N, N), tuple(int(v*255) for v in (lo + hi)/2) + (255 if solid else 0,)); d = ImageDraw.Draw(im)
        def blade(x, y, a, l, w, t, bend=0.):
            c = tuple((mix(lo, hi, np.clip(t, 0, 1))*rnd.uniform(.86, 1.12)*255).clip(0, 255).astype(int)) + (255,); p = [(x, y)]; m = 5
            for i in range(m): a_ = a + bend*(i + 1)/m; p.append((p[-1][0] + math.cos(a_)*l/m, p[-1][1] - math.sin(a_)*l/m))
            for i in range(m): d.line([p[i], p[i + 1]], fill=c, width=max(1, round(w*(1 - .75*i/m))))
        draw(blade, N/512); a = np.asarray(im, np.float32); al = a[..., 3:]/255; low = nd.gaussian_filter(np.dstack([a[..., :3]*al, al]), (6, 6, 0)); fill = np.where(low[..., 3:] > .02, low[..., :3]/np.maximum(low[..., 3:], 1e-3), (lo + hi)/2*255)      # colour goes on under the clear parts, else the edges turn dark
        im = Image.fromarray(np.dstack([np.where(al > 0, a[..., :3], fill), al*255]).clip(0, 255).astype(np.uint8), 'RGBA').resize((n, n), Image.LANCZOS); out.paste(im, ((q % 2)*n, (q//2)*n))
    def spray(blade, u):                                                                           # a dozen loose plumes, dark between them, no clear outline
        plumes = sorted([(rnd.uniform(110, 402), rnd.uniform(200, 490), rnd.uniform(110, 230), rnd.normal(0, .28)) for _ in range(24)], key=lambda p: p[1])
        for q_, (x0, y0, long, lean) in enumerate(plumes):
            for i in range(95):
                h = rnd.uniform()**.9; x = x0 + math.sin(lean)*long*h + rnd.normal(0, 22*(1 - .8*h)); y = y0 + 18 - math.cos(lean)*long*h
                for j in range(3): blade(x*u, min(y, 508)*u, math.pi/2 - lean + rnd.normal(0, .55), rnd.uniform(12, 30)*u, 4.2*u, .10 + .45*i/95 + rnd.uniform(-.12, .22))
    def body(blade, u):
        for i in range(5200): x, y = rnd.uniform(-10, 522, 2); blade(x*u, y*u, math.pi/2 + rnd.normal(0, .5), rnd.uniform(16, 42)*u, 5*u, .05 + .6*i/5200 + rnd.uniform(-.2, .2))
    def fescue(blade, u):
        for i in range(900): a = rnd.normal(0, .62); blade((256 + rnd.normal(0, 26))*u, 508*u, math.pi/2 - a*.75, rnd.uniform(250, 430)*(1 - .16*abs(a))*u, 3.4*u, .15 + .75*i/900 + rnd.uniform(-.2, .2), -a*1.1)
    def wild(blade, u):
        for i in range(130): x = 256 + rnd.normal(0, 85); a = (x - 256)/260 + rnd.normal(0, .22); blade(x*u, 510*u, math.pi/2 - a*.8, rnd.uniform(130, 420)*u, rnd.uniform(4, 8)*u, rnd.uniform(0, 1), -a*rnd.uniform(.4, 1.6))
    cell(0, spray, rgb('27391f'), rgb('56683a')); cell(1, body, rgb('1b2917'), rgb('46573099'[:6]), True); cell(2, fescue, rgb('44584a'), rgb('93a893')); cell(3, wild, rgb('3f4e28'), rgb('7a864a'))
    TEX.mkdir(exist_ok=True); out.save(TEX/'plants.webp', quality=68, method=4, exact=True); print('plants', out.size, round((TEX/'plants.webp').stat().st_size/1e6, 2), 'MB, solid', [round(float((np.asarray(out)[(q//2)*n:(q//2 + 1)*n, (q % 2)*n:(q % 2 + 1)*n, 3] > 127).mean()), 2) for q in range(4)])
    n = 128; yy, xx = (np.mgrid[0:n, 0:n] + .5)/n*2 - 1; r = np.hypot(xx, yy) + .16*noise(n, n, n/5, rnd, 4, tile=False); a = (1 - step(r, .12, .80))*(.72 + .12*noise(n, n, n/16, rnd, 3)); a *= 1 - step(np.hypot(xx, yy), .8, .97); Image.fromarray((np.dstack([np.ones((n, n, 3))*rgb('4a3f30'), a]).clip(0, 1)*255).astype(np.uint8), 'RGBA').save(TEX/'soil.webp', quality=80, exact=True)      # earth and shade round a foot

def flags():
    """Portugal (left) and the city of Lisbon (right), 3 x 2 m each; the cloth's light comes from its folds."""
    from PIL import ImageDraw
    n = 1024; im = Image.new('RGB', (1536, 512)); d = ImageDraw.Draw(im); W, H = 768, 512; y = H/2; d.rectangle((0, 0, W*.4, H), fill=(0, 92, 48)); d.rectangle((W*.4, 0, W, H), fill=(196, 28, 36)); x = W*.4; r = H*.25; gold = (236, 196, 40)
    d.ellipse((x - r, y - r, x + r, y + r), outline=gold, width=13); d.ellipse((x - r*.45, y - r, x + r*.45, y + r), outline=gold, width=9); d.ellipse((x - r, y - r*.42, x + r, y + r*.42), outline=gold, width=9); d.line((x - r, y, x + r, y), fill=gold, width=9); d.line((x - r*.7, y - r*.7, x + r*.7, y + r*.7), fill=gold, width=9)
    shield = lambda k: [(x - k*.62, y - k*.75), (x + k*.62, y - k*.75), (x + k*.62, y + k*.1), (x + k*.42, y + k*.55), (x, y + k*.8), (x - k*.42, y + k*.55), (x - k*.62, y + k*.1)]; d.polygon(shield(r*.92), fill=(200, 24, 32), outline=(255, 255, 255)); d.polygon(shield(r*.60), fill=(245, 245, 240))
    for a, b in ((0, 0), (-.19, 0), (.19, 0), (0, -.22), (0, .22)): d.rectangle((x + a*r - 8, y + b*r - 10, x + a*r + 8, y + b*r + 10), fill=(20, 40, 120))
    for a, b in ((-.46, -.55), (0, -.57), (.46, -.55), (-.46, -.1), (.46, -.1), (-.36, .35), (.36, .35)): d.rectangle((x + a*r - 7, y + b*r - 7, x + a*r + 7, y + b*r + 7), fill=gold)
    c = np.array([W*1.5, y]); e = [(W, 0), (W*1.5, 0), (2*W, 0), (2*W, y), (2*W, H), (W*1.5, H), (W, H), (W, y)]
    for i in range(8): d.polygon([tuple(c), e[i], e[(i + 1) % 8]], fill=((236, 236, 232), (26, 26, 28))[i % 2])
    d.ellipse((c[0] - 74, y - 80, c[0] + 74, y + 80), fill=(224, 190, 70)); d.polygon([(c[0] - 44, y - 52), (c[0] + 44, y - 52), (c[0] + 44, y + 12), (c[0], y + 60), (c[0] - 44, y + 12)], fill=(236, 236, 232)); d.polygon([(c[0] - 34, y + 6), (c[0] + 34, y + 6), (c[0] + 20, y + 28), (c[0] - 20, y + 28)], fill=(40, 38, 36)); d.rectangle((c[0] - 3, y - 40, c[0] + 3, y + 6), fill=(60, 50, 40))
    a = np.asarray(im.resize((768, 256), Image.LANCZOS), np.float32)/255; save('flags', a*.94 + .02, 82)

def stain():
    h, w = (256, 256) if SMALL else (1024, 1024); rnd = np.random.default_rng(31); a = np.zeros((h, w), np.float32); u = (np.arange(w) + .5)/w*4; v = 1 - ((np.arange(h) + .5)/h)[:, None]        # four runs side by side, v = distance from the top
    lean = noise(h, w, (h/3, w/10), rnd, 3); run = noise(h, w, (h/2.2, w/50), rnd, 3); spot = noise(h, w, w/40, rnd, 4); q = np.abs(np.mod(u[None] + .10*lean, 1) - .5)*2; wide = np.array([.55, .8, .4, .95])[np.clip(np.floor(u), 0, 3).astype(int)][None]; long = np.array([.95, .6, .85, .5])[np.clip(np.floor(u), 0, 3).astype(int)][None]
    a = step(wide - q, 0, .55)*(1 - step(v, long*.25, long))*(.55 + .3*run + .22*spot); a *= step(v, 0, .015); edge = step(np.abs(np.mod(u, 1) - .5)*2, .8, .98)[None]; a = np.clip(a*(1 - edge), 0, .82); c = np.ones((h, w, 3))*rgb('2f2a22'); save('stain', np.dstack([c, a]).astype(np.float32), 80)

if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.startswith('-')] or ['wall', 'ground', 'stain', 'grass', 'plants', 'flags']
    for t in todo: {'wall': sheet, 'ground': ground, 'stain': stain, 'grass': grass, 'plants': plants, 'flags': flags}[t]()
