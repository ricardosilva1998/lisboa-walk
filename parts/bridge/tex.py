# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Surface pictures of the bridge, all calculated, no photos.  python3 tools/slot.py blender -b --factory-startup -P parts/bridge/tex.py [-- name ...]
Colours are multiplied by the vertex colour 'wear' (paint.py), so painted steel is nearly white here. Row 0 is the bottom; every tile repeats without a seam."""
import math, pathlib, sys
import bpy
import numpy as np
TEX = pathlib.Path(__file__).resolve().parent/'tex'

def noise(h, w, seed, lo, hi, sx=1., sy=1.):
    """Seamless noise with features between lo and hi pixels, spread 1; sx, sy stretch it."""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((h, w)).astype(np.float32)); k = np.hypot(np.fft.fftfreq(h)[:, None]*sy, np.fft.rfftfreq(w)[None]*sx)
    f *= np.where((k > 1/hi) & (k < 1/lo), 1/np.maximum(k, 1e-6), 0); a = np.fft.irfft2(f, (h, w)).astype(np.float32); return a/a.std()
def sm(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def mix(c, col, a): return c*(1 - a[..., None]) + np.array(col, np.float32)*a[..., None]
def grey(a, tint=(1, 1, 1)): return (a[..., None]*np.array(tint, np.float32)).astype(np.float32)
def save(name, col, height, px, rough, metal=0., q=80, alpha=None, nq=76):
    """col linear, height in metres, px metres per pixel (x, y)."""
    def put(kind, a, q, al=None):
        h, w = a.shape[:2]; im = bpy.data.images.new(kind, w, h, alpha=al is not None); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
        im.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((h, w, 1)) if al is None else al[..., None]], -1).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(TEX/f'{name}_{kind}.webp'), quality=q); bpy.data.images.remove(im)
    c = np.clip(col, 0, 1); print(name, 'mean colour', c.mean((0, 1)).round(3)); put('base', np.where(c < .0031308, c*12.92, 1.055*c**(1/2.4) - .055), q, alpha)
    gx = (np.roll(height, -1, 1) - np.roll(height, 1, 1))/(2*px[0]); gy = (np.roll(height, -1, 0) - np.roll(height, 1, 0))/(2*px[1]); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); put('normal', n*.5 + .5, nq)
    r = np.broadcast_to(np.asarray(rough, np.float32), height.shape); r = (r[::2, ::2] + r[1::2, ::2] + r[::2, 1::2] + r[1::2, 1::2])/4; put('orm', np.stack([np.ones_like(r), r, np.full_like(r, metal)], -1), 70)

def paint(name, seed, dirt, rust):
    """Painted steel, 4 m tile: chalky fading, runs of dirt, small rust spots with a tail."""
    n = 1024; broad, mid, fine = noise(n, n, seed, 150, 700), noise(n, n, seed + 1, 20, 160), noise(n, n, seed + 2, 2, 14); run = noise(n, n, seed + 3, 6, 700, 1, 14)
    v = .81 + .035*broad + .03*mid + .015*fine + .055*run; c = grey(v); chalk = sm(.6, 2.2, broad*.4 + mid*.3 + run*.8); c = mix(c, (1, 1.25, 1.3), chalk*.5)
    c *= (1 - dirt*sm(.3, 2.2, run*.9 + mid*.5))[..., None]*np.array([1, 1, 1], np.float32)
    spot = sm(2.35 - rust, 2.75 - rust, mid*.75 + fine*.55 + broad*.45); tail = sum(np.roll(spot, -k*6, 0)*(1 - k/14) for k in range(1, 14))/6
    c = mix(c, (.42, .72, .62), np.clip(tail, 0, 1)*.5); c = mix(c, (.30, .80, .66), spot)
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)*(4/n); d = lambda v, p: abs(v - np.round(v/p)*p); dot = lambda a, b: np.exp(-((d(a - .06, 2)**2 + d(b, .125)**2)/.014**2)**2) + np.exp(-((d(a + .06, 2)**2 + d(b, .125)**2)/.014**2)**2)
    seam = np.exp(-(np.minimum(d(x, 2), d(y, 2))/.008)**2); rivet = np.clip(dot(x, y) + dot(y, x), 0, 1); c *= (1 - .32*seam - .10*rivet)[..., None]*(1 + np.array([[.05, -.03], [-.06, .03]], np.float32)[(y//2).astype(int) % 2, (x//2).astype(int) % 2])[..., None]      # plates of 2 m with their rows of rivets
    save(name, c, .0006*mid + .0005*fine*spot + .0002*fine + .004*rivet - .002*seam, (4/n, 4/n), .66 + .05*mid*.5 + .1*chalk + .2*spot)

def concrete():
    """Viaduct and blocks, 12 m tile: four pours, boards, runs under every pour line, tie holes."""
    n = 2048; px = 12/n; y, x = np.mgrid[0:n, 0:n].astype(np.float32)*px; broad, mid, fine = noise(n, n, 11, 300, 1500), noise(n, n, 12, 30, 300), noise(n, n, 13, 2, 16); run = noise(n, n, 14, 10, 1500, 1, 20); rag = noise(n, n, 15, 6, 90)
    k = np.floor(y/3).astype(int) % 4; f = y - np.floor(y/3)*3; v = 1 + np.array([.002, -.004, .003, -.002])[k] + .022*broad + .02*mid + .012*fine + .02*run
    panel = np.random.default_rng(3).uniform(-.006, .006, (4, 5))[k, np.floor(x/2.4).astype(int) % 5]; v += panel
    line = np.exp(-(np.minimum(f, 3 - f)/.026)**2)*sm(-1.4, .6, rag); seam = np.exp(-((x/2.4 - np.round(x/2.4))*2.4/.012)**2)*sm(-.4, 1.2, rag)
    below = np.exp(-(3 - f)/.8)*sm(.2, 2., run*1.1 + mid*.3)                                    # water that leaves a pour line runs down
    hx, hy = (x % 1.2) - .6, (y % 1.5) - .75; hole = np.exp(-((hx**2 + hy**2)/.028**2)**2); pore = sm(2.6, 3.4, fine)
    c = grey(v, (.72, .688, .618)); c = mix(c, (.45, .37, .25), .42*below*sm(.2, 1.2, broad)); c = mix(c, (.25, .235, .20), .035*line + .02*seam + .22*hole); c = mix(c, (.50, .47, .40), .35*sm(1., 2.6, broad*.7 + run*.8)); c *= (1 - .35*pore)[..., None]
    save('concrete', c, -.0006*line - .0004*seam - .006*hole - .002*pore + .0003*fine + .00025*mid, (px, px), .82 + .03*mid)

# ---- pier blocks in the river ----
def inside(poly, X, Y):
    p = np.array(poly, float); r = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, 0)):
        if y0 != y1: r ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0)*(Y - y0)/(y1 - y0) + x0)
    return r
def dolphin(c, X, Z, cx, cz, L, turn, bend, way):
    """Own drawing of a leaping dolphin, as on the real blocks: body along a bent line, dark back, pale belly."""
    s = np.linspace(0, 1, 40); a = turn + bend*(.5 - s); P = np.cumsum(np.stack([np.cos(a), np.sin(a)], 1), 0)*L/40; P -= P.mean(0); N = np.stack([-np.sin(a), np.cos(a)], 1)
    w = L*np.interp(s, [0, .1, .13, .2, .35, .55, .8, .93, 1], [.010, .017, .045, .072, .092, .078, .032, .013, .010]); w0 = L*np.interp(s, [0, .1, .13, .2, .35, .55, .8, .93, 1], [.010, .017, .035, .06, .082, .08, .035, .014, .012])
    put = lambda q: np.stack([cx + way*q[:, 0], cz + q[:, 1]], 1); at = lambda t, h: np.array([np.interp(t, s, P[:, i] + 0*s) for i in (0, 1)]) + h*L*np.array([np.interp(t, s, N[:, i]) for i in (0, 1)])
    body = put(np.vstack([P + N*w[:, None], (P - N*w0[:, None])[::-1]])); belly = put(np.vstack([(P - N*(.28*w0)[:, None])[5:30], (P - N*(w0*.98)[:, None])[5:30][::-1]])); flank = put(np.vstack([(P + N*(.35*w)[:, None])[3:36], (P - N*(.3*w0)[:, None])[3:36][::-1]]))
    fin = put(np.array([at(.36, .09), at(.43, .150), at(.49, .180), at(.555, .192), at(.525, .150), at(.525, .115), at(.55, .07)])); flip = put(np.array([at(.27, -.02), at(.32, -.09), at(.38, -.125), at(.375, -.08), at(.36, -.02)])); fluke = put(np.array([at(.95, 0), at(1, .03), at(1, .03) + (.055*L, .022*L), at(1, 0) + (.03*L, 0), at(1, -.022) + (.06*L, -.012*L), at(1, -.02)]))
    back = inside(body, X, Z) | inside(fin, X, Z) | inside(flip, X, Z) | inside(fluke, X, Z); near = noise(*X.shape, 77, 3, 60); c[back] = (.075, .08, .088); c[inside(flank, X, Z) & back] = (.21, .215, .22); c[inside(belly, X, Z) & back] = (.40, .405, .40); c[inside(flip, X, Z)] = (.075, .08, .088)
    c[back] *= (1 + .07*near[back])[:, None]; e = put(np.array([at(.175, .012)]))[0]; r = np.hypot(X - e[0], Z - e[1])/L; c[r < .011] = (.62, .62, .60); c[r < .0065] = (.03, .03, .035)
def pier():
    """Lower row: long face 38.8 m, upper row: short face 20.8 m (left part); both from 1.2 m under water to 6.2 m above; third row: the round upper block, 0 to 3.9 m, brown runs from its edge."""
    w, h = 2048, 1536; px, pz = 38.8/w, 7.4/512; c = np.zeros((h, w, 3), np.float32); hh = np.zeros((h, w), np.float32); ro = np.zeros((h, w), np.float32)
    for row, items in enumerate(([(3.7, 2.3, 9, -.80, .5, 1), (13.9, 3.2, 15.5, -.07, .22, 1), (27.4, 3.0, 11.5, -.22, 1.5, 1)], [(5.0, 2.5, 10, -.85, .5, 1), (14.6, 2.9, 10.5, -.2, 1.4, -1)], [])):
        Z, X = np.mgrid[0:512, 0:w].astype(np.float32); Z = Z*pz - 1.2; X = X*px; broad, mid, fine, run = noise(512, w, 21 + row, 150, 900), noise(512, w, 23 + row, 12, 150), noise(512, w, 25 + row, 2, 12), noise(512, w, 27 + row, 6, 700, 1, 14)
        a = grey(1 + .03*broad + .025*mid + .015*fine, (.62, .605, .56)); [dolphin(a, X, Z, *i) for i in items]
        line = sum(np.exp(-((Z - z)/.02)**2) for z in (2.6, 4.4)); a = mix(a, (.3, .28, .24), .35*line*sm(-1, 1, mid)); top = 3.9 if row == 2 else 6.2; Z += 1.2*(row == 2); a = mix(a, (.26, .175, .10), .72*sm(.1, 2.0, run + .5*mid)*sm(top - 3.4, top - .2, Z) + .3*sm(top - .35, top, Z)*sm(-1, 1, mid)); a = mix(a, (.42, .37, .27), .45*sm(3.4, 1.2, Z + .5*mid)*(row < 2))
        if row == 2:
            thin = noise(512, w, 41, 2, 900, 1, 40); a = mix(a, (.30, .20, .12), .6*sm(.5, 2.2, thin + .4*run)*sm(-1.2, 3.6, Z)); a = mix(a, (.2, .18, .15), .6*np.exp(-((Z - 1.95)/.025)**2)*sm(-1.5, .3, mid)); r = np.random.default_rng(6)
            for x0, x1, z0, h0 in ((14.5, 18.2, 2.9, .16), (14.8, 15.9, 1.15, .42), (16.4, 17.2, 1.15, .42), (17.9, 20.2, 1.2, .3), (23.4, 24.4, 1.15, .42), (25, 26.6, 1.2, .3), (27.5, 28.3, 1.15, .42)):   # title and rows of signs, unreadable at this size (photo 148)
                k = x0
                while k < x1: g = r.uniform(.4, .8)*h0; a[(X > k) & (X < k + g) & (Z > z0) & (Z < z0 + h0*r.uniform(.7, 1))] = (.09, .09, .095); k += g + .22*h0
            c[1024:] = a; hh[1024:] = .001*mid; ro[1024:] = .8; continue
        e = Z + .03*mid; a = mix(a, (.10, .080, .048), .95*sm(2.06, 1.98, e)); a = mix(a, (.038, .034, .020), sm(1.5, .9, Z + .12*mid)); shell = sm(1.0, 1.7, mid)*sm(1.9, 1.7, e)*sm(1.1, 1.3, e); a = mix(a, (.40, .38, .32), .65*shell)
        c[row*512:row*512 + 512] = a*(1 + .10*fine*sm(2, 1.6, e))[..., None]; hh[row*512:row*512 + 512] = .001*mid + sm(2.04, 1.96, e)*(.02 + .003*mid + .002*fine) - .004*line; ro[row*512:row*512 + 512] = .8 - .45*sm(1.0, .3, e)
    save('pier', c, hh, (px, pz), ro, q=84)

# ---- road ----
def road(name, w, half, lanes, grids, edge):
    """One truss panel (23.02 m) of the road from railing to railing; lanes = dashed lines, grids = open steel grating, edge = edge lines, all as distance from the middle."""
    h = 2048; px, py = 2*half/w, 23.02/h; Y, X = np.mgrid[0:h, 0:w].astype(np.float32); X = X*px - half; Y *= py; A = abs(X); broad, mid, fine, long = noise(h, w, 31, 200, 1500), noise(h, w, 32, 14, 200), noise(h, w, 33, 2, 5), noise(h, w, 34, 8, 1500, 1, 25)
    v = 1 + .11*broad + .09*mid + .20*fine + .09*long; tracks = sum(np.exp(-((A - t)/.32)**2) for a, b in zip((edge[0], *lanes), (*lanes, edge[1])) for t in ((a + b)/2 - .85, (a + b)/2 + .85)); c = grey(v*(1 - .10*tracks), (.074, .073, .073)); hh = .0012*fine; ro = .86 - .10*tracks
    oil = sum(np.exp(-((A - (a + b)/2)/.30)**2) for a, b in zip((edge[0], *lanes), (*lanes, edge[1]))); c = mix(c, (.045, .043, .041), .30*oil*sm(-1, 1.5, long))
    l = lanes[0]; c = mix(c, (.125, .122, .117), .55*sm(.05, .3, A - l)*sm(1.15, .75, A - l + .06*mid)); c = mix(c, (.17, .166, .158), .45*np.exp(-((A - l - .98 + .05*mid + .04*broad)/.07)**2)*sm(-.8, .9, long + .5*mid))     # older, paler strip beside the first lane line with a faint edge (photos 297, 339)
    for a, b in grids:
        g = ((A > a) & (A < b)).astype(np.float32); u, t = (A - a) % .0532, Y % .1151; bar = (u < .0213).astype(np.float32); rod = (t < .024).astype(np.float32); frame = (abs((Y + .575) % 1.15 - .575) < .03).astype(np.float32); m = np.clip(bar*.55 + rod*.4 + frame*.10, 0, 1)
        c = c*(1 - g[..., None]) + g[..., None]*mix(np.broadcast_to(np.array((.016, .015, .015), np.float32), c.shape), (.115, .098, .088), m*(.85 + .1*mid)); hh = hh*(1 - g) + g*.005*m; ro = ro*(1 - g) + g*(.75 - .22*m); rim = np.exp(-(np.minimum(abs(A - a), abs(A - b))/.03)**2); c = mix(c, (.12, .105, .095), rim*.8)
        if b - a < 1: c = mix(c, (.42, .41, .37), .8*np.exp(-((A - a + .05)/.035)**2))
    worn = sm(-2.2, -.4, fine*.6 + mid*.9 + 1.0); dash = sum((abs(A - l) < .075) & (Y % 11.51 < 4) for l in lanes); solid = sum(abs(A - l) < .075 for l in edge); mark = np.clip(dash + solid, 0, 1)*worn; c = mix(c, (.56, .55, .50), .88*mark); hh += .002*mark
    dirt = sm(edge[1] - .1, edge[1] + .7, A) + sm(edge[0] + .05, edge[0] - .25, A); c = mix(c, (.12, .108, .09), .55*np.clip(dirt, 0, 1)*sm(-1.5, 1, mid))
    if grids: j = np.exp(-(np.minimum(Y, 23.02 - Y)/.05)**2); c = mix(c, (.03, .028, .028), .9*j); hh -= .008*j
    crack = np.exp(-((mid*.5 + long*.6 - .9)/.010)**2)*sm(.3, 1.4, broad); c = mix(c, (.03, .03, .03), .5*crack); save(name, c, hh, (px, py), ro, q=72, nq=66)

def holes():
    """Truss bars, 8.8 m along: lower half with a row of oval holes, upper half plain."""
    w, h = 2048, 256; x, y = np.meshgrid(np.arange(w)*8.8/w, np.arange(h)/h); a, m, f = noise(h, w, 71, 60, 700), noise(h, w, 72, 8, 60), noise(h, w, 73, 2, 6); c = grey(.80 + .04*a + .04*m + .02*f); c *= (1 - .25*sm(.6, 2.2, m + .5*a))[..., None]
    d = np.hypot(np.maximum(abs((x % 1.1) - .55) - .13, 0)/.09, (y - .25)/.075); hole = sm(1.08, .92, d); rim = np.exp(-((d - 1.25)/.12)**2); c = mix(c*(1 + .10*rim)[..., None], (.02, .015, .015), hole); save('holes', c, -.004*hole, (8.8/w, 1/h), .6 + .35*hole)
def grate():
    """Ladders, 2.3 m along: left half the road grating from below (six cells across), right half sleepers. Closed share over the 0.42 of the cut, so both stay whole from far away."""
    n = 512; x, y = np.meshgrid(np.arange(n)/n, np.arange(n)*2.3/n); m, f = noise(n, n, 81, 8, 120), noise(n, n, 82, 2, 5); left = x < .5; u = (x*12) % 1; al = np.where(left, 1 - (abs(u - .5) < .34)*(abs((y % 1.15) - .575) < .36), 1.); al = np.where(left & (abs(u - .5) < .34) & (abs((y % .23) - .115) < .02), 1, al); al = np.where(x > .85, (((x - .85)*n % 5) < 2.4) | ((y/2.3*n % 5) < 2.4), al)*1.     # last strip: mesh of the viaduct's railing
    al = np.where((x > .5) & (x < .85) & (abs((y % .575) - .2875) > .135), 0., al); save('grate', grey(.82 + .06*m + .04*f), .002*m, (2.6*2/n, 2.3/n), .85, alpha=al.astype(np.float32))
def worn():
    """Bare places on the legs, 5.3 m high: two broken columns (0 to .3, .3 to .6 of the width, 2.95 m each), then small chips (2.6 m). Alpha: where the paint is gone."""
    n = 1024; x, y = np.meshgrid(np.arange(n)/n, np.arange(n)/n); a, m, f, run = noise(n, n, 91, 60, 400), noise(n, n, 92, 10, 90), noise(n, n, 93, 2, 10), noise(n, n, 94, 6, 400, 1, 6); s = np.full((n, n), -9.)
    for x0, mid, k in ((0, .55, 1.), (.3, .45, .75)):
        u = (x - x0)/.3; wide = .10 + .20*np.exp(-(y/.16)**2) + .07*np.exp(-((y - .55)/.2)**2); s = np.where((u >= 0) & (u < 1), k*(1.05 - abs(u - mid - .05*a)/wide) - 1.6*sm(.45, .95, y) + .42*m + .16*f + .34*run + .18*a, s)
    s = np.where(x >= .6, .55*m + .45*f + .35*a - 1.72 - 1.3*y + .5*np.exp(-(y/.12)**2), s); s -= 3*(np.minimum(abs(x - .3), abs(x - .6)) < .006); al = sm(-.1, .1, s); c = grey(1 + .05*m + .05*f, (.60, .51, .42)); c = mix(c, (.36, .25, .18), .85*sm(.1, 1.6, run + .6*m)); c = mix(c, (.27, .10, .055), .9*sm(.55, .05, s))
    save('worn', c, .0004*f - .001*al, (2.95/.3/n, 5.3/n), .75, q=70, alpha=al.astype(np.float32), nq=50)
def small():
    n = 512; a, b, f = noise(n, n, 41, 30, 300), noise(n, n, 42, 6, 40), noise(n, n, 43, 6, 400, 1, 12); save('galv', mix(grey(.86 + .04*a + .03*b), (.6, .52, .42), .6*sm(.3, 2.2, f + .4*a)), .0004*b, (2/n, 2/n), .55 + .05*a, .0)
    y, x = np.mgrid[0:1024, 0:n].astype(np.float32); x *= 6/n; y *= 8/1024; d = lambda v, p: abs(v - np.round(v/p)*p); r = np.random.default_rng(5).uniform(.8, 1.3, (4, 4))[(y//2).astype(int) % 4, (x//1.5).astype(int) % 4]; c = grey(r.astype(np.float32), (.014, .050, .078)); slab = d(y, 4) < .16; c[slab] = (.02, .05, .07); bar = (d(x, 1.5) < .05) | (d(y, 2) < .04); c[bar] = (.10, .11, .115); save('glass', c, .02*bar.astype(np.float32), (6/n, 8/1024), np.where(bar, .5, .12))
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)*(2.4/n); rib = np.exp(-((d(y, .2))/.018)**2); seam = np.exp(-((d(x, 2.4))/.035)**2); save('panel', grey(np.clip(.86 + .03*a + .02*b + .03*f, 0, 1)*(1 - .38*rib)*(1 - .5*seam)), -.01*rib, (2.4/n, 2.4/n), .65)

JOBS = {'paint': lambda: paint('paint', 51, .10, 0.), 'weathered': lambda: paint('weathered', 61, .26, .35), 'concrete': concrete, 'pier': pier,
        'road': lambda: road('road', 2048, 10.9, (3.68, 6.78), ((.68, 3.56), (8.55, 9.35)), (.56, 9.86)), 'vroad': lambda: road('vroad', 1024, 9.3, (3.35, 6.1), (), (.52, 8.9)), 'galv': small, 'holes': holes, 'grate': grate, 'worn': worn}
def make(names=()):
    TEX.mkdir(exist_ok=True)
    for k, f in JOBS.items():
        if k in names or not names and not (TEX/f'{k}_orm.webp').exists(): f()
if __name__ == '__main__': make(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else tuple(JOBS))
