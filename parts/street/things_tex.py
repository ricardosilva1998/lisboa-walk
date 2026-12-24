# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One atlas for the small street things: an invented advertisement, a city map, posters, the metro cube face.
uv run --with numpy --with pillow python parts/street/things_tex.py"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tex import T, S, noise, save, normal

W, H = 2048, 2048
CELLS = {'ad': (0, 0, 384, 560), 'map': (384, 0, 384, 560), 'metro': (768, 0, 188, 256), 'station': (768, 256, 224, 224),
         'post0': (0, 560, 256, 384), 'post1': (256, 560, 256, 384), 'post2': (512, 560, 256, 384), 'post3': (768, 560, 256, 384),
         'way': (1024, 0, 360, 704), 'plate': (1032, 712, 128, 152), 'board': (1176, 712, 192, 264),
         'totem': (1408, 0, 640, 424), 'band': (1408, 432, 640, 80), 'post4': (1400, 810, 150, 208), 'post5': (1556, 810, 150, 208),
         'dface': (0, 1024, 384, 128), 'brush': (400, 1024, 128, 128), 'foot': (544, 1024, 256, 256), 'steel': (816, 1024, 128, 256), 'scraps': (960, 1024, 256, 256),
         'conc': (0, 1160, 384, 256), 'cab': (0, 1440, 512, 256), 'terra': (528, 1296, 768, 544), 'leafL': (1312, 1024, 240, 660), 'leafR': (1568, 1024, 240, 660),
         'bdoor': (1824, 1024, 192, 256), 'inside': (1824, 1296, 192, 384), 'nums': (0, 1968, 1280, 64),
         'edge': (0, 1712, 256, 32), 'lockp': (416, 1712, 64, 112), 'plinth': (272, 1848, 128, 96), 'lid': (0, 1848, 256, 64), 'sill': (0, 1760, 256, 64), 'flange': (272, 1712, 128, 128), 'hyd': (1712, 560, 256, 192), 'leafback': (1712, 768, 192, 256)}
STONE = {'v0': (0, 0, 341, 420), 'v1': (341, 0, 341, 420), 'v2': (682, 0, 341, 420), 'plain': (0, 420, 341, 420), 'stain': (341, 420, 341, 420),
         'post': (682, 420, 341, 420), 'cope': (0, 840, 1024, 112), 'step': (0, 952, 512, 72), 'riser': (512, 952, 512, 72)}                  # their own texture, about 400 px/m
r = np.random.default_rng(12)
def font(size, bold=True): return ImageFont.truetype(S + ('Arial Bold.ttf' if bold else 'Arial.ttf'), size)
WORDS = 'Baixa Chiado Castelo Teatro Alfama Rossio Carmo Sé Mouraria museu jardim praça centro rio metro'.split()
def lines(d, x, y, w, n, col, gap=11, h=4):
    """Rows of small print in real short words: bars read as fake from 2 m"""
    f = font(max(9, int(h * 2.4)))
    for i in range(n):
        row = str(r.choice(WORDS))
        while f.getlength(row) > w: row = row[:-1]
        while True:
            more = f'{row} · {r.choice([v for v in WORDS if not row.endswith(v)])}'
            if f.getlength(more) > w: break
            row = more
        d.text((x, y + i * gap - 2), row, font=f, fill=col)
def centred(d, cx, y, text, size, col): f = font(size); d.text((cx - d.textlength(text, font=f) / 2, y), text, font=f, fill=col)

def soft(im, col, blur, draw):
    """Paint through a mask: draw(ImageDraw) on a blank, blurred, then laid on in the colour"""
    m = Image.new('L', im.size); draw(ImageDraw.Draw(m)); im.paste(col, (0, 0), m.filter(ImageFilter.GaussianBlur(blur)))
def ad(im, d, w, h):                                                        # a summer fair that does not exist, pale pink, a painted picture above (1193)
    d.rectangle((0, 0, w, h), fill=(216, 192, 196))
    for y in range(16, 230): t = (y - 16) / 214; d.line([(0, y), (w, y)], fill=(int(226 + 16 * t), int(208 + 6 * t), int(208 - 22 * t)))   # a pale day sky
    soft(im, (255, 236, 176), 7, lambda m: m.ellipse((266, 62, 318, 114), fill=240))
    x = 0
    while x < w:                                                              # house fronts with lit windows
        a, top = int(r.uniform(34, 62)), int(r.uniform(86, 132)); col = [(166, 92, 82), (188, 138, 96), (120, 96, 126), (196, 160, 130), (134, 70, 66)][int(r.integers(5))]
        d.polygon([(x, top), (x + a / 2, top - 14), (x + a, top), (x + a, 186), (x, 186)], fill=col)
        for wx in range(x + 7, x + a - 9, 13):
            for wy in range(top + 8, 164, 19): d.rectangle((wx, wy, wx + 6, wy + 10), fill=(248, 214, 146) if r.random() < .4 else (78, 54, 62))
        x += a
    for k in range(3):                                                        # striped stalls
        x0 = 20 + k * 122; d.rectangle((x0 + 6, 176, x0 + 94, 216), fill=(92, 62, 54))
        for n in range(6): d.polygon([(x0 + n * 17, 158), (x0 + n * 17 + 17, 158), (x0 + n * 17 + 15, 178), (x0 + n * 17 - 2, 178)], fill=(178, 58, 52) if n % 2 else (238, 228, 208))
    for _ in range(46):                                                       # people, small: a head on shoulders
        x, y = r.uniform(4, w - 4), r.uniform(188, 214); c = [(48, 36, 50), (112, 58, 52), (62, 72, 104), (150, 84, 60)][int(r.integers(4))]
        d.ellipse((x - 3.5, y - 10, x + 3.5, y - 3), fill=(182, 130, 104)); d.rounded_rectangle((x - 6, y - 3, x + 6, 232), 5, fill=c)
    for x0, y0 in ((0, 48), (192, 52)):                                       # strings of lights
        for k in range(17): x, y = x0 + k * 12, y0 + 18 * math.sin(k / 16 * math.pi); d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 232, 160))
    im.paste(im.crop((0, 16, w, 230)).filter(ImageFilter.GaussianBlur(.8)), (0, 16))
    centred(d, w / 2, 292, 'FEIRA DE VERÃO', 40, (112, 30, 56))
    for y0, big, small in ((352, 'Música e petiscos', 'no coração da cidade'), (408, '12 — 28 julho', 'todos os dias, 11h – 23h'), (464, 'Entrada livre', 'artesanato · jogos · livros')):
        d.rectangle((22, y0, w - 50, y0 + 50), fill=(244, 240, 238)); d.text((32, y0 + 3), big, font=font(24), fill=(44, 34, 58)); d.text((32, y0 + 30), small, font=font(15, False), fill=(60, 56, 66))
    d.ellipse((w - 53, 368, w - 13, 408), fill=(196, 44, 56)); centred(d, w - 33, 381, 'grátis', 11, (255, 244, 236))                # a badge
    d.ellipse((w - 46, 466, w - 10, 502), outline=(112, 30, 56), width=3)                                                          # the fair's own mark
    for k in range(3): d.arc((w - 40, 472 + 7 * k, w - 28, 484 + 7 * k), 200, 340, fill=(112, 30, 56), width=2); d.arc((w - 28, 472 + 7 * k, w - 16, 484 + 7 * k), 20, 160, fill=(112, 30, 56), width=2)
    for x, a, head, rows in ((16, 172, 'AVISO', ('a feira abre às onze', 'entrada pela praça', 'sem carros na rua')), (198, 170, 'PROGRAMA', ('12h  mercado aberto', '17h  concerto', '21h  baile na praça'))):
        d.polygon([(x, 236), (x + a, 232), (x + a + 2, 284), (x + 3, 287)], fill=(250, 248, 240)); d.text((x + 10, 236), head, font=font(13), fill=(30, 30, 40))
        for k, t in enumerate(rows): d.text((x + 10, 249 + 10 * k), t, font=font(10, False), fill=(60, 60, 70))
    d.rectangle((0, 0, w, 16), fill=(62, 46, 40)); d.rectangle((0, h - 24, w, h), fill=(62, 46, 40))        # the paper stops short of the pane
def map_(d, w, h):                                                          # the real lie of the streets round the square, drawn simply; north up
    q = np.random.default_rng(91); ground, road, block, block2 = (232, 228, 218), (255, 253, 248), (212, 198, 176), (198, 182, 160)
    d.rectangle((0, 0, w, h), fill=ground); d.rectangle((0, 0, w, 44), fill=(58, 62, 66)); centred(d, w / 2, 9, 'ROSSIO · BAIXA', 24, (240, 240, 236))
    def quad(x0, y0, x1, y1): d.polygon([(x0 + q.uniform(-1, 1), y0), (x1, y0 + q.uniform(-1, 1)), (x1 + q.uniform(-1, 1), y1), (x0, y1 + q.uniform(-1, 1))], fill=block if q.random() < .6 else block2)
    for x0 in range(128, 262, 27):                                            # the Baixa: a regular grid from the square to the river
        for y0 in range(196, 392, 33): quad(x0, y0, x0 + 20, y0 + 26)
    for x0, x1 in ((6, 116), (270, 378)):                                     # the hills on both sides: irregular lanes
        for _ in range(95):
            x, y = q.uniform(x0, x1 - 26), q.uniform(52, 378); a, b = q.uniform(12, 30), q.uniform(10, 24); t = q.uniform(-.5, .5); c, sn = math.cos(t), math.sin(t)
            d.polygon([(x + u * c - v * sn, y + u * sn + v * c) for u, v in ((0, 0), (a, 0), (a * q.uniform(.7, 1), b), (0, b))], fill=block if q.random() < .6 else block2, outline=ground)
    for y0 in range(56, 190, 33):                                             # blocks round the squares, no white void
        for x0 in (122, 214, 241):
            if not (x0 > 200 and 96 < y0 < 160): quad(x0, y0, x0 + (25 if x0 == 122 else 23), y0 + 27)
    for x0 in (174,): quad(x0, 56, x0 + 34, 86)
    for x in (151, 178, 205, 232): d.rectangle((x - 4, 194, x + 4, 392), fill=road)      # the four long streets of the grid
    d.rectangle((152, 92, 212, 190), fill=(246, 236, 206), outline=(170, 150, 110))                 # Rossio
    d.rectangle((222, 112, 266, 164), fill=(246, 236, 206), outline=(170, 150, 110))                # Figueira
    d.polygon([(132, 50), (148, 50), (168, 90), (152, 90)], fill=(176, 196, 152))                   # the avenue's trees
    d.rectangle((130, 394, 250, 428), fill=(246, 236, 206), outline=(170, 150, 110))                # Comércio
    d.polygon([(0, 434), (w, 426), (w, 500), (0, 500)], fill=(158, 192, 210))
    for t, x, y in (('Restauradores', 62, 56), ('Rossio', 162, 132), ('Figueira', 224, 132), ('Comércio', 160, 405), ('Rio Tejo', 250, 462), ('Chiado', 40, 268), ('Castelo', 306, 196),
                    ('Carmo', 76, 208), ('Alfama', 312, 340), ('São Domingos', 214, 96), ('Rua do Amparo', 214, 176)):
        d.text((x, y), t, font=font(11), fill=(56, 52, 60), stroke_width=2, stroke_fill=(248, 246, 238))
    for t, x, y in (('Rua do Ouro', 151, 232), ('Sapateiros', 178, 262), ('Rua Augusta', 205, 228), ('Rua da Prata', 232, 232)):      # each in its own street, south from the square
        im_ = Image.new('L', (90, 11)); ImageDraw.Draw(im_).text((0, 0), t, font=font(9), fill=255); d.bitmap((x - 5, y), im_.rotate(90, expand=True), fill=(56, 52, 60))
    d.ellipse((186, 165, 200, 179), fill=(190, 40, 40), outline=(255, 255, 255), width=2); d.text((108, 166), 'você está aqui', font=font(10), fill=(150, 30, 36), stroke_width=2, stroke_fill=(255, 255, 255))
    d.polygon([(352, 56), (360, 80), (352, 74), (344, 80)], fill=(40, 40, 48)); centred(d, 352, 82, 'N', 14, (40, 40, 48))
    d.rectangle((16, 444, 66, 449), fill=(40, 40, 48)); d.rectangle((66, 444, 116, 449), fill=(250, 250, 250), outline=(40, 40, 48)); d.text((16, 452), '0        100       200 m', font=font(9), fill=(30, 40, 50))
    for k, t in enumerate(('1  Praça do Rossio', '2  Praça da Figueira', '3  Arco do Bandeira', '4  Elevador', '5  Estação', '6  Teatro')):
        d.text((16 + 190 * (k // 3), 506 + 16 * (k % 3)), t, font=font(12, False), fill=(50, 50, 56))
    for n, x, y in ((1, 196, 120), (2, 244, 156), (3, 178, 192), (4, 118, 250), (5, 118, 112), (6, 176, 78)): d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(44, 74, 120)); centred(d, x, y - 7, str(n), 10, (255, 255, 255))
def metro(d, w, h):                                                         # our own letter, not the operator's mark
    d.rectangle((0, 0, w, h), fill=(196, 34, 38)); centred(d, w / 2, 34, 'metro', 46, (246, 244, 240))
    d.line([(36, 206), (50, 120), (94, 176), (138, 120), (152, 206)], fill=(246, 244, 240), width=23, joint='curve')
def station(d, w, h):                                                       # the pale plate on the metro post: a faint line map of our own (010)
    d.rectangle((0, 0, w, h), fill=(158, 196, 190)); ink = (30, 60, 66); centred(d, w / 2, 14, 'ROSSIO', 22, ink)
    for col, pts in (((196, 80, 70), [(20, 180), (70, 140), (120, 132), (150, 80), (204, 60)]), ((70, 110, 170), [(30, 60), (80, 100), (120, 132), (130, 180), (190, 200)]), ((90, 140, 80), [(100, 48), (112, 100), (120, 132), (80, 170), (60, 204)])):
        d.line(pts, fill=col, width=4, joint='curve')
        for x, y in pts[1:-1]: d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(240, 240, 232), outline=ink)
    for t, x, y in (('Baixa', 128, 140), ('Chiado', 30, 108), ('Castelo', 150, 92), ('Teatro', 140, 178), ('Carmo', 34, 182)): d.text((x, y), t, font=font(12, False), fill=ink)
    for x in (10, w - 10):
        for y in (10, h - 10): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(120, 124, 126), outline=(60, 64, 66)); d.line([(x - 3, y + 2), (x + 3, y - 2)], fill=(60, 64, 66), width=1)
    for _ in range(12): x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(-30, 30), y + r.uniform(-8, 8))], fill=(196, 214, 210), width=1)
def cab(im, d, w, h):                                                       # light grey paint flaking off in irregular patches, thickest along door edges, under the lid and low down (018)
    yy, xx = np.mgrid[0:h, 0:w]; edge_x = np.min([np.abs(xx - w * u) for u in (0, .337, .679, .701, 1)], axis=0)      # door edges
    near = np.maximum(np.exp(-edge_x / 12), np.maximum(np.clip((yy - h * .62) / (h * .3), 0, 1), np.exp(-yy / 12))) * np.clip(noise((h, w), 72, 50) + .9, 0, 1)
    n = .66 * noise((h, w), 66, 52) + .34 * noise((h, w), 67, 18) + .12 * noise((h, w), 68, 6) + 3.2 * near
    mask = (n > np.quantile(n, .84)) & ((yy < h * .75) | (noise((h, w), 73, 40) > .2)); low = mask & ~np.roll(mask, -2, 0)                # the lower side of each patch casts a thin line
    a = np.array((172, 172, 167), float) + (noise((h, w), 69, 60) * 2.5 + noise((h, w), 70, 2.5) * 1.6)[..., None]
    a[mask] = a[mask] + np.array((14, 14, 12), float); a[low] = (148, 146, 138)
    G = 10; J = np.random.default_rng(74).uniform(0, G, (h // G + 3, w // G + 3, 2)); d1 = d2 = np.full((h, w), 1e9)      # the crack net: borders of jittered cells, 3 to 4 cm
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            gx, gy = xx // G + i, yy // G + j; dd = np.hypot(xx - gx * G - J[gy + 1, gx + 1, 0], yy - gy * G - J[gy + 1, gx + 1, 1])
            d1, d2 = np.minimum(d1, dd), np.where(dd < d1, d1, np.minimum(d2, dd))
    crack = (d2 - d1 < .9) & (yy < h * .75) & (noise((h, w), 75, 30) > .2); a[crack] = a[crack] * .93
    a = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.5)), np.uint8); im.paste(Image.fromarray(a))
def poster(i):                                                              # six designs, none of one template
    def draw(im, d, w, h):
        k = w / 256
        def text(y, s, size, col, x=None, bold=True):
            size = int(size * k)
            while font(size, bold).getlength(s) > w * .9: size -= 1
            f = font(size, bold); d.text((x * k if x else (w - f.getlength(s)) / 2, y * k), s, font=f, fill=col)
        def small(y, n, col): lines(d, 20 * k, y * k, w - 40 * k, n, col, int(12 * k + 1), max(3, int(4 * k)))
        if i == 0:                                                            # a street party, painted night skyline and lights
            d.rectangle((0, 0, w, h), fill=(34, 34, 66))
            soft(im, (150, 74, 100), 30, lambda m: m.rectangle((0, 120 * k, w, 220 * k), fill=255))
            for x in range(0, 256, 22):
                t = 186 - 36 * math.sin(math.pi * x / 270) + r.uniform(-7, 7)
                soft(im, (24, 20, 34), 1, lambda m: m.rectangle((x * k, t * k, (x + 21) * k, 226 * k), fill=255))
                soft(im, (112, 48, 56), 1, lambda m: m.polygon([(x * k, t * k), ((x + 10.5) * k, (t - 10) * k), ((x + 21) * k, t * k)], fill=255))
                soft(im, (246, 196, 96), .8, lambda m: [m.rectangle(((x + 4 + 8 * a) * k, (t + 6 + 11 * b) * k, (x + 8 + 8 * a) * k, (t + 11 + 11 * b) * k), fill=int(r.choice([0, 255]))) for a in range(2) for b in range(2)])
            for j in range(34): x, y = j * 8 * k, (60 + 26 * math.sin(j * .37)) * k; soft(im, (255, 214, 120), 1.6, lambda m: m.ellipse((x - 4 * k, y - 4 * k, x + 4 * k, y + 4 * k), fill=255))
            text(230, 'FESTA NA', 42, (244, 240, 230)); text(276, 'CALÇADA', 52, (244, 200, 70)); text(338, 'sábado 11 junho · 18h', 16, (210, 206, 200), bold=False); small(358, 2, (170, 168, 180))
        elif i == 1:                                                          # jazz
            d.rectangle((0, 0, w, h), fill=(224, 204, 62)); d.pieslice((-60 * k, 182 * k, 236 * k, 434 * k), 270, 90, fill=(32, 30, 40)); d.ellipse((40 * k, 248 * k, 140 * k, 348 * k), fill=(196, 52, 80))
            text(12, 'JAZZ', 76, (32, 30, 40), 20); text(98, 'NO LARGO', 28, (32, 30, 40), 22); small(132, 3, (60, 54, 40)); text(352, '21 maio · entrada livre', 17, (32, 30, 40), 20, False)
        elif i == 2:                                                          # theatre
            d.rectangle((0, 0, w, h), fill=(232, 228, 216)); d.rectangle((24 * k, 24 * k, w - 24 * k, 232 * k), fill=(96, 34, 40))
            for x in range(34, 222, 26): soft(im, (134, 52, 56), 3, lambda m: m.polygon([(x * k, 24 * k), ((x + 14) * k, 24 * k), ((x + 4) * k, 232 * k), ((x - 8) * k, 232 * k)], fill=255))
            soft(im, (240, 226, 196), 9, lambda m: m.ellipse((92 * k, 80 * k, 164 * k, 180 * k), fill=235))
            text(244, 'A Varanda', 40, (32, 30, 36)); text(292, 'teatro em três atos', 20, (90, 80, 76), bold=False); text(318, '3 — 9 julho, 21h30', 19, (96, 34, 40)); small(344, 3, (96, 90, 84))
        elif i == 3:                                                          # a market, a painted stall
            d.rectangle((0, 0, w, h), fill=(62, 96, 84)); d.rectangle((0, 62 * k, w, 112 * k), fill=(196, 90, 62))
            for x in range(6): soft(im, (232, 224, 204) if x % 2 else (176, 78, 56), 1, lambda m: m.pieslice((x * 43 * k, 90 * k, (x * 43 + 43) * k, 134 * k), 0, 180, fill=255))
            soft(im, (120, 84, 54), 2, lambda m: m.rectangle((24 * k, 236 * k, 232 * k, 292 * k), fill=255))
            for _ in range(130):
                x, y = r.uniform(34, 222), r.uniform(196, 262); q = r.uniform(7, 15); col = [(222, 122, 48), (196, 56, 48), (148, 170, 60), (230, 190, 60), (110, 50, 90)][int(r.integers(5))]
                soft(im, col, 1, lambda m: m.ellipse(((x - q) * k, (y - q) * k, (x + q) * k, (y + q) * k), fill=255)); soft(im, (252, 236, 210), 2, lambda m: m.ellipse(((x - q * .5) * k, (y - q * .6) * k, (x - q * .1) * k, (y - q * .2) * k), fill=190))
            text(16, 'MERCADO', 40, (240, 236, 224)); text(300, 'de produtores', 30, (240, 236, 224)); text(336, 'todos os sábados', 19, (214, 220, 200), bold=False); small(358, 2, (170, 190, 170))
        elif i == 4:                                                          # a talk, typed
            d.rectangle((0, 0, w, h), fill=(214, 120, 140)); text(24, 'CONVERSAS', 40, (50, 20, 40)); text(72, 'sobre a cidade', 30, (50, 20, 40), bold=False)
            for j, s in enumerate(('quem vive na Baixa?', 'habitação e comércio', 'com moradores e', 'lojistas do bairro', 'quinta, 19h', 'sala da junta')): text(150 + j * 34, s, 22, (250, 240, 236), 22, False)
        else:                                                                 # a lost cat
            d.rectangle((0, 0, w, h), fill=(236, 234, 228)); text(16, 'PERDEU-SE', 46, (30, 30, 34)); d.ellipse((64 * k, 110 * k, 192 * k, 236 * k), fill=(96, 84, 74))
            d.polygon([(72 * k, 140 * k), (80 * k, 84 * k), (118 * k, 116 * k)], fill=(96, 84, 74)); d.polygon([(138 * k, 116 * k), (176 * k, 84 * k), (184 * k, 140 * k)], fill=(96, 84, 74))
            for x in (100, 156): d.ellipse(((x - 9) * k, 150 * k, (x + 9) * k, 170 * k), fill=(206, 180, 90))
            text(254, 'gato tigrado, muito meigo', 20, (30, 30, 34), bold=False); text(288, 'responde por Farrusco', 20, (30, 30, 34), bold=False); text(340, 'obrigado!', 28, (160, 40, 44))
        a = np.asarray(im, float); wr = noise((h, w), 50 + i, 18); wr = np.clip(1 + .011 * (wr - np.roll(wr, 3, 1)) * 3, .975, 1.02)      # wrinkles, a few long folds, and faded by the sun
        yy, xx = np.mgrid[0:h, 0:w]
        for n_ in range(3):
            off = (yy - h * (.22 + .29 * n_) - (xx - w / 2) * .12 * (n_ - 1)); wr = wr * (1 + .07 * np.exp(-(off / 2.5) ** 2) - .06 * np.exp(-((off - 4) / 3) ** 2))
        im.paste(Image.fromarray(np.clip(a * wr[..., None] * .88 + 24, 0, 255).astype(np.uint8)))
    return draw
def vertical(size, text, col, bg, bold=False):
    f = font(size, bold); im = Image.new('RGB', (int(f.getlength(text)) + 4, int(size * 1.3)), bg); ImageDraw.Draw(im).text((2, 0), text, font=f, fill=col); return im.rotate(90, expand=True)
def totem(im, d, w, h):                                                     # the white part unrolled: almost empty, the name running up (017)
    bg = (232, 236, 238); d.rectangle((0, 0, w, h), fill=bg)
    for x0 in (60, 380):                                                      # once on each side of the post
        name = vertical(22, 'Praça do Rossio', (120, 118, 116), bg); im.paste(name.resize((name.width, 122), Image.LANCZOS), (x0, 41))
        d.rectangle((x0 + 46, 60, x0 + 106, 260), fill=(214, 220, 222))
        for k in range(6): d.line([(x0 + 50, 76 + k * 30), (x0 + 102, 90 + k * 30 - 40 * (k % 3))], fill=(238, 241, 242), width=3)
        d.ellipse((x0 + 70, 150, x0 + 80, 160), fill=(150, 196, 40))
    for x0 in (200, 520):                                                     # round the sides: a few short level words, a line drawing, a thin strip (017)
        for k, t in enumerate(('partilha', 'pedala', 'vai longe')): centred(d, x0 + 50, 58 + 34 * k, t, 27, (178, 208, 128))
        for cx in (x0 + 26, x0 + 74): d.ellipse((cx - 16, 190, cx + 16, 222), outline=(150, 156, 156), width=1)
        d.line([(x0 + 26, 206), (x0 + 44, 182), (x0 + 74, 206), (x0 + 50, 206), (x0 + 44, 182), (x0 + 66, 180)], fill=(150, 156, 156), width=1)
        d.rectangle((x0 - 12, 300, x0 + 112, 314), fill=(150, 185, 90)); lines(d, x0 - 12, 321, 124, 1, (150, 154, 156), 9, 3)
    for x in (100, 383): d.line([(x, 0), (x, h)], fill=(150, 156, 160), width=1)      # panel seams beside the studs
    for x0 in (90, 410):
        for _ in range(7): x, y = x0 + r.uniform(0, 60), r.uniform(h - 90, h - 30); d.line([(x, y), (x + r.uniform(-14, 14), y + r.uniform(-9, 9))], fill=(120, 122, 122), width=1)
    for _ in range(60): x, y = r.uniform(0, w), h - r.uniform(0, 1) ** 2 * 120; d.point((x, y), fill=(96, 96, 92))
def band(d, w, h):                                                          # our own name and station number
    d.rectangle((0, 0, w, h), fill=(165, 210, 45))
    for x0 in (60, 380):
        d.text((x0, 26), 'VAI', font=font(26), fill=(250, 252, 246)); d.ellipse((x0 + 96, 15, x0 + 150, 65), outline=(250, 252, 246), width=2); centred(d, x0 + 123, 32, '223', 16, (250, 252, 246))
SIDE = ((0, .2275), (.10, .2265), (.20, .2245), (.30, .216), (.39, .2045), (.46, .190), (.53, .174), (.61, .150), (.68, .128), (.73, .109), (.77, .091), (.84, .046), (.92, 0))
def way(im, d, w, h):                                                       # 1019's layout with our own words; the head is 0.455 x 0.92 m, 773 x 757 px/m
    bg, ink, red, white = (80, 76, 73), (226, 222, 214), (132, 46, 40), (236, 232, 224); d.rectangle((0, 0, w, h), fill=bg); c = w / 2
    Y = lambda m: 4 + m * 756.5; half = lambda m: float(np.interp(m, [a for a, _ in SIDE], [b for _, b in SIDE]))      # plate half width at a depth below the top
    d.ellipse((c - 36, 24, c + 36, 96), fill=(200, 152, 58)); d.pieslice((c - 36, 24, c + 36, 96), 0, 180, fill=(70, 112, 146)); d.pieslice((c - 23, 39, c + 23, 85), 180, 360, fill=(150, 52, 44)); d.line([(c - 31, 60), (c + 31, 60)], fill=white, width=4)
    f = ImageFont.truetype(S + 'Times New Roman.ttf', 40); d.text((c - d.textlength('LISBOA', font=f) / 2, 92), 'LISBOA', font=f, fill=white); centred(d, c, 133, 'cidade das sete colinas', 14, ink)
    d.rectangle((c - 158, Y(.21), c + 158, Y(.21) + 4), fill=red); centred(d, c, Y(.218), 'Arco do Bandeira', 22, (178, 92, 80))
    def block(text, d0, d1, n):
        words = text.split(); f = font(11, False); step = (d1 - d0) / n
        for i in range(n):
            avail = max(40, (half(d0 + step * (i + 1)) - .02) * 2 * 773.6); row = []
            while words and f.getlength(' '.join(row + [words[0]])) <= avail: row.append(words.pop(0))
            y = Y(d0 + step * i)
            if len(row) < 2 or i == n - 1 or not words: centred_row = ' '.join(row); d.text((c - f.getlength(centred_row) / 2, y), centred_row, font=f, fill=ink); continue
            gap = (avail - sum(f.getlength(t) for t in row)) / (len(row) - 1); x = c - avail / 2
            for t in row: d.text((x, y), t, font=f, fill=ink); x += f.getlength(t) + gap
        assert not words, f'text does not fit the plate: {words}'
    block('Construído no século XVIII, o arco liga a praça à Rua dos Sapateiros. A sua fachada segue o desenho da Baixa reconstruída depois do terramoto de 1755. No alto há um relevo e uma varanda de pedra que olha '
          'sobre o Rossio. Passe por baixo dele para chegar às ruas do comércio, onde ainda há oficinas antigas, pequenas lojas de família, padarias e cafés com esplanada ao fim da tarde, a dois passos da praça e do rio Tejo.', .255, .38, 8)
    y0 = Y(.385); d.polygon([(c - 46, y0 + 26), (c, y0), (c + 46, y0 + 26)], fill=(124, 82, 76)); d.rectangle((c - 43, y0 + 26, c + 43, y0 + 104), fill=(124, 82, 76))
    for k in range(1, 8): d.line([(c - 43, y0 + 26 + 10 * k), (c + 43, y0 + 26 + 10 * k)], fill=(150, 118, 110), width=1)      # thin stone joints
    for k in range(1, 8): d.line([(c - 43 + 11 * k + 5 * (k % 2), y0 + 36), (c - 43 + 11 * k + 5 * (k % 2), y0 + 56)], fill=(150, 118, 110), width=1)
    d.pieslice((c - 11, y0 + 60, c + 11, y0 + 82), 180, 360, fill=bg); d.rectangle((c - 10, y0 + 70, c + 10, y0 + 104), fill=bg)
    for y in (y0 + 34, y0 + 48): d.line([(c - 43, y), (c + 43, y)], fill=(176, 140, 130), width=2)
    for x in (-28, 28): d.line([(c + x, y0 + 48), (c + x, y0 + 104)], fill=(176, 140, 130), width=2)
    block('Built in the eighteenth century, this arch links the square to Rua dos Sapateiros, the old street of the shoemakers. Its front follows the plan of the Baixa, rebuilt after the great earthquake of 1755. '
          'A stone balcony and a carved panel look down on the square. Walk through to find small shops, old cafés and the tailors that still work near by, a short walk from here. In the morning the street fills with deliveries and the smell of fresh bread; by evening the cafés put their tables out and the arch frames the column.', .53, .78, 16)
    y = Y(.79); d.rectangle((c - 19, y, c + 19, y + 10), fill=white); d.rectangle((c - 19, y + 10, c + 19, y + 23), fill=(60, 140, 140)); d.rectangle((c - 19, y + 23, c - 1, y + 48), fill=(128, 44, 40)); d.rectangle((c - 1, y + 23, c + 19, y + 48), fill=(208, 170, 60))
    q = np.random.default_rng(9)
    for row in (0, 1):                                                        # two rows of handwriting that reads as nothing, and a small ring
        x, y = 44 + 6 * row, y0 + 16 + 24 * row
        while x < 122 - 8 * row:
            pts = [(x + q.uniform(-1, 1), y + q.uniform(-2, 2))]
            for k in range(1, 6): pts.append((x + 2.6 * k + q.uniform(-2.5, 2.5), y + q.uniform(-10, 6) if k % 2 else y + q.uniform(-2, 4)))
            d.line(pts, fill=(212, 210, 202), width=2, joint='curve'); x += q.uniform(14, 20)
    d.ellipse((60, y0 + 56, 78, y0 + 74), outline=(212, 210, 202), width=2)
    for x, y, n, a, wd in ((243, y0 + 10, 56, 8, 8), (258, y0 + 26, 34, -10, 6), (272, y0 + 2, 27, 16, 9), (232, y0 + 46, 26, -22, 5)):      # torn strips, none alike, one against the arch
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.polygon([(x + u * ca - v * sa, y + u * sa + v * ca) for u, v in ((0, q.uniform(0, 4)), (wd, 0), (wd - q.uniform(0, 3), n), (wd * .4, n - q.uniform(3, 9)), (-1, n * .55))], fill=(186, 182, 170))
def plate(im, d, w, h):                                                     # the worn ochre plate on some bins (018): loose purple writing with drips, a white scrap upper left
    d.rectangle((0, 0, w, h), fill=(185, 160, 110))
    for _ in range(90): x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(-4, 4), y + r.uniform(-12, 12))], fill=(152, 132, 92), width=1)
    def tag(m):
        m.line([(24, 60), (40, 40), (50, 66), (62, 52), (58, 84), (76, 66), (88, 86), (96, 58), (108, 72)], fill=200, width=4, joint='curve'); m.line([(34, 92), (66, 100), (102, 90)], fill=170, width=3)
        for x, y, n in ((50, 66, 40), (88, 86, 30), (66, 100, 22)): m.line([(x, y), (x + 1, y + n)], fill=150, width=1)
    soft(im, (112, 66, 124), 1, tag)
    d.polygon([(16, 22), (66, 18), (70, 30), (64, 48), (40, 44), (20, 50), (18, 36)], fill=(226, 222, 212))
    for x in (8, w - 8):
        for y in (8, h - 8): d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(120, 112, 90))
def board(d, w, h):                                                         # pale orange panel with a white double line, two fittings, a line near the top (023)
    d.rectangle((0, 0, w, h), fill=(233, 172, 112))
    for q in (16, 26): d.rounded_rectangle((q, q, w - q, h - q), 24, outline=(236, 228, 214), width=4)
    d.line([(30, int(h * .13)), (w - 30, int(h * .13))], fill=(236, 228, 214), width=2)
    for y in (int(h * .38), int(h * .55)):
        x = int(w * .60); d.rounded_rectangle((x, y, x + 14, y + 28), 3, fill=(146, 148, 150), outline=(88, 86, 86), width=2); d.ellipse((x + 4, y + 11, x + 10, y + 17), fill=(70, 70, 72))
def terra(d, w, h):                                                         # the road front of the info box, 2.97 x 2.1 m: faded terracotta, each panel its own tone, joints right through (023)
    base = np.array((176, 108, 82), float)
    for k in range(6): d.rectangle((0, h * k / 6, w, h * (k + 1) / 6), fill=tuple(int(v) for v in base * (.945, 1.035, .975, 1.05, .96, 1.01)[k]))
    for k in range(1, 6):
        x = 0
        while x < w:
            n = r.uniform(30, 160); f = r.choice([1.0, .8, .6, .4]); d.line([(x, h * k / 6), (x + n, h * k / 6)], fill=tuple(int(v) for v in base * (1 - f) + np.array((214, 168, 142)) * f), width=1); x += n
    for _ in range(5200): x, y = r.uniform(0, w), r.uniform(0, h); d.point((x, y), fill=tuple(int(v) for v in base * r.uniform(.88, 1.12)))
    for _ in range(6): x, q = r.uniform(0, w), r.uniform(0, h); d.ellipse((x, q, x + r.uniform(1, 2.5), q + r.uniform(1, 2.5)), fill=(96, 74, 62))
    d.rectangle((556, 46, 594, 58), fill=(236, 234, 228)); d.rectangle((w - 53, h // 2, w - 17, h // 2 + 12), fill=(230, 228, 220))
    for x in (561, 569, 573, 582): d.line([(x, 49), (x + 3, 49)], fill=(70, 60, 56), width=2)
    d.line([(560, 54), (588, 54)], fill=(110, 100, 92), width=1)
    d.rectangle((0, h - 16, w, h), fill=(142, 92, 72))
def spray(im, col, pts, width, seed):
    """A sprayed stroke: smoothed, even, thinner at both ends, edges a few mm soft with a little overspray"""
    q = np.random.default_rng(seed)
    for _ in range(3): pts = [pts[0]] + [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(pts, pts[1:]) for t in (.25, .75)] + [pts[-1]]
    lens = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; total = sum(lens); m = Image.new('L', im.size); md = ImageDraw.Draw(m); s = 0
    for (a, b), n in zip(zip(pts, pts[1:]), lens):
        for k in range(int(n) + 1):
            u = (s + k) / total; rad = width / 2 * min(1, .35 + u / .12, .35 + (1 - u) / .18) * (1 + .34 * math.sin(u * 23 + seed * 2.1)); x, y = a[0] + (b[0] - a[0]) * k / max(n, 1), a[1] + (b[1] - a[1]) * k / max(n, 1)
            md.ellipse((x - rad, y - rad, x + rad, y + rad), fill=255)
        s += n
    core = np.asarray(m.filter(ImageFilter.GaussianBlur(1.1)), float); halo = np.asarray(m.filter(ImageFilter.GaussianBlur(width * .45)), float) * (q.random((im.height, im.width)) < .16)
    im.paste(col, (0, 0), Image.fromarray(np.clip(core + halo * .7, 0, 255).astype(np.uint8)))
def tags(im, seed, specs):
    """Invented spray writing: each tag (x, y, width, height, colour, line) is a few crossing letter-like strokes, none of one shape"""
    q = np.random.default_rng(seed)
    for k, (x, y, a, b, col, wd) in enumerate(specs):
        for j in range(int(q.integers(3, 6))):
            px_, py_ = x + a * j / 4 + q.uniform(-.1, .1) * a, y + q.uniform(-.2, .6) * b; pts = [(px_, py_)]
            for _ in range(int(q.integers(3, 6))): px_ += q.uniform(-.22, .34) * a; py_ = y + q.uniform(-.5, .5) * b; pts.append((px_, py_))
            spray(im, col, pts, wd * q.uniform(.7, 1.25), seed * 31 + 7 * k + j)
def drips(d, seed, xs, col):
    q = np.random.default_rng(seed)
    for x, y in xs: d.line([(x, y), (x + q.uniform(-1, 1), y + q.uniform(24, 62))], fill=col, width=2)
def faded(im, seed, spec):
    old = im.copy(); tags(old, seed, [spec]); im.paste(Image.blend(im, old, .38))
def leafL(im, d, w, h):                                                     # north end door, 0.8 x 2.07 m: black curves crossing, some running off the edge, a thin angular yellow line (023)
    d.rectangle((0, 0, w, h), fill=(152, 74, 36)); ink = (26, 24, 28)
    faded(im, 5, (30, 520, 170, 80, (214, 208, 196), 8))
    soft(im, (116, 72, 120), 26, lambda m: m.ellipse((30, 300, 190, 440), fill=120))
    soft(im, (30, 28, 34), 14, lambda m: m.ellipse((120, 120, 230, 220), fill=80))
    tags(im, 11, [(-16, 300, 190, 210, ink, 11), (110, 210, 170, 150, ink, 8), (24, 120, 120, 90, ink, 6)])
    tags(im, 12, [(60, 450, 150, 60, ink, 4)])
    spray(im, (236, 224, 40), [(-6, 392), (50, 318), (70, 366), (132, 284), (140, 352), (246, 300)], 4, 11)
    tags(im, 13, [(44, 200, 90, 34, (228, 224, 216), 4)])
    drips(d, 14, ((64, 420), (140, 330), (176, 270)), ink)
def leafback(d, w, h):                                                      # an end door seen from the pavement: faint joints, a lock and handle, soft dirt at the foot (188)
    a = np.array((166, 92, 66), float) * (1 + .018 * noise((h, w), 81, 60))[..., None]
    t = np.clip((np.arange(h) - (h - 36)) / 36, 0, 1)[:, None] * np.clip(.7 + .35 * noise((h, w), 82, 14), 0, 1); a = a * (1 - t[..., None] * .4) + np.array((96, 76, 62), float) * t[..., None] * .4
    d._image.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    for k in (.2, .42, .66, .86): d.line([(0, h * k), (w, h * k)], fill=(138, 74, 54), width=1); d.line([(0, h * k + 2), (w, h * k + 2)], fill=(190, 118, 90), width=1)
    y = h * .52; d.rounded_rectangle((16, y - 14, 30, y + 14), 3, fill=(170, 172, 172), outline=(74, 66, 62), width=2); d.rectangle((20, y - 2, 52, y + 3), fill=(52, 46, 44)); d.ellipse((20, y + 5, 26, y + 11), fill=(40, 36, 34))
def leafR(im, d, w, h):                                                     # south end door: a loose white tag on top, a black one under it, thin sharp yellow lines off the edge, violet by the hinge, small white writing low down
    d.rectangle((0, 0, w, h), fill=(146, 70, 34)); ink = (26, 24, 28); white = (232, 230, 224); yellow = (236, 224, 40)
    faded(im, 6, (20, 420, 180, 130, (60, 40, 70), 9))
    soft(im, (112, 76, 128), 30, lambda m: m.ellipse((-30, 200, 130, 380), fill=150)); soft(im, (112, 76, 128), 24, lambda m: m.ellipse((-20, 420, 90, 520), fill=110))
    tags(im, 21, [(20, 250, 200, 170, ink, 10), (60, 330, 150, 110, ink, 7)])
    tags(im, 22, [(36, 110, 170, 80, white, 6)])
    for pts in ([(10, 420), (78, 190), (112, 334), (150, 176), (176, 300), (250, 214)], [(30, 360), (120, 282), (96, 392), (196, 330), (250, 386)], [(70, 440), (150, 300), (168, 420), (248, 320)]):
        spray(im, yellow, pts, 4.5, len(pts) + pts[0][0])
    tags(im, 23, [(46, 505, 140, 26, white, 3), (66, 552, 110, 22, white, 3)])
    drips(d, 24, ((90, 400), (160, 360), (60, 180)), ink)
def bdoor(d, w, h):                                                         # the two grey-brown doors to the pavement: fine upright lines, soft dirt low down, a few broad worn patches (188)
    d.rectangle((0, 0, w, h), fill=(98, 80, 68))
    for x in range(3, w, 5): d.line([(x + r.uniform(-1, 1), 0), (x, h)], fill=tuple(int(v) for v in np.array((98, 80, 68)) * r.uniform(.9, 1.1)), width=1)
    a = np.asarray(d._image, float); t = np.clip((np.arange(h) - (h - 34)) / 34, 0, 1)[:, None] * np.clip(.7 + .35 * noise((h, w), 83, 16), 0, 1)
    a = a * (1 - .4 * t[..., None]) + np.array((126, 112, 96), float) * .4 * t[..., None] + (5 * np.clip(noise((h, w), 84, 46) - 1.2, 0, 1))[..., None]
    d._image.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def inside(d, w, h):                                                        # what shows through an open end of the info box: dark brown upright boards (023)
    base = np.array((92, 60, 46), float); x = 0
    while x < w:
        n = int(r.uniform(24, 40)); d.rectangle((x, 0, x + n, h), fill=tuple(int(v) for v in base * r.uniform(.86, 1.14))); d.line([(x, 0), (x, h)], fill=(22, 14, 12), width=3); x += n
    for _ in range(260): x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(-.6, .6), y + r.uniform(6, 30))], fill=tuple(int(v) for v in base * r.uniform(.8, 1.25)), width=1)
    d.rectangle((0, h - 24, w, h), fill=(40, 28, 22))
def brushed(w, h, seed, base=(132, 138, 147)):
    q = np.random.default_rng(seed); a = np.array(base, float) + q.standard_normal((1, w, 1)) * 4.5 + q.standard_normal((h, w, 1)) * 1.5
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def brush(im, d, w, h): im.paste(brushed(w, h, 71))
def dface(im, d, w, h):                                                     # one long face of a dock head, 0.41 x 0.14 m: brushed, lock frame round its hole, a pale disc
    im.paste(brushed(w, h, 72))
    for box in ((0, 0, w, 3), (0, 0, 2, h), (w - 3, 0, w, h)): d.rectangle(box, fill=(192, 197, 203))
    d.rounded_rectangle((34, 14, 144, 114), 8, fill=(206, 209, 212), outline=(122, 126, 130), width=2); d.rectangle((52, 29, 125, 99), fill=(40, 42, 46))
    d.ellipse((238 - 41, 64 - 41, 238 + 41, 64 + 41), fill=(203, 208, 212), outline=(112, 118, 124), width=2)
    for _ in range(26): x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(-16, 16), y + r.uniform(-4, 4))], fill=(168, 172, 176), width=1)
def nums(d, w, h):                                                          # twenty end faces, 0.155 x 0.14 m: cream, a thin ring with the dock's number
    for k in range(20):
        x = 64 * k; yel = r.uniform(0, 1); bg = (int(226 + 8 * yel), int(222 + 2 * yel), int(214 - 36 * yel)); d.rectangle((x, 0, x + 63, h), fill=bg)
        if k not in (6, 17):
            d.ellipse((x + 15, 13, x + 48, 50), outline=(108, 142, 96), width=2); d.ellipse((x + 22, 21, x + 41, 42), fill=(206, 222, 176)); centred(d, x + 32, 24, str(k + 1), 12, (52, 70, 48))
        for _ in range(5): px_, py_ = x + r.uniform(2, 60), r.uniform(2, h - 4); d.point((px_, py_), fill=(130, 126, 110))
def conc(im, d, w, h):                                                      # pale neutral concrete, fine speckle, tyre marks and a few stains (017)
    q = np.random.default_rng(73); a = np.array((162, 162, 160), float) + q.standard_normal((h, w, 1)) * 7; im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    for x in (90, 250): soft(im, (108, 108, 108), 4, lambda m: m.line([(x, 0), (x + 26, h)], fill=110, width=13))
    for _ in range(6): x, y = q.uniform(0, w), q.uniform(0, h); soft(im, (126, 122, 114), 7, lambda m: m.ellipse((x - 14, y - 9, x + 14, y + 9), fill=120))
def foot(im, d, w, h):                                                      # the totem's worn steel foot plate: dark and shiny, streaked, a small rust stain at one corner (1193)
    im.paste(brushed(w, h, 74, (92, 90, 88)))
    for col, n in (((140, 156, 176), 9), ((200, 202, 204), 7), ((132, 96, 68), 3)):
        for _ in range(n): x, y = r.uniform(0, w), r.uniform(0, h); soft(im, col, 3, lambda m: m.line([(x, y), (x + r.uniform(-90, 90), y + r.uniform(-24, 24))], fill=int(r.uniform(90, 180)), width=int(r.uniform(3, 12))))
    soft(im, (140, 92, 56), 10, lambda m: m.ellipse((-14, h - 46, 46, h + 14), fill=55))
def edge(im, d, w, h):                                                      # the plate's edge: plain worn steel, barely warm, long soft changes, a bright upper line
    q = np.random.default_rng(76); a = np.array((138, 132, 126), float) + noise((h, w), 77, 90, 8)[..., None] * 5 + q.standard_normal((h, w, 1)) * 2
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))); d.rectangle((0, 0, w, 3), fill=(188, 186, 182))
def steel(im, d, w, h):                                                     # the front of the totem's post: the head's own pale steel, faint smudges, a little dirt low down
    im.paste(brushed(w, h, 75, (192, 194, 196)))
    a = np.asarray(im, float) * (1 + .13 * np.linspace(0, 1, h)[:, None, None]); im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))      # paler downwards, against the foot's shade
    for _ in range(7): x, y = r.uniform(0, w), r.uniform(0, h); soft(im, (164, 170, 178), 8, lambda m: m.ellipse((x - 12, y - 8, x + 12, y + 8), fill=80))
    soft(im, (170, 162, 150), 8, lambda m: m.rectangle((0, h - 14, w, h + 30), fill=110))
def sill(im, d, w, h):                                                      # a bin's sill: chalky wear in the middle of its top, gone before the corners, fine dark specks (018)
    q = np.random.default_rng(78); x = np.linspace(-1, 1, w)[None, :]; y = np.linspace(1, 0, h)[:, None]      # y 0 at the front edge (image bottom)
    wear = np.clip((.74 - np.abs(x)) / .4, 0, 1) * np.clip((y - .12 - .14 * noise((h, w), 79, 12)) * 3, 0, 1)
    a = np.array((41, 44, 49), float) + wear[..., None] * np.array((104, 104, 104), float); a[(q.random((h, w)) < .16) & (wear > .2)] -= 46
    im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def flange(im, d, w, h):                                                    # a round steel flange: weld ring round the tube, four dark bolts (018)
    d.rectangle((0, 0, w, h), fill=(150, 154, 158)); c = w / 2
    d.ellipse((4, 4, w - 4, h - 4), outline=(112, 116, 120), width=2)
    d.ellipse((c - 38, c - 38, c + 38, c + 38), outline=(116, 118, 120), width=7); d.ellipse((c - 34, c - 34, c + 34, c + 34), outline=(186, 188, 190), width=2)
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)): bx, by = c + x * 37, c + y * 37; d.ellipse((bx - 7, by - 7, bx + 7, by + 7), fill=(56, 56, 60), outline=(196, 196, 198))
def hyd(im, d, w, h):                                                       # the hydrant's paint round and up: crimson, faded on top, dusty below, small chips to the metal
    z = (1 - (np.arange(h) + .5) / h)[:, None] * .75; red = np.array((188, 46, 63), float)
    t = np.clip((z - .6) * 7, 0, 1)[..., None]; a = red * (1 - t) + np.array((206, 84, 89), float) * t
    t = np.clip((.3 - z) * 4, 0, 1)[..., None]; a = a * (1 - t) + np.array((157, 97, 85), float) * t
    a = a + (noise((h, w), 61, 30) * 5 + noise((h, w), 62, 3) * 3)[..., None]; im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
    q = np.random.default_rng(63)
    for _ in range(12):                                                       # chips 5 to 10 mm, sharp, mostly low down and on the cap
        x = q.uniform(0, w); y = h - (q.uniform(.08, .2) if q.random() < .5 else q.uniform(.55, .7)) / .75 * h; a_, b_ = q.uniform(1.4, 2.6), q.uniform(.8, 1.6)
        d.polygon([(x + a_ * math.cos(k) * q.uniform(.5, 1.4), y + b_ * math.sin(k) * q.uniform(.5, 1.4)) for k in np.linspace(0, 6.28, 7)[:-1]], fill=(88, 58, 58))
def plinth(d, w, h):                                                        # the hydrant's stone block: sides below (v up to .5), top above: grain, dirt at the ground, shade under the ring
    a = np.array((190, 186, 176), float) + (noise((h, w), 85, 26) * 6 + noise((h, w), 86, 2) * 7)[..., None]
    t = np.clip((np.arange(h) - h * .80) / (h * .2), 0, 1)[:, None, None]; a = a * (1 - t * .7) + np.array((112, 100, 84), float) * t * .7
    yy, xx = np.mgrid[0:h, 0:w]; ring = np.exp(-((np.hypot((xx - w * .5) / (w * .5), (yy - h * .225) / (h * .225)) - 1.0) / .14) ** 2) * (yy < h * .45)
    a = a * (1 - .35 * ring[..., None]); d._image.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))
def scraps(d, w, h):                                                        # torn remains of older posters, one flat colour each: yellow, beige, turquoise, white
    for k, c in enumerate(((214, 186, 92), (212, 200, 174), (104, 162, 160), (228, 224, 212))): d.rectangle((k * w // 4, 0, (k + 1) * w // 4, h), fill=c)
    for _ in range(500): x, y = r.uniform(0, w), r.uniform(0, h); d.point((x, y), fill=(150, 144, 130))
def lockp(d, w, h):                                                         # an oval worn metal recess with a small lock, a little rust (018)
    d.rectangle((0, 0, w, h), fill=(172, 172, 167)); d.ellipse((5, 6, w - 6, h - 7), fill=(178, 178, 174), outline=(92, 90, 86), width=4)
    d.ellipse((w / 2 - 11, h / 2 - 11, w / 2 + 11, h / 2 + 11), fill=(60, 58, 55)); d.line([(w / 2, h / 2 - 6), (w / 2, h / 2 + 6)], fill=(170, 168, 160), width=3)
    for _ in range(26): x, y = r.uniform(12, w - 12), r.uniform(h / 2, h - 12); d.point((x, y), fill=(142, 94, 58))
def lid(d, w, h):                                                           # the cabinets' lids: rough grey paint, pits, dirt, flakes along the front edge
    q = np.random.default_rng(76)
    for y in range(0, h, 2):
        for x in range(0, w, 2): v = int(q.normal(0, 6)); d.rectangle((x, y, x + 1, y + 1), fill=(170 + v, 170 + v, 165 + v))
    for _ in range(50): x, y = q.uniform(0, w), q.uniform(0, h); d.point((x, y), fill=(136, 132, 122))
    for _ in range(20): x, y = q.uniform(0, w), q.uniform(h - 11, h - 2); d.ellipse((x, y, x + q.uniform(1, 4), y + q.uniform(1, 2)), fill=(150, 146, 136))
def stone_textures():
    """The metro's stone, about 400 px/m: cream-white with thin broken dark hairlines running steeply and soft beige clouds; a plain cut, a stained one,
    the grey post with upright weathering, the coping, the steps (018, 010). And a fine grain for the normal map"""
    q = np.random.default_rng(81); out = Image.new('RGB', (1024, 1024), (206, 202, 192))
    def clouds(w, h, seed, base, amp):
        a = np.array(base, float) + noise((h, w), seed, 260)[..., None] * np.array(amp, float) * .22 + noise((h, w), seed + 1, 3)[..., None] * 2.2      # noise has unit variance
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    def veins(im, n, ang):
        """Faint wandering cracks: each cut leans its own way, no two strokes parallel, broken and forked"""
        m = Image.new('L', im.size); d = ImageDraw.Draw(m); w, h = im.size
        for _ in range(n):
            x, y = q.uniform(0, w), q.uniform(0, h); a = math.radians(ang + q.uniform(-28, 28)); tone = q.uniform(110, 225)
            for _ in range(int(q.integers(5, 16))):
                a += q.uniform(-.55, .55); a += .18 * math.sin(math.radians(ang) - a); l = q.uniform(5, 19); p = (x + l * math.cos(a), y - l * math.sin(a))
                if q.random() > .18: d.line([(x, y), p], fill=int(tone * q.uniform(.4, 1)), width=int(q.choice([1, 1, 2])))
                if q.random() < .12: b = a + q.choice([-1, 1]) * q.uniform(.6, 1.3); d.line([p, (p[0] + 14 * math.cos(b), p[1] - 14 * math.sin(b))], fill=int(tone * .5), width=1)
                x, y = p
        im.paste((126, 114, 102), (0, 0), m.filter(ImageFilter.GaussianBlur(.6))); return im
    for k, name in enumerate(('v0', 'v1', 'v2', 'plain', 'stain')):
        x, y, w, h = STONE[name]; im = veins(clouds(w, h, 83 + 3 * k, (208, 204, 194), (20, 22, 30)), {'v0': 16, 'v1': 11, 'v2': 20, 'plain': 0, 'stain': 7}[name], {'v0': 58, 'v1': 18, 'v2': 104, 'plain': 40, 'stain': 75}[name])
        if name == 'stain':
            for x0, n in ((90, 320), (230, 190)): soft(im, (164, 156, 140), 11, lambda m: m.line([(x0, 0), (x0 + q.uniform(-10, 10), n)], fill=150, width=int(q.uniform(20, 38))))
        out.paste(im, (x, y))
    x, y, w, h = STONE['post']; im = clouds(w, h, 101, (192, 188, 180), (16, 16, 18))
    pd = ImageDraw.Draw(im)
    for _ in range(150): x0, y0 = q.uniform(0, w), q.uniform(0, h); n = q.uniform(8, 50); c = int(q.uniform(-16, 12)); pd.line([(x0, y0), (x0 + q.uniform(-2, 2), y0 + n)], fill=(192 + c, 188 + c, 180 + c), width=1)
    def mottle(m):                                                            # under the sign: many short upright flecks, thinning downwards (018)
        for _ in range(620):
            x0, y0 = q.uniform(0, w), q.uniform(0, 1) ** 1.8 * 128; m.line([(x0, y0), (x0 + q.uniform(-1.5, 1.5), y0 + q.uniform(3, 13))], fill=int(q.uniform(50, 190) * (1 - y0 / 150)), width=int(q.integers(2, 6)))
    soft(im, (142, 132, 118), 1.6, mottle)
    out.paste(im, (x, y))
    x, y, w, h = STONE['cope']; im = veins(clouds(w, h, 111, (207, 203, 193), (18, 20, 26)), 14, 25); d = ImageDraw.Draw(im)
    for _ in range(70): x0, y0 = q.uniform(0, w), q.uniform(0, h); d.ellipse((x0, y0, x0 + q.uniform(1, 4), y0 + q.uniform(1, 3)), fill=(140, 100, 72))
    out.paste(im, (x, y))
    x, y, w, h = STONE['step']; out.paste(clouds(w, h, 121, (176, 170, 160), (20, 20, 22)), (x, y))
    x, y, w, h = STONE['riser']; im = clouds(w, h, 122, (142, 136, 128), (18, 18, 20)); ImageDraw.Draw(im).rectangle((0, h - 9, w, h), fill=(66, 60, 54)); out.paste(im, (x, y))      # a dark line under each step's edge
    save('marble_c', np.asarray(out, float) / 255, 82); save('marble_n', normal(.00032 * noise((512, 512), 131, 2.5), .005), 90)
def bin_textures():
    """The bin unrolled, u round it from +X, v up 0..1.25 m: anthracite, pale specks, drips and a scratch, the door's gaps over half the shell,
    pen tags and a smear on the hood; fine upright ribs in the normal map"""
    w, h = 1024, 512; q = np.random.default_rng(31); im = Image.new('RGB', (w, h), (41, 44, 49)); d = ImageDraw.Draw(im); Y = lambda z: h * (1 - z / 1.25)
    for _ in range(240): x, y = q.uniform(0, w), Y(q.uniform(0, 1.05)); d.point((x, y), fill=tuple([int(q.uniform(62, 112))] * 3))
    for _ in range(7): x, y = q.uniform(0, w), Y(q.uniform(.35, .85)); d.line([(x, y), (x + q.uniform(-1, 1), y + q.uniform(10, 40))], fill=(66, 69, 74), width=1)      # drips
    for x, z in ((120, .80), (172, .95), (300, .74), (70, .55)): soft(im, (92, 92, 90), 1.5, lambda m: m.ellipse((x - 9, Y(z) - 4, x + 9, Y(z) + 4), fill=int(q.uniform(110, 170))))      # scuffs by the openings
    d.line([(96, Y(.70)), (150, Y(.60)), (222, Y(.49)), (258, Y(.47))], fill=(132, 134, 136), width=1)      # one long pale scratch
    hood = np.asarray(im, float); zz = (1 - (np.arange(h) + .5) / h) * 1.25; dust = np.clip((zz - 1.085) / .04, 0, 1)[:, None] * (1 + .25 * noise((h, w), 33, 9))      # the hood: chalky dust
    im.paste(Image.fromarray(np.clip(hood + 24 * dust[..., None], 0, 255).astype(np.uint8))); d = ImageDraw.Draw(im)
    for x in (0, w // 2, w - 1):                                              # the door is the half of the shell from one cheek's middle to the other's
        d.line([(x, Y(.90)), (x, Y(.095))], fill=(4, 5, 6), width=6); d.line([(x, Y(1.18)), (x, Y(1.06))], fill=(10, 11, 12), width=3)
    d.line([(0, Y(.898)), (w, Y(.898))], fill=(3, 3, 4), width=4); d.line([(0, Y(.095)), (w // 2, Y(.095))], fill=(6, 7, 8), width=5)
    d.line([(0, Y(1.06)), (0, Y(.90))], fill=(12, 13, 15), width=2); d.line([(w - 2, Y(1.06)), (w - 2, Y(.90))], fill=(12, 13, 15), width=2)      # the cheek's seam runs on down
    for k, (x0, span, zc, tone) in enumerate(((-110, 225, 1.128, 138), (914, 225, 1.128, 138), (330, 90, 1.135, 122), (690, 70, 1.14, 130))):      # bold pen writing, first over the cheek
        pts = []
        for i in range(160):
            t = i / 159; a = t * 2 * math.pi * span / 34; amp = 9 + 4 * math.sin(1.3 * a + k % 2)
            pts.append((x0 + t * span + 11 * math.sin(a), Y(zc) - amp * math.cos(a) + 3 * math.sin(9 * t)))
        d.line(pts, fill=(tone, tone, tone + 6), width=3, joint='curve')
    d.polygon([(70, Y(1.165)), (118, Y(1.17)), (112, Y(1.152)), (124, Y(1.14)), (96, Y(1.143)), (86, Y(1.135)), (74, Y(1.15))], fill=(146, 146, 140))      # a torn white patch
    soft(im, (150, 152, 152), 2, lambda m: m.polygon([(520, Y(1.15)), (548, Y(1.168)), (584, Y(1.158)), (612, Y(1.14)), (566, Y(1.128)), (536, Y(1.133))], fill=110))
    save('bin_c', np.asarray(im, float) / 255, 82)
    px = 2 * math.pi * .255 / w; x = np.arange(w) * px; rib = .0045 * (.5 + .5 * np.cos(2 * math.pi * x / (2 * math.pi * .255 / 72)))
    z = (1 - (np.arange(h) + .5) / h) * 1.25; fade = np.clip(np.minimum((z - .10) / .05, (.87 - z) / .05), 0, 1); hm = rib[None, :] * (fade * fade * (3 - 2 * fade))[:, None]      # ribs die softly into the plain bands
    nm = normal(hm, px); nm[..., 1] = .5                                        # only sideways tilt: an up or down tilt lights a bead at each rib end
    save('bin_n', nm, 92)
def wifi_texture():
    """The Wi-Fi post's front, 0.45 x 2.9 m: brushed steel in three sections with one upright reflection, a blue-grey glass panel, the black quarter sign, papers (023)"""
    w, h = 256, 1024; Y = lambda z: h * (1 - z / 2.9); q = np.random.default_rng(41)
    a = np.array((121, 125, 131), float) + q.standard_normal((1, w, 1)) * 3.5 + q.standard_normal((h, w, 1)) * 2
    a = a + 74 * np.exp(-((np.arange(w) - 190) / 13.0) ** 2)[None, :, None]
    fade = np.clip((np.arange(h) - Y(.28)) / (h - Y(.28)), 0, 1)[:, None] * np.clip(.8 + .25 * noise((h, w), 43, 40), .3, 1.3); a = a * (1 - .12 * fade[..., None])
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for z in (1.0, 1.95): d.rectangle((0, Y(z) - 1, w, Y(z) + 1), fill=(40, 42, 46))
    box = (8, Y(1.93), w - 8, Y(1.02))
    glass = Image.new('RGB', (w, h)); gd = ImageDraw.Draw(glass)
    for y in range(int(box[1]), int(box[3])): t = (y - box[1]) / (box[3] - box[1]); gd.line([(0, y), (w, y)], fill=(int(128 - 30 * t), int(142 - 30 * t), int(158 - 30 * t)))
    m = Image.new('L', (w, h)); ImageDraw.Draw(m).rounded_rectangle(box, 30, fill=255); im.paste(glass, (0, 0), m)
    d.rounded_rectangle(box, 30, outline=(196, 200, 204), width=3)
    soft(im, (188, 176, 130), 4, lambda g: g.ellipse((106, Y(1.16), 136, Y(1.09)), fill=170))      # what is left of the old glue
    def shreds(g):                                                            # three thin curled remains, pointed, meeting low down
        for (xa, za), (xb, zb), (xc, zc), wd in (((118, 1.12), (80, 1.20), (74, 1.37), 4.5), ((120, 1.12), (128, 1.26), (104, 1.43), 3.5), ((122, 1.125), (150, 1.19), (170, 1.31), 4.0)):
            for k in range(60):
                t = k / 59; x = (1 - t) ** 2 * xa + 2 * t * (1 - t) * xb + t * t * xc; y = Y((1 - t) ** 2 * za + 2 * t * (1 - t) * zb + t * t * zc); rad = wd / 2 * (1 - t) ** .6 + .3
                g.ellipse((x - rad, y - rad, x + rad, y + rad), fill=215)
    soft(im, (212, 208, 196), .6, shreds)
    for k, t in enumerate(('AQUI HÁ', 'REDE WI-FI')): centred(d, w / 2 - 6, Y(2.74) + k * 22, t, 24, (20, 20, 24))
    sym = Image.new('L', (290, 290)); sd = ImageDraw.Draw(sym); sd.ellipse((210, 210, 280, 280), fill=255)
    for R in (140, 232): sd.arc((245 - R, 245 - R, 245 + R, 245 + R), 180, 270, fill=255, width=48)
    sym = sym.resize((165, 102), Image.LANCZOS); im.paste((16, 16, 20), (w // 2 - 92, int(Y(2.44))), sym)
    d.rectangle((w / 2 - 30, Y(2.11), w / 2 + 22, Y(2.06)), fill=(224, 222, 216))
    d.polygon([(34, Y(1.86)), (221, Y(1.858)), (222, Y(1.60)), (35, Y(1.602))], fill=(232, 230, 222)); centred(d, w / 2, Y(1.84), 'REDE ABERTA', 23, (176, 36, 40)); centred(d, w / 2, Y(1.755), 'ligue-se aqui', 20, (176, 36, 40)); centred(d, w / 2, Y(1.69), 'sem registo nem senha', 11, (176, 36, 40)); centred(d, w / 2, Y(1.65), 'dia e noite, nesta praça', 11, (176, 36, 40))
    d.polygon([(9, Y(.98)), (247, Y(.978)), (246, Y(.64)), (10, Y(.642))], fill=(232, 230, 224)); centred(d, w / 2, Y(.955), 'INTERNET', 36, (184, 30, 36)); centred(d, w / 2, Y(.855), 'GRÁTIS', 40, (184, 30, 36)); 
    for k, t in enumerate(('abra o telefone e escolha', 'a rede da praça', 'sem registo nem pagamento')): centred(d, w / 2, Y(.748) + 12 * k, t, 12, (184, 30, 36))
   
    d.polygon([(150, Y(.50)), (196, Y(.52)), (188, Y(.44)), (206, Y(.40)), (158, Y(.38))], fill=(188, 186, 176))
    save('wifi_c', im, 86)
if __name__ == '__main__':
    out = Image.new('RGB', (W, H), (128, 128, 128))
    draws = {'ad': ad, 'map': map_, 'metro': metro, 'station': station, 'way': way, 'plate': plate, 'board': board, 'totem': totem, 'band': band, 'terra': terra, 'leafL': leafL, 'leafR': leafR,
             'bdoor': bdoor, 'plinth': plinth, 'lockp': lockp, 'lid': lid, 'inside': inside, 'edge': edge, 'sill': sill, 'flange': flange, 'hyd': hyd, 'leafback': leafback, 'brush': brush, 'dface': dface, 'nums': nums, 'conc': conc, 'foot': foot, 'steel': steel, 'scraps': scraps, 'cab': cab}
    whole = (ad, way, plate, totem, leafL, leafR, brush, dface, conc, foot, steel, cab, edge, sill, flange, hyd)      # these take the image as well
    for name, (x, y, w, h) in CELLS.items():
        im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); f = draws.get(name)
        if not f: poster(int(name[-1]))(im, d, w, h)
        elif f in whole: f(im, d, w, h)
        else: f(d, w, h)
        out.paste(im, (x, y))
    a = np.asarray(out, float) / 255; a = a * (.95 + .008 * noise((H, W), 31, 120) + .012 * noise((H, W), 32, 3))[..., None]           # sun-bleached and dusty
    bin_textures(); wifi_texture(); stone_textures(); save('things_atlas', a * .9 + .07, 74); (T / 'things_atlas.json').write_text(json.dumps({**CELLS, **STONE}))
