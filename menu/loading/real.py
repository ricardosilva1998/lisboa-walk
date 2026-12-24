# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run --with numpy --with scipy --with pillow python menu/loading/real.py      the realistic look of the loading screen (real.json): pictures of our own models, given one low evening sun. Writes real-*.webp. The second page is made in Blender by parts/loading/poster.py: real.py film [shot ...] turns those renders into real-<shot>-2.webp."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur
HERE = Path(__file__).parent; ROOT = HERE.parents[1]
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
soft = lambda im, s: np.stack([blur(im[..., i], s) for i in range(im.shape[-1])], -1)
hexa = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]) ** 2.2
NIGHT, VIOLET, ROSE, ORANGE, GOLD = map(hexa, ('#0f2350', '#3f4478', '#c4685f', '#f58a3c', '#ffd27a'))

def grade(name, src, crop, width, sun, horizon=1., sky=(.02, .10), top=0., water=None, light=1.15, polygon=(), paint=None):
    """crop in pixels of src; sun and horizon in shares of the crop; sky: how much bluer than red a sky pixel is, from and to; top: how far the evening sky has already begun at the upper edge"""
    im = Image.open(ROOT / 'parts' / src).convert('RGB'); a = np.asarray(im, float) / 255
    hold = None
    if polygon:      # in front of it sharp, behind it out of focus
        m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
        for p in polygon: d.line(p[1], fill=255, width=p[0]) if isinstance(p[0], int) else d.polygon(p, fill=255)
        a = paint(a, np.asarray(blur(np.asarray(m, float) / 255, 4) < .02)); hold = blur(np.asarray(m, float) / 255, 1.1)
        out = 1 - blur(np.asarray(m, float) / 255, 2) ** .5; far = soft(a * out[..., None], 13) / np.maximum(blur(out, 13), .02)[..., None]; a = far * (1 - hold[..., None]) + a * hold[..., None]
    x0, y0, x1, y1 = crop; box = lambda q: q[y0:y1, x0:x1]; a = box(a); hold = None if hold is None else box(hold)
    h, w = a.shape[:2]; H = round(h * width / w)
    size = lambda q: np.stack([np.asarray(Image.fromarray(q[..., i].astype('f4')).resize((width, H), Image.LANCZOS)) for i in range(q.shape[-1])], -1)
    a = np.clip(size(a), 0, 1); hold = None if hold is None else size(hold[..., None])[..., 0]; Y, X = np.mgrid[0:H, 0:width]; y, x = Y / H, X / width; r = np.hypot((x - sun[0]) * width / H, y - sun[1])
    k = step(*sky, a[..., 2] - a[..., 0]) * step(horizon + .01, horizon - .01, y)
    if hold is not None: k *= 1 - np.clip(hold, 0, 1)
    lin = a ** 2.2; grey = lin @ [.21, .72, .07]
    # the evening sky, with the clouds of the picture
    t = np.clip(top + (1 - top) * y / max(horizon, .01), 0, 1)[..., None]; S = NIGHT * 1.0
    for at, c in ((.35, VIOLET), (.65, ROSE), (.88, ORANGE), (1., GOLD)): S = S * (1 - step(at - .33, at, t)) + c * step(at - .33, at, t)
    cloud = np.clip(grey / np.maximum(blur(grey * k, 40) / np.maximum(blur(k, 40), .02), .02) - 1, 0, 1.5)[..., None]; glow = np.exp(-r * 3.2)[..., None]
    S = S * 1.15 + cloud * .5 * (ROSE + GOLD) / 2 + glow * 1.1 * ORANGE + np.exp(-r * 14)[..., None] * 1.6 * GOLD
    # the subject: warm where it is light, cool and deeper where it is dark, warmer still towards the sun
    lo, hi = np.percentile(grey[k < .5], [3, 96]); v = np.clip((grey - lo) / (hi - lo), 0, 1.3)[..., None]
    F = lin * light / hi * .62; F = F * (np.array([.62, .74, 1.12]) * .62 * (1 - step(.12, .62, v)) + np.array([1.38, 1.0, .64]) * 1.12 * step(.12, .62, v)); F *= .72 + .65 * np.exp(-r * 1.1)[..., None]
    if water:      # the sun's path on the river
        q = step(water, water + .02, y)[..., None]; path = np.exp(-((x - sun[0]) / (.10 + .25 * (y - water))) ** 2)[..., None] * q; near = (1 - step(water, 1.05, y))[..., None]
        wave = np.clip(grey / np.maximum(blur(grey, 14), .01), .4, 2.2)[..., None] ** 3; F = F * (1 - .75 * q) + q * wave * (VIOLET * .45 + ROSE * .55 * near + path * GOLD * .9)
    K = k[..., None]; out = F * (1 - K) + S * K; out += soft(S * K, H / 45) * .16 * (1 - K) + glow * .10 * ORANGE
    out += soft(np.clip(out - .75, 0, 3), H / 40) * .5      # bright parts bleed a little, as on film
    out = np.clip(out / (1 + .22 * out), 0, None) * 1.12; out *= (1 - .42 * np.clip(np.hypot((x - .5) * 1.25, (y - .5) * 1.25) - .35, 0, 1))[..., None]
    g = np.clip(out, 0, 1) ** (1 / 2.2); g = np.clip(g + .10 * (g - .5) * 4 * g * (1 - g) * 2, 0, 1); g = np.clip(g + (g - soft(g, 1.3)) * .55, 0, 1)
    p = HERE / f'real-{name}.webp'; Image.fromarray((g * 255 + .5).astype('u1')).save(p, quality=86, method=6); print(name, width, H, p.stat().st_size // 1000, 'kB')

def tram(a, behind):      # no company sign: the half ring at the left edge of the front; the lamps burn
    a = a.copy(); a[768:816, 799:818] = a[826:874, 799:818]; Y, X = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for x, y, s in ((921, 911, 22), (812, 967, 10), (1057, 997, 13)):
        d = np.hypot(X - x, Y - y); a = a + (np.exp(-(d / s) ** 4) * .9 + np.exp(-d / (s * 2.2)) * .3)[..., None] * [1, .86, .55]
    warm = (a[..., 0] < .1) & (Y < 960) & behind & ((X // 37 + Y // 260) % 3 > 0); a[warm] = [.62, .38, .17]      # the windows of the house behind are lit
    return np.clip(a, 0, 1)
BODY = [(760, 1050), (778, 1000), (799, 940), (800, 760), (812, 560), (816, 500), (806, 470), (822, 432), (868, 396), (868, 308), (1210, 282), (1240, 318), (1262, 344), (1330, 330), (1366, 344), (1370, 372), (1420, 392), (1470, 440), (1530, 470), (1600, 470), (1622, 500), (1680, 500), (1684, 552), (1718, 580), (1720, 640), (1704, 640), (1694, 946), (1660, 992), (1560, 1000), (1470, 1070), (1420, 1072), (1370, 1100), (1330, 1090), (1200, 1100), (1140, 1114), (1056, 1096), (1056, 1172), (774, 1124), (800, 1062)]
def film(shot, width, warm=1.):      # a picture from parts/loading/poster.py: light and sky are already right, only a little bloom, contrast and darker corners. -> real-<shot>-2.webp
    im = Image.open(ROOT / f'parts/loading/out/{shot}.png').convert('RGB'); H = round(im.height * width / im.width); a = (np.asarray(im.resize((width, H), Image.LANCZOS), float) / 255) ** 2.2
    a = a + soft(np.clip(a - .55, 0, 1), width / 60) * .7 + soft(a, width / 25) * .05; a = a * [1 + .04 * warm, 1, 1 - .05 * warm]; Y, X = np.mgrid[0:H, 0:width]; a *= (1 - .38 * np.clip(np.hypot((X / width - .5) * 1.25, (Y / H - .5) * 1.25) - .38, 0, 1))[..., None]
    g = np.clip(a, 0, 1) ** (1 / 2.2); g = np.clip(g + .55 * (g - .5) * g * (1 - g), 0, 1); m = g @ [.21, .72, .07]; g = np.clip(m[..., None] + (g - m[..., None]) * 1.12, 0, 1); g = np.clip(g + (g - soft(g, 1.2)) * .35, 0, 1)
    p = HERE / f'real-{shot}-2.webp'; Image.fromarray((g * 255 + .5).astype('u1')).save(p, quality=86, method=6); print(shot, width, H, p.stat().st_size // 1000, 'kB')
if __name__ == '__main__':
    import sys
    if sys.argv[1:2] == ['film']: [film(n, {'pigeon': 860, 'bridge': 1150, 'tram': 1100, 'fountain': 1150, 'tart': 1150}[n]) for n in sys.argv[2:] or ('pigeon', 'bridge', 'tram', 'fountain', 'tart')]; sys.exit()
    grade('lift', 'lift/shots/44-whole-110.png', (0, 40, 1000, 1760), 1000, (.97, .70), sky=(.10, .20), top=.2, light=1.25)
    grade('cristo', 'cristo_rei/shots/17-figure.jpg', (190, 30, 1090, 660), 1150, (.18, .50), horizon=.62, sky=(.0, .05), top=.05)
    grade('tram', 'vehicles/shots/160-tram28-front.jpg', (660, 215, 1625, 1200), 1150, (.98, .10), sky=(.12, .3), top=.4, light=1.12, polygon=[BODY, [(724, 530), (770, 540), (772, 628), (724, 628)], (7, [(722, 560), (722, 640), (812, 650)]), (7, [(722, 545), (745, 528), (815, 544)]), (9, [(1450, 392), (1590, 190)]), (4, [(1590, 190), (1622, 500)]), (12, [(1240, 306), (1440, 352), (1510, 350), (1535, 405)])], paint=tram)
    grade('bridge', 'bridge/shots/17-far-version-from-the-river.jpg', (380, 0, 1680, 1080), 1150, (.66, .60), horizon=.655, sky=(.0, .05), top=.1, water=.665)
    grade('arch', 'arch/shots/38-near-from-below.jpg', (0, 60, 1280, 853), 1280, (.93, .18), sky=(.15, .3), top=.25)
