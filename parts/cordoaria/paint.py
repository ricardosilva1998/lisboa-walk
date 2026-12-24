# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The one picture of the far version (tex/far_c.webp), painted with numpy, nothing taken from photos. Every wall has a patch that knows its windows, bands and ground, so the dirt sits where water runs. Row 0 is the bottom.
Patch(key, w, z0, z1, mat, ...): metres; pack() gives each a place, uv() turns metres on the wall into the picture."""
import math, pathlib, sys, zlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent/'buildings')]
import tex
from tex import smooth, hexc
N, WIDE = 2048, 112.; S = N/WIDE; PAD = 4                            # picture size, metres across, pixels per metre
srgb = lambda c: np.array([12.92*v if v < .0031308 else 1.055*v**(1/2.4) - .055 for v in c], np.float32)
GRIME, DAMP, BARE = hexc('6a6355'), hexc('97907c'), hexc('c4b99f')
rng = lambda key: np.random.default_rng(zlib.crc32(str(key).encode()))

class Patch:
    """mat: base colour name; ops [(y, half width, z0, z1)...]; bars: stone boxes [(y0, y1, z0, z1)...]; per: repeats every w metres from y0 on; wear: how weathered; fine: share of the usual sharpness."""
    def __init__(s, key, w, z0, z1, mat, y0=0., ops=(), bars=(), per=False, wear=1., kind='wall', fine=1.):
        s.key, s.w, s.z0, s.z1, s.mat, s.y0, s.ops, s.bars, s.per, s.wear, s.kind = key, w, z0, z1, mat, y0, ops, bars, per, wear, kind; s.foot = -6.1; s.patched = []; s.full = kind != 'wall' and kind != 'pane'
        s.W, s.H = N if s.full else round(w*S*fine), max(2, round((z1 - z0)*S*fine)); s.x = s.y = 0
    def uv(s, y, z):
        """Picture place of metres along the wall and height."""
        return ((s.x + np.asarray(y)/s.w*s.W)/N, (s.y + np.clip((np.asarray(z) - s.z0)/(s.z1 - s.z0), .002, .998)*s.H)/N)

def pack(patches):
    """Highest first, each where it can sink lowest."""
    sky = np.zeros(N, int)
    for p in sorted(patches, key=lambda p: (-p.full, -p.H, -p.W, str(p.key))):
        q = 0 if p.full else PAD; w = p.W + 2*q; assert w <= N, (p.key, p.W); y, x = min((sky[x:x + w].max(), x) for x in range(0, N - w + 1, 4)); p.x, p.y = x + q, y + PAD; sky[x:x + w] = y + p.H + 2*PAD
    print('PICTURE', sky.max(), 'of', N, 'rows used'); assert sky.max() <= N, 'picture too small'

def cloud(r, h, w, beta, size):
    """Noise as in tex.fbm, but its largest shapes are given in metres, so long walls do not stretch it. Joins at all edges."""
    f = np.hypot(np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None])*S; amp = np.where(f > 1/size, 1/np.maximum(f, 1e-6)**beta, 0); a = np.fft.irfft2(amp*np.exp(1j*r.uniform(0, math.tau, amp.shape)), (h, w)); return (a/max(a.std(), 1e-9)).astype(np.float32)
def line(r, w, beta=1., lo=2):
    """Noise along one row, joins at its ends."""
    f = np.arange(w//2 + 1); a = np.where(f > lo, 1/np.maximum(f, 1.)**beta, 0); q = np.fft.irfft(a*np.exp(1j*r.uniform(0, math.tau, len(f))), w); return q/max(q.std(), 1e-6)
def wall(p, base):
    r = rng(p.key); h, w = p.H, p.W; z = p.z0 + (np.arange(h) + .5)[:, None]/h*(p.z1 - p.z0); x = p.y0 + (np.arange(w) + .5)[None]/w*p.w; wrap = lambda d: (d + p.w/2) % p.w - p.w/2 if p.per or p.full else d
    big, mid, fine, spot = cloud(r, h, w, 1.6, 9), cloud(r, h, w, 1.1, 2), cloud(r, h, w, .5, .4), cloud(r, h, w, 1.3, 2.5); W = p.wear; ash = p.mat == 'stone'; q = .35 if ash else .5 if p.mat == 'street' else 1.; c = base*(1.05 if ash else 1.)*(1 + q*(.022*big + .016*mid) + .013*fine)[..., None]
    c += (.22*W*q*smooth(.2, 1.8, big))[..., None]*(hexc('d8d3bd')*base.mean()*1.25 - c)                                      # bleached
    for _ in range(int(p.w*(p.z1 - p.z0)/22)):                                                                       # mended and painted over
        k = smooth(1.1, .9, np.maximum(abs(wrap(x - p.y0 - r.uniform(0, p.w)))/r.uniform(.3, 1.4), abs(z - r.uniform(p.z0, p.z1))/r.uniform(.25, .9)) + .10*mid); c *= 1 + (k*r.choice([-.055, .05])*W*q)[..., None]
    for y0, y1, lo, hi, k in p.patched: jag = .012*line(r, w, .9, 6)[None] + .006*fine; inside = (abs(wrap(x - (y0 + y1)/2) + .008*fine) < (y1 - y0)/2) & (z > lo + jag) & (z < hi + jag); c = np.where(inside[..., None], c*np.array(k, np.float32), c)      # painted over with another colour
    if p.mat == 'stone':                                                                                              # courses of ashlar
        row = np.floor((z - p.z0)/.62).astype(int); u = (x - p.y0)/2.3 + .5*(row % 2); t = r.normal(0, .014, (99, 99)); c *= (1 + t[row % 99, np.floor(u).astype(int) % 99])[..., None]; up, side = (z - p.z0) % .62, u % 1
        c *= (1 - np.maximum(.20*smooth(1.3/S, .3/S, np.minimum(up, .62 - up)), .07*smooth(1.2/S, .3/S, np.minimum(side, 1 - side)*2.3)))[..., None]
    if p.mat == 'street': c *= (1 + .022*cloud(r, h, w, .8, .5) - .045*smooth(.3, 1.7, cloud(r, h, w, 1., .9)))[..., None]      # finely mottled
    top = p.z1; dirt = .16*np.exp(-(top - z)/.35); a, b = line(r, w, .55, 4)[None], line(r, w, 1.2, 1)[None]; dirt = dirt + .30*W*smooth(.1, 2., a + .6*b)*np.exp(-np.maximum(top - z, 0)/(1.1 + .8*smooth(-1, 1, b)))
    for y, hw, lo, hi in p.ops:
        d = wrap(x - y); out = np.maximum(abs(d) - hw, np.maximum(lo - z, z - hi)); dirt = np.maximum(dirt, .16*np.exp(-np.maximum(out, 0)/.10))
        if lo < -6: continue
        for q in (-hw + .08, hw - .08, *r.uniform(-hw, hw, 3)):                                                       # water off the sill
            sag = lo - z; dirt = dirt + W*r.uniform(.18, .50)*np.exp(-((d - q - .03*np.sin(z*3 + y))/r.uniform(.05, .13))**2)*np.exp(-np.maximum(sag, 0)/r.uniform(.5, 1.9))*(sag > 0)
        dirt = dirt + .13*W*smooth(hw + .1, hw - .1, abs(d))*np.exp(-np.maximum(lo - z, 0)/.6)*(z < lo)
    for y0, y1, lo, hi in p.bars:
        m, hw = (y0 + y1)/2, (y1 - y0)/2; d = np.maximum(abs(wrap(x - m)) - hw, np.maximum(lo - z, z - hi)); dirt = np.maximum(dirt, .15*np.exp(-np.maximum(d, 0)/.10))
        if hw > 1 and lo > -6: dirt = dirt + .26*W*smooth(0, 1.8, a + .4*mid)*np.exp(-np.maximum(lo - z, 0)/.55)*(z < lo)*(abs(wrap(x - m)) < hw)      # below a band
    g = np.exp(-np.maximum(z - p.foot, 0)/(.55 + .40*smooth(-1, 1.5, b)))*W; damp = smooth(.55, 1.15, g + .22*spot); bare = smooth(1.15, 1.35, g*.9 + .30*spot + .10*fine)      # wet foot of the wall, plaster off
    c += (.42*damp)[..., None]*(DAMP*base.mean()*1.45 - c); c += (.55*bare)[..., None]*(BARE*.92 - c); dirt = np.clip(dirt, 0, .75); return c + (dirt*.72)[..., None]*(GRIME - c)
def quoin(p, base):
    """Rough stones .5 m long with a real groove between them; along u. Turned upright on the corners."""
    r = rng(p.key); h, w = p.H, p.W; n = round(WIDE/.5); u = (np.arange(w) + .5)/w*n; k = np.floor(u).astype(int); e = np.minimum(u % 1, 1 - u % 1)*.5; f = cloud(r, h, w, .5, .4); c = base*(1 + r.normal(0, .04, n)[k][None] + .022*f + .010*cloud(r, h, w, 1.2, 3))[..., None]
    c *= (1 + .07*smooth(.10, .05, abs(u % 1 - .82))[None])[..., None]; c += (.09*smooth(.6, 2, cloud(r, h, w, 1., 3)))[..., None]*(GRIME - c); return c*(1 - .45*smooth(.045, .018, e))[None, :, None]
def band(p, base):
    """Plinths and bands: blocks of 1.25 m, upper edge at the top, dirt towards the foot."""
    r = rng(p.key); h, w = p.H, p.W; n = round(WIDE/1.25); u = (np.arange(w) + .5)/w*n; k = np.floor(u).astype(int); e = np.minimum(u % 1, 1 - u % 1)*1.25; d = p.z1 - (p.z0 + (np.arange(h) + .5)[:, None]/S)
    c = base*(1 + r.normal(0, .035, n)[k][None] + .016*cloud(r, h, w, .5, .4) + .010*cloud(r, h, w, 1.2, 3))[..., None]; c *= (1 - .30*smooth(.04, .015, e))[None, :, None]; return c + (.20*smooth(.1, .75, d + .12*line(r, w, .8)[None]))[..., None]*(GRIME*1.1 - c)
def stain(p, base):
    """Old cornice stone: black runs of very different width, clean places between them."""
    r = rng(p.key); h, w = p.H, p.W; m = smooth(-.2, 2.2, .7*line(r, w, .6, 6)[None] + .8*cloud(r, h, w, 1.2, 4) + .5*cloud(r, h, w, .6, .6)); c = band(p, base); return c + (.62*m)[..., None]*(hexc('4d4840') - c)
def brick(p, base):
    """Brick courses, coarser than real so that they read from afar; soot towards the top."""
    r = rng(p.key); h, w = p.H, p.W; z = p.z0 + (np.arange(h) + .5)/h*(p.z1 - p.z0); x = (np.arange(w) + .5)/w*p.w; row = np.floor(z/.3).astype(int); u = x[None]/.55 + .5*(row % 2)[:, None]; t = r.normal(0, .13, (99, 99)); c = base*(1 + t[row[:, None] % 99, np.floor(u).astype(int) % 99])[..., None]
    c = c + (.5*smooth(.12, .02, z % .3))[:, None, None]*(hexc('b7a18c') - c); soot = smooth(12, 20, z[:, None] + 2*cloud(r, h, w, 1.2, 3)) + .3*smooth(.8, 2.2, cloud(r, h, w, 1.4, 4)); return c + np.clip(.45*soot, 0, .5)[..., None]*(hexc('3a2a24') - c)
def plain(p, base): r = rng(p.key); return base*(1 + .012*line(r, p.W, .5, 8))[None, :, None]*np.ones((p.H, 1, 1), np.float32)
def tiles(p, base):
    """Roman tiles: rows up the slope, every tile its own tone, dark where one lies over the next, lichen and soot in clouds."""
    r = rng(p.key); h, w = p.H, p.W; n, m = w//4, round((p.z1 - p.z0)/.37); u = (np.arange(w) + .5)/w*n; v = (np.arange(h) + .5)/h*m; i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    kind = r.random((m, n)); tone = 1 + r.normal(0, .10, (m, n)); hue = np.stack([base, base*np.array([1.06, .95, .88]), base*np.array([.86, .90, .95]), base*np.array([1.14, 1.12, 1.05])])[np.digitize(kind, [.55, .75, .90])]*tone[..., None]; c = hue[j][:, i].astype(np.float32)
    c *= (.70 + .42*np.sin(math.pi*(u % 1)))[None, :, None]; c *= (1 - .30*smooth(.30, .0, v % 1))[:, None, None]; a, b = cloud(r, h, w, 1.5, 14), cloud(r, h, w, .9, 2); c *= (1 + .05*a)[..., None]
    return c + (.42*smooth(.3, 2.1, a + .7*b))[..., None]*(hexc('5b5348') - c)
def pane(p, base):
    """Glass, never twice the same: sky in the upper part, a curtain or a blind behind some; iron grilles; gate leaves."""
    r = rng(p.key); h, w = p.H, p.W; y, x = (np.mgrid[0:h, 0:w] + .5)/np.array([h, w])[:, None, None]; kind, i = p.key; ln = lambda q, at, t: smooth(t, t*.4, abs(q - at))
    if kind == 'glass':
        c = hexc('222a30')*r.uniform(.75, 1.35)*np.ones((h, w, 1)); c = c + (r.uniform(.12, .50)*smooth(.35, 1.05, y + r.uniform(-.35, .35)*(x - .5) + r.uniform(-.2, .2)))[..., None]*(hexc('8fa3b2') - c)
        if i % 5 < 2: k = smooth(.0, .06, y - (0 if i % 2 else r.uniform(.25, .6)))*r.uniform(.45, .8); fold = 1 + .07*np.sin(x*math.tau*r.uniform(3, 7) + r.uniform(0, 6)); c = c + k[..., None]*(hexc('b9b4a4')*fold[..., None]*r.uniform(.75, 1.) - c)
        for at in (.18, .37, .56): c = c + (.8*ln(y, at, .025))[..., None]*(hexc('cfd0cc') - c)
    elif kind == 'bars':
        c = hexc('20262a')*r.uniform(.8, 1.4)*np.ones((h, w, 1)); s = np.maximum.reduce([ln(x, .5, .05), ln(x, .06, .05), ln(x, .94, .05), ln(y, .72, .04), ln(y, .37, .025)]); c = c + (.55*s)[..., None]*(hexc('b9bbb6') - c)
        for q in np.linspace(.08, .92, 7): c = c + (.9*ln(x, q, .035))[..., None]*(hexc('15191b') - c)
        for q in (.1, .3, .5, .7, .9): c = c + (.9*ln(y, q, .025))[..., None]*(hexc('15191b') - c)
    elif kind == 'gate':
        c = base*(1 + .05*cloud(r, h, w, .6, 1))[..., None]
        for q in np.linspace(.04, .96, 17): c = c*(1 + .35*ln(x, q, .022))[..., None]
        for q in (.04, .38, .42, .70, .75): c = c*(1 + .4*ln(y, q, .014))[..., None]
        c = c*(1 - .7*ln(x, .5, .02))[..., None]; a = np.arctan2(y - .75, x - .5); c = np.where((y > .75)[..., None], base*(.7 + .8*smooth(.5, .9, np.cos(a*18)))[..., None], c)
    else:
        c = base*(1 + .05*cloud(r, h, w, .6, 1))[..., None]
        for q in np.linspace(0, 1, 11): c = c*(1 - .35*ln(x, q, .016))[..., None]
        for q in (.12, .45, .72): c = c*(1 - .28*ln(y, q, .02))[..., None]*(1 + .18*ln(y, q + .025, .016))[..., None]
        c = c*(1 - .6*ln(x, .5, .016))[..., None]; c = c + (.4*smooth(.16, 0, y))[..., None]*(hexc('7b7a66') - c)
    return c
def picture(patches, colour, name='far_c', save=None):
    """Paint all patches into one picture; the edges run on for a few pixels, so that nothing shows from next door."""
    out = np.full((N, N, 3), .5, np.float32); how = dict(wall=wall, blank=wall, quoin=quoin, band=band, stain=stain, plain=plain, tiles=tiles, pane=pane, brick=brick)
    for p in patches: a = np.clip(how[p.kind](p, srgb(colour[p.mat])), 0, 1); q = 0 if p.full else PAD; a = np.pad(a, ((PAD, PAD), (q, q), (0, 0)), 'edge') if not p.per else np.pad(np.pad(a, ((0, 0), (q, q), (0, 0)), 'wrap'), ((PAD, PAD), (0, 0), (0, 0)), 'edge'); out[p.y - PAD:p.y + p.H + PAD, p.x - q:p.x + p.W + q] = a
    tex.TEX = HERE/'tex'; tex.TEX.mkdir(exist_ok=True); (save or tex.save)(out, name, 84)
