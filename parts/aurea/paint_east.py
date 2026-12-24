# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the east row: worn plaster (5.2 m), cast lace railing (0.70 x 0.93 m, cut out), eight shop walls, shirts and small goods, awning cloths. Painted from nothing, never pixels of photos.
uv run -q --with numpy --with pillow --with scipy python parts/aurea/paint_east.py [sheet.png: contact sheet for looking]"""
import sys, pathlib, math, random; sys.path.insert(0, 'tools'); import guard
import numpy as np; from PIL import Image, ImageDraw, ImageFilter, ImageFont; from scipy.ndimage import gaussian_filter as blur
TEX = pathlib.Path(__file__).resolve().parent / 'tex'; assert TEX.parent.name == 'aurea'; TEX.mkdir(exist_ok=True); R = np.random.default_rng(1755); r = random.Random(1755); N = 1024
def cloud(s, sy=None): a = blur(R.normal(0, 1, (N, N)), (sy or s, s), mode='wrap'); return a / a.std()
def plaster():
    """Old lime plaster: soft clouds, paler patches of repairs, bald spots with the grey render, thin vertical runs, cracks as edges between two clouds."""
    big, mid, fine, run = cloud(110), cloud(26), cloud(1.1), cloud(3, 70); v = .80 + .055 * big + .045 * mid + .022 * fine + .018 * run; grey = np.clip(.5 + .5 * cloud(75), 0, 1); c = np.dstack([v, v * (.965 + .03 * grey), v * (.89 + .09 * grey)])
    patch = np.clip((cloud(60) - 1.35) * 9, 0, 1)[..., None]; c = c * (1 - patch) + patch * (c * .62 + .31)
    bald = np.clip((cloud(13) + .55 * cloud(45) + .15 * cloud(2) - 2.75) * 7, 0, 1)[..., None]; c = c * (1 - bald) + bald * np.array((.60, .565, .50)) * (1 + .05 * fine[..., None])
    q = cloud(34) + .10 * cloud(4); crack = np.clip(1 - np.abs(q - .4) / (np.hypot(*np.gradient(q)) * 1.1 + 1e-6), 0, 1) * np.clip(cloud(70) - .5, 0, 1); c *= 1 - .28 * crack[..., None]
    Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')).save(TEX / 'eplaster_c.webp', quality=78, method=6)
def lace():
    """One length of the cast railing: ring border above and below, two mirrored S-scrolls with a rosette between the bars [Partial view of Rua do Ouro, 2007; May 2017 (02)]. Edges repeat."""
    W, H, K = 384, 512, 3; m = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(m); p = W * K / .70; X = lambda x: x * p; Y = lambda z: H * K * (1 - z / .93)
    def line(P, w): P = [(X(a), Y(b)) for a, b in P]; k = max(2, int(w * p)); d.line(P, 255, k, joint='curve'); [d.ellipse((a - k / 2, b - k / 2, a + k / 2, b + k / 2), fill=255) for a, b in (P[0], P[-1])]
    def spiral(cx, cz, R0, a0, turns, w, g=1): line([(cx + g * R0 * (1 - .8 * t) * math.cos(a0 + turns * math.tau * t), cz + R0 * (1 - .8 * t) * math.sin(a0 + turns * math.tau * t)) for t in np.linspace(0, 1, 40)], w)
    for z in (.03, .175, .755, .905): line([(-.1, z), (.8, z)], .017)
    for i in range(6): c = (i + .5) * .70 / 6; [d.ellipse((X(c - q), H * K * (1 - (z + q) / .93), X(c + q), H * K * (1 - (z - q) / .93)), outline=255, width=int(.016 * p)) for z in (.103, .83) for q in (.052,)]
    for x in (0, .35, .70): line([(x, 0), (x, .93)], .014)
    for c in (.175, .525):
        for g in (-1, 1):
            spiral(c + g * .068, .315, .068, math.pi, 1.35, .016, g); spiral(c + g * .068, .610, .068, math.pi, -1.35, .016, g); line([(c + g * .150, .19), (c + g * .150, .33)], .012); line([(c + g * .150, .60), (c + g * .150, .74)], .012)
            line([(c + g * (.02 + .11 * math.sin(t * math.pi)), .355 + .215 * t) for t in np.linspace(0, 1, 14)], .015)
        q = .030; d.ellipse((X(c - q), H * K * (1 - (.4625 + q) / .93), X(c + q), H * K * (1 - (.4625 - q) / .93)), fill=255); line([(c, .175), (c, .755)], .013)
    a = np.array(m.resize((W, H), Image.LANCZOS)); g = np.clip(38 + 9 * R.normal(0, 1, (H, W, 1)), 0, 90) * np.array((.95, 1., .97)); Image.fromarray(np.dstack([g, a]).astype('u1'), 'RGBA').save(TEX / 'elace_c.webp', quality=60, method=6, exact=True)
def roof():
    """Old Lisbon canal tiles, 12 columns of 0.22 m and 8 rows of 0.36 m: long even runs from ridge to eave, close in colour, darker between the ribs, moss and a few pale repairs; the ribs of the model carry the same columns (east.slope)."""
    H = 1024; x = np.arange(N) / N * 12; y = np.arange(H) / H * 8; X_, Y_ = np.meshgrid(x, y); i = X_.astype(int); cov = np.abs(X_ - i - .5) < .34; q = np.where(cov, Y_, (Y_ + .5) % 8); j = q.astype(int); v = q - j; u = np.where(cov, (X_ - i - .5) / .34, ((X_ + .5) % 1 - .5) / .16)          # v 0 = upper end, 1 = lower lip
    a = (cov.astype(int), j, i); k = R.normal(1, .10, (1, 1, 12)) * R.normal(1, .045, (2, 8, 12)); c = np.array((.205, .078, .044)) * k[a][..., None]; red = R.normal(0, .06, (2, 8, 12))[a][..., None]; c *= 1 + red * np.array((-.3, .6, .9))
    pale = (R.random((2, 8, 12)) < .035)[a][..., None]; c = np.where(pale, np.array((.36, .19, .125)) * k[a][..., None], c)
    h = np.where(cov, .45 + .55 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), .25 * u ** 2) + .16 * v; edge = np.clip((v - .94) / .05, 0, 1) + np.clip((.04 - v) / .04, 0, 1) * .7; c *= ((1 - .35 * edge) * np.where(cov, .74 + .30 * np.sqrt(np.clip(1 - u ** 2, 0, 1)), .42) * (1 + .06 * cloud(1.2) + .09 * cloud(5, 60) + .09 * cloud(40)))[..., None]
    f = cloud(1.2); l = np.clip((cloud(5) * .6 + cloud(28) + .7 * ~cov - 1.7) * 1.3, 0, 1)[..., None] * .75; c = c * (1 - l) + l * np.array((.060, .066, .030)); w = np.clip((cloud(3) + .5 * cloud(30) - 2.5) * 2, 0, 1)[..., None] * .5; c = c * (1 - w) + w * np.array((.22, .20, .15))          # moss in the channels, dots of lichen
    save(c, 'eroof_c', 74); h = blur(h - .5 * edge + .015 * f, 1.2); gy, gx = (np.roll(h, -1, a_) - np.roll(h, 1, a_) for a_ in (0, 1)); n = np.dstack([-gx * 3, gy * 3, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype('u1')).resize((768, 768)).save(TEX / 'eroof_n.webp', quality=82, method=6)
def save(c, name, q=78, size=None):
    """Linear light to a file."""
    c = np.clip(c, 1e-6, 1); s = np.where(c < .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055); im = Image.fromarray((s * 255).astype('u1')); (im.resize(size, Image.LANCZOS) if size else im).save(TEX / f'{name}.webp', quality=q, method=6)
def frames():
    """Limestone of the window frames, 1.7 m: grey, uneven, black crust in patches and runs, bald light spots."""
    v = .80 + .05 * cloud(70) + .05 * cloud(16) + .045 * cloud(1.3); c = np.dstack([v, v * .975, v * .92]); crust = np.clip((1.1 * cloud(34) + .5 * cloud(9) + .35 * cloud(2, 26) + .2 * cloud(1.2) - .55) * .7, 0, 1)[..., None] * .62; c = c * (1 - crust) + crust * np.array((.16, .15, .125)); s = np.clip((cloud(9) + .4 * cloud(2) - 2.1) * 3, 0, 1)[..., None] * .6; c = c * (1 - s) + s * np.array((.98, .95, .88)); save(c, 'eframe_c', 74, (768, 768))
def dirt():
    """Three films of 6 m, cut-through: top third (v .67 to 1) bare patches, thick at its lower edge; middle: dark runs from the top down; bottom: soot rising from the lower edge."""
    n = 341; t = np.linspace(0, 1, n)[:, None]; C = np.zeros((N, N, 4)); soft = lambda s, sy=None: cloud(s, sy)[:n]
    m = np.clip((soft(15) + .6 * soft(42) + .28 * soft(3) - 2.5 + 1.75 * t) * 5, 0, 1) * np.clip(t * 6, 0, 1) * np.clip((1.0 - t) * 60, 0, 1); g = (.23 + .035 * soft(8) + .03 * soft(1.2))[..., None] * np.array((1, .93, .78)); k = np.clip(soft(9) + .4 * soft(2) - .6, 0, 1)[..., None]; C[:n] = np.dstack([g * (1 - k) + k * np.array((.045, .042, .035)), m * .88])
    x = R.normal(0, 1, N); s = blur(x, 3.2, mode='wrap'); b = blur(R.normal(0, 1, N), 14, mode='wrap'); L = blur(R.normal(0, 1, N), 5, mode='wrap'); L = np.clip(.62 + .26 * L / L.std(), .12, 1.2); a = np.clip(.42 + .30 * s / s.std() + .24 * b / b.std(), 0, 1) * np.clip(1 - t / L, 0, 1) ** .8 * (1 + .12 * soft(3)); C[n:2 * n] = np.dstack([np.broadcast_to(np.array((.040, .036, .027)), (n, N, 3)), np.clip(a * .74, 0, .8)])
    q = N - 2 * n; t = np.linspace(0, 1, q)[:, None]; a = np.clip(t ** 2.2 * .72 + t * .30 * cloud(14)[:q] + .10 * t * cloud(2)[:q], 0, .9); C[2 * n:] = np.dstack([np.broadcast_to(np.array((.036, .034, .028)), (q, N, 3)), a])
    C = np.clip(C, 0, 1); C[..., :3] = C[..., :3] ** (1 / 2.2); Image.fromarray((C * 255).astype('u1'), 'RGBA').save(TEX / 'edirt_c.webp', quality=62, method=6, exact=True)
def rooms():
    """Sixteen windows as they look from the street by day: mostly dark glass with a breath of the houses opposite, some curtains half drawn, two nets, a blind; the fanlight often hangs with a grey cloth. Foot of the window = foot of the cell."""
    S = 256; C = np.zeros((N, N, 3)); y, x = np.mgrid[0:S, 0:S] / S; y = 1 - y; rgb = lambda *a: np.array(a)
    for i in range(16):
        f = (.70 + .30 * np.sin(x * r.uniform(60, 90) + .9 * np.sin(x * 11 + i)))[..., None]; b = np.where((x + .25 * y + r.random()) % .62 < .30, 1., .55) * (.4 + .6 * y); c = (.007 + .010 * blur(b, 6) + .008 * np.exp(-((x - r.random()) ** 2 + (y - .4) ** 2) / .03))[..., None] * rgb(.86, .95, 1.08)
        cloth = r.choice((rgb(.17, .165, .15), rgb(.15, .13, .10), rgb(.12, .125, .125))) * f; w = r.uniform(.20, .42); kind = 'dark dark left dark both dark halfnet dark right dark blind dark net dark dark left'.split()[i]
        on = dict(left=x < w, right=x > 1 - w, both=(x < w * .8) | (x > 1 - w * .6), halfnet=y < .5, net=y > 0, blind=y > .42).get(kind); k = {'halfnet': .5, 'net': .45}.get(kind, 1)
        if on is not None: c = np.where(on[..., None], (rgb(.15, .145, .12) * (.86 + .14 * np.sin(y * 230))[..., None] if kind == 'blind' else cloth * k), c)
        if i % 3 == 0: c = np.where((y > r.uniform(.60, .72))[..., None], rgb(.075, .075, .068) * (.8 + .2 * np.sin(y * 90 + 2 * np.sin(x * 7)))[..., None], c)
        C[(i // 4) * S:(i // 4 + 1) * S, (i % 4) * S:(i % 4 + 1) * S] = c * (1 + .10 * cloud(20)[:S, :S, None])
    save(C, 'erooms_c', 80)
def poster():
    """First-floor windows of E2 [May 2017 (02)]: above two pictures of long hair on black (0 to .5, .5 to 1), below a white sheet of short lines and a purple cloth."""
    S = 1024; im = Image.new('RGB', (S, S), (9, 9, 11)); y, x = np.mgrid[0:512, 0:512] / 512
    for x0, tone, seed in ((0, (150, 84, 44), 5), (512, (96, 62, 44), 8)):          # long hair from behind on black, no face
        q = np.random.default_rng(seed); u = x if not x0 else 1 - x; m = .42 + .05 * np.sin(5 * y + 1); w = smooth(y, (0, 0), (.13, 0), (.17, .10), (.26, .165), (.40, .17), (.62, .21), (.86, .26), (1, .27)); v = (u - m) / np.maximum(w, .01); g = blur(q.normal(0, 1, (1, 4096)), (0, 2.2))[0]; g = g / g.std(); g2 = blur(q.normal(0, 1, (1, 4096)), (0, 40))[0]; g2 /= g2.std(); wave = v * (1 + .10 * np.sin(9 * y + 2.2 * v)) + .10 * np.sin(11 * y + 3 * v) * np.clip(y - .3, 0, 1) * 2; k = np.clip((wave + 1.6) / 3.2 * 4095, 0, 4095).astype(int); shine = np.exp(-((y - .25 - .05 * v ** 2) / .045) ** 2) + .55 * np.exp(-((y - .60 - .04 * np.sin(4 * v)) / .07) ** 2); l = np.clip(.26 + .07 * g[k] + .12 * g2[k] + shine * (.42 + .16 * g[k]), .02, 1.3) * np.clip(1.15 - .8 * np.abs(v + .25), .1, 1); a = np.clip((1 - np.abs(v) + .05 * g[k]) * 14, 0, 1); a[y < .135] = 0
        sh = smooth(y, (0, 0), (.62, 0), (.70, .20), (.80, .38), (1, .44)); skin = np.clip((sh - np.abs(u - .43)) * 60, 0, 1); c = np.array((9, 9, 11.)) * (1 - skin[..., None]) + skin[..., None] * np.array((150, 98, 74)) * (.25 + .75 * np.clip(1.5 - 2.2 * u, 0, 1))[..., None]; c = c * (1 - a[..., None]) + a[..., None] * np.array(tone) * 1.5 * l[..., None]; im.paste(Image.fromarray(np.clip(c, 0, 255).astype('u1')), (x0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 512, 512, S), fill=(226, 236, 238)); F = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', s)
    for i, (w, s) in enumerate((('CORTE', 74), ('COR', 60), ('BARBA', 60), ('PENTEADOS', 60), ('MANICURE', 60), ('ESTÉTICA', 60), ('1.º ANDAR', 66))): d.text((256, 552 + i * 66), w, font=F(s), fill=(24, 34, 44), anchor='mm')
    a = np.array(im); x = np.arange(512); a[512:, 512:] = ((np.array((74, 30, 84)) * (.72 + .28 * np.sin(x * .16 + np.sin(x * .03)))[:, None])[None]).astype('u1'); Image.fromarray(a).resize((768, 768), Image.LANCZOS).save(TEX / 'eposter_c.webp', quality=82, method=6)
def card(w, h):
    """An invented picture postcard: sky over sea or hills with pale houses, a yellow tram, a tile pattern."""
    im = Image.new('RGB', (w, h), (236, 232, 222)); d = ImageDraw.Draw(im); m = max(1, w // 24); k = r.random(); J = lambda c, q: tuple(int(min(255, max(0, v * r.uniform(1 - q, 1 + q)))) for v in c)
    if k < .22:          # tiles
        n = 3; s = (w - 2 * m) / n; a, b = r.choice((((236, 234, 224), (40, 78, 150)), ((230, 214, 160), (36, 96, 90)), ((236, 230, 220), (170, 70, 40))))
        for i in range(n):
            for j in range(int(h / s) + 1): x, y = m + i * s, m + j * s; d.rectangle((x, y, x + s, y + s), fill=a); d.polygon([(x + s / 2, y), (x + s, y + s / 2), (x + s / 2, y + s), (x, y + s / 2)], outline=b, width=max(1, w // 40)); d.ellipse((x + s * .3, y + s * .3, x + s * .7, y + s * .7), fill=b)
        d.rectangle((0, 0, w - 1, h - 1), outline=(236, 232, 222), width=m); return im
    z = int(h * r.uniform(.35, .6)); q = J(r.choice(((96, 150, 204), (150, 186, 214), (226, 170, 110), (70, 104, 160))), .1)
    for y in range(m, z): t = (y - m) / max(1, z - m); d.line((m, y, w - m - 1, y), fill=tuple(int(v + (232 - v) * t * .6) for v in q))
    d.rectangle((m, z, w - m - 1, h - m - 1), fill=J(r.choice(((50, 96, 132), (120, 112, 96), (84, 104, 70))), .15)); x = m
    while x < w - 2 * m: s = r.uniform(.08, .2) * w; y = z - r.uniform(-.05, .22) * h; e = min(w - m - 1, x + s); d.rectangle((x, y, e, z + h * .16), fill=J(r.choice(((232, 220, 196), (226, 190, 130), (214, 160, 140), (240, 238, 230))), .08)); d.rectangle((x, y, e, y + h * .03), fill=(168, 82, 52)); [d.rectangle((x + s * .25, y + h * u, x + s * .45, y + h * (u + .03)), fill=(70, 70, 76)) for u in (.07, .13)]; x += s
    if k > .7: d.rounded_rectangle((w * .22, h * .56, w * .78, h * .84), w * .05, fill=(238, 184, 30)); d.rectangle((w * .28, h * .61, w * .72, h * .71), fill=(40, 46, 54)); d.rectangle((w * .22, h * .77, w * .78, h * .80), fill=(236, 232, 220))
    return im
def cards():
    """Eight by five postcards of 0.105 x 0.15 m for the turning stands."""
    im = Image.new('RGB', (768, 688), (40, 38, 36)); [im.paste(card(90, 128), (3 + i * 96, 5 + j * 137)) for i in range(8) for j in range(5)]; im.save(TEX / 'ecards_c.webp', quality=80, method=6)
def cloth(w, h, col, sil, seed, k=1.):
    """A garment as it hangs, w x h pixels: sil(x -1 to 1, y 0 top to 1 hem) > 0 inside; folds wander and deepen towards the hem, light from above left."""
    q = np.random.default_rng(seed); x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(0, 1, h)); s = sil(x, y); z = sum(q.uniform(.4, 1) / f * np.sin(f * (x + .10 * np.sin(3 * y + q.uniform(0, 6))) + q.uniform(0, 6)) for f in (5, 8.5, 14, 23)) * (.25 + .9 * y) + .09 * np.sin(26 * (y + .35 * x * x) + q.uniform(0, 6)) * np.exp(-((y - .45) / .16) ** 2)
    gx = np.gradient(z, axis=1) * w / 2; gy = np.gradient(z, axis=0) * h; l = np.clip(.60 - .13 * gx * k - .012 * gy * k, .10, 1.15) * (1 - .30 * np.abs(x) ** 4) * (1.08 - .30 * y) * np.clip(.35 + s * 9, .35, 1); a = np.clip(s * min(w, h) * .5, 0, 1); return Image.fromarray(np.dstack([np.clip(np.array(col) * l[..., None], 0, 255), a * 255]).astype('u1'), 'RGBA')
smooth = lambda y, *p: np.interp(y, [q[0] for q in p], [q[1] for q in p])
SIL = dict(
    dress=lambda x, y: np.minimum(smooth(y, (0, .40), (.05, .58), (.18, .48), (.38, .36), (.6, .62), (1, .92)) - np.abs(x), y - np.clip(.10 - 1.3 * np.maximum(np.abs(x) - .02, 0) ** 1.2, 0, 1)),
    coat=lambda x, y: np.minimum(smooth(y, (0, .30), (.06, .70), (.14, .86), (.62, .98), (.66, .96), (.67, .72), (1, .76)) - np.abs(x), y - np.clip(.08 - np.abs(x) * .4, 0, 1)),
    top=lambda x, y: np.minimum(smooth(y, (0, .28), (.10, .72), (.42, .99), (.44, .97), (.52, .66), (.53, .60), (1, .62)) - np.abs(x), y - np.clip(.12 - np.abs(x) * .45, 0, 1)),
    trousers=lambda x, y: np.minimum(smooth(y, (0, .60), (.25, .80), (1, .70)) - np.abs(x), np.where(y > .3, np.abs(x) - .05 - .10 * (y - .3), 1)),
    side=lambda x, y: smooth(y, (0, .10), (.05, .62), (.12, .82), (1, .92)) + .06 * np.sin(9 * y) - np.abs(x),
    knot=lambda x, y: smooth(y, (0, .5), (.10, .75), (.16, .40), (.24, .62), (.9, .9), (1, .86)) + .04 * np.sin(12 * y) - np.abs(x))
class Wall:
    """Back wall of a shop, 2.6 x 3.4 m, painted twice as large; dark by itself, things are lit and throw a soft shadow."""
    def __init__(s, col, seed): s.S = 1024; s.r = random.Random(seed); s.n = seed * 100; n = np.random.default_rng(seed); a = blur(n.normal(0, 1, (s.S, s.S)), 50); y = np.linspace(.75, 1.1, s.S)[:, None]; s.im = Image.fromarray(np.clip(np.array(col) * (y * (1 + .12 * a / a.std()))[..., None], 0, 255).astype('u1')); s.X = s.S / 2.6; s.Z = s.S / 3.4
    def put(s, q, x, z, shade=.55):
        """Picture q with its lower left corner at (x, z)."""
        P = (round(x * s.X), round(s.S - z * s.Z) - q.height); a = q.getchannel('A'); k = Image.new('L', s.im.size, 0); k.paste(a, (P[0] + 9, P[1] + 7)); s.im = Image.composite(Image.new('RGB', s.im.size, (6, 5, 5)), s.im, k.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * shade))); s.im.paste(q.convert('RGB'), P, a)
    def wear(s, kind, x, z, w, h, col, k=1.): s.n += 1; s.put(cloth(max(4, round(w * s.X)), max(4, round(h * s.Z)), tuple(v * s.r.uniform(.85, 1.1) for v in col), SIL[kind], s.n, k), x, z)
    def bar(s, x0, z0, x1, z1, col): d = ImageDraw.Draw(s.im); P = (x0 * s.X, s.S - z1 * s.Z, x1 * s.X, s.S - z0 * s.Z); d.rectangle(P, fill=col); d.line((P[0], P[1], P[2], P[1]), fill=tuple(min(255, int(v * 1.5)) for v in col), width=2)
    def shelf(s, x0, x1, z, col=(74, 54, 36)): s.bar(x0, z - .035, x1, z, col); q = Image.new('RGBA', (round((x1 - x0) * s.X), round(.16 * s.Z)), (4, 3, 3, 0)); q.putalpha(Image.fromarray(np.broadcast_to(np.linspace(170, 0, q.height)[:, None], (q.height, q.width)).astype('u1'))); s.im.paste(q.convert('RGB'), (round(x0 * s.X), round(s.S - (z - .035) * s.Z)), q.getchannel('A'))
    def pile(s, x, z, w, n, cols):
        for i in range(n): q = np.array(s.r.choice(cols)) * s.r.uniform(.7, 1); H, W_ = round(.052 * s.Z), round(w * s.X); y = np.linspace(0, 1, H)[:, None]; u = np.linspace(-1, 1, W_)[None]; a = np.clip((1 - np.abs(u) ** 14 - np.abs(2 * y - 1) ** 5 * .6) * 6, 0, 1); l = (1.05 - .75 * y) * (1 - .18 * u) * (1 + .04 * np.sin(u * 19 + i)); s.put(Image.fromarray(np.dstack([np.clip(q * l[..., None], 0, 255), a * 255]).astype('u1'), 'RGBA'), x + s.r.uniform(-.008, .008), z + i * .049, .2)
DARK = ((44, 46, 56), (30, 30, 34), (92, 86, 78), (120, 104, 84), (58, 66, 84), (104, 44, 44), (70, 76, 62)); SOFT = ((176, 160, 138), (196, 188, 174), (134, 96, 78), (92, 104, 118), (150, 122, 116), (62, 60, 66), (112, 116, 92))
def clothes():
    """Coats and jackets: two high rails, some turned to the front, shirts below, folded trousers."""
    W = Wall((50, 45, 41), 21); r = W.r; W.bar(0, 0, 2.6, .34, (40, 30, 24))
    for z, h, x0, x1 in ((2.42, 1.05, .05, 1.62), (1.22, .80, .05, 1.62)):
        W.bar(x0, z, x1, z + .02, (128, 124, 118)); x = x0
        while x < x1 - .16: w = r.uniform(.07, .12); W.wear('side', x, z - h * (e := r.uniform(.86, 1.)) - .02, w, h * e, r.choice(DARK if z > 2 else SOFT)); x += w * r.uniform(.62, .95)
    for x, z, k, w, h, c in ((1.74, 1.42, 'coat', .74, 1.08, (112, 92, 68)), (.98, 1.38, 'coat', .62, 1.02, (52, 56, 70)), (1.80, .42, 'trousers', .36, .92, (58, 62, 78)), (2.16, .44, 'trousers', .36, .90, (124, 112, 92))): W.wear(k, x, z, w, h, c)
    W.shelf(1.70, 2.56, .40); W.shelf(0, 2.6, 2.74); [W.pile(.08 + i * .36, 2.74, .30, r.randrange(2, 5), DARK + SOFT) for i in range(7)]; return W.im
def knits():
    """Women's shop: folded knitwear in open shelves on the left, dresses and tops hung to the front on the right."""
    W = Wall((104, 96, 86), 22); r = W.r; W.bar(.04, .1, 1.20, 2.62, (58, 48, 40))
    for i in range(6): W.shelf(.04, 1.20, .30 + i * .40, (122, 98, 72)); [W.pile(.09 + k * .37, .30 + i * .40, .31, r.randrange(3, 6), SOFT) for k in range(3)]
    for x in (.04, .42, .79, 1.17): W.bar(x, .1, x + .03, 2.62, (118, 94, 68))
    W.bar(1.32, 2.52, 2.58, 2.54, (150, 146, 138))
    for x, k, w, h, c in ((1.30, 'dress', .52, 1.22, (134, 62, 60)), (1.68, 'dress', .54, 1.30, (72, 88, 104)), (2.06, 'dress', .52, 1.18, (186, 170, 142))): W.wear(k, x, 2.50 - h, w, h, c)
    for x, c in ((1.32, (190, 182, 166)), (1.74, (120, 128, 108)), (2.14, (156, 104, 88))): W.wear('top', x, .42, .46, .64, c)
    return W.im
def handbag(w, h, col, seed):
    q = np.random.default_rng(seed); x, y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(0, 1, h)); e = q.uniform(.72, .9); s = np.minimum(e + (1 - e) * np.clip((y - .35) / .5, 0, 1) - np.abs(x), np.minimum(y - .34, 1.0 - y)); ring = .055 - np.abs(np.hypot(x / .46, (y - .36) / .30) - 1) * .35; s = np.maximum(s, np.where(y < .4, ring, -1)); n = blur(q.normal(0, 1, (h, w)), 2.5); l = (.95 - .5 * y + .22 * np.exp(-((x + .3) ** 2 + (y - .5) ** 2) / .05) + .5 * n) * (1 - .35 * x ** 6); flap = np.exp(-((y - .62 - .06 * np.cos(x * 2)) / .012) ** 2) * (seed % 2); l *= 1 - .5 * flap; c = np.array(col) * l[..., None]; m = (np.hypot(x / 1.3, (y - .62)) < .035)[..., None]; c = np.where(m, (176, 150, 92), c); return Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip(s * h * .5, 0, 1) * 255]).astype('u1'), 'RGBA')
def bags():
    W = Wall((86, 74, 60), 23); r = W.r; C = ((92, 52, 28), (36, 28, 26), (124, 78, 42), (70, 30, 28), (52, 56, 52), (150, 116, 76), (34, 38, 50)); n = 0
    for z in (.42, .96, 1.50, 2.04, 2.56):
        W.shelf(.04, 2.56, z, (96, 70, 44)); x = .08
        while x < 2.25: w = r.uniform(.25, .38); h = w * r.uniform(1.05, 1.35); n += 1; W.put(handbag(round(w * W.X), round(min(h, .46) * W.Z), r.choice(C), n), x, z); x += w + r.uniform(.03, .10)
    return W.im
def hats():
    """Hats on shelves, scarves knotted on a rail, folded shawls."""
    W = Wall((62, 48, 38), 24); r = W.r; C = ((44, 40, 40), (120, 96, 66), (86, 60, 42), (164, 144, 108), (58, 62, 68), (96, 40, 36))
    for z in (1.66, 2.02, 2.38, 2.74):
        W.shelf(.04, 2.56, z, (84, 58, 36)); x = .08
        while x < 2.2:
            w = r.uniform(.30, .36); a, b = round(w * W.X), round(.17 * W.Z); X_, Y_ = np.meshgrid(np.linspace(-1, 1, a), np.linspace(0, 1, b)); c = np.array(r.choice(C)); crown = np.minimum(.56 + .10 * Y_ - np.abs(X_), Y_ - .06 - .10 * np.exp(-(X_ / .2) ** 2)); brim = .13 - np.abs(Y_ - .84 + .10 * X_ ** 2) - .10 * X_ ** 4; band = (Y_ > .62) & (Y_ < .76) & (crown > 0); l = 1.0 - .55 * (X_ + .25) ** 2 - .15 * Y_; l = np.where(brim > 0, 1.05 - .3 * np.abs(X_), l); col = np.where(band[..., None], (26, 22, 22), c * l[..., None]); W.put(Image.fromarray(np.dstack([np.clip(col, 0, 255), np.clip(np.maximum(crown, brim) * b * .5, 0, 1) * 255]).astype('u1'), 'RGBA'), x, z); x += w + .05
    W.bar(.04, 1.50, 2.56, 1.52, (140, 116, 74)); x = .06
    while x < 2.4: w = r.uniform(.13, .20); h = r.uniform(.70, .98); W.wear('knot', x, 1.52 - h, w, h, r.choice(((150, 52, 50), (58, 70, 96), (176, 160, 130), (106, 112, 84), (60, 50, 52), (178, 130, 70))), 1.3); x += w * 1.05
    W.shelf(.04, 2.56, .28); [W.pile(.1 + .41 * i, .28, .34, r.randrange(2, 4), SOFT) for i in range(6)]; return W.im
def plate(n, seed):
    """Round painted plate, blue or ochre on white."""
    q = random.Random(seed); im = Image.new('RGBA', (n * 3, n * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = q.choice(((38, 62, 118), (150, 96, 36), (44, 92, 74), (130, 44, 38))); c = n * 1.5; e = lambda f, **a: d.ellipse((c * (1 - f), c * (1 - f), c * (1 + f), c * (1 + f)), **a); e(.98, fill=(176, 172, 160, 255)); e(.92, outline=(*k, 255), width=max(2, n // 9)); e(.62, outline=(150, 146, 134, 255), width=3); m = q.choice((8, 10, 12))
    for i in range(m): t = i * math.tau / m; [d.ellipse((c + f * c * math.cos(t) - g, c + f * c * math.sin(t) - g, c + f * c * math.cos(t) + g, c + f * c * math.sin(t) + g), fill=(*k, 255)) for f, g in ((.77, n * .13), (.34, n * .10))]
    e(.14, fill=(*k, 255)); return im.resize((n, n), Image.LANCZOS)
def tiles():
    """Painted plates, tiles, cork bags and small pottery on dark shelves."""
    W = Wall((46, 36, 28), 25); r = W.r; C = ((104, 70, 42), (120, 84, 52), (92, 62, 38)); n = 0
    for z, s in ((2.92, .24), (2.62, .24), (2.32, .24)): [W.put(plate(round(s * W.X), 10 * round(z * 10) + i), .06 + i * .32, z) for i in range(8)]
    for z in (.50, .92, 1.34, 1.76):
        W.shelf(.04, 2.56, z, (70, 48, 30)); x = .07
        while x < 2.36:
            n += 1; k = r.random(); w = r.uniform(.10, .2)
            if k < .4: q = card(48, 48).resize((round(.15 * W.X), round(.15 * W.Z))).convert('RGBA'); w = .15; q = Image.fromarray((np.asarray(q) * np.array((.6, .6, .6, 1))).astype('u1'), 'RGBA')
            elif k < .65: w = .24; q = handbag(round(w * W.X), round(.27 * W.Z), r.choice(C), n)
            else: a, b = round(w * W.X), round(r.uniform(.14, .28) * W.Z); X_, Y_ = np.meshgrid(np.linspace(-1, 1, a), np.linspace(0, 1, b)); s = smooth(Y_, (0, .5), (.12, .42), (.3, .5), (.62, .95), (1, .55)) - np.abs(X_); c = np.array(r.choice(((40, 60, 110), (150, 142, 124), (128, 58, 34), (140, 104, 42), (36, 80, 64)))); l = 1.05 - .6 * (X_ + .3) ** 2 + .35 * (np.abs(X_ + .35) < .07); q = Image.fromarray(np.dstack([np.clip(c * l[..., None] * (1 - .45 * (np.abs(Y_ - .5) < .05))[..., None], 0, 255), np.clip(s * a * .5, 0, 1) * 255]).astype('u1'), 'RGBA')
            W.put(q, x, z); x += w + r.uniform(.015, .05)
    return W.im
def souvenirs():
    """Dark wall full to the ceiling: shirts pinned to it, magnets, bags, rows of small boxes."""
    W = Wall((30, 25, 22), 26); r = W.r
    for i, (x, c) in enumerate(zip(np.arange(6) * .43 + .02, ((112, 22, 26), (120, 116, 108), (24, 32, 58), (40, 72, 50), (112, 22, 26), (30, 30, 33)))): W.wear('top', x, 2.18 + .1 * (i % 2), .46, .62, c); W.wear('top', x + .1, 1.62 + .06 * (i % 3), .44, .58, ((40, 44, 60), (112, 106, 96), (104, 26, 28))[i % 3])
    for z in (.42, .74, 1.06, 1.38):
        W.shelf(.03, 2.57, z, (58, 42, 28)); x = .05
        while x < 2.42: w = r.uniform(.07, .16); h = r.uniform(.10, .24); q = card(max(24, round(w * 200)), max(24, round(h * 200))).resize((round(w * W.X), round(h * W.Z)), Image.LANCZOS).convert('RGBA'); W.put(Image.fromarray((np.asarray(q) * np.array((.42, .42, .42, 1))).astype('u1'), 'RGBA'), x, z); x += w + r.uniform(.005, .02)
    return W.im
def ware():
    """Four by four cells of 256: eight shirt fronts (0.9 x 0.75 m), then magnets, key rings, tins, painted tiles; cork, straw, canvas, leather."""
    S = 256; out = Image.new('RGB', (4 * S, 4 * S)); F = lambda n, s: ImageFont.truetype(f'/System/Library/Fonts/Supplemental/{n}.ttf', s); K = 3
    for i, (c, ink, word) in enumerate((((128, 20, 26), (206, 186, 120), 'PORTUGAL'), ((176, 172, 162), (40, 52, 92), 'LISBOA'), ((24, 32, 62), (190, 184, 168), 'LISBOA'), ((30, 30, 32), (196, 150, 52), 'tram'), ((36, 78, 52), (188, 40, 38), 'PORTUGAL'), ((150, 146, 136), (150, 34, 34), 'heart'), ((120, 126, 134), (32, 34, 40), 'LISBOA'), ((168, 126, 44), (36, 42, 60), 'tram'))):
        im = Image.new('RGB', (S * K, S * K), c); d = ImageDraw.Draw(im); m = S * K / 2; y = S * K * .40
        if word == 'tram': d.rounded_rectangle((m - 90, y - 60, m + 90, y + 50), 14, fill=ink); d.rectangle((m - 74, y - 42, m + 74, y - 4), fill=c); [d.line((m + e, y - 42, m + e, y - 4), fill=ink, width=7) for e in (-37, 0, 37)]; [d.ellipse((m + e - 16, y + 38, m + e + 16, y + 70), fill=ink) for e in (-48, 48)]; d.line((m, y - 60, m + 40, y - 104), fill=ink, width=6)
        elif word == 'heart': q = [(m + 5.0 * 16 * math.sin(t) ** 3, y - 5.0 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))) for t in np.linspace(0, math.tau, 60)]; d.polygon(q, fill=ink); d.text((m, y + 120), 'LISBOA', font=F('Arial Bold', 44), fill=(40, 40, 44), anchor='mm')
        else: d.text((m, y), word, font=F('Arial Bold' if i % 3 else 'Georgia Bold', 62 if len(word) < 7 else 50), fill=ink, anchor='mm'); d.line((m - 110, y + 46, m + 110, y + 46), fill=ink, width=7); d.text((m, y + 78), 'EST. 1755' if i % 2 else '1143', font=F('Arial', 34), fill=ink, anchor='mm')
        d.arc((m - 96, -108, m + 96, 100), 0, 180, fill=tuple(int(v * .6) for v in c), width=9); im = im.resize((S, S), Image.LANCZOS); q = np.asarray(cloth(S, S, (255, 255, 255), lambda x, y: np.ones_like(x), 900 + i, .9).convert('RGB'), np.float32) / 165; out.paste(Image.fromarray(np.clip(np.asarray(im) * np.clip(q, .35, 1.4), 0, 255).astype('u1')), (i % 4 * S, i // 4 * S))
    def panel(i, col, f): im = Image.new('RGB', (S * 2, S * 2), col); f(im, ImageDraw.Draw(im)); out.paste(im.resize((S, S), Image.LANCZOS), (i % 4 * S, i // 4 * S))
    dim = lambda q, k=.75: q.point(lambda v: int(v * k))
    def magnets(im, d):
        for j in range(9):
            for i in range(9): w, h = r.randrange(34, 50), r.randrange(30, 48); x, y = i * 57 + r.randrange(0, 8), j * 57 + r.randrange(0, 8); d.rectangle((x + 4, y + 5, x + w + 4, y + h + 5), fill=(10, 9, 9)); im.paste(dim(card(w, h)), (x, y))
    def rings(im, d):
        for j in range(4):
            for i in range(13): x = 8 + i * 39; y = 8 + j * 127; c = r.choice(((150, 116, 50), (120, 122, 126), (140, 40, 36), (44, 66, 116), (52, 96, 70))); d.line((x + 12, y, x + 12, y + 46), fill=(130, 130, 132), width=3); d.ellipse((x + 3, y + 24, x + 21, y + 44), outline=(150, 150, 150), width=3); r.random() < .5 and d.ellipse((x - 2, y + 50, x + 28, y + 90), fill=c) or d.rounded_rectangle((x - 2, y + 48, x + 26, y + 98), 6, fill=c); d.rectangle((x + 4, y + 62, x + 20, y + 72), fill=tuple(min(255, v + 70) for v in c))
    def tins(im, d):
        for j in range(8):
            for i in range(5): x, y = i * 102 + 3, j * 64 + 3; c = r.choice(((150, 46, 38), (190, 150, 60), (40, 84, 116), (178, 168, 144), (60, 104, 82), (188, 110, 60))); d.rounded_rectangle((x, y, x + 95, y + 57), 10, fill=c, outline=(120, 118, 110), width=3); k = tuple(int(v * .4) for v in c); d.ellipse((x + 22, y + 18, x + 66, y + 38), fill=k); d.polygon([(x + 62, y + 28), (x + 78, y + 18), (x + 78, y + 38)], fill=k)
    def tile(im, d):
        for j in range(4):
            for i in range(4): x, y = i * 128, j * 128; a = r.choice(((34, 60, 118), (34, 60, 118), (150, 100, 40), (40, 92, 80))); d.rectangle((x + 2, y + 2, x + 125, y + 125), fill=(182, 178, 164)); [d.pieslice((x + e - 60, y + f - 60, x + e + 60, y + f + 60), 0, 360, outline=a, width=9) for e in (0, 128) for f in (0, 128)] if (i + j) % 2 else d.polygon([(x + 64, y + 14), (x + 114, y + 64), (x + 64, y + 114), (x + 14, y + 64)], outline=a, width=9); d.ellipse((x + 46, y + 46, x + 82, y + 82), fill=a)
        for k in range(5): d.rectangle((k * 128 - 3, 0, k * 128 + 2, 512), fill=(24, 22, 20)); d.rectangle((0, k * 128 - 3, 512, k * 128 + 2), fill=(24, 22, 20))
    panel(8, (34, 32, 31), magnets); panel(9, (40, 34, 30), rings); panel(10, (28, 24, 22), tins); panel(11, (24, 22, 20), tile); n = np.random.default_rng(77)
    for i, (c, s, k) in enumerate((((132, 90, 52), 2.4, .16), ((170, 142, 92), .8, .10), ((164, 154, 132), .7, .05), ((86, 48, 28), 1.3, .05))): a = blur(n.normal(0, 1, (S, S)), s, mode='wrap'); a = 1 + k * a / a.std(); y, x = np.mgrid[0:S, 0:S]; a = a * (1 + .14 * np.sin(x * math.tau / 8) * np.sin(y * math.tau / 8)) if i in (1, 2) else a; out.paste(Image.fromarray(np.clip(np.array(c) * a[..., None], 0, 255).astype('u1')), (i * S, 3 * S))
    out.save(TEX / 'eware_c.webp', quality=78, method=6)
def awnings():
    """Four awning cloths, one above the other, each 2.4 m along the street (repeats) and 2.0 m from the wall (top) to the hem: cream with sewn seams, cream and sand stripes, off-white with narrow green stripes, faded wine red and cream. Dust gathers at the wall, rain runs down."""
    H = 256; x = np.arange(N) / N * 2.4; y = np.arange(H)[:, None] / H * 2.; C = []
    for i, (a, b, step, share) in enumerate((((.72, .58, .37), (.72, .58, .37), .60, .5), ((.70, .57, .37), (.50, .35, .17), .40, .5), ((.71, .61, .43), (.13, .20, .10), .30, .2), ((.66, .52, .34), (.27, .06, .045), .60, .5))):
        s = np.clip(((x / step) % 1 < share) * 1., 0, 1); s = blur(s, 1.0, mode='wrap')[None, :, None]; c = np.array(a) * (1 - s) + np.array(b) * s; q = cloud(24)[:H]; f = cloud(5, 34)[:H]; seam = np.minimum((x % .60), .60 - x % .60)[None]; c = c * (1 + .035 * cloud(1.)[:H] + .05 * q + .05 * f)[..., None]; c = c * (1 - .42 * np.exp(-(seam / .007) ** 2) + .10 * np.exp(-((seam - .02) / .012) ** 2))[..., None]
        dust = np.clip(.55 * np.exp(-y / .16) + .16 * np.clip(f, 0, 2) * np.clip(y - .2, 0, 1) + .22 * np.exp(-((y - 1.70) / .05) ** 2) + .16 * np.clip((y - 1.86) / .14, 0, 1), 0, .7)[..., None]; C.append(c * (1 - dust) + dust * np.array((.16, .125, .08)))
    save(np.concatenate(C), 'eawn_c', 80)
def goods():
    """Eight back walls of 2.6 x 3.4 m, four beside each other: 0 bakery, 1 souvenirs, 2 clothes on rails, 3 shoes, 4 knitwear and dresses, 5 bags, 6 hats and scarves, 7 tiles, plates and cork."""
    S = 512; out = Image.new('RGB', (4 * S, 2 * S)); mx, mz = S / 2.6, S / 3.4; J = lambda c, k: tuple(int(min(255, max(0, v * r.uniform(1 - k, 1 + k)))) for v in c)
    def cell(i, col): im = Image.new('RGB', (S, S), col); return im, ImageDraw.Draw(im), lambda x0, z0, x1, z1: (x0 * mx, S - z1 * mz, x1 * mx, S - z0 * mz)
    im, d, b = cell(0, (84, 60, 40))
    for i in range(9): x = .04 + i * .285; d.rectangle(b(x, 2.35, x + .26, 2.62), fill=(226, 214, 190)); d.ellipse(b(x + .03, 2.38, x + .23, 2.59), fill=J((205, 122, 48), .12)); d.ellipse(b(x + .06, 2.41, x + .20, 2.56), fill=J((232, 160, 72), .1))
    d.rectangle(b(0, 0, 2.6, .95), fill=(44, 30, 20)); d.rectangle(b(0, .93, 2.6, 1.0), fill=(196, 184, 160))
    for z in (1.02, 1.32, 1.62, 1.92):
        d.rectangle(b(0, z - .03, 2.6, z), fill=(92, 60, 36)); d.rectangle(b(0, z, 2.6, z + .26), fill=(88, 62, 38)); x = .03
        while x < 2.5: w = r.uniform(.07, .24); h = r.uniform(.06, .17); c = J(r.choice(((196, 128, 58), (168, 92, 38), (222, 170, 96), (134, 72, 32), (204, 156, 96))), .1); d.ellipse(b(x, z - h * .5, x + w, z + h), fill=c); d.ellipse(b(x + w * .2, z + h * .3, x + w * .7, z + h * .85), fill=J(tuple(min(255, int(v * 1.22)) for v in c), .05)); d.rectangle(b(x, z - .03, x + w, z), fill=(92, 60, 36)); x += w * r.uniform(.85, 1.15)
    out.paste(im, (0, 0)); im, d, b = cell(3, (62, 58, 54)); d.rectangle(b(0, 0, 2.6, .5), fill=(40, 37, 35)); d.rectangle(b(0, 2.75, 2.6, 3.4), fill=(44, 41, 39)); d.rectangle(b(.95, 0, 1.55, 2.3), fill=(24, 22, 22)); d.polygon([(X_ * mx, S - Z_ * mz) for X_, Z_ in ((.95, .5), (1.55, 1.5), (1.55, 1.6), (.95, .6))], fill=(96, 92, 86))
    for x0, x1 in ((.06, .88), (1.62, 2.54)):
        d.rectangle(b(x0, .5, x1, 2.6), fill=(88, 82, 74))
        for z in (.55, .85, 1.15, 1.45, 1.75, 2.05, 2.35):
            d.rectangle(b(x0, z - .025, x1, z), fill=(150, 145, 136)); d.rectangle(b(x0, z + .20, x1, z + .27), fill=(58, 54, 49)); x = x0 + r.uniform(.02, .08)
            while x < x1 - .2:
                c = J(r.choice(((30, 23, 20), (74, 45, 28), (20, 20, 23), (104, 74, 48), (84, 24, 26), (130, 122, 110), (22, 20, 19))), .15)
                for q in (0, .075): d.polygon([(X_ * mx, S - Z_ * mz) for X_, Z_ in ((x + q, z), (x + q + .066, z), (x + q + .066, z + .07), (x + q + .045, z + .085), (x + q + .025, z + .04), (x + q, z + .028))], fill=c)
                x += .17 + r.uniform(0, .07)
    out.paste(im, (3 * S, 0)); [out.paste(f().resize((S, S), Image.LANCZOS), (k % 4 * S, k // 4 * S)) for k, f in {1: souvenirs, 2: clothes, 4: knits, 5: bags, 6: hats, 7: tiles}.items()]; out.save(TEX / 'egoods_c.webp', quality=76, method=6)
if __name__ == '__main__':
    plaster(); lace(); goods(); roof(); frames(); dirt(); rooms(); poster(); cards(); ware(); awnings(); print({p.name: p.stat().st_size for p in sorted(TEX.glob('e*_c.webp'))})
    a = np.array(Image.open(TEX / 'elace_c.webp'))[..., 3] > 127; assert .15 < a.mean() < .6 and (a[:, 0] == a[:, -1]).mean() > .9, a.mean()          # neither shut nor empty, and it repeats
    if sys.argv[1:]: Image.open(TEX / 'egoods_c.webp').save(sys.argv[1] + '.goods.png'); s = Image.new('RGB', (1500, 1040), (190, 200, 215)); [(q := Image.open(TEX / f'e{n}_c.webp').convert('RGBA').resize((370, 510)), s.paste(q, (i * 375, 525), q)) for i, n in enumerate(('frame', 'dirt', 'rooms', 'poster'))]; s.paste(Image.open(TEX / 'eroof_c.webp').resize((400, 400)), (520, 110)); s.paste(Image.open(TEX / 'eplaster_c.webp').resize((512, 512)), (0, 0)); q = Image.open(TEX / 'elace_c.webp'); s.paste(q, (520, 0), q); s.paste(Image.open(TEX / 'egoods_c.webp').resize((512, 512)), (930, 0)); s.save(sys.argv[1])
