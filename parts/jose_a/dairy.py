# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The tile picture beside the former dairy (138): our own drawing in cobalt on white, a milkmaid with a cow, invented words -> data/dairy.webp
uv run -q --with numpy --with scipy --with pillow python parts/jose_a/dairy.py"""
import math, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
S, W, H = 2, 672, 1536; R = np.random.default_rng(4); FONT = '/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf'
def smooth(P, closed=True, n=10):      # a soft line through the points
    P = np.array(P, float); m = len(P); out = []
    for i in range(m if closed else m - 1):
        a, b, c, d = [P[j % m] if closed else P[min(max(j, 0), m - 1)] for j in (i - 1, i, i + 1, i + 2)]
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(p * S) for p in out + ([] if closed else [P[-1]])]
def mask(P, soft=True): m = Image.new('L', (W * S, H * S)); ImageDraw.Draw(m).polygon(smooth(P) if soft else [(x * S, y * S) for x, y in P], fill=255); return np.asarray(m) > 127
def stroke(P, w): m = Image.new('L', (W * S, H * S)); q = smooth(P, False); d = ImageDraw.Draw(m); d.line(q, fill=255, width=int(w * S), joint='curve'); [d.ellipse((x - w * S / 2, y - w * S / 2, x + w * S / 2, y + w * S / 2), fill=255) for x, y in (q[0], q[-1])]; return np.asarray(m) > 127
T = np.full((H * S, W * S), .08)      # darkness of the blue, 0 white to 1 navy
yy, xx = np.mgrid[0:H * S, 0:W * S] / S
grain = nd.gaussian_filter(R.normal(size=T.shape), (1.2 * S, 5 * S)); grain /= grain.std(); up = nd.gaussian_filter(R.normal(size=T.shape), (6 * S, 1.1 * S)); up /= up.std(); wash = nd.gaussian_filter(R.normal(size=T.shape), 16 * S); wash /= wash.std()
def put(m, dark, round_=26, light=.42, folds=0., line=.85, brush=up):      # a rounded body lit from the upper left, with brush lines and a darker outline
    d = nd.distance_transform_edt(m) / S; h = np.sqrt(np.clip(1 - (1 - np.clip(d / round_, 0, 1)) ** 2, 0, 1)) * round_; h = nd.gaussian_filter(h, 2 * S); gy, gx = np.gradient(h, 1 / S); n = (gx * -.62 + gy * -.62 + .5) / np.sqrt(1 + gx ** 2 + gy ** 2)
    v = dark + light * (.42 + n * -.8) * 1.0 + .045 * brush + folds * brush + .03 * wash; v = np.where(d < 1.7, line, v); T[m] = np.clip(v, .03, 1)[m]
panel = mask([(70, 1130), (70, 520), (110, 455), (200, 420), (336, 400), (472, 420), (562, 455), (602, 520), (602, 1130), (470, 1172), (336, 1185), (200, 1172)])
# ---------- land and sky
sky = .10 + .10 * np.clip((760 - yy) / 350, 0, 1) + .05 * grain * (yy < 800) + .05 * wash; T[panel] = np.clip(sky, .03, .5)[panel]
put(mask([(40, 800), (120, 720), (210, 690), (300, 745), (380, 780), (380, 960), (40, 960)]) & panel, .24, 60, .10, line=.32, brush=grain); put(mask([(330, 800), (430, 730), (520, 700), (640, 745), (640, 960), (330, 960)]) & panel, .30, 60, .10, line=.36, brush=grain)
for x, y, r in ((128, 640, 46), (96, 690, 40), (160, 690, 42), (120, 600, 32)): put(mask([(x + r * (1 + .13 * math.sin(5 * a + x)) * math.cos(a), y + r * (1 + .12 * math.cos(4 * a + y)) * math.sin(a)) for a in np.linspace(0, 6.28, 14, endpoint=False)]) & panel, .40, 22, .34, .07, .6)
put(stroke([(126, 720), (122, 800), (130, 870)], 13) & panel, .62, 6)
put(mask([(486, 700), (486, 640), (508, 604), (530, 640), (530, 700)], False) & panel, .20, 16, .2, line=.55); put(mask([(528, 706), (528, 668), (580, 668), (580, 706)], False) & panel, .28, 16, .16, line=.55)      # a chapel far off
land = panel & (yy > 868 + 10 * np.sin(xx / 60)); T[land] = np.clip(.26 + .10 * grain + .06 * wash + .16 * (yy - 868) / 300, .06, .9)[land]
# ---------- the cow, side view, before her stands the milkmaid
legs = [[(176, 960), (172, 1040), (180, 1120)], [(236, 975), (240, 1050), (236, 1128)], [(478, 965), (494, 1040), (486, 1118)], [(530, 955), (548, 1030), (540, 1106)]]
for i, l in enumerate(legs): put(stroke(l, 31 if i % 2 else 28) & panel, .50 if i in (0, 3) else .40, 14, .36); put(stroke([l[-1], (l[-1][0] - 4, l[-1][1] + 9)], 33) & panel, .82, 9, .1)
put(stroke([(566, 850), (590, 920), (584, 1010)], 9) & panel, .6, 5); put(stroke([(584, 1010), (586, 1040)], 20) & panel, .75, 8, brush=up, folds=.08)
put(mask([(150, 880), (170, 815), (260, 790), (380, 800), (490, 786), (560, 812), (582, 880), (566, 955), (500, 985), (400, 1000), (280, 996), (190, 975), (156, 935)]) & panel, .36, 78, .52, .02)
for P in ([(260, 812), (330, 822), (322, 880), (268, 892), (236, 850)], [(480, 806), (545, 822), (560, 880), (505, 910), (468, 862)], [(196, 900), (250, 930), (236, 972), (192, 955)], [(388, 905), (446, 925), (430, 980), (380, 965)]): m = mask(P) & panel; T[m] = np.clip(T[m] * .45 + .02, .04, 1)      # white patches
put(mask([(430, 985), (490, 978), (500, 1018), (466, 1034), (432, 1020)]) & panel, .22, 22, .3)
put(mask([(60, 838), (96, 796), (150, 784), (204, 812), (206, 872), (168, 906), (134, 930), (112, 975), (78, 976), (68, 930)]) & panel, .34, 40, .48); m = mask([(100, 806), (128, 800), (126, 880), (106, 940), (92, 900)]) & panel; T[m] = T[m] * .4 + .03
put(mask([(66, 948), (108, 944), (116, 976), (92, 992), (68, 984)]) & panel, .56, 14, .3); put(mask([(150, 800), (206, 776), (218, 798), (170, 830)]) & panel, .55, 12, .3); put(stroke([(104, 796), (84, 760), (100, 728)], 12) & panel, .22, 6, .5); put(stroke([(150, 786), (168, 748), (150, 716)], 12) & panel, .22, 6, .5)
for x, y, r in ((116, 858, 7), (84, 962, 4), (100, 963, 4)): T[(xx - x) ** 2 + (yy - y) ** 2 < r * r] = .95
put(stroke([(170, 905), (215, 925), (300, 900), (352, 858)], 5) & panel, .75, 3)      # halter rope to her hand
# ---------- the milkmaid
for x in (366, 432): put(mask([(x - 16, 1126), (x + 16, 1126), (x + 24, 1152), (x + 4, 1160), (x - 24, 1154)]) & panel, .8, 9, .2)
put(mask([(350, 792), (446, 792), (476, 890), (506, 1010), (524, 1118), (470, 1138), (400, 1142), (326, 1134), (282, 1112), (306, 1000), (330, 890)]) & panel, .56, 60, .40, .11)
for x0, x1 in ((340, 296), (372, 348), (424, 452), (446, 502)): m = stroke([(x0 + 22, 830), ((x0 + x1) / 2 + 14, 960), (x1, 1120)], 5) & panel; T[m] = np.minimum(1, T[m] + .22)
for y in (1076, 1094): m = stroke([(292 - (y - 1076) * .3, y), (400, y + 24), (518, y)], 4) & panel; T[m] = .12
put(mask([(362, 800), (436, 800), (456, 900), (468, 1010), (460, 1066), (402, 1076), (344, 1064), (338, 1000), (348, 900)]) & panel, .10, 46, .34, .05, .6)      # apron with a hem
for i in range(9): x = 350 + i * 13.5; T[(xx - x) ** 2 + (yy - 1050 - 6 * math.sin(i / 8 * 3.14)) ** 2 < 16] = .6
put(mask([(352, 640), (396, 628), (444, 640), (462, 700), (448, 800), (350, 800), (336, 700)]) & panel, .60, 38, .40, .03)
put(mask([(372, 630), (424, 630), (436, 680), (400, 716), (362, 682)]) & panel, .10, 24, .25, line=.5); put(stroke([(364, 640), (398, 716), (434, 640)], 9) & panel, .35, 5, .3)      # scarf crossed over the chest
put(mask([(350, 640), (318, 660), (296, 716), (306, 768), (340, 772), (362, 720)]) & panel, .14, 28, .42, .04); put(stroke([(318, 764), (330, 810), (356, 850)], 21) & panel, .12, 10, .4); put(mask([(344, 838), (366, 838), (374, 862), (352, 872), (340, 858)]) & panel, .12, 10, .3)
put(mask([(446, 640), (482, 652), (508, 690), (500, 742), (468, 748), (444, 710)]) & panel, .14, 28, .42, .04); put(stroke([(494, 735), (510, 690), (494, 640)], 20) & panel, .12, 10, .4)
put(stroke([(400, 606), (400, 640)], 30) & panel, .20, 14, .4, line=.3)
put(mask([(354, 560), (366, 506), (400, 490), (438, 506), (450, 562), (456, 636), (430, 652), (402, 640), (372, 652), (346, 634)]) & panel, .66, 30, .36, .06)      # head cloth, falls on the shoulders
put(mask([(372, 548), (384, 528), (402, 524), (420, 530), (430, 552), (428, 586), (414, 610), (400, 616), (386, 608), (374, 584)]) & panel, .06, 24, .30, 0, .4)
for P, w, v in (([(380, 560), (386, 556), (393, 559)], 2.6, .8), ([(408, 559), (415, 556), (422, 560)], 2.6, .8), ([(379, 550), (387, 547), (394, 550)], 2, .55), ([(407, 550), (415, 547), (423, 550)], 2, .55), ([(400, 562), (397, 578), (403, 580)], 2, .45), ([(392, 592), (400, 594), (409, 591)], 3, .7)): T[stroke(P, w) & panel] = v
for x in (387, 415): T[(xx - x) ** 2 + (yy - 561) ** 2 < 9] = .95
put(mask([(338, 516), (380, 494), (392, 468), (420, 466), (430, 494), (470, 512), (440, 526), (400, 530), (364, 526)]) & panel, .30, 16, .5, .04)      # straw hat
pole = stroke([(246, 700), (380, 652), (560, 588)], 12) & panel; put(pole, .5, 6, .4); put(stroke([(494, 646), (484, 622)], 19) & panel, .12, 9, .4)
for x, y in ((262, 694), (546, 594)):      # two cans on the yoke
    if x < 300: m = stroke([(x, y), (x - 4, y + 34)], 4) & panel; T[m] = .8; put(mask([(x - 28, y + 40), (x + 20, y + 40), (x + 26, y + 96), (x - 34, y + 96)], False) & panel, .26, 24, .5); put(stroke([(x - 28, y + 40), (x + 20, y + 40)], 8) & panel, .6, 4)
    else: m = stroke([(x, y), (x + 2, y + 44)], 4) & panel; T[m] = .8; put(mask([(x - 22, y + 48), (x + 26, y + 48), (x + 32, y + 104), (x - 28, y + 104)], False) & panel, .26, 24, .5); put(stroke([(x - 22, y + 48), (x + 26, y + 48)], 8) & panel, .6, 4)
for _ in range(1500):      # grass
    x, y = R.uniform(70, 602), 1000 + 180 * R.random() ** .7; l = R.uniform(8, 26) * (y - 900) / 220; d = R.uniform(-5, 5)
    if 1110 < y or not 290 < x < 520: a = [(x * S, y * S), ((x + d) * S, (y - l) * S)]; b = [int(min(a[0][0], a[1][0])) - 2, int(a[1][1]), int(max(a[0][0], a[1][0])) + 3, int(a[0][1]) + 1]; n = 24; px = np.linspace(a[0][0], a[1][0], n).astype(int); py = np.linspace(a[0][1], a[1][1], n).astype(int); ok = (px > 0) & (px < W * S - 1) & (py < H * S); v = R.uniform(.35, .85); T[py[ok], px[ok]] = v; T[py[ok], px[ok] + 1] = v
T[~panel] = 0; T = np.clip(nd.gaussian_filter(T, .5 * S), 0, 1)
ramp = np.array([[240, 241, 238], [176, 196, 226], [92, 126, 190], [40, 70, 146], [20, 36, 92]], float); c = np.stack([np.interp(T, [0, .22, .5, .76, 1], ramp[:, k]) for k in range(3)], -1)
# ---------- white tiles, frame, scrolls, words
glaze = np.zeros((H * S, W * S)); q = 96 * S
for j in range(0, H * S, q):
    for i in range(0, W * S, q): glaze[j:j + q, i:i + q] = R.uniform(-5, 5)
c[~panel] = np.array([238, 235, 222.]); c += glaze[..., None] + (2.2 * wash)[..., None]; im = Image.fromarray(np.clip(c, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
def line(P, w, col, closed=False): q = smooth(P, closed); d.line(q + (q[:2] if closed else []), fill=col, width=int(w * S), joint='curve')
OCHRE, BROWN, GOLD, GREEN, NAVY = (206, 152, 52), (128, 86, 30), (232, 192, 96), (70, 100, 62), (30, 52, 116)
for o, w, col in ((18, 13, BROWN), (18, 9, OCHRE), (15, 3, GOLD), (34, 3, BROWN)): d.rounded_rectangle((o * S, o * S, (W - o) * S, (H - o) * S), 14 * S, outline=col, width=int(w * S))
edge = [(70, 1130), (70, 520), (110, 455), (200, 420), (336, 400), (472, 420), (562, 455), (602, 520), (602, 1130), (470, 1172), (336, 1185), (200, 1172)]
for w, col in ((17, BROWN), (12, OCHRE), (4, GOLD)): line(edge, w, col, True)
def scroll(x, y, s, r=44, turns=1.6, w=11):      # a leaf scroll
    P = [(x + s * (r * (1 - t) + 6) * math.cos(t * turns * 6.28), y + (r * (1 - t) + 6) * math.sin(t * turns * 6.28)) for t in np.linspace(0, .9, 22)]
    for k, col in ((w + 4, BROWN), (w, OCHRE), (w * .35, GOLD)): line(P, k, col)
for s, x in ((1, 150), (-1, 522)): scroll(x, 418, -s); scroll(x + s * 86, 396, s, 32); scroll(x - s * 60, 480, s, 24, w=8); scroll(x, 1186, s, 32); line([(x - s * 40, 1200), (x + s * 40, 1222), (x + s * 130, 1206)], 9, OCHRE)
for w, col in ((15, BROWN), (10, OCHRE)): line([(286, 398), (310, 362), (336, 352), (362, 362), (386, 398)], w, col)
def words(t, size, x, y, bend, col, wide=1.0):      # letters along an arch
    f = ImageFont.truetype(FONT, size * S); adv = [f.getlength(ch) * wide for ch in t]; at = -sum(adv) / 2
    for ch, a in zip(t, adv):
        u = (at + a / 2) / S; at += a; g = Image.new('L', (size * 2 * S, size * 2 * S)); ImageDraw.Draw(g).text((size * S, size * S), ch, font=f, fill=255, anchor='mm', stroke_width=2 * S); g = g.rotate(-math.degrees(math.atan(2 * bend * u)), resample=Image.BICUBIC); im.paste(col, (int((x + u - size) * S), int((y + bend * u * u - size) * S)), g)
words('LEITE', 100, 336, 128, .0008, NAVY, 1.1); words('E', 62, 336, 206, 0, OCHRE); words('MANTEIGA', 104, 336, 284, .00055, NAVY, 1.08); words('FRESCOS', 84, 336, 1300, -.0004, (34, 36, 40), 1.1); words('DO DIA', 84, 336, 1392, -.0004, (34, 36, 40), 1.1)
for i in range(64):      # leaves and small flowers round the lower words
    s = 1 if i % 2 else -1; t = (i // 2) / 31; x = 336 + s * (40 + 236 * min(1, t * 1.5)); y = 1470 - 200 * max(0, t - .55) / .45 + 9 * math.sin(i * 1.7); a = R.uniform(0, 3.14); l, b = R.uniform(13, 21), 7
    d.polygon([((x + l * math.cos(k) * math.cos(a) - b * math.sin(k) * math.sin(a)) * S, (y + l * math.cos(k) * math.sin(a) + b * math.sin(k) * math.cos(a)) * S) for k in np.linspace(0, 6.28, 14)], fill=GREEN if i % 3 else (108, 128, 74), outline=(44, 66, 42))
    if i % 7 == 3: d.ellipse(((x - 9) * S, (y - 9) * S, (x + 9) * S, (y + 9) * S), fill=OCHRE, outline=BROWN, width=S)
for i in range(96, W, 96): d.line((i * S, 0, i * S, H * S), fill=(150, 146, 134), width=S)
for j in range(96, H, 96): d.line((0, j * S, W * S, j * S), fill=(150, 146, 134), width=S)
im.resize((W, H), Image.LANCZOS).save(pathlib.Path(__file__).parent / 'data/dairy.webp', quality=88); print('data/dairy.webp')
