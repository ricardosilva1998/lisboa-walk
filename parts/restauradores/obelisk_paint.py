# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the obelisk, painted with numpy, nothing from photos: two stone tiles, the laurel panels of the base, and the sheets of the sculpted pieces from cache/obelisk_<name>.npz.
Look at them without Blender: uv run -q --with numpy --with pillow python obelisk_paint.py <folder>   (writes PNG there); inside Blender obelisk.py calls paint_all()."""
import importlib.util, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; [sys.path.insert(0, str(p)) for p in (HERE.parent / 'arch', HERE) if str(p) not in sys.path]; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('king_paint', HERE.parent / 'king_jose/paint.py'); KP = importlib.util.module_from_spec(_s); _s.loader.exec_module(KP)      # by path: this folder has a paint.py too
noise, ss, lerp, C = KP.noise, KP.ss, KP.lerp, KP.C
LEAF = (1.50, .58); OUT = None                              # metres of the laurel panel; folder for PNGs instead of tex/
_leaves = None

def save(name, a, q=88, half=False):
    a = np.clip(np.asarray(a, 'f4'), 0, 1); a = a if not half else a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).mean((1, 3))
    if OUT: from PIL import Image; Image.fromarray((a[::-1] * 255 + .5).astype('u1')).save(OUT / f'{name}.png'); return
    import bpy; h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h); im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), 'f4')], 2).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(HERE / f'tex/{name}.webp'), quality=q); bpy.data.images.remove(im)
def normal(h, px): g = [(np.roll(h, -1, a) - np.roll(h, 1, a)) / px / 2 for a in (1, 0)]; n = np.stack([-g[0], -g[1], np.ones_like(h)], 2); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def leaves():
    """Heights of the laurel panel: two rows of leaves lying from left to right (photos 117, 190)."""
    global _leaves
    if _leaves is None:
        import relief; w, h = LEAF; relief.U0, relief.U1, relief.Z0, relief.Z1 = 0, w, 0, h; p = relief.Pic(w / 1024); r = np.random.default_rng(4)
        for row, (z0, bend) in enumerate(((.15, .02), (.42, -.02))):
            x = np.linspace(-.05, w + .05, 14); s = [(a, z0 + bend * math.sin(a * 5) + .02 * math.sin(a * 11 + row)) for a in x]; p.stroke(s, .009, .05)
            for a in np.arange(-.02, w - .05, .062):
                z = float(np.interp(a, x, [q[1] for q in s]))
                for g in (1, -1): l = r.uniform(.14, .20); p.leaf(a, z, g * r.uniform(.35, .85), l, l * .13, r.uniform(.035, .062)); p.leaf(a + .03, z, g * r.uniform(.05, .35), l * .9, l * .13, r.uniform(.045, .07))
                if r.random() < .35: p.blob(a + .05, z + r.choice((-1, 1)) * .05, .012, .012, .05)
        for a in np.arange(.02, w, .085): p.leaf(a, .285 + r.normal(0, .01), r.uniform(-1.1, 1.1), r.uniform(.13, .18), .021, r.uniform(.03, .05))
        H = p.H; n = 512; i = np.linspace(0, H.shape[0] - 1.001, n); f = (i % 1)[:, None]; i = i.astype(int); H = H[i] * (1 - f) + H[i + 1] * f; e = np.minimum(np.arange(1024), np.arange(1024)[::-1])[None] * w / 1024; v = np.minimum(np.arange(n), np.arange(n)[::-1])[:, None] * h / n; _leaves = (H * ss(0, .03, e) * ss(0, .02, v)).astype('f4')
    return _leaves
def torus(n, size):
    """Points on a doughnut in space: noise there repeats at the edges of the tile."""
    a = np.arange(n) / n * math.tau; u, v = np.meshgrid(a, a); r = size / math.tau; return np.stack([(3 * r + r * np.cos(v)) * np.cos(u) / 3, (3 * r + r * np.cos(v)) * np.sin(u) / 3, r * np.sin(v)], 2).reshape(-1, 3)
def tile(n, *a, **k): return noise(TP, *a, **k).reshape(n, n)
def stone(dirty):
    """Pale lioz with fine grey clouds, veins and pits; dirty: black lichen and run-off from the ledges above."""
    global TP
    n, size = 1024, 2.4 if dirty else 3.6; TP = torus(n, size); px = size / n; big, mid, fine, gr = tile(n, .9, 3, 1), tile(n, .22, 4, 2), tile(n, .05, 3, 3), tile(n, .012, 2, 4)
    c = C(.61, .575, .515) * (1 + .035 * big + .035 * mid + .025 * fine + .03 * gr)[..., None]; c = lerp(c, C(.56, .50, .42), .35 * ss(.4, 2, tile(n, .5, 3, 5))); v = ss(.05, 0, np.abs(tile(n, .5, 4, 7))) * ss(-.2, 1, tile(n, .5, 2, 8)); c = lerp(c, C(.40, .36, .31), .4 * v); pit = .6 * ss(1.9, 2.6, tile(n, .011, 2, 9)) * ss(-.3, 1.2, mid)
    f = np.fft.irfft2(np.fft.rfft2(np.random.default_rng(3).normal(size=(n, n))) * np.exp(-(np.fft.rfftfreq(n)[None] * 9) ** 2 - (np.fft.fftfreq(n)[:, None] * 150) ** 2), (n, n)); f /= f.std()                  # lines that run down
    run = ss(.7, 2.2, f + .5 * mid) * ss(-1, 1, big); c = lerp(c, C(.27, .255, .23), (.85 if dirty else .22) * run); rough = .80 + .05 * fine
    if dirty:
        c = .55 * c + .45 * C(.30, .28, .25); crust = ss(-1.3, 1.9, .55 * mid + .5 * big + .3 * fine + .9 * f); c = lerp(c, C(.115, .11, .10), .80 * crust); c = lerp(c, C(.40, .39, .35), .5 * ss(1.1, 1.8, fine + .4 * gr) * crust); c = lerp(c, C(.16, .155, .075), .5 * ss(1.1, 2., tile(n, .3, 4, 11)))
    h = .0010 * mid * .3 + .0006 * fine + .0003 * gr - .0018 * pit - .0005 * v; name = 'obelisk_dirty' if dirty else 'obelisk_stone'
    save(name + '_c', KP.srgb(c * (1 - .3 * pit)[..., None])); save(name + '_n', normal(h, px)); save(name + '_r', np.repeat(rough[..., None], 3, 2), half=True)
def leaf_sheet():
    H = leaves(); n, w = H.shape; y, x = np.mgrid[0:n, 0:w]; p = np.stack([x * LEAF[0] / w, y * LEAF[1] / n, 0 * x], 2).reshape(-1, 3); nz = lambda *a, **k: noise(p, *a, **k).reshape(n, w)
    k = np.ones(9) / 9; B = np.apply_along_axis(np.convolve, 0, np.apply_along_axis(np.convolve, 1, H, k, 'same'), k, 'same'); hollow = 1.1 * ss(.002, -.010, H - B) + .75 * ss(.018, 0, H)
    c = C(.575, .555, .515) * (1 + .03 * nz(.3, 3, 1) + .015 * nz(.03, 3, 2))[..., None]; c = lerp(c, C(.36, .34, .30), np.clip(.62 * hollow, 0, .72)) * np.clip(1 - .16 * np.gradient(B, LEAF[1] / n, axis=0), .72, 1.12)[..., None]; save('obelisk_laurel_c', KP.srgb(c)); g = np.stack([-np.gradient(H, LEAF[0] / w, axis=1), -np.gradient(H, LEAF[1] / n, axis=0), np.ones_like(H)], 2) * (.6, .6, 1); save('obelisk_laurel_n', g / np.linalg.norm(g, axis=2, keepdims=True) * .5 + .5)

def age(p, n, streaks=1.):
    """Tone for each corner of the stone: clouds, black crust on ledges and high up on the attic, run-off below the bronzes, damp foot."""
    k = 1 + .045 * noise(p, 1.6, 3, 1) + .03 * noise(p, .4, 2, 2); c = np.repeat(k[:, None], 3, 1); up = n[:, 2]; z = p[:, 2]; r = noise(p, .7, 3, 5)
    dark = ss(.35, .8, up) * np.where(z < 6.7, .16, .62) * ss(-1.4, .6, r); dark += .10 * ss(-.2, -.8, up)
    run = noise(p * C(1, 1, .12), .33, 2, 6)                                                                   # long upright marks under the ledges
    for ledge, reach in ((9.05, .55), (6.36, .4), (16.35, .4), (19.5, .3), (14.95, .5), (17.4, .5)): dark += .38 * ss(reach, 0, ledge - z) * (z < ledge) * ss(.1, 1.6, run) * (np.abs(up) < .6)
    north = ss(.5, .9, n[:, 1]); dark += north * ss(9.08, 9.12, z) * ss(9.75, 9.7, z) * ss(-1.2, .5, r) * .55 * (np.abs(p[:, 0]) > .95)
    c = c * (1 - np.clip(dark, 0, .85) * streaks)[:, None]; g = ss(.98, .80, np.abs(p[:, 0])) * ss(.3, .8, np.abs(n[:, 1])) * ss(8.3, 9.4, z) * ss(9.75, 9.7, z) * (.55 + .25 * run); c = lerp(c, c * C(.62, .88, .80), np.clip(g, 0, .9)); foot = ss(5.9, 5.1, z) * ss(4.6, 5.0, z)
    return c * (1 - .10 * foot * ss(-.5, 1, r))[:, None] * lerp(C(1, 1, 1), C(1., .955, .88), .5 * ss(0, 1.6, noise(p, 1.1, 3, 9)))

def bronze(p, n, ao, small, sky):
    """Near-black bronze, pale green where rain runs."""
    mid, sm, gr = noise(p, .22, 4, 22), noise(p, .05, 3, 23), noise(p, .012, 2, 24); st = noise(p * C(1, 1, .1), .10, 3, 25); up = n[:, 2]
    c = C(.036, .046, .046) * (1 + .15 * mid + .10 * sm)[:, None]; g = ss(-.25, .95, .75 * up + .55 * st + .8 * (sky - .55) + .15 * mid); c = lerp(c, C(.115, .185, .165) * (1 + .08 * gr)[:, None], .74 * g); c = lerp(c, C(.20, .29, .26), .5 * ss(1.2, 2.2, st + .5 * sm) * ss(-.3, .4, up)); c = lerp(c, C(.010, .012, .012), .8 * ss(.8, .25, small + .05 * sm))
    return c, .50 + .16 * g + .03 * sm, np.full(len(p), 0., 'f4'), .0006 * sm + .0003 * gr
def marble(p, n, ao, small, sky): c, r, h = KP.lioz(p, n, ao, small, sky, .75, .05); return c * C(.94, .97, 1.02), r, np.zeros(len(p), 'f4'), h
def sheets(names):
    KP.save = save; KP.CACHE = HERE / 'cache'; KP.TEX = HERE / 'tex'
    class Sheet(KP.Sheet):
        def write(s, *a):
            try: super().write(*a)
            except FileNotFoundError: pass                     # its size report looks for tex/ files that a PNG run does not write
    for k in names: s = Sheet('obelisk_' + k); s.write(*s.each(lambda q, f=bronze if k in ('victory', 'genius') else marble: f(q.p, q.n, q.ao, q.small, q.sky)))
def paint_all(): stone(0); stone(1); leaf_sheet()
if __name__ == '__main__': OUT = pathlib.Path(sys.argv[1]); sheets(sys.argv[2:]) if sys.argv[2:] else paint_all()
