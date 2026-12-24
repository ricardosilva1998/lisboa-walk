# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The weathered bronze of the fountain figures, painted with numpy from baked masks. Nothing comes from a photo. Colours are linear albedo.
Two layers with a hard, broken border (048 and 231 enlarged): dark blue-green bronze below, a chalky matt grey-white crust on top. The crust is gone in vertical
runs that follow the water, in hollows and where water stands; its edge is ragged, never a soft gradient. The figures differ (measured in 231, NOTES.md):
the mermaid is nearly all crust with fine dark runs, the triton greener, with more thin crust and dark blue wet parts."""
import numpy as np

ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
lerp = lambda a, b, t: a + (b - a) * t
C = lambda *c: np.array(c, 'f4')
# crust, thin crust (the blue-green shows through), bare metal; then how rare each kind of bare place is (higher = less): thin crust, fine runs, broad runs;
# the occlusion below which a hollow is bare; the distance from the fold within which the bronze stays wet (0: nowhere)
# The mermaid is painted by calm() (BRIEF.md, Bronze colour, LATEST): pale warm grey, grey-green of the folds, soft dark of deep hollows, ochre low on the fish body.
LOOK = {'mermaid': dict(calm=True, crust=C(.63, .72, .665), fold=C(.25, .33, .29), metal=C(.080, .105, .094), ochre=C(.36, .33, .18), blue=C(.25, .40, .40),      # these five: the calm paint (calm(), used by figures in other files); speckled() takes the ochre for its yellow-grey too
                        pale=C(.645, .715, .660), thin=C(.250, .370, .320), green=C(.040, .165, .145), hollow=C(.030, .125, .110), bloom=C(.150, .215, .205), warm=C(1.05, 1.0, .94), cool=C(.98, 1.0, .985), side=-1., pale_share=.64),      # speckled(): pale crust, thin crust, the fountain body's green metal, which side is the wetter one, and the share of the openly visible surface with crust
        'triton': dict(calm=True, crust=C(.61, .715, .675), fold=C(.25, .33, .29), metal=C(.060, .115, .120), ochre=C(.36, .33, .18), blue=C(.20, .40, .42),
                       pale=C(.645, .715, .660), thin=C(.250, .370, .320), green=C(.040, .165, .145), hollow=C(.030, .125, .110), bloom=C(.120, .200, .205), warm=C(1.05, 1.0, .94), cool=C(.98, 1.0, .985), side=1., pale_share=.54),
        'old': dict(crust=C(.54, .68, .62), thin=C(.29, .48, .48), metal=C(.05, .17, .20), thin_at=.5, runs=1.3, broad=1.6, hollow=.56, wet=.30)}      # the two-layer paint of patina(), kept for figures elsewhere
# The two pool figures after review 3: how strongly each kind of place loses its crust, and colours of their own. The seated figures hand their own look to speckled() and keep the older even speckle.
# open: more crust on the open front of the trunk; glow: how much lighter it is there; runs: soft dark runs down the front of the trunk, each (metres from the figure's middle towards the wetter side, top, bottom, half width); veil: faint fine streaks on the wetter side; drape, plate, belly: how much crust leaves and fold, the plate's sides and the undersides of the tail lose; side: the whole wetter side; arm: the outer arm on it; face, hair: the wetter half of the head, the hair;
# clear: how much of the dark in the lines of the face is left out; low: more crust on the raised parts of leaves and fold; full: from which crust on it is at its palest
GATHER = {'mermaid': dict(veil=.10, open=.45, glow=1.07, drape=-.02, plate=1.1, belly=.6, runs=((-.082, 1.02, .78, .004), (.012, 1.04, .84, .004), (.050, 1.02, .76, .005)), side=.30, arm=.25, face=.05, hair=.6, clear=.45, low=.12, full=.75, pale=C(.530, .572, .520), pale_share=.74),
          'triton': dict(veil=.45, open=.12, glow=1., drape=-.02, plate=1.2, belly=.7, runs=((-.10, 1.0, .74, .005), (-.045, 1.04, .72, .006), (.03, 1.02, .70, .006), (.062, .98, .70, .007), (.095, 1.02, .72, .007)), side=.95, arm=1.0, face=1.0, hair=.9, clear=.3, low=-.05, full=1.2, pale=C(.415, .468, .430), pale_share=.64)}
EXTRA = {}      # set by sculpt.paint before patina() is called: ny = how far each texel faces the figure's back (-1 to 1). Not an argument, so patina() keeps its signature for the figures in other files
Q, QC, QN = 80, 78, 79      # webp quality of the colour sheet: the speckle costs bytes (700 kB at 88), and 2 MB per figure is the budget; QC and QN: write()'s colour and normals of the pool figures
PLATE_T, HEAD = .13, 1.40      # metres above the underside of the plate: its thickness, and where the pool figures' heads begin

def blur(a, r=4):
    """Box blur twice, r pixels each way: baked occlusion is grainy, and a threshold on grain is stipple (fine grain) or blotches (grain blurred too little)."""
    for _ in range(2):
        for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax, dtype='f8'); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype('f4')
    return a

def calm(L, ao, mid, line, up, a, f, m, e, k, s1, s2, x, y, z, fold=None, ny=None):
    """One calm, pale, warm grey like weathered stone (231 in sun), quietly mottled at 45, 14 and 4.5 cm; grey-green in folds and under things, near black only deep in them, and
    a thin dark line under every scale, strand and leaf edge: from 3 to 8 m those lines are what makes her crisp. Blue-green and ochre patches on the fish body and low down only.
    Faint thin runs on steep faces; the plate a bit darker and greener. No border is hard. This is the paint of review 1 ("one matte tone, so plaster"); the seated figures and
    the children still start from it and add their own. With fold (the middle of the tail fold) and ny (how far a texel faces the back) the pool figures get speckled() instead.
    a, f, m, e, k, s1, s2 are the noises as patina() scales them: half of each lies within 0.4 of zero and one twentieth above 0.9 to 1.1, so a threshold near 2 paints nothing."""
    if fold is not None: return speckled(L, ao, mid, line, up, a, f, m, e, k, s1, s2, x, y, z, fold, ny)
    col = L['crust'] * (1 + .06 * a + .07 * m + .07 * f + .05 * e + .03 * k)[..., None] * lerp(C(1.03, 1, .96), C(.97, 1, 1.03), ss(-.8, .8, .7 * a - .6 * m)[..., None])      # warmer and cooler patches
    steep = ss(.92, .55, up); pl = ss(PLATE_T + .012, PLATE_T - .004, z); face = ss(HEAD - .06, HEAD + .04, z); low = ss(.80, .35, z) * (1 - pl)
    fish = low * np.maximum(ss(-.12, -.22, x), ss(.22, .32, y))      # coil and tail
    runs = steep * (1 - .6 * face) * .22 * np.maximum(ss(.75, 1.25, s2 + .2 * a), ss(.9, 1.4, s1 + .2 * m))
    patch = .20 * ss(-.2, .9, a) + .20 * ss(0, .9, m) + .16 * ss(.1, .9, f) + .10 * ss(.2, 1., e)      # quiet grey-green mottling at three sizes: without it she is plaster
    green = np.clip(.8 * ss(.88, .45, ao) + .5 * ss(.9, .5, mid) + patch + .3 * ss(.30, .05, up) + runs + .35 * pl, 0, 1)
    deep = 1 - (1 - ss(.55, .18, ao)) * (1 - .95 * ss(.72, .30, mid)) * (1 - (.80 - .30 * face) * ss(.985, .72, line))
    col = lerp(col, L['fold'] * (1 + .06 * f + .05 * a)[..., None], green[..., None])
    col = lerp(col, L['blue'] * (1 + .08 * f)[..., None], (.80 * fish * ss(-.1, .9, m + .6 * f))[..., None])
    col = lerp(col, L['ochre'] * (1 + .08 * f)[..., None], (np.maximum(fish, .5 * low) * ss(.62, .30, z) * (.08 + .55 * ss(-.3, 1.3, .6 * a - .5 * m + .7 * f)))[..., None])
    col = lerp(col, L['metal'] * (1 + .08 * f)[..., None], (.88 * deep)[..., None])
    return col, .9 - .12 * deep, .1 * deep

def speckled(L, ao, mid, line, up, a, f, m, e, k, s1, s2, x, y, z, fold, ny):
    """The pool figures after review 2: ONE bronze, one rule on skin, scales, leaves, hair, shell and plate (048 enlarged shows it best, 231 and 177 the shares).
    Dark green metal is the ground; on it lies a pale matt crust. X says how much crust a place keeps: most on what faces up and on ridges, none in hollows, under things and
    on undersides, and on steep faces it comes and goes in soft areas of 15 to 45 cm that are drawn out downwards. Where X is in between, the crust breaks into ragged
    islands and pits of 0.3 to 3 cm (noises of 4.5, 1.7, 0.8 cm and of a few texels), never into one soft tone and never with a drawn edge. Thin crust is also darker crust, so
    islands do not read as flaking white paint. Runs of 1 to 3 cm, dark on the pale and pale on the dark, are the same noise stretched downwards.
    LOOK's pale_share is the share of the openly visible surface with more than half its crust. EXTRA gets 'crust' and 'pits' (how deep a texel is pitted, for normals()).
    Tried before: soft blots (airbrush, camouflage), two flat colours (flaking paint), a level split of pale skin and green leaves (two materials)."""
    ao, mid, line = (q.astype('f4') for q in (ao, mid, line)); on = z > .002; nz = 2 * up - 1; steep = ss(.75, .25, np.abs(nz)); face = ss(HEAD - .06, HEAD + .04, z); pl = ss(PLATE_T + .012, PLATE_T - .004, z) * steep
    r = np.random.default_rng(7).standard_normal(z.shape).astype('f4'); g1 = blur(r, 1) * 3.; g2 = blur(np.random.default_rng(8).standard_normal(z.shape).astype('f4'), 3) * 7.; g1, g2 = (np.clip(q, -2.5, 2.5).astype('f4') for q in (g1, g2))      # grain of about 4 and 10 mm
    zc = np.linspace(.1, 1.75, 34); xc = np.array([np.median(x[on & (np.abs(z - q) < .03)]) if (on & (np.abs(z - q) < .03)).any() else 0. for q in zc]); xc = np.interp(z, zc, np.convolve(np.pad(xc, 5, mode='edge'), np.ones(11) / 11, 'valid')).astype('f4'); wet = ss(-.10, .16, L['side'] * (x - xc))      # the wetter side, measured from the figure's middle at each height, smoothed over half a metre: a jump at the hips drew a level border across the belly
    X = (.50 * nz - .30 * ss(.0, -.6, nz) - 1.00 * ss(.80, .30, ao) - .75 * ss(.92, .50, mid) - .30 * ss(.98, .75, line)
         + .46 * a + .22 * m + .26 * s1 * steep - (.80 if L['side'] > 0 else .55) * wet * steep - .30 * ss(.0, .7, ny) * steep - .15 * pl + .15 * face - (.55 if L['side'] > 0 else .30) * face * ss(-.45, .25, ny) - .9 * face * ss(.985, .80, mid))      # the last: the hair is darker than the face, his most (177)
    if 'veil' in L:      # review 3: even stains of 3 to 8 cm read as camouflage. The dark is gathered: hollows, undersides, one side, the hair, and thin veils down the skin; what is open to the rain stays calm
        front = ss(-.1, -.5, ny); mid, line = (q + (1 - q) * L['clear'] * face * front for q in (mid, line)); dx = L['side'] * (x - xc); g_ = .5 * f + .35 * m      # dx: metres from the figure's middle towards the wetter side
        thin = np.maximum(.50 * ss(.72, .62, z) * ss(PLATE_T + .02, PLATE_T + .08, z), .70 * ss(.30, .38, np.hypot(x, y)) * ss(.98, .92, z) * ss(.5, .6, z)); mid, line = (q + (1 - q) * thin for q in (mid, line))      # leaves and fin are thin raised sheets (231, 177): pale in their grooves too, dark only in the gaps between them (ao)
        body = steep * (1 - pl) * ss(.55, .72, z) * (1 - face); veil = ss(.7, 1.5, s2 + .3 * f + .2 * e) * ss(1.25, .95, z) * np.maximum(wet, ss(.99, .85, mid))
        u = dx + .0035 * m + .0014 * f + .0008 * e; run = np.zeros_like(z)      # drawn as lines, not cut out of the streak noise: that gave one straight bar 4 cm wide (review 3). The noises make them wander, swell, break and fray
        for i, (u0, top, bot, w) in enumerate(L['runs']):
            t = (top - z) / (top - bot); w_ = w * np.clip(1 + .40 * f + .22 * e + .12 * k, .3, 1.8) * np.clip(1.15 - .5 * t, .4, 1.4); there = ss(-.02, .10, t) * ss(1.05, .55, t + .12 * f) * ss(-1.2, .3, (f, m, a)[i % 3] * (-1) ** i + .3 * e)
            run = np.maximum(run, ss(2.2, .0, np.abs(u - u0 - .006 * np.sin(6 * t * (top - bot) / .25 + 2.1 * i)) / w_) * there)
        run = run * front; arm = ss(.10, .20, dx + .02 * g_) * ss(.92, 1.02, z)
        X = (.42 * nz - .55 * ss(-.05, -.6, nz) - 1.25 * ss(.80, .35, ao) - .95 * ss(.90, .50, mid) - .35 * ss(.97, .72, line) + .10 * a + .03 * m - (L['veil'] * veil - L['open'] * front) * body
             - (L['side'] * wet * ss(-.75, .15, ny + .5 * wet) + L['arm'] * arm) * steep * (1 - face) - face * (L['face'] * ss(.0, .09, dx + .02 * g_) + L['hair'] * ss(-.45, .1, ny)) - .30 * ss(.0, .7, ny) * steep - .15 * pl + .12 * face - 1.0 * face * ss(.985, .80, mid)
             + L['low'] * ss(.66, .56, z) * ss(.70, .92, mid))
    open_ = on & (ao > .6); X = X - float(np.percentile(X[open_], 100 * (1 - L['pale_share']))) if open_.any() else X      # counted where the figure is open to the eye: over the whole sheet the hidden hollows took all the green
    if 'veil' in L:      # after the shares are set, so the skin keeps its brightness: leaves, fold and tail pale only on ridges and upward faces, the plate's sides green with pale streaks, its top worn
        drape = ss(.75, .62, z + .01 * f) * ss(PLATE_T + .01, PLATE_T + .05, z); flat = ss(PLATE_T + .05, PLATE_T + .01, z) * ss(.4, .8, nz)
        X = X - drape * (L['drape'] + .85 * ss(.98, .72, mid) + .35 * ss(.98, .80, line) + .30 * ss(.5, -.2, nz) + L['belly'] * ss(.05, -.55, nz) - .30 * ss(.3, .9, nz)) - pl * (L['plate'] - 1.25 * ss(.35, 1.7, .55 * s1 + .75 * s2 + .45 * f + .25 * m)) - flat * (1.0 + .30 * m + .20 * f)
    rag = (.03 if 'veil' in L else .10) * f + .15 * e + .14 * k + .14 * g2 + .07 * g1 + .14 * s2 * steep * (1 - .5 * face)
    c = ss(-.50, .50, X + rag); thick = ss(-.35, L.get('full', 1.3), X + .4 * rag)      # c: crust there or not, with a ragged border; thick: how much of it, softly
    pit = ss(1.1, 1.9, .8 * g2 + .55 * k + .35 * g1) * (.45 + .55 * ss(.9, -.1, X)) * (1 - .4 * face); c = c * (1 - .85 * pit)      # pits down to the metal, everywhere, fewer where the crust is thick
    pale = lerp(L['thin'] * 1.12, L['pale'], (.24 + .64 * thick)[..., None]) * (1 + .07 * f + .06 * m + .08 * e + .05 * k + .05 * g1)[..., None] * lerp(L['cool'], L['warm'], ss(-.9, .9, .5 * a - .5 * m + .5 * f)[..., None])
    low = ss(.62, .25, z) * (1 - pl); pale = lerp(pale, L['ochre'] * (1 + .10 * f + .08 * e)[..., None], (low * (.10 + .45 * ss(-.2, 1.3, .6 * a - .5 * m + .7 * f)))[..., None])      # yellow-grey low on the tail
    hollow = ss(.45, .15, ao); metal = lerp(L['green'] * C(.95, .80, .84), L['hollow'] * .7, hollow[..., None]) * (1 + .12 * f + .10 * a + .10 * e)[..., None]
    metal = lerp(metal, L['bloom'] * (1 + .10 * f + .08 * e)[..., None], ((1 - hollow) * ss(.45, .85, mid) * (.55 + .30 * ss(-.8, .8, s1 + .5 * m + .4 * g2)))[..., None])      # open metal carries a thin blue-grey bloom (231: sRGB 86 120 123); only hollows and undersides show it dark
    if 'veil' in L: pale = pale * (1 + (L['glow'] - 1) * (body * front * ss(.45, .8, ao))[..., None])
    col = lerp(metal, pale, c[..., None]); col = col * ((1 - .45 * ss(.88, .45, mid)) * (1 - (.55 - .2 * face) * ss(.985, .72, line)) * (1 - .30 * ss(.7, .3, ao)))[..., None]
    if 'veil' in L: col = col * (1 - .42 * (run * body)[..., None] * C(1.05, .92, .96))      # the runs are a soft stain in the colour, not a gap in the crust: that broke them into specks
    EXTRA['crust'] = c; EXTRA['pits'] = np.clip(.75 * (1 - c) + .5 * pit + .10 * e, 0, 1.2)
    return col, np.clip(lerp(.42 + .06 * np.clip(a + f, -1.2, 1.2) + .22 * hollow, .80 + .05 * np.clip(e, -1, 1), c), .2, 1), .12 * (1 - c) * (1 - hollow)

def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """Colour, roughness and metallic from baked masks (0..1): occlusion within 30, 7 and 1.8 cm, two fine noises,
    slope (1 = facing up), noises of 45, 4.5 and 14 cm, two vertical streak noises (4 and 1.7 cm wide), the position in metres; fold = the middle of the tail fold."""
    L = LOOK.get(name, LOOK['mermaid']); L = {**L, **GATHER[name]} if name in GATHER else L; g = lambda q: np.clip((q - .5) / .14, -2.5, 2.5); a, f, s1, m, s2, e, k = g(n1), g(n2), g(st), g(n3), g(st2), g(e60), g(e130)
    used = (z > .002).astype('f4'); soft = lambda q, r: blur(q * used, r) / np.maximum(blur(used, r), .05)      # only what is on the figure counts: empty texture next to an island's edge darkened it along every seam
    ao = soft(ao, 4)
    if L.get('calm'): return calm(L, ao, soft(mid, 1), soft(line, 1), up, a, f, m, e, k, s1, s2, x, y, z, *((fold, EXTRA.get('ny', np.zeros_like(z))) if name in LOOK else ()))      # a figure without an entry of its own keeps the calm paint it had (figures in other files)
    rag = .65 * f + .3 * e + .1 * k      # noise of a few cm breaks the borders; it never tints a surface, and the finest has little say (both read as sand)
    steep = ss(.92, .55, up); side = ss(PLATE_T + .012, PLATE_T - .004, z) * ss(.8, .6, up); d = np.sqrt((x - fold[0]) ** 2 + (y - fold[1]) ** 2 + (z - fold[2]) ** 2)
    face = .5 * ss(HEAD - .06, HEAD + .04, z)      # fewer runs on head and face: they must stay readable
    bare = np.maximum.reduce([(s2 - L['runs'] + .35 * a) * .6 - (1 - steep) * 1.2 - face + .22 * rag,      # fine runs down every steep face
                              (s1 - L['broad'] + .4 * m) * .6 - (1 - steep) * .8 - face + .22 * rag,       # a few broad ones
                              (L['hollow'] - ao) * 16 + .25 * a + .05 * rag,                               # hollows and what lies under something: the edge follows the form (ragged, it is blotches)
                              (L['wet'] - d) * 4 + .4 * m + .22 * rag if L['wet'] else ao * 0 - 9,         # where water stands
                              side * (1.3 + .6 * s2) - 1. + .22 * rag])                                    # the plate's sides: mostly bare, crust left in runs
    metal = ss(-.07, .07, bare); thin = np.maximum(ss(-.07, .07, .6 * m + .5 * a + .3 * s1 * steep - L['thin_at'] + .2 * rag), ss(-.07, .07, bare + .5 + .08 * rag)) * (1 - metal)      # in patches, and round every bare place: most runs are only this, with a bare core in the strongest
    col = L['crust'] * (1 + .05 * a + .03 * m)[..., None]; col = lerp(col, L['thin'] * (1 + .06 * f)[..., None], thin[..., None]); col = lerp(col, L['metal'] * (1 + .12 * f + .1 * a)[..., None], metal[..., None])
    col = col * lerp(.72, 1., ss(.35, .9, ao))[..., None]      # dirt settles where the rain does not reach
    return col, np.clip(lerp(.93, .5, metal) - .1 * thin, .3, 1), .25 * metal

def places(name, px):
    """x, y, z in metres of every texel of a built figure, drawn from its game mesh (nan where there is none). The baked positions have 8 bits, steps of 8 mm: a line a few mm wide drawn from them had square steps of 1 cm."""
    import pathlib
    d = np.load(pathlib.Path(__file__).resolve().parent / 'cache' / f'{name}.npz'); P = np.full((px, px, 3), np.nan, 'f4')
    for t, v in zip(d['uv'] * (px, -px) + (0, px), d['v'][d['f']]):
        a, b, c = t; e = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); x0, y0 = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0); x1, y1 = np.ceil(t.max(0)).astype(int) + 1
        if abs(e) < 1e-9: continue
        X, Y = np.meshgrid(np.arange(x0, min(x1, px)) + .5 - a[0], np.arange(y0, min(y1, px)) + .5 - a[1]); p = (X * (c[1] - a[1]) - Y * (c[0] - a[0])) / e; q = (Y * (b[0] - a[0]) - X * (b[1] - a[1])) / e; k = (p > -.02) & (q > -.02) & (p + q < 1.02)
        P[y0:min(y1, px), x0:min(x1, px)][k] = (v[0] + p[k][:, None] * (v[1] - v[0]) + q[k][:, None] * (v[2] - v[0])).astype('f4')
    return np.moveaxis(P, -1, 0)

def masks(name, half=True, rows=None):
    """The masks a build left in cache/masks/<name>.npz, as sculpt.paint hands them to patina(): its arguments after the name, and ny. rows: only these rows (a slice)."""
    import pathlib
    d = np.load(pathlib.Path(__file__).resolve().parent / 'cache' / 'masks' / f'{name}.npz'); st = 2 if half else 1; rows = rows or slice(None); ch = lambda k: np.moveaxis(d[k][rows][::st, ::st].astype('f4') / 255, -1, 0); dd = ch('d'); c = ch('c')
    z, x, y = c[2] * 2, dd[0] * 2 - 1, dd[1] * 2 - 1
    if name in GATHER:      # the exact place where the mesh of this very build has one (a gutter texel, or a mesh of another build, keeps the baked one)
        E_ = places(name, d['c'].shape[1])[:, rows][:, ::st, ::st]; ok = (np.abs(E_ - np.stack([x, y, z])) < .02).all(0); print('exact places', round(float(ok[z > .002].mean()), 3), 'of the figure'); x, y, z = (np.where(ok, e, b) for e, b in zip(E_, (x, y, z)))
    return (*ch('o'), *ch('a'), *ch('b'), c[0], c[1], z, x, y, d['fold']), dd[2] * 2 - 1

def pitted(n, pits, texel=.0018, deep=.0013):
    """The baked normals (8 bit, tangent space, green up) with the crust's ragged edges and pits, `deep` metres, cut into them; texel: metres per pixel of the sheet."""
    n = n.astype('f4') / 127.5 - 1; h = -deep * blur(pits, 1); s = np.clip(np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) / (2 * texel), (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * texel)], -1), -.7, .7)
    n[..., :2] += s; n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6; return n * .5 + .5

def write(name, out=None):
    """Paint the saved masks at full size and write tex/<name>{,_orm,_n}.webp: colour and roughness as sculpt.paint does, and the baked normals with the pits of the crust in them, which
    only this function adds (build.test() calls it after every build or repaint of a pool figure).
    out: another folder than tex/ (to try a paint without touching the game's files). The whole sheet at once, in float32: speckled() takes its thresholds from percentiles over the whole figure."""
    import pathlib, OpenImageIO as oiio
    here = pathlib.Path(__file__).resolve().parent; args, ny = masks(name, False); EXTRA['ny'] = ny; col, rough, metal = patina(name, *args); del args, ny; orm = np.stack([np.ones_like(rough), rough, metal], -1); nrm = pitted(np.load(here / 'cache' / 'masks' / f'{name}.npz')['n'], EXTRA['pits'])
    srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
    for nm, a, q in ((name, srgb(col), QC), (name + '_orm', orm, 72), (name + '_n', nrm, QN)):
        b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); f = str(pathlib.Path(out or here / 'tex') / f'{nm}.webp'); spec = oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8'); spec.attribute('Compression', f'webp:{q}')
        o = oiio.ImageOutput.create(f); assert o and o.open(f, spec), oiio.geterror(); o.write_image(b); o.close(); print('wrote', f, b.shape)

if __name__ == '__main__':      # without Blender: <Blender's python> tex.py <figure> [png | write [folder]]: paints the saved masks at half size, prints what share of the texels is what, writes the colour sheet; `write` writes the game textures at full size
    import cap, sys      # cap: the memory guard
    if sys.argv[2:3] == ['write']: write(sys.argv[1], *sys.argv[3:4]); print('memory', round(sys.modules['guard'].taken(), 2), 'GB'); sys.exit()
    name = sys.argv[1]; args, ny = masks(name); EXTRA['ny'] = ny; col, rough, metal = patina(name, *args); on = args[11] > .002; c = EXTRA['crust'][on]
    print(name, 'share of the texture on the figure: pale (crust over 0.75)', round(float((c > .75).mean()), 3), 'in between', round(float(((c <= .75) & (c >= .25)).mean()), 3), 'green (under 0.25)', round(float((c < .25).mean()), 3),
          '; pale median albedo', np.median(col[on][c > .75], 0).round(3), 'in between', np.median(col[on][(c <= .75) & (c >= .25)], 0).round(3), 'green', np.median(col[on][c < .25], 0).round(3), '; roughness pale', round(float(rough[on][c > .75].mean()), 2), 'green', round(float(rough[on][c < .25].mean()), 2))
    if len(sys.argv) > 2:
        import OpenImageIO as oiio
        b = np.ascontiguousarray((np.clip(col, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)); o = oiio.ImageOutput.create(sys.argv[2]); o.open(sys.argv[2], oiio.ImageSpec(b.shape[1], b.shape[0], 3, 'uint8')); o.write_image(b); o.close()
