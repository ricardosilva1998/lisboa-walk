# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What stands in the shops of the east row, as one painted sheet (tex/goods_c.webp): stocked back walls and prints with their lamp light painted in; and the glass in front of them.
The material 'goods' shows the sheet twice: as colour, darkened by the vertex tint, and as its own glow. So rooms look right without baked light, in Blender and in the browser."""
import hashlib, inspect, math, sys, numpy as np
import tex, mats
from tex import fbm, hexc, save, smooth
from east_houses import G, ROOT
from tex import inside as within
# the open shops whose goods and rooms are rendered pictures (east_stock.py): kind of each opening (W window, D glazed door, O open doorway, - not ours)
STOCKED = {'N01': 'WDW', 'N04': 'DWD', 'N07': 'WOW', 'N10': 'WOW', 'N16': 'WOD', 'NN1': '--W'}; KEYS = [f'{n}{i}' for n, ks in STOCKED.items() for i, k in enumerate(ks) if k != '-']
CW, CH, DCAM, ZB, CEIL = 512, 896, 4.0, .10, 3.10      # pixels of one picture; the camera stands DCAM before the wall face; foot of the picture
LAYERS = {'W': (.62, 1.45), 'D': (.85, 1.6), 'O': (1.05, 1.95)}; DEPTH = {'N162': 2.0, 'NN12': .9}      # depth behind the wall face where the two see-through layers stand; rooms that are not 2.6 m deep
def frame(w): return w + .24, (w + .24) * CH / CW      # width and height the picture of an opening w wide covers on the wall face
_fonts = {}
def letters(c, s, x, y, size, col, ppm, font='Arial Bold.ttf', wide=None):
    """Print a word into picture c, centred on x, foot at y (metres); ppm = pixels a metre (across, up). Copied from parts/west/west_tex.py, so their changes cannot stop our build."""
    import bpy
    f = _fonts.setdefault(font, None) or _fonts.__setitem__(font, bpy.data.fonts.load('/System/Library/Fonts/Supplemental/' + font)) or _fonts[font]; t = bpy.data.curves.new('t', 'FONT'); t.body, t.font, t.size, t.resolution_u, t.align_x = s, f, size, 3, 'CENTER'; ob = bpy.data.objects.new('t', t); bpy.context.scene.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); V = np.array([v.co[:2] for v in me.vertices]); F = [list(p.vertices) for p in me.polygons]; bpy.data.objects.remove(ob); bpy.data.curves.remove(t); k = min(1, wide / np.ptp(V[:, 0])) if wide else 1; V = (V * (k, 1) + (x, y)) * ppm
    for p in F: stamp(c, V[p], col)
def stamp(c, poly, col, a=1.):
    """One polygon in pixels, edges smoothed on a 3 x 3 grid."""
    p = np.asarray(poly, float); h, w = c.shape[:2]; i0, j0 = np.maximum(np.floor(p.min(0)).astype(int), 0); i1, j1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, (w, h))
    if i1 <= i0 or j1 <= j0: return
    X, Y = np.arange(i0 * 3, i1 * 3)[None] / 3 + 1 / 6, np.arange(j0 * 3, j1 * 3)[:, None] / 3 + 1 / 6; m = within(p, X, Y).reshape(j1 - j0, 3, i1 - i0, 3).mean((1, 3))[..., None] * a; q = c[j0:j1, i0:i1]; q[..., :3] += m * (np.asarray(col, np.float32) - q[..., :3])
def oval(x, y, a, b, turn=0, n=12): t = np.arange(n) * math.tau / n; u, v = a * np.cos(t), b * np.sin(t); return np.c_[x + u * math.cos(turn) - v * math.sin(turn), y + u * math.sin(turn) + v * math.cos(turn)]
def rect(x0, x1, y0, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def motif(c, i, col):
    """Print i on the chest of a T-shirt whose picture c is as wide as the shirt; col: the cloth. east_stock.tees() lays it over real folds."""
    s = len(c); ink = hexc('f2eee4') if np.mean(col) < .5 else hexc('20242c'); cx, cz = s * .5, s * .55; k = i % 8 if i != 8 else 3
    if k == 0: letters(c, 'LISBOA', cx, cz, s * .16, ink, (1, 1)); letters(c, 'PORTUGAL', cx, cz - s * .10, s * .07, ink, (1, 1))
    elif k == 1: stamp(c, rect(cx - s * .19, cx + s * .19, cz - s * .12, cz + s * .12), hexc('e8b820')); [stamp(c, rect(cx + s * a, cx + s * (a + .09), cz, cz + s * .085), hexc('2a3440')) for a in (-.17, -.05, .07)]; stamp(c, rect(cx - s * .21, cx + s * .21, cz - s * .14, cz - s * .10), hexc('5a2a18')); letters(c, '28', cx, cz - s * .085, s * .07, hexc('20242c'), (1, 1))
    elif k == 2: stamp(c, rect(cx - s * .2, cx - s * .04, cz - s * .13, cz + s * .13), hexc('1f6a3a')); stamp(c, rect(cx - s * .04, cx + s * .2, cz - s * .13, cz + s * .13), hexc('c0281c')); stamp(c, oval(cx - s * .04, cz, s * .065, s * .065, 0, 16), hexc('e8c030'))
    elif k == 3: letters(c, 'I', cx - s * .15, cz - s * .03, s * .17, ink, (1, 1)); [stamp(c, oval(cx + s * a, cz + s * .055, s * .055, s * .05), hexc('c8201c')) for a in (-.015, .075)]; stamp(c, [(cx - s * .065, cz + s * .04), (cx + s * .03, cz - s * .05), (cx + s * .125, cz + s * .04)], hexc('c8201c')); letters(c, 'LX', cx, cz - s * .20, s * .14, ink, (1, 1))
    elif k == 4: [stamp(c, oval(cx, cz + s * a, s * .19, s * .035), hexc(q)) or stamp(c, [(cx + s * .15, cz + s * a), (cx + s * .24, cz + s * (a + .04)), (cx + s * .24, cz + s * (a - .04))], hexc(q)) for a, q in ((.10, '7a98b0'), (0, 'd8a030'), (-.10, '7a98b0'))]
    elif k == 5: [stamp(c, [(cx + s * (.15 * math.cos(t) - .015), cz + s * .15 * math.sin(t)), (cx + s * (.15 * math.cos(t) + .02), cz + s * .15 * math.sin(t)), (cx, cz)], hexc('24468c')) for t in np.arange(12) * .5236]; stamp(c, oval(cx, cz, s * .05, s * .05), hexc('d9a321'))
    elif k == 6: letters(c, 'PORTO', cx, cz + s * .03, s * .12, ink, (1, 1)); letters(c, 'LISBOA', cx, cz - s * .08, s * .12, hexc('c8781c'), (1, 1))
    else: letters(c, 'PT', cx, cz - s * .08, s * .26, hexc('c0281c'), (1, 1), 'Impact.ttf')
SIZE, PX, GLOW = 2048, 128, .4      # pixels of the sheet; pixels a metre of a back wall; strength of the glow
# name: (left, foot, width, height) in pixels, from the lower left. Back walls are 8 x 3 m
CELL = {**{k: (1024 * (i % 2), 512 + 384 * (i // 2), 1024, 384) for i, k in enumerate(('shoes', 'tea', 'cafe', 'clothes', 'burger', 'shirts', 'souvenirs', 'empty'))},
        'menu': (0, 0, 512, 160), 'burgerad': (0, 160, 224, 352), 'friesad': (224, 160, 224, 352), 'sale': (448, 160, 200, 352), 'rates': (648, 160, 240, 352), 'lisboa': (888, 160, 136, 352), 'hours': (512, 0, 112, 160), 'cards': (624, 0, 112, 160), 'daily': (736, 0, 152, 160), 'crate': (888, 0, 136, 160),
        'warm': (1024, 0, 256, 256), 'cold': (1280, 0, 256, 256), 'wood': (1536, 0, 256, 256), 'dark': (1792, 0, 256, 256)}
TEES = 256; TEE_AT = 4 * CH      # rendered T-shirts, 16 in one row above the goods in tex/stock_c.webp: pixels of each, foot of the row
TEE = [(.22, .02), (.78, .02), (.79, .62), (.92, .53), (.99, .72), (.75, .96), (.61, .99), (.5, .93), (.39, .99), (.25, .96), (.01, .72), (.08, .53), (.21, .62)]

def burger(c, x, y, s):
    """Bun, salad, meat, cheese, bun; s: half its width in pixels."""
    for q, z, a, b in (('b06a24', 0, 1, .34), ('5a8a2a', .30, 1.08, .16), ('4a2412', .46, 1.02, .20), ('e8a020', .60, 1.06, .10), ('5a2a14', .72, 1.0, .18), ('c98030', .98, 1.02, .42)): stamp(c, oval(x, y + s * (z + .3), s * a, s * b, 0, 20), hexc(q))
    stamp(c, oval(x - s * .25, y + s * 1.42, s * .5, s * .10), hexc('e8b468'), .7); [stamp(c, oval(x + s * (.17 * i - .6), y + s * (1.45 - .5 * (.17 * i - .6) ** 2), 1.6, 1.1), hexc('f4e2b8')) for i in range(8)]
def fries(c, x, y, s):
    for i in range(9): a = (i - 4) * .11; stamp(c, [(x + s * (a - .06), y + s * .5), (x + s * (a + .06), y + s * .5), (x + s * (1.5 * a + .07), y + s * (1.7 + .2 * math.sin(i * 2.3))), (x + s * (1.5 * a - .05), y + s * (1.7 + .2 * math.sin(i * 2.3)))], hexc('f0c040') * (.85 + .05 * (i % 4)))
    stamp(c, [(x - s * .45, y), (x + s * .45, y), (x + s * .62, y + s * 1.05), (x, y + s * .85), (x - s * .62, y + s * 1.05)], hexc('b01c14'))
def cup(c, x, y, s): stamp(c, [(x - s * .32, y), (x + s * .32, y), (x + s * .45, y + s * 1.5), (x - s * .45, y + s * 1.5)], hexc('c8372a')); stamp(c, rect(x - s * .5, x + s * .5, y + s * 1.5, y + s * 1.6), hexc('eeeeea')); stamp(c, [(x + s * .05, y + s * 1.6), (x + s * .13, y + s * 1.6), (x + s * .3, y + s * 2.1), (x + s * .2, y + s * 2.1)], hexc('e8e4dc'))

def sheet():
    """Paint it all. Colours are what one sees, sRGB."""
    R = tex.R = np.random.default_rng(1755); S = np.zeros((SIZE, SIZE, 3), np.float32); U = R.uniform; pick = lambda *s: hexc(R.choice(s)) * U(.8, 1.12)
    def shelves(c, x0, x1, z0, z1, rows, back, lip, fill, post=128):
        """Lit shelves: brightest right under the board above, each with its own goods."""
        h = (z1 - z0) / rows; stamp(c, rect(x0, x1, z0, z1), hexc(back))
        for i in range(rows): z = z0 + i * h; fill(c, x0 + 3, x1 - 3, z + 3, h - 7)
        v = ((np.arange(int(z0), int(z1)) - z0) / h) % 1; c[int(z0):int(z1), int(x0):int(x1)] *= (.50 + .62 * v ** .8 - .55 * smooth(.88, 1, v))[:, None, None]
        for i in range(rows + 1): stamp(c, rect(x0, x1, z0 + i * h - 2, z0 + i * h + 2.5), hexc(lip))
        for x in np.arange(x0, x1 + 1, post): stamp(c, rect(x - 1.5, x + 1.5, z0, z1), hexc(lip) * .7)
    def row(step, draw, gap=.05):
        def fill(c, x0, x1, z, h):
            x = x0
            while x < x1 - step[1] * .7:
                w = U(*step)
                if R.random() > gap: draw(c, x, z, min(w, x1 - x), h)
                x += w + U(.5, 3)
        return fill
    def shoe(c, x, z, w, h):
        col = pick('2a1a10', '4a2a18', '15130f', '8a5a34', 'a88454', '3a2020', '6a1f1f', 'd8ccb4', '2b3242'); t = min(h * .8, w * .55); f = R.choice([-1, 1]); X = lambda u: x + w * (.5 + f * (u - .5))
        for d in (0, w * .16): stamp(c, [(X(a) + d, z + b * t) for a, b in ((0, 0), (.95, 0), (1, .2), (.8, .42), (.52, .55), (.34, 1), (.02, .95))][::f], col * (.55 if not d else 1)); stamp(c, rect(x + d, x + w * .95 + d, z, z + 1.6), hexc('15100c'))
        stamp(c, [(X(a), z + b * t) for a, b in ((.6, .42), (.85, .25), (.8, .38), (.55, .55))][::f], np.clip(col * 1.9 + .08, 0, 1), .6)
    def carton(c, x, z, w, h):
        y = z; col = pick('e4ddcf', 'c9b48a', '7a2a2a', '2c3038', 'b8b0a0', '3a5a4a', 'd8a878')
        while y < z + h * U(.55, .95): stamp(c, rect(x, x + w, y, y + 10), col * U(.88, 1.08)); stamp(c, rect(x, x + w, y, y + 1.5), col * .4); stamp(c, rect(x + w * .3, x + w * .7, y + 3, y + 7), np.clip(1.15 - col, .1, .95), .7); y += 11
    def jar(c, x, z, w, h):
        col, t = pick('7a1f1a', '1f4a38', 'c09040', '26303f', '8a5a2a', 'd8c8a0', '3a2418', 'a8482a'), h * U(.6, .92); stamp(c, rect(x, x + w, z, z + t * .82), col); stamp(c, rect(x + w * .12, x + w * .27, z, z + t * .8), np.clip(col * 1.8 + .1, 0, 1), .55); stamp(c, rect(x + w * .8, x + w, z, z + t * .82), col * .45, .8)
        stamp(c, rect(x + w * .08, x + w * .92, z + t * .82, z + t), pick('20201c', 'b89040', 'c8c4b8')); stamp(c, rect(x + 1, x + w - 1, z + t * .25, z + t * .55), pick('ece2c8', 'e0c890', '1c1c1a')); stamp(c, rect(x + w * .2, x + w * .8, z + t * .38, z + t * .43), hexc('4a2a1a'), .8)
    def bottle(c, x, z, w, h):
        col, t = pick('1e3a24', '3c1f12', '8a6428', 'a8a898', '5a1218', '20303a'), h * U(.75, .95); stamp(c, [(x, z), (x + w, z), (x + w, z + t * .58), (x + w * .68, z + t * .74), (x + w * .66, z + t), (x + w * .34, z + t), (x + w * .32, z + t * .74), (x, z + t * .58)], col); stamp(c, rect(x + .6, x + w - .6, z + t * .16, z + t * .44), pick('e6dfc8', 'd8c48c', '8a2020', 'efeae0')); stamp(c, rect(x + w * .14, x + w * .28, z + 2, z + t * .56), np.clip(col * 2.4 + .1, 0, 1), .5)
    def pile(c, x, z, w, h, cols=('d8b4ba', 'e9e4df', '2a282c', 'a8434c', '8fa3b8', 'cdb79c', '3f5877', '4c5a4a', '7a6a50')):
        for i in range(int(h * U(.5, .95) / 6)): col = pick(*cols); e = U(-1, 1); stamp(c, rect(x + e, x + w + e, z + i * 6, z + i * 6 + 5.5), col); stamp(c, rect(x + e, x + w + e, z + i * 6, z + i * 6 + 1.4), col * .4)
    def souvenir(c, x, z, w, h):
        k = R.integers(0, 6); t = h * U(.6, .92); col = pick('24468c', 'd9a321', 'b23a22', '2f6b45', 'e8e2d4', '1c1c20', '4a90b8')
        if k < 2: r = min(w, h) * .48; X, Y = x + r, z + r; stamp(c, oval(X, Y, r, r, 0, 20), hexc('ece6d8')); stamp(c, oval(X, Y, r * .86, r * .86, 0, 20), col); stamp(c, oval(X, Y, r * .62, r * .62, 0, 20), hexc('f0ead8')); [stamp(c, oval(X + r * .3 * math.cos(a), Y + r * .3 * math.sin(a), r * .2, r * .13, a), pick('b23a22', '24468c', 'd9a321', '2f6b45')) for a in np.arange(5) * 1.26]
        elif k == 2:
            for i in range(int(t / 7)): stamp(c, rect(x, x + w, z + i * 7, z + i * 7 + 6), pick('d9a321', 'b23a22', '24468c', '2f8a7a', 'e07090')); stamp(c, rect(x + w * .2, x + w * .75, z + i * 7 + 2, z + i * 7 + 4), hexc('f0ead8'), .8)
        elif k == 3:      # a cockerel of Barcelos
            stamp(c, [(x + w * a, z + t * b) for a, b in ((.4, 0), (.6, 0), (.62, .15), (.85, .4), (.78, .75), (.9, .9), (.7, 1), (.55, .85), (.5, .6), (.3, .62), (.1, .95), (.02, .6), (.3, .2))], hexc('17171a')); stamp(c, oval(x + w * .75, z + t * .98, w * .16, t * .09), hexc('c22a1c')); [stamp(c, oval(x + w * q, z + t * v, 1.6, 1.6), pick('d9a321', 'c22a1c', 'f0ead8')) for q, v in ((.3, .4), (.45, .35), (.6, .45), (.5, .25), (.15, .7))]
        elif k == 4: stamp(c, rect(x, x + w, z, z + min(t, w * 1.1)), hexc('e8e4d6')); [stamp(c, rect(x + w * (.1 + .27 * (i % 3)), x + w * (.3 + .27 * (i % 3)), z + w * (.1 + .3 * (i // 3)), z + w * (.32 + .3 * (i // 3))), pick('24468c', 'd9a321', 'b23a22', '4a90b8')) for i in range(9)]
        else: stamp(c, rect(x + w * .1, x + w * .9, z, z + t), hexc('a87a4a') * U(.8, 1.1)); stamp(c, rect(x + w * .25, x + w * .75, z + t * .3, z + t * .6), col)
    def garments(c, x0, x1, top, long, cols):
        """A rail of clothes, seen from the front of the shop: sleeves and edges, dark gaps between."""
        x = x0; stamp(c, rect(x0 - 4, x1 + 4, top, top + 2.5), hexc('c8c8c8'))
        while x < x1:
            w, t = U(5, 11), long * U(.75, 1.05); col = pick(*cols); stamp(c, [(x, top - t), (x + w, top - t + U(-3, 3)), (x + w, top - 8), (x + w * .5, top - 2), (x, top - 8)], col); stamp(c, rect(x, x + 1.6, top - t, top - 8), col * .35); stamp(c, rect(x + w * .55, x + w * .8, top - t, top - 10), np.clip(col * 1.35 + .03, 0, 1), .6); x += w * .85
    def tee(c, x, z, s, col):
        """Small T-shirt on the back wall of N19-21's neighbours, s pixels wide, with soft folds and a dot for its print."""
        col = np.asarray(col, np.float32); T = [(x + a * s, z + b * s) for a, b in TEE]; stamp(c, T, col); [stamp(c, [(x + s * a, z + s * .05), (x + s * (a + .035), z + s * .05), (x + s * (a + e + .02), z + s * .6), (x + s * (a + e), z + s * .6)], col * .72, .5) for a, e in ((.28, .05), (.45, -.04), (.66, .03))]; stamp(c, [(x + s * a, z + s * b) for a, b in ((.40, .985), (.5, .92), (.60, .985), (.5, .955))], col * .4)
        stamp(c, oval(x + s * .5, z + s * .55, s * .13, s * .12), pick('d9a321', 'b23a22', '24468c', 'f0ead8'))
    def lamps(c, xs, k=.8, base=.30, warm=(1, .92, .78)):
        """Pools of light down a wall, dark towards the floor and into the corners."""
        z, x = np.mgrid[0:c.shape[0], 0:c.shape[1]].astype(np.float32); L = base * (.55 + .45 * z / c.shape[0]) + k * sum(np.exp(-((x - q) / 62) ** 2 - ((z - 270) / 120) ** 2) for q in xs); c *= np.minimum(L, 1.25)[..., None] * np.array(warm, np.float32)
    def wall(name, f): x, y, w, h = CELL[name]; c = np.zeros((h, w, 3), np.float32); f(c); S[y:y + h, x:x + w] = np.clip(c * (1 + .05 * fbm(1024, 1024, 1.8)[:h, :w])[..., None], 0, 1)
    LEFT = np.arange(60, 1024, 128)

    def shoes(c):
        c[:] = hexc('8a7458'); stamp(c, rect(0, 1024, 0, 46), hexc('3a2415')); shelves(c, 0, 460, 46, 350, 6, '9a8264', 'c8a878', row((30, 38), shoe)); shelves(c, 470, 730, 46, 350, 5, '6a5640', 'a88a60', row((38, 46), carton)); shelves(c, 740, 1024, 46, 350, 6, '9a8264', 'c8a878', row((30, 38), shoe)); lamps(c, LEFT)
    def tea(c):
        c[:] = hexc('4a2f1c'); shelves(c, 0, 1024, 122, 356, 5, '4a2f1c', 'a87a48', row((13, 24), jar)); stamp(c, rect(0, 1024, 0, 116), hexc('5a3a22')); stamp(c, rect(0, 1024, 114, 122), hexc('b08a58'))
        for x in range(4, 1020, 42): [stamp(c, rect(x, x + 38, y, y + 24), hexc('6e4a2c') * U(.85, 1.12)) or stamp(c, oval(x + 19, y + 12, 2.6, 2.6), hexc('e0b860')) for y in (8, 34, 60, 86)]
        stamp(c, rect(420, 560, 170, 330), hexc('20160e')); stamp(c, rect(428, 552, 178, 322), hexc('d8c8a0')); letters(c, 'CHÁ', 490, 268, 34, hexc('5a2a18'), (1, 1), 'Georgia Bold.ttf'); letters(c, 'CAFÉ', 490, 232, 30, hexc('5a2a18'), (1, 1), 'Georgia Bold.ttf'); letters(c, 'desde 1932', 490, 206, 14, hexc('5a2a18'), (1, 1), 'Georgia.ttf'); lamps(c, LEFT[::2], .85, .30)
    def cafe(c):
        c[:] = hexc('c8bca4')
        for x in range(0, 1024, 16): [stamp(c, rect(x + .6, x + 15.4, y + .6, y + 15.4), pick('dfe4e6', 'd4dce2', '9ab4cc')) for y in range(136, 216, 16)]
        shelves(c, 0, 330, 216, 350, 3, '4a3020', 'b08a58', row((10, 14), bottle)); shelves(c, 800, 1024, 216, 350, 3, '4a3020', 'b08a58', row((10, 14), bottle))
        for x0, x1 in ((345, 560), (572, 788)):
            stamp(c, rect(x0, x1, 232, 350), hexc('1c1f1c')); letters(c, ('CAFÉS', 'TOSTAS')[x0 > 500], (x0 + x1) / 2, 326, 17, hexc('f0e2b8'), (1, 1)); [stamp(c, rect(x0 + 14, x0 + 14 + U(70, 120), y, y + 4), hexc('d8d4c4')) or stamp(c, rect(x1 - 42, x1 - 16, y, y + 4), hexc('e0b850')) for y in range(244, 318, 12)]
        stamp(c, rect(0, 1024, 0, 128), hexc('4a2c1a')); [stamp(c, rect(x + 5, x + 75, 14, 112), hexc('6a4228') * U(.9, 1.1)) for x in range(0, 1024, 80)]; stamp(c, rect(0, 1024, 126, 135), hexc('d8d0c4'))
        for x0, x1 in ((40, 420), (700, 1000)):      # lit cake counters
            stamp(c, rect(x0, x1, 135, 196), hexc('f4e2b4')); [row((22, 40), lambda c, x, z, w, h: [stamp(c, oval(x + 5 + 9 * i, z + 5, 5, 4.4), pick('c98a3a', 'd8a85a', '8a4a22', 'e8dcc0', 'c9502e')) for i in range(int(w / 9))])(c, x0 + 4, x1 - 4, z, 20) for z in (137, 158, 178)]; stamp(c, rect(x0, x1, 194, 199), hexc('e8e8e4')); stamp(c, rect(x0, x1, 154, 156), hexc('b8b8b4'))
        stamp(c, rect(480, 640, 135, 205), hexc('9a9c9e')); stamp(c, rect(486, 634, 178, 200), hexc('d4d6d8')); [stamp(c, rect(x, x + 14, 150, 172), hexc('26282a')) for x in (500, 545, 590)]; stamp(c, rect(478, 642, 203, 210), hexc('b83020')); lamps(c, LEFT[::3], .85, .24)
    def clothes(c):
        c[:] = hexc('cfc8bc'); a = ('2c3038', 'a89a84', '4c5a4a', 'e0dcd2', '7a2a2a', '3f5877', 'b88a4a', '1c1c20', 'c8b8a0'); garments(c, 12, 500, 176, 120, a); garments(c, 12, 500, 340, 118, a); shelves(c, 520, 800, 20, 352, 6, 'b0a898', 'ece6da', row((38, 46), pile)); garments(c, 820, 1016, 182, 126, a); stamp(c, rect(830, 1010, 206, 352), hexc('6a4a30')); stamp(c, rect(838, 1002, 214, 344), hexc('c87a3a'))
        [stamp(c, oval(920 + U(-70, 70), 280 + U(-55, 55), U(6, 22), U(4, 12), U(0, 3)), pick('d89a4a', 'a8542a', '7a3a1c', 'e0b060')) for _ in range(70)]; letters(c, 'OUTONO', 920, 268, 30, hexc('fff4e0'), (1, 1), 'Futura.ttc'); lamps(c, LEFT[1::3], .85, .24, (1, .95, .86))
    def kitchen(c):
        c[:] = hexc('57504a'); stamp(c, rect(0, 620, 128, 250), hexc('8f9290')); [stamp(c, rect(x, x + U(10, 44), y, y + U(8, 24)), pick('a8acac', '5a5c5c', '6e7272', '8a3026', '3a3a3a', 'c4c0b6', '2a2a2a', '94785a')) for x in range(6, 590, 23) for y in (138, 170, 206)]; [stamp(c, rect(0, 620, y - 3, y), hexc('c4c8c8')) for y in (138, 170, 206)]; [stamp(c, rect(x, x + 90, 234, 243), hexc('fff2d8')) for x in (40, 200, 360, 500)]
        stamp(c, rect(0, 620, 0, 122), hexc('3a2c22')); [stamp(c, rect(x, x + 4, 4, 112), hexc('5a4432')) for x in range(0, 620, 9)]; stamp(c, rect(0, 620, 112, 126), hexc('c8c0b4')); [stamp(c, rect(x, x + 34, 126, 154), hexc('16181a')) or stamp(c, rect(x + 3, x + 31, 130, 151), hexc('5a88a8')) for x in (60, 210, 360, 510)]
        for i, x in enumerate(range(8, 600, 150)):      # lit menu screens over the counter
            stamp(c, rect(x, x + 142, 262, 346), hexc(('f2e8d4', '7a1a12', 'f2e8d4', '26241f')[i]))
            for k in range(6): (burger, fries, cup, burger)[(i + k) % 4](c, x + 24 + 46 * (k % 3), 306 - 38 * (k // 3), 11); stamp(c, rect(x + 10 + 46 * (k % 3), x + 38 + 46 * (k % 3), 300 - 38 * (k // 3), 303 - 38 * (k // 3)), hexc(('3a2a1a', 'f0d8a0', '3a2a1a', 'f0d8a0')[i]))
        for x in range(624, 1024, 32): [stamp(c, rect(x + .6, x + 31.4, y + .6, y + 15.4), hexc('8f7f6c') * U(.8, 1.12)) for y in range(0, 384, 16)]
        for x in (660, 760):      # order terminals
            stamp(c, rect(x, x + 72, 30, 250), hexc('1c1c1c')); stamp(c, rect(x + 6, x + 66, 100, 242), hexc('f4eee0')); stamp(c, rect(x + 6, x + 66, 214, 242), hexc('b01c14')); [burger(c, x + 22 + 28 * (k % 2), 176 - 34 * (k // 2), 9) for k in range(4)]
        stamp(c, rect(866, 1006, 150, 330), hexc('d8a020')); burger(c, 936, 190, 44); lamps(c, LEFT[::2], .7, .36, (1, .90, .74))
    def shirts(c):
        c[:] = hexc('8a8278'); cols = ('e6e2d8', 'b3261e', '1f4e79', '2b2b2b', '386641', 'e0b030', 'e8e8e4', '6a8aa8'); shelves(c, 0, 1024, 10, 150, 3, '6a5a48', 'a89878', row((34, 42), lambda *a: pile(*a, cols=cols)))
        [tee(c, 4 + 64 * i + U(-2, 2), 158 + 74 * r + U(-2, 2), 62, pick(*cols)) for r in range(3) for i in range(16)]; lamps(c, LEFT[::2], .8, .32)
    def souvenirs(c): c[:] = hexc('6a4a2c'); shelves(c, 0, 1024, 8, 372, 10, '7a5632', 'b88a58', row((20, 34), souvenir, .03), 170); lamps(c, LEFT[::2], .85, .34)
    def empty(c):
        """Shops being fitted out: bare and patched plaster, a door into the dark, ladder, boards, dust sheets, wires."""
        a, b = fbm(1024, 1024, 1.7, 2)[:384], fbm(1024, 1024, 1.1, 8)[:384]; c[:] = hexc('a8a296') * (1 + .05 * a + .03 * b)[..., None]; c += (.8 * smooth(.9, 1.15, a + .2 * b))[..., None] * (hexc('7d6a58') - c); [stamp(c, rect(x, x + w, z, z + h), hexc('c4beb0') * U(.9, 1.08), .8) for x, z, w, h in U((0, 60, 20, 14), (980, 330, 90, 60), (26, 4))]
        stamp(c, rect(180, 292, 0, 280), hexc('d0c8b8')); stamp(c, rect(188, 284, 0, 272), hexc('14120f')); stamp(c, rect(700, 804, 0, 276), hexc('c8c0b0')); stamp(c, rect(708, 796, 0, 268), hexc('6a5238')); [stamp(c, rect(718, 786, z, z + 100), hexc('7a6044')) for z in (20, 144)]
        for x in (60, 100): stamp(c, [(x, 0), (x + 5, 0), (x + 25, 300), (x + 20, 300)], hexc('a8804a'))
        [stamp(c, rect(62 + z * .07, 104 + z * .07, z, z + 4), hexc('b89058')) for z in range(20, 296, 27)]
        for x, w, h in ((330, 130, 110), (470, 90, 74), (850, 150, 100)): stamp(c, [(x, 0), (x + w, 0), (x + w * .96, h * .8), (x + w * .7, h), (x + w * .3, h * .94), (x + w * .04, h * .7)], hexc('d8d4c8')); [stamp(c, [(x + w * k, 0), (x + w * k + 4, 0), (x + w * (.3 + .4 * k) + 2, h * .85), (x + w * (.3 + .4 * k), h * .85)], hexc('98948a'), .7) for k in np.linspace(.08, .9, 7)]
        [stamp(c, [(600 + 9 * i, 0), (606 + 9 * i, 0), (626 + 9 * i, 230 + 6 * (i % 3)), (620 + 9 * i, 230 + 6 * (i % 3))], hexc('b8905a') * U(.8, 1.1)) for i in range(6)]; [stamp(c, [(x, 384), (x + 2, 384), (x + 14 + U(-20, 20), 300), (x + 12, 300)], hexc('20201e')) for x in (320, 540, 620, 900)]; [stamp(c, [(x, 0), (x + 26, 0), (x + 29, 32), (x - 3, 32)], hexc(q)) for x, q in ((140, 'e0ded6'), (566, '2a2a2a'), (825, 'c8b060'))]
        z, x = np.mgrid[0:384, 0:1024].astype(np.float32); c *= (.20 + .30 * np.exp(-((z - 60) / 130) ** 2) + .16 * np.sin(x / 90) ** 2)[..., None]      # no lamp is on: only what daylight reaches the back wall low down
    for k, f in dict(shoes=shoes, tea=tea, cafe=cafe, clothes=clothes, burger=kitchen, shirts=shirts, souvenirs=souvenirs, empty=empty).items(): wall(k, f)

    def cell(name, ground, f): x, y, w, h = CELL[name]; c = np.ones((h, w, 3), np.float32) * hexc(ground); f(c); S[y:y + h, x:x + w] = c
    one = (1, 1); W = lambda c, s, x, y, size, col, font='Arial Bold.ttf', wide=None: letters(c, s, x, y, size, hexc(col), one, font, wide)
    def menu(c):
        for i, (x, g, t) in enumerate(((0, 'f4ead6', '3a2a1a'), (172, '8a1c12', 'fbe6b0'), (344, 'f4ead6', '3a2a1a'))):
            stamp(c, rect(x + 2, x + 167, 2, 158), hexc(g)); W(c, ('MENUS', 'NOVIDADE', 'BEBIDAS')[i], x + 84, 140, 14, t)
            for k in range(6): q = x + 30 + 55 * (k % 3); y = 84 - 66 * (k // 3); (burger, burger, cup)[i](c, q, y + 6, 15 if i < 2 else 17) if k % 3 or i == 1 else fries(c, q, y + 6, 17); W(c, f'{3 + (k * 7 + i * 3) % 5},{(k * 3 + 1) % 10}0 €', q, y - 8, 11, t)
    def burgerad(c): stamp(c, [(0, 0), (224, 0), (224, 120), (0, 170)], hexc('b01c14')); burger(c, 112, 96, 78); W(c, 'O MAIOR', 112, 286, 38, '7a1a12', wide=200); W(c, 'SABOR', 112, 250, 34, '7a1a12', wide=170); W(c, '5,95 €', 140, 26, 44, 'fff0c8')
    def friesad(c): stamp(c, oval(112, 150, 104, 104, 0, 40), hexc('f4d27a')); fries(c, 84, 74, 74); cup(c, 170, 74, 54); W(c, 'PEÇA AQUI', 112, 300, 30, '2a2018', wide=200); W(c, 'e levante já', 112, 272, 22, '2a2018', 'Arial.ttf', 180); W(c, 'ATÉ ÀS 2H', 140, 24, 20, 'b01c14', wide=120)
    def sale(c): W(c, 'SALDOS', 100, 278, 46, 'fff4ec', wide=184); W(c, 'até', 100, 226, 30, 'fff4ec', 'Arial.ttf'); W(c, '-50%', 100, 120, 92, 'fff4ec', 'Impact.ttf', 184); W(c, 'EM ARTIGOS ASSINALADOS', 100, 60, 14, 'fff4ec', 'Arial.ttf', 176)
    def rates(c):
        W(c, 'CÂMBIO', 82, 326, 17, 'f0f0ec'); W(c, 'COMPRA', 152, 326, 10, 'f0f0ec'); W(c, 'VENDA', 208, 326, 10, 'f0f0ec')
        for i, (k, a, b, p, q) in enumerate((('USD', '1,0912', '1,0318', '28407a', 'b83028'), ('GBP', '0,8890', '0,8371', '203468', 'c03a30'), ('CHF', '1,0450', '0,9702', 'c0281c', 'f0f0ec'), ('BRL', '5,7210', '5,1034', '1f7a3a', 'e8c030'), ('CAD', '1,4602', '1,3541', 'c0281c', 'f0f0ec'), ('JPY', '146,80', '136,10', 'f0f0ec', 'c0281c'), ('AUD', '1,6240', '1,5012', '28407a', 'f0f0ec'), ('NOK', '10,820', '9,9120', 'b83028', '28407a'), ('PLN', '4,9430', '4,4210', 'f0f0ec', 'c0281c'))):
            y = 290 - 33 * i; stamp(c, rect(6, 234, y - 7, y + 23), hexc('17191f')); stamp(c, rect(12, 40, y - 1, y + 17), hexc(p)); stamp(c, rect(12, 40, y - 1, y + 6), hexc(q)); W(c, k, 66, y, 17, 'f0f0ec'); [W(c, s, x, y - 1, 21, 'ff4a28', 'DIN Condensed Bold.ttf') for s, x in ((a, 150), (b, 207))]
    def lisboa(c):
        for i, q in enumerate(('d8742a', 'e09a3a', 'e8c060', '6a98a8', '2a5a78')): stamp(c, rect(0, 136, 0, 300 - 46 * i), hexc(q))
        [stamp(c, [(x, 60), (x + w, 60), (x + w, 60 + h), (x + w / 2, 72 + h), (x, 60 + h)], pick('f0e4c8', 'e8a888', 'f4ead6', 'd8c090')) or stamp(c, [(x - 1, 60 + h), (x + w + 1, 60 + h), (x + w / 2, 73 + h)], hexc('b04a28')) for x, w, h in ((4, 26, 60), (30, 30, 92), (60, 24, 70), (84, 28, 104), (110, 24, 64))]; stamp(c, rect(26, 112, 20, 74), hexc('e8b820')); [stamp(c, rect(x, x + 18, 42, 64), hexc('2a3440')) for x in (32, 60, 88)]; W(c, 'LISBOA', 68, 318, 28, 'f8f0dc', wide=122)
    def hours(c): W(c, 'HORÁRIO', 56, 134, 15, '20242c', wide=96); [W(c, s, 56, 112 - 17 * i, 10, '20242c', 'Arial.ttf', 100) for i, s in enumerate(('Segunda a Sexta', '10h00 - 20h00', 'Sábado', '10h00 - 19h00', 'Domingo', 'Encerrado'))]
    def cards(c): [stamp(c, rect(x, x + 44, y, y + 28), hexc(q)) or stamp(c, rect(x, x + 44, y + 17, y + 23), hexc(k)) for (x, y), q, k in zip(((8, 118), (60, 118), (8, 82), (60, 82)), ('28407a', 'f0f0ec', 'c8501c', '2f7a5a'), ('e8c030', 'c0281c', 'f0e0b0', 'f0f0ec'))]; stamp(c, oval(56, 38, 28, 28, 0, 28), hexc('c0281c')); stamp(c, oval(56, 38, 21, 21, 0, 28), hexc('f0f0ec')); stamp(c, rect(40, 66, 35, 41), hexc('20242c')); stamp(c, [(36, 22), (40, 18), (76, 54), (72, 58)], hexc('c0281c'))
    def daily(c): W(c, 'MENU DO DIA', 76, 136, 14, 'f4e6c0', wide=130); [W(c, s, 76, 112 - 19 * i, 11, 'f0ece0', 'Arial.ttf', 134) for i, s in enumerate(('Sopa de legumes  2,50', 'Bacalhau à Brás  9,80', 'Bifana no pão  4,20', 'Pastel de nata  1,40', 'Café  1,00'))]
    def crate(c): [stamp(c, rect(0, 136, y, y + 36), hexc('a87a48') * U(.85, 1.1)) for y in range(2, 160, 40)]
    for k, q, f in (('menu', '141210', menu), ('burgerad', 'f0c040', burgerad), ('friesad', 'f6efe0', friesad), ('sale', 'b3201c', sale), ('rates', '0c0d10', rates), ('lisboa', 'd05a2a', lisboa), ('hours', 'eceae4', hours), ('cards', 'eceae4', cards), ('daily', '1c211e', daily), ('crate', '5a3a20', crate)): cell(k, q, f)
    y, x = np.mgrid[0:256, 0:256] / 256.; spots = lambda s: sum(np.exp(-((x - a) ** 2 + (y - b) ** 2) / s) for a in (.2, .5, .8) for b in (.17, .5, .83))
    S[0:256, 1024:1280] = np.clip(np.array([.34, .30, .25]) + spots(.006)[..., None] * (.30, .24, .15) + (spots(.00022) > .35)[..., None] * 1., 0, 1)      # ceilings: spots; battens
    S[0:256, 1280:1536] = np.clip(np.array([.40, .41, .42]) + sum(smooth(.16, .02, np.abs(y - b)) for b in (.25, .75))[..., None] * .22 + sum((np.abs(y - b) < .022) & (np.abs(x - .5) < .36) for b in (.25, .75))[..., None] * 1., 0, 1)
    plank = np.floor(x * 14).astype(int); S[0:256, 1536:1792] = hexc('4a3322') * (1 + .10 * R.normal(0, 1, 15)[plank] + .05 * fbm(256, 256, 1.2) - .5 * (x * 14 % 1 < .06))[..., None] * (.55 + .5 * y)[..., None]; S[0:256, 1792:2048] = hexc('4c4a47') * (1 + .03 * fbm(256, 256, 1.4) - .35 * ((x * 5 % 1 < .02) | (y * 5 % 1 < .02)))[..., None] * (.5 + .5 * y)[..., None]
    save(S, 'goods_c', 80)

PAPER_M = (1.4, 2.8)      # metres one of the four pictures of tex/paper_c.webp covers
def papers():
    """Paper taped behind closed shop panes, four pictures side by side: 0 and 1 fresh, pale and faintly green (1274), 2 yellowed white, 3 brown wrapping paper. Each: two to four sheets hung from the top, off true, overlapping, creased where they were folded, wrinkled, some with a corner hanging down or stopping short of the foot, held by strips of tape; where no paper is, the dark room."""
    r = tex.R = np.random.default_rng(1274); h, w = 1024, 512; S = np.zeros((h, 4 * w, 3), np.float32); y, x = np.mgrid[0:h, 0:w].astype(np.float32); px = w / PAPER_M[0]
    for i, base in enumerate(((.835, .855, .80), (.82, .85, .79), (.80, .76, .64), (.60, .47, .33))):
        c = np.zeros((h, w, 3), np.float32) + (.035, .033, .030); n = int(r.integers(2, 5)); e = np.linspace(0, w, n + 1); wr = fbm(1024, 1024, 1.5, 6)[:, :w]; cl = fbm(1024, 1024, 1.9)[:, :w]
        for j in r.permutation(n):
            x0, x1 = e[j] - r.uniform(4, 30), e[j + 1] + r.uniform(4, 30); top = h + 4 - r.choice([0, 0, 5, 14, 40]); low = r.choice([-4, -4, -4, 20, 60, 150]); sl, sk = r.normal(0, .012), r.normal(0, .010); X, Y = x - sl * (y - h / 2), y - sk * (x - w / 2); m = (X > x0) & (X < x1) & (Y > low) & (Y < top)
            if r.random() < .35: s = r.choice([-1, 1]); k = r.uniform(40, 110); m &= ~((top - Y) + ((X - x0) if s < 0 else (x1 - X)) * r.uniform(.6, 1.4) < k)      # a top corner has come off and hangs down behind
            shadow = np.zeros((h, w), bool); shadow[:-3, 2:] = m[3:, :-2]; c[shadow & ~m] *= .62      # the sheet lies on what was hung before it
            t = np.array(base, np.float32) * r.uniform(.93, 1.03) * (1 + r.uniform(-.012, .012, 3)); p = np.ones((h, w), np.float32) * (1 + .020 * cl + .030 * wr)
            for horiz in (0, 1):      # folds: a light and a dark side, and each field between two folds catches the light a little differently
                q, f = (Y, r.uniform(90, 170)) if horiz else (X, r.uniform(110, 190)); f0 = r.uniform(0, f); field = np.floor((q - f0) / f); p *= 1 + .022 * np.sin(field * 12.9898 + j * 7 + horiz) ; d = (q - f0) % f; d = np.minimum(d, f - d) * np.where((q - f0) % f < f / 2, 1, -1) + 1.5 * wr
                p *= 1 + r.choice([-1, 1]) * .075 * (np.exp(-((d - 1.6) / 1.5) ** 2) - np.exp(-((d + 1.6) / 1.5) ** 2))
            p *= 1 - .10 * smooth(1.2, 2.6, wr + .6 * cl) - .05 * smooth(8, 0, np.minimum(X - x0, x1 - X))      # deeper wrinkles; the long edges curl away from the glass
            c[m] = (t[None] * p[m][:, None]); c[m & (np.abs(X - x0) < 1.2)] *= .8
            for tx in ([x0 + r.uniform(10, 30), x1 - r.uniform(10, 30)] + ([(x0 + x1) / 2] if x1 - x0 > 200 else [])):      # tape over the upper edge, some down the seams
                a, b = r.uniform(12, 18), r.uniform(26, 44); ty = top - r.uniform(4, 16); T = (np.abs(x - tx - .1 * (y - ty)) < a / 2) & (np.abs(y - ty) < b / 2); c[T] = c[T] * .45 + .55 * np.array(r.choice([(.66, .58, .40), (.56, .44, .26), (.74, .74, .70)]), np.float32) * r.uniform(.85, 1.05)
            if r.random() < .5: ty = r.uniform(.3, .7) * h; T = (np.abs(x - x0 - 2) < r.uniform(14, 22)) & (np.abs(y - ty) < 7); c[T] = c[T] * .45 + .55 * np.array((.66, .58, .40), np.float32)
        S[:, i * w:(i + 1) * w] = c
    save(S, 'paper_c', 84)

def glass(name='shopglass', mirror=1):
    """Shop panes. The browser gets a clear pane that mirrors 17 % face on (double glazing: 14) and everything at a flat angle; app/shaders.js adds that in full over the pane's small alpha.
    Cycles would weaken the mirror by the alpha and lay a sunlit film over the room, so it has its own output: Fresnel between a clear view and a mirror, bent by slow waves."""
    m = mats._material(name, (0, 0, 0), .02, ior=2.4, alpha=.06); t = m.node_tree; n, l = t.nodes, t.links; n['Principled BSDF'].inputs['Specular IOR Level'].default_value = .5 * mirror; n['Principled BSDF'].inputs['Specular Tint'].default_value = (.999, .999, .999, 1)      # a tint that is not white makes the exporter write the ior too
    def node(kind, *links, **k):
        a = n.new('ShaderNode' + kind)
        for key, v in k.items(): setattr(a, key, v)
        for i, v in links: l.new(v, a.inputs[i]) if hasattr(v, 'is_output') else setattr(a.inputs[i], 'default_value', v)
        return a
    geo = node('NewGeometry'); wave = node('Bump', ('Distance', .004), ('Height', node('TexNoise', ('Scale', 1.4), ('Detail', 0), ('Vector', geo.outputs['Position'])).outputs[0]))
    ior = node('Math', (0, geo.outputs['Backfacing']), (1, -.8333), (2, 1.5), operation='MULTIPLY_ADD'); F = node('Fresnel', ('IOR', ior.outputs[0]), ('Normal', wave.outputs[0])).outputs[0]
    two = node('Math', (0, node('Math', (0, F), (1, 4.), operation='MULTIPLY').outputs[0]), (1, node('Math', (0, F), (1, 3.), (2, 1.), operation='MULTIPLY_ADD').outputs[0]), operation='DIVIDE')      # four faces: 4F / (1 + 3F)
    mix = node('MixShader', (0, two.outputs[0]), (1, node('BsdfTransparent', (0, (.90, .92, .91, 1))).outputs[0]), (2, node('BsdfGlossy', ('Roughness', .01), ('Normal', wave.outputs[0])).outputs[0])); node('OutputMaterial', (0, mix.outputs[0]), target='CYCLES', is_active_output=False); return m

def dress(M):
    """Add the shops' own materials to those of east_paint.materials(); paint the sheets if this file has changed."""
    f = tex.TEX / 'keys_goods.txt'; key = hashlib.md5((inspect.getsource(burger) + inspect.getsource(fries) + inspect.getsource(cup) + inspect.getsource(sheet) + inspect.getsource(papers)).encode()).hexdigest()
    if not (tex.TEX / 'goods_c.webp').exists() or not (tex.TEX / 'paper_c.webp').exists() or not f.exists() or f.read_text() != key: sheet(); papers(); f.write_text(key)
    M['paper'] = mats._material('paper', img='paper', rough=.85, tint=True, tex=tex.TEX); M['bluegreen'] = mats._material('bluegreen', (.004, .022, .024), .34)      # closed fronts of the S block and the side streets: the green of N22-27 a step darker and bluer (18, 208)
    M['goods'] = mats._material('goods', img='goods', rough=.55, tint=True, tex=tex.TEX); t = M['goods'].node_tree; I = t.nodes['Principled BSDF'].inputs; t.links.new(next(n for n in t.nodes if n.type == 'TEX_IMAGE').outputs[0], I['Emission Color']); I['Emission Strength'].default_value = GLOW
    M['shopglass'] = glass(); M['shopglass_shade'] = glass('shopglass_shade', .35)      # north front and side streets: the walk has one mirror picture for the whole row, the sunny square, far too bright for panes that face shaded walls
    M['oldwhite'] = mats._material('oldwhite', (.47, .455, .41), .55)
    for name in ('stock', 'rooms'):      # rendered pictures that hold their own light (east_stock.py): shown as glow of strength 1, hardly lit by the walk, no sheen; 'stock' is cut out by its alpha
        m = M[name] = mats._material(name, img=name, rough=1, tint=True, tex=tex.TEX); t = m.node_tree; I = t.nodes['Principled BSDF'].inputs; im = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); t.links.new(im.outputs[0], I['Emission Color']); I['Emission Strength'].default_value = 1; I['Specular IOR Level'].default_value = 0
        if name == 'stock': im.image.alpha_mode = 'CHANNEL_PACKED'; g = t.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; t.links.new(im.outputs['Alpha'], g.inputs[0]); t.links.new(g.outputs[0], I['Alpha'])
    return M

# ---------------------------------------------------------------- pictures in the mesh
def pic(m, name, pts, k=.8, part=(0, 0, 1, 1)):
    """Picture on four corners, from bottom left round to top left; part: which piece of it; k: how much daylight it throws back."""
    x, y, w, h = CELL[name]; a, b, c, d = part; e = .75; u0, u1, v0, v1 = (x + max(a * w, e)) / SIZE, (x + min(c * w, w - e)) / SIZE, (y + max(b * h, e)) / SIZE, (y + min(d * h, h - e)) / SIZE; m.add(pts, [[0, 1, 2, 3]], 'goods', tint=(k,) * 3, uv=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def flat(m, name, o, y0, y1, z0, z1, k=.8, part=(0, 0, 1, 1)): pic(m, name, [(o, y0, z0), (o, y1, z0), (o, y1, z1), (o, y0, z1)], k, part)
def inside(m, op, kind, at=0., depth=2.6, ceil='warm', floor='wood', k=.07, foot=None):
    """Room behind one opening: back and side walls from the sheet, floor, ceiling at 3.1 m, a dark header above it. at: metres along the picture where the back wall starts."""
    y, w, top, *_ = op; a, b, p, q, z0, z1 = -.355, -.355 - depth, y - w / 2 - .18, y + w / 2 + .18, G + .02 if foot is None else foot, min(CEIL, top); up = (z1 - G) / 3.
    def side(c, d, s, L): s %= 8 - L; pic(m, kind, [(*c, z0), (*d, z0), (*d, z1), (*c, z1)], k, (s / 8, 0, (s + L) / 8, up))
    side((b, p), (b, q), at, q - p); side((a, p), (b, p), at + 3, depth); side((b, q), (a, q), at + 5.3, depth)
    pic(m, floor, [(*c, z0 + .004) for c in ((a, p), (a, q), (b, q), (b, p))], .25); pic(m, ceil, [(b, p, z1), (b, q, z1), (a, q, z1), (a, p, z1)], k)
    if top > z1: m.add([(a - .02, p, z1), (a - .02, q, z1), (a - .02, q, top + .03), (a - .02, p, top + .03)], [[0, 1, 2, 3]], 'matte', tint=(.022, .021, .020))
def tee(m, o, y, z, s, i, g, k=.003):
    """Rendered T-shirt i (east_stock.tees) on a card that bows and hangs a little askew; y, z: lower left corner, s: its width."""
    e, u, v = g.uniform(-.03, .03), (i * TEES + 1.5) / 4096, (TEE_AT + 1.5) / 4096; d = (TEES - 3) / 4096; X = (0, .33, .67, 1); y, z, s = y - .05 * s, z - .05 * s, 1.1 * s      # the picture leaves a rim round the shirt
    m.add([(o + .02 * math.sin(math.pi * a) + g.uniform(0, .008), y + s * a + e * b * s, z + s * b - e * a * s) for b in (0, 1) for a in X], [[j, j + 1, j + 5, j + 4] for j in range(3)], 'stock', True, (k,) * 3, [(u + d * a, v + d * b) for b in (0, 1) for a in X])

def proj(w, x, t, z):
    """Where the camera of east_stock.py sees a point x across, t behind the wall face, z up: its place in the picture (0..1)."""
    Wf, Hf = frame(w); s = DCAM / (DCAM + t); zc = ZB + Hf / 2; return .5 + x * s / Wf, (zc + (z - zc) * s - ZB) / Hf
def stocked(m, op, key, k=.003):
    """Room and goods of one opening from the rendered sheets. The room picture lies on a real box, cut into small fields so that it keeps its perspective (a picture stretched over one large trapezoid bends at its diagonal: zigzag shadows on the floor); the two layers of goods stand as cut-out cards at their depth, so they shift against the room as one walks past."""
    y, w, top, *_ = op; n = KEYS.index(key); kind = STOCKED[key[:3]][int(key[3])]; tb = .355 + DEPTH.get(key, 2.6); a = w / 2 + .18; z0, z1 = G + .02, CEIL; cx, cy = n % 8 * CW, n // 8 * CH; e = 1.5
    def face(pts, mat, high, row=0): m.add([(-t, y + x, z) for x, t, z in pts], [[0, 1, 2, 3]], mat, tint=(k,) * 3, uv=[((cx + min(max(u * CW, e), CW - e)) / 4096, (cy + row * CH + min(max(v * CH, e), CH - e)) / high) for u, v in (proj(w, *q) for q in pts)])
    face([(-a, tb, z0), (a, tb, z0), (a, tb, z1), (-a, tb, z1)], 'rooms', 2048)
    def side(p, q, n, across):      # from the edge p to the edge q (each x, z), n fields towards the back
        T = [.355 + (tb - .355) * (i / n) ** 1.4 for i in range(n + 1)]; E = [(p[0] + (q[0] - p[0]) * i / across, p[1] + (q[1] - p[1]) * i / across) for i in range(across + 1)]
        for t0, t1 in zip(T, T[1:]):
            for (x0, h0), (x1, h1) in zip(E, E[1:]): face([(x0, t0, h0), (x1, t0, h1), (x1, t1, h1), (x0, t1, h0)], 'rooms', 2048)
    side((-a, z0), (a, z0), 12, 8); side((a, z1), (-a, z1), 6, 4); side((-a, z1), (-a, z0), 8, 4); side((a, z0), (a, z1), 8, 4)      # floor, ceiling, walls
    for j, t in enumerate(LAYERS[kind]):
        if t < tb - .08: face([(-a, t, z0), (a, t, z0), (a, t, z1), (-a, t, z1)], 'stock', 4096, 2 * j)
    if top > z1: m.add([(-.375, y - a, z1), (-.375, y + a, z1), (-.375, y + a, top + .03), (-.375, y - a, top + .03)], [[0, 1, 2, 3]], 'matte', tint=(.022, .021, .020))
