# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the Padrão that repeat, painted with numpy; no photo in them. tex/<name>_c colour, _n bumps, _r (green = roughness, blue = metal).
uv run -q --with numpy --with pillow python parts/padrao/tiles.py [name ...]
clad: 4.69 m, six courses of bush-hammered limestone slabs; rough: 2.4 m, the same stone without joints; step: 1.6 m, lower half polished tread, upper half tooled riser; steel, bronze.   Paving: beige red dark (rose), pale and dark setts (waves), asphalt."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'king_jose'))
import paint as K
from paint import C, bumps, cloud, lerp, srgb, ss
from concurrent.futures import ThreadPoolExecutor
K.TEX = HERE / 'tex'
def out(name, col, h, rough, m, metal=0., q=(84, 72)):
    n = len(h); K.save(name + '_c', srgb(col), q[0]); K.save(name + '_n', bumps(h, m / n), q[1]); r = np.clip(rough, 0, 1); K.save(name + '_r', np.stack([0 * r + 1, r, 0 * r + metal], 2), 72, True); print(name, 'mean', np.round(srgb(col.reshape(-1, 3).mean(0)) * 255), [round((K.TEX / f'{name}_{k}.webp').stat().st_size / 1e6, 2) for k in 'cnr'], flush=True)
def grain(n, m, size, seed):
    """Bush-hammer marks: small round dents of `size` metres, one per cell of a jittered grid that repeats. Height -1..0."""
    k = round(m / size); r = np.random.default_rng(seed); jx, jy, dep = r.random((k, k)) * .7 + .15, r.random((k, k)) * .7 + .15, r.uniform(.25, 1, (k, k)); y, x = (np.mgrid[0:n, 0:n] + .5) / n * k; i, j = x.astype(int), y.astype(int); best = np.zeros((n, n), 'f4')
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): p, q = (i + a) % k, (j + b) % k; d = np.hypot(x - i - a - jx[q, p], y - j - b - jy[q, p]); best = np.minimum(best, -dep[q, p] * np.clip(1 - (d / .75) ** 2, 0, 1))
    return best
def limestone(n, m, seed):
    """Cream limestone, beige clouds, hammered."""
    big, mid, sm, fine = cloud(n, 1.7, 0, seed), cloud(n, 1.3, 5, seed + 1), cloud(n, 1.0, 40, seed + 2), cloud(n, .5, 200, seed + 3); a = np.ones((n, n, 3), 'f4') * C(.735, .672, .575) * (1 + .03 * big + .03 * mid + .03 * sm + .035 * fine)[..., None]
    a = lerp(a, C(.60, .485, .345), .30 * ss(.3, 2., cloud(n, 1.6, 2, seed + 4, 1.8))); a = lerp(a, C(.80, .755, .68), .4 * ss(.5, 1.8, cloud(n, 1.3, 4, seed + 5))); g = grain(n, m, .019, seed) * (.45 + .55 * ss(-1.2, .8, mid)); pit = ss(2.2, 3., cloud(n, .8, 60, seed + 6)); a *= (1 + .10 * (g + .3) - .35 * pit)[..., None]
    return a, .0016 * g + .0005 * mid + .0003 * sm + .00012 * fine - .002 * pit, .86 + .04 * mid
def rough(n=2048, m=2.4): a, h, r = limestone(n, m, 11); out('rough', a, h, r, m)
def clad(n=2048, m=6 * .782):
    a, h, r = limestone(n, m, 31); g = np.random.default_rng(8); y, x = (np.mgrid[0:n, 0:n] + .5) / n * m; k = (y / .782).astype(int); joint = np.minimum(y % .782, .782 - y % .782); tone = np.zeros((n, n), 'f4'); warm = tone.copy(); drop = tone.copy(); tilt = tone.copy()
    for i in range(6):
        w = g.uniform(.78, 1.25, 6); w *= m / w.sum(); e = np.r_[0, np.cumsum(w)] + g.uniform(0, m); row = k == i
        for j in range(6): d = (x - e[j]) % m; s = row & (d < w[j]); tone[s] = np.clip(g.normal(), -.8, 1.1); warm[s] = g.random(); drop[s] = g.uniform(-1, 1); tilt[s] = ((y % .782 / .782 - .5) * g.normal())[s]; joint = np.where(row, np.minimum(joint, np.minimum(d, m - d)), joint)
    mid = cloud(n, 1.5, 3, 60, 1.6); a *= (1 + .055 * tone)[..., None]; beige = ss(.52, .95, warm) * ss(-.7, .7, mid + 1.6 * drop * (y % .782 / .782 - .4)); a = lerp(a, C(.565, .455, .325), .34 * beige)      # weak: the stains come from the tint, where the rain runs, not from a picture that repeats every 4.7 m
    wob = joint + .0012 * cloud(n, 1., 20, 61); line = ss(.0048, .0020, wob); edge = ss(.02, .004, joint) * ss(.9, 1.8, cloud(n, 1.1, 20, 62)); a = lerp(a, C(.30, .255, .20), .62 * line * ss(-2., .3, cloud(n, 1.4, 3, 63))); a = lerp(a, C(.62, .56, .47), .5 * edge); out('clad', a, h - .0030 * line - .002 * edge + .0009 * tone * (1 - line) + .0012 * tilt, r, m)
def step(n=1024, m=1.6):
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * m; big, mid, sm = cloud(n, 1.7, 1, 71), cloud(n, 1.2, 8, 72), cloud(n, .7, 60, 73); a = np.ones((n, n, 3), 'f4') * C(.545, .515, .465) * (1 + .05 * big + .04 * mid + .03 * sm)[..., None]; v = ss(.05, 0, np.abs(cloud(n, 1.5, 1, 74, 2.))); a = lerp(a, C(.40, .37, .33), .35 * v)
    up = y > .81; tool = np.abs(np.sin(x * np.pi / .0125)) ** 2; dirt = ss(.25, 1.8, cloud(n, 1.3, 3, 75)); a = np.where(up[..., None], a * (.80 + .16 * tool)[..., None], a); a = lerp(a, C(.27, .25, .21), .35 * dirt); end = ss(.004, .0015, np.abs((x + .8 * up) % m - .3)); a = lerp(a, C(.16, .14, .12), .7 * end)      # a joint every 1.6 m
    out('step', a, np.where(up, .0016 * tool, .0002 * mid) + .00015 * sm - .002 * end, np.where(up, .86, .52 + .06 * mid + .2 * dirt), m)
def steel(n=512, m=.5): a = cloud(n, 1.4, 2, 81); b = cloud(n, .9, 20, 82); c = lerp(np.ones((n, n, 3), 'f4') * C(.052, .046, .036), C(.105, .070, .040), .6 * ss(.2, 1.8, a)); out('steel', c * (1 + .10 * b)[..., None], .00018 * b + .0002 * a, .58 + .08 * a, m, .35)
def bronze(n=256, m=.5): a = cloud(n, 1.3, 2, 91); b = cloud(n, .9, 12, 92); out('bronze', lerp(np.ones((n, n, 3), 'f4') * C(.040, .046, .040), C(.07, .125, .105), .7 * ss(.3, 1.8, a)) * (1 + .12 * b)[..., None], .0004 * b, .6 + .06 * a, m, .4)
def slabs(n, m, w, h, seed, lean=0., shift=.5):
    """Regular slabs of w x h metres that repeat over the tile: (distance to the joint in metres, random number per slab, a second one). lean: joints that run up slant by that much per row."""
    y, x = (np.mgrid[0:n, 0:n] + .5) / n * m; row = np.floor(y / h).astype(int); rows, cols = round(m / h), round(m / w); x = x + (row * shift * w) + lean * (y % h); col = np.floor(x / w).astype(int); u, v = x % w, y % h; g = np.random.default_rng(seed); A, B = g.normal(size=(rows, cols)), g.random((rows, cols)); return np.minimum(np.minimum(u, w - u), np.minimum(v, h - v)), A[row % rows, col % cols], B[row % rows, col % cols]
def paved(name, base, spread, w, h, joint, wide, seed, m=2.4, n=1024, lean=0., shift=.5, vein=None, rough=.62, warm=(0, 0, 0)):
    d, tone, pick = slabs(n, m, w, h, seed, lean, shift); big, mid, sm, fine = cloud(n, 1.6, 1, seed + 1), cloud(n, 1.2, 6, seed + 2), cloud(n, .9, 40, seed + 3), cloud(n, .4, 150, seed + 4); a = np.ones((n, n, 3), 'f4') * C(*base) * (1 + spread * tone + .03 * big + .035 * mid + .03 * sm + .03 * fine)[..., None]; a = a * (1 + np.array(warm) * (pick - .5)[..., None])
    if vein: a = vein(a, n, seed, tone)
    dirt = ss(.6, 2.2, cloud(n, 1.3, 3, seed + 5)); a = lerp(a, C(.23, .21, .18), .16 * dirt); line = ss(wide, wide * .45, d + .0006 * sm); a = lerp(a, C(*joint), .85 * line); a *= (1 - .22 * (wide > 1e-4) * ss(.022, .0, d) * ss(-.5, 1.5, mid))[..., None]; out(name, a, .0004 * mid + .0002 * sm + .0010 * tone * (1 - line) - .0022 * line, rough + .05 * mid + .10 * dirt + .2 * line, m)
def beige(): paved('beige', (.545, .500, .432), .075, .40, .20, (.30, .27, .225), .0032, 101, warm=(.07, 0, -.09))      # brick-like slabs of pale lioz
def red(): paved('red', (.405, .235, .190), .10, .48, .30, (.55, .50, .43), .0050, 121, lean=.5, shift=.35, vein=lambda a, n, s, t: lerp(lerp(a, C(.56, .40, .32), .40 * ss(.6, 2., cloud(n, 1.2, 8, s + 8))), C(.26, .11, .085), .5 * ss(.06, 0, np.abs(cloud(n, 1.2, 4, s + 9)))))
def dark(): paved('dark', (.098, .108, .121), .13, .48, .30, (.42, .40, .36), .0042, 141, lean=.5, shift=.35, vein=lambda a, n, s, t: lerp(a, C(.165, .17, .175), .35 * ss(.4, 2., cloud(n, 1.4, 5, s + 8))), rough=.55)
def slate(): paved('slate', (.092, .103, .118), .07, .80, .80, (.055, .055, .055), .0022, 151, vein=lambda a, n, s, t: lerp(a, C(.155, .16, .165), .40 * ss(.3, 2., cloud(n, 1.4, 4, s + 8))), rough=.50)      # large dark plates under the leaves
def marble(): paved('marble', (.640, .620, .575), .075, .58, .58, (.085, .080, .070), .0052, 161, m=1.74, shift=0., vein=lambda a, n, s, t: lerp(lerp(a, C(.46, .455, .44), .45 * ss(.2, 2., cloud(n, 1.5, 2, s + 8, 2.6))), C(.60, .50, .38), .30 * ss(.7, 2., cloud(n, 1.3, 4, s + 9))), rough=.45)
def leaf(): paved('leaf', (.625, .605, .555), .0, 1.74, 1.74, (.4, .4, .4), 1e-6, 171, m=1.74, shift=0., vein=lambda a, n, s, t: lerp(a, C(.47, .465, .44), .45 * ss(.2, 2., cloud(n, 1.5, 2, s + 8, 2.6))), rough=.45)      # inlaid leaves: marble without joints
def land():
    def vein(a, n, s, t):
        for k, (c, w) in enumerate((((.52, .33, .25), .9), ((.30, .10, .075), .6), ((.62, .50, .42), 1.5))): a = lerp(a, C(*c), .65 * ss(w, w + .5, cloud(n, 1.15, 9, s + 20 + k)))      # broken shells in red lioz
        return lerp(a, C(.20, .085, .07), .6 * ss(.05, 0, np.abs(cloud(n, 1.05, 8, s + 30))))
    paved('land', (.365, .172, .136), .08, .58, .58, (.085, .080, .070), .0045, 181, m=1.74, shift=0., vein=vein, rough=.45)
def asphalt(n=1024, m=2.4):
    g = grain(n, m, .009, 201) + .6 * grain(n, m, .014, 202); big, mid, f = cloud(n, 1.6, 1, 203), cloud(n, 1.2, 8, 204), cloud(n, .4, 100, 205); a = np.ones((n, n, 3), 'f4') * C(.088, .086, .083) * (1 + .06 * big + .06 * mid - .28 * (g + .5) + .10 * f)[..., None]; out('asphalt', a, -.0016 * g, .88 + .02 * mid, m)
def setts():
    """Shrinks what setts.py laid: half the size is plenty at eye height."""
    for a, b, n in (('setts_wave', 'wave', 2048), ('setts_plain', 'plain', 1024)):
        for f, k, q in (('color', 'c', 82), ('normal', 'n', 76), ('rough', 'r', 72)): im = K.Image.open(K.TEX / f'{a}_{f}.webp').convert('RGB'); s = n // (2 if k == 'r' else 1); im.resize((s, s), K.Image.LANCZOS).save(K.TEX / f'{b}_{k}.webp', quality=q, method=6)
ALL = ['rough', 'clad', 'step', 'steel', 'bronze', 'beige', 'red', 'dark', 'slate', 'marble', 'leaf', 'land', 'asphalt', 'setts']
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as T: list(T.map(lambda k: globals()[k](), sys.argv[1:] or ALL))
