# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the Sé, painted with numpy (nothing taken from photos): tex/se_*.webp. Row 0 is the bottom.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/se_paint.py -- [blocks dressed ...]     paints what is missing, or the named ones again
`blocks` is no tiling wall but a sheet of single stones: se.py lays every stone of the building as its own face and picks one of the 170 stones for it, so no repeat can show."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROW, SHEET = .40, 6.4                                                 # metres: height of one row of stones, width of the sheet
KIND = 'smooth worn worn layer layer pits worn layer pits worn smooth layer pits worn layer worn'.split()   # surface of each of the 16 rows
def layout():
    """[(kind, row, x0, x1)] in metres on the sheet; the same every time."""
    r = np.random.default_rng(1147); res = []
    for i, k in enumerate(KIND):
        w = r.uniform(.36, 1.06, 9 if i % 3 else 10); w *= SHEET / w.sum(); x = np.r_[0, np.cumsum(w)]; x[-1] = SHEET; res += [(k, i, float(a), float(b)) for a, b in zip(x, x[1:])]
    return res
def _tools():
    global tex, fbm, smooth, hexc, save, nor, rgba
    sys.path[:0] = [str(HERE.parent / 'buildings'), str(HERE.parent / 'carmo')]; import tex, paint; from tex import fbm, smooth, hexc, save; from paint import nor, rgba; tex.TEX = HERE / 'tex'
def along(n, beta, k, lo): return tex.aniso(n, n, beta, k, lo).T      # noise drawn out sideways
def surface(n, S, kind, r):
    """Height in metres, darkness of holes and cracks (0..1) and tone of one kind of worn limestone, tileable."""
    tex.R = r; a, b, f, g = fbm(n, n, 1.7, 3), fbm(n, n, 1.2, 16), fbm(n, n, .8, 80), fbm(n, n, 1.5, 7); h = .0011 * b + .0004 * f; hole = np.zeros((n, n), np.float32); tone = .5 * a + .35 * b + .3 * f
    if kind == 'smooth': return .35 * h, hole + .5 * smooth(2.3, 2.9, f + .4 * b), tone * .7
    if kind == 'worn':
        p = smooth(1.9, 2.6, f + .5 * b + .3 * g); l = along(n, 1.2, 5, 5); c = smooth(.10, .02, np.abs(l)) * smooth(1.0, 1.7, g + .4 * b); h += -.004 * p - .004 * c + .0016 * g; return h, np.clip(.7 * p + .7 * c, 0, 1), tone
    if kind == 'pits':                                               # shelly stone: many small round holes in drifts, some as big as a coin
        q = fbm(n, n, .95, 45); m = smooth(-.6, 1.3, g + .3 * a); p = smooth(1.55, 2.15, q + .55 * m) * m; big = smooth(2.2, 2.7, fbm(n, n, 1.3, 30) + .5 * m); p = np.maximum(p, big); return h + .001 * g - .007 * p, .85 * p, tone
    l, l2, m = along(n, 1.35, 7, 4), along(n, 1.1, 9, 12), smooth(-.5, 1.2, g + .3 * a)             # layer: the soft beds have washed out, dark slits run along
    st = np.clip(l, -2, 2); c = smooth(.09, .015, np.abs(l + .25 * l2 - .7)) * smooth(.55, 1.15, m * 1.2 + .25 * b); c2 = smooth(1.75, 2.3, l2 + .5 * m) * m
    return h + .0032 * st * m - .010 * c - .006 * c2, np.clip(.95 * c + .75 * c2, 0, 1), tone + .35 * l * m
def blocks():
    n, S = 2048, SHEET; px = S / n; r = np.random.default_rng(31); y, x = (np.mgrid[0:n, 0:n].astype(np.float32) + .5) * px; idx = np.zeros((n, n), int); d = np.zeros((n, n), np.float32); L = layout()
    for i, (k, row, x0, x1) in enumerate(L): q = (y >= row * ROW) & (y < (row + 1) * ROW) & (x >= x0) & (x < x1); idx[q] = i; d[q] = np.minimum(np.minimum(y[q] - row * ROW, (row + 1) * ROW - y[q]), np.minimum(x[q] - x0, x1 - x[q]))
    H, D, T = [np.zeros((n, n), np.float32) for _ in range(3)]; rows = np.floor(y / ROW).astype(int)
    for k in dict.fromkeys(KIND):
        h, o, t = surface(n, S, k, np.random.default_rng(hash(k) % 1 + len(k) * 7)); q = np.isin(rows, [i for i, a in enumerate(KIND) if a == k]); H[q], D[q], T[q] = h[q], o[q], t[q]
    tex.R = r; b, f, g = fbm(n, n, 1.2, 24), fbm(n, n, .8, 90), fbm(n, n, 1.4, 9); N = len(L); rnd = lambda s=1.: (r.normal(0, s, N)[idx]).astype(np.float32); wear = np.clip(rnd() + .5, 0, 2.2); neat = np.isin(rows, [0, 10])
    gap = np.where(neat, .0022, .0032 + .0022 * wear) * (1 + .5 * np.clip(g, -1.2, 2)); joint = smooth(gap + .0045, gap * .5, d + .0010 * b); round_ = smooth(.030, 0, d - .004 * b) * np.where(neat, .25, .35 + .4 * wear); chip = smooth(.034, .0, d - .012 * np.clip(b + g - .6, 0, 2.6)) * smooth(.4, 1.3, b * .6 + g + .4 * wear) * ~neat
    c = hexc('efe9dd') * (1 + .040 * T + .020 * rnd())[..., None]; c[..., 2] *= 1 - .012 * g + .008 * rnd()                               # nearly neutral: the colour of a stone comes from its corners
    c += (.62 * D)[..., None] * (hexc('5b5040') - c); c *= 1 - (.10 * chip)[..., None]; c *= 1 - (.05 * round_)[..., None]
    fill = smooth(-.9, .7, g + .4 * rnd()); jc = hexc('74695a') * (1 - fill)[..., None] + hexc('a89c86') * fill[..., None]; c += (joint * .82)[..., None] * (jc - c)
    crust = smooth(1.5, 2.6, g + .55 * b + .3 * rnd()); c += (.34 * crust)[..., None] * (hexc('6e6a61') - c)
    H += -.006 * round_ ** 2 - .008 * chip - .009 * joint; save(c, 'se_blocks_c', 80); save(nor(H, S), 'se_blocks_n', 55)
def dressed():
    """Carved and sawn stone of mouldings, shafts and steps, 2.4 m; no joints in it."""
    n, S = 1024, 2.4; tex.R = r = np.random.default_rng(41); a, b, f, g = fbm(n, n, 1.7), fbm(n, n, 1.2, 9), fbm(n, n, .8, 60), fbm(n, n, 1.5, 4); p = smooth(1.9, 2.5, f + .4 * b); c = hexc('ece5d8') * (1 + .035 * a + .035 * b + .018 * f)[..., None]; c += (.45 * p)[..., None] * (hexc('6a5f50') - c); s = smooth(1.1, 2.4, g + .5 * b); c += (.42 * s)[..., None] * (hexc('6b665c') - c)
    save(c, 'se_dressed_c', 80); save(nor(.0009 * b + .0005 * f - .0025 * p + .001 * g, S), 'se_dressed_n', 55)
TONES = [('d6c19c', 5), ('cfb68d', 4), ('dccbad', 4), ('c79e68', 2.2), ('b98d5b', 1.2), ('d9d3c6', 1.6), ('b7ab97', 1.6), ('c4b295', 3)]
def wall():
    """Whole coursed wall for the far version and for hidden places, 12.8 m, colours in it."""
    n, S = 1024, 12.8; r = np.random.default_rng(51); tex.R = r; from paint import courses; idx, d, dz, dx, k = courses(n, S, .40, 52, .16, .68, .03); w = np.array([t[1] for t in TONES]); tones = np.array([hexc(t[0]) for t in TONES]); tones += .6 * ((tones * w[:, None]).sum(0) / w.sum() - tones); col = tones[r.choice(len(TONES), k, p=w / w.sum())] * r.normal(1, .035, (k, 1)); a, b, f, g = fbm(n, n, 1.7, 2), fbm(n, n, 1.1, 20), fbm(n, n, .7, 90), along(n, 1.2, 6, 20)
    c = col[idx].astype(np.float32) * (1 + .03 * a + .035 * b + .03 * f)[..., None]; c *= 1 - (.36 * smooth(1.5, 2.3, g + .4 * a))[..., None]; c *= 1 - (.30 * smooth(.016, .004, d) * smooth(-1., .8, b + a))[..., None]; c += (.25 * smooth(1.1, 2.3, a + .5 * b))[..., None] * (hexc('77705f') - c)
    save(c, 'se_wall_c', 78); save(nor(-.006 * smooth(.016, .004, d) - .005 * smooth(1.5, 2.3, g + .4 * a) + .001 * b, S), 'se_wall_n', 40)
def stucco():
    """Grey lime plaster of the sacristy with big worn patches (photo 1012)."""
    n, S = 512, 6.; tex.R = np.random.default_rng(61); a, b, f = fbm(n, n, 1.8, 2), fbm(n, n, 1.2, 9), fbm(n, n, .8, 40); c = hexc('b0a793') * (1 + .025 * a + .025 * b + .02 * f)[..., None]; c += (.35 * smooth(.5, 1.6, a + .5 * b))[..., None] * (hexc('bfb49b') - c); c += (.30 * smooth(1.5, 2.3, -a + .6 * b))[..., None] * (hexc('8b8475') - c); save(c, 'se_stucco_c', 80); save(nor(.0016 * b + .0008 * f, S), 'se_stucco_n', 60)
def tile():
    """Clay tiles: the painter of the west row, our own colour (old, brown-red)."""
    sys.path.insert(0, str(HERE.parent / 'west')); import west_tex; keep = west_tex.save; west_tex.save = lambda a, name, q=84: save(a, name.replace('canal_mid', 'se_tile'), q); west_tex.canal('mid'); west_tex.save = keep
def polar(n): y, x = ((np.mgrid[0:n, 0:n] + .5) / n * 2 - 1).astype(np.float32); return x, y, np.hypot(x, y), np.arctan2(y, x)
def glass():
    """Stained glass from outside: nearly black violet, lead net, a round picture in the head of every petal (photo 974)."""
    n = 1024; tex.R = r = np.random.default_rng(71); x, y, q, w = polar(n); k = np.round((w - math.pi / 2) / (math.pi / 6)); v = w - math.pi / 2 - k * math.pi / 6; s, t = q * np.cos(v), q * np.sin(v); net = np.minimum(np.abs(((s + t) * 24) % 1 - .5), np.abs(((s - t) * 24) % 1 - .5)); lead = smooth(.09, .04, net); m = np.hypot(s - .70, t); inside = m < .155; ring = smooth(.012, .005, np.abs(m - .150)) + smooth(.008, .003, np.abs(m - .118)); sp = smooth(.010, .004, np.abs(((np.arctan2(t, s - .70) * 9 / math.tau) % 1 - .5)) * m) * (m > .118); fig = smooth(.05, .02, np.abs(fbm(n, n, 1.4, 18))) * .8
    lead = np.where(inside, np.clip(ring + sp + fig * (m < .118), 0, 1), np.clip(lead + ring, 0, 1)); cell = r.normal(0, 1, (64, 64, 3))[(np.floor((s + t) * 24).astype(int)) % 64, (np.floor((s - t) * 24).astype(int) + k.astype(int) * 7) % 64]; c = hexc('3a333c') * (1 + .16 * cell); c += lead[..., None] * (hexc('6b6468') - c); save(c, 'se_glass_c', 84); save(nor(.003 * lead + .002 * fbm(n, n, 1.5, 6), 3.), 'se_glass_n', 60)
def clock():
    """Engraved dial: pale stone, Roman hours read from the middle, thin arrows between (photo 974)."""
    n = 1024; tex.R = np.random.default_rng(81); x, y, q, _ = polar(n); w = np.degrees(np.arctan2(x, y)) % 360; a, b, f = fbm(n, n, 1.7), fbm(n, n, 1.1, 12), fbm(n, n, .8, 60); ink = np.zeros((n, n), np.float32); e = .007
    line = lambda u, h: smooth(h + e, h - e, np.abs(u))
    for i, s in enumerate('I II III IIII V VI VII VIII IX X XI XII'.split(), 1):
        d = np.radians((w - i * 30 + 180) % 360 - 180); u, t = np.sin(d) * q, (q * np.cos(d) - .60) / .27; on = smooth(-.01, .03, t) * smooth(1.01, .97, t); p, x0, wid = [], 0, dict(I=.046, V=.105, X=.105)
        for ch in s: p.append((ch, x0 + wid[ch] / 2)); x0 += wid[ch]
        for ch, c0 in p:
            z = u - (c0 - x0 / 2); g = line(z, .015) if ch == 'I' else np.maximum(line(z + .040 * t, .015), line(z - .040 * t, .006)) if ch == 'V' else np.maximum(line(z + .040 * (2 * t - 1), .015), line(z - .040 * (2 * t - 1), .006)); ink = np.maximum(ink, g * on)
            if ch == 'I': ink = np.maximum(ink, smooth(.030, .024, np.abs(z)) * np.maximum(line(t - .02, .018), line(t - .98, .018)))
        d = np.radians((w - i * 30 + 15 + 180) % 360 - 180); u, t = np.sin(d) * q, q * np.cos(d); ink = np.maximum(ink, line(u, .0035) * (t > .5) * (t < .84) * .9); ink = np.maximum(ink, smooth(.0, -.01, np.abs(u) - .022 * np.clip((.70 - np.abs(t - .70)) - .62, 0, .08) / .08) * .9)
    seam = np.zeros_like(q)
    for a_ in (18, 78, 138): s = x * math.cos(math.radians(a_)) - y * math.sin(math.radians(a_)); seam = np.maximum(seam, line(s, .002))
    c = hexc('c6b594') * (1 + .06 * a + .02 * b + .02 * f)[..., None]; c += (.72 * ink)[..., None] * (hexc('6f6d68') - c); c += (.35 * seam)[..., None] * (hexc('8b8272') - c); c *= 1 - (.22 * smooth(.965, 1., q))[..., None]; save(c, 'se_clock_c', 84); save(nor(-.004 * ink - .002 * seam + .0006 * b, 3.2), 'se_clock_n', 60)
def door():
    """Old dark boards; the rows of nails and iron flowers are shapes and drawing."""
    n, S = 512, 2.; tex.R = np.random.default_rng(91); a, w, f = fbm(n, n, 1.5, 3), tex.aniso(n, n, 1., 8, 4), fbm(n, n, .8, 30); x = (np.mgrid[0:n, 0:n][1] + .5) / n * 8; j = smooth(.03, .008, .5 - np.abs(x % 1 - .5)); c = hexc('4a4038') * (1 + .09 * a + .11 * w + .03 * f + .05 * np.random.default_rng(4).normal(0, 1, 8)[np.floor(x).astype(int)])[..., None]; c *= 1 - (.6 * j)[..., None]; save(c, 'se_door_c', 82); save(nor(.0006 * w - .004 * j, S), 'se_door_n', 65)
def runs():
    """Black water runs under ledges as see-through veils: eight different ones, side by side."""
    n, W = 512, 2048; tex.R = np.random.default_rng(95); r = np.random.default_rng(96); A = np.zeros((n, W), np.float32); y, x = np.mgrid[0:n, 0:256].astype(np.float32); y = 1 - (y + .5) / n; x = (x + .5) / 256 - .5
    for i in range(8):
        a, b, s = fbm(n, n, 1.5, 2)[:, :256], fbm(n, n, 1.1, 20)[:, :256], tex.aniso(n, n, 1.2, 14, 3)[:, :256]; k = np.zeros((n, 256))
        for _ in range(r.integers(3, 7)): u, l, wd = r.uniform(-.34, .34), r.uniform(.25, 1.05), r.uniform(.03, .11); k = np.maximum(k, smooth(1, .15, np.abs(x - u + .010 * a) / (wd * (1.15 - .6 * y))) * smooth(1.05, .1, y / l + .10 * s) * r.uniform(.5, 1))
        k = np.maximum(k, .55 * smooth(.16, .0, y + .05 * a) * smooth(.5, .3, np.abs(x))); A[:, i * 256:(i + 1) * 256] = np.clip(k * (.85 + .16 * s + .14 * b), 0, 1) * smooth(.5, .40, np.abs(x)) * smooth(1, .92, y) * .8
    rgba(np.broadcast_to(np.array(hexc('2d2a25')), (n, W, 3)), A, 'se_runs_c', 70)
ALL = [blocks, dressed, wall, stucco, tile, glass, clock, door, runs]
def paint(only=()):
    _tools(); tex.TEX.mkdir(exist_ok=True)
    for f in ALL:
        if f.__name__ in only or not (tex.TEX / f'se_{f.__name__}_c.webp').exists(): f(); print('painted', f.__name__, flush=True)
if __name__ == '__main__': paint(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ())
