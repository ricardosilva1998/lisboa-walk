# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the concourse, all drawn here, names and adverts invented: shop rooms, shop signs, big adverts, wayfinding. No Blender:
uv run -q --with numpy --with pillow python parts/cais_platforms/paint_hall.py      -> tex/ph_sheet_c.webp, tex/hall.json (form of tex/signs.json)"""
import json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from paint import Sheet, TEX, arrow, fbm, plate, save, text, tube, worn
INK, BLUE, WHITE = (24, 26, 28), (22, 74, 150), (232, 233, 230)
def shade(im, k=.75, seed=0):
    """Darker towards ceiling corners and floor, soft light from spots."""
    a = np.asarray(im, float) / 255; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w] / np.array([h, w]).reshape(2, 1, 1); g = 1 - k * (np.abs(x - .5) * 1.7) ** 2.4 * .7 - k * .55 * np.clip(y - .62, 0, 1) * 2; return Image.fromarray((np.clip(a * np.clip(g, .1, 1)[..., None], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))
def room(kind, seed):
    """What one sees through a shop front 5.2 x 2.6 m."""
    W, H = 660, 330; r = np.random.default_rng(seed); bg = dict(news=(120, 104, 88), bread=(150, 112, 74), pharmacy=(206, 214, 208), clothes=(176, 170, 164), cafe=(98, 74, 54), sweets=(188, 160, 150))[kind]; im, d = plate(W, H, bg); d.rectangle((0, 0, W, 44), tuple(int(c * .55) for c in bg)); d.rectangle((0, 268, W, H), tuple(int(c * .5) for c in bg))
    for x in range(50, W, 92): d.ellipse((x - 9, 26, x + 9, 34), (255, 246, 220))
    P = dict(news=[(186, 40, 44), (236, 214, 120), (60, 100, 160), (235, 235, 230), (70, 130, 90), (30, 30, 34)], bread=[(204, 150, 82), (176, 112, 52), (226, 190, 124), (140, 84, 40)], pharmacy=[(240, 242, 240), (90, 160, 190), (120, 180, 120), (230, 200, 120), (214, 120, 110)], clothes=[(40, 44, 60), (160, 60, 60), (220, 210, 196), (90, 110, 90), (190, 150, 110)], cafe=[(220, 210, 190), (120, 70, 40), (60, 90, 70), (200, 170, 110)], sweets=[(230, 120, 150), (240, 210, 90), (150, 200, 190), (244, 240, 230), (130, 80, 60)])[kind]
    dark = tuple(int(c * .42) for c in bg)
    if kind == 'clothes':
        for x0, x1 in ((30, 210), (240, 420), (450, 630)):
            for y in (70, 168):
                d.line((x0, y, x1, y), (60, 60, 62), 4)
                for x in np.arange(x0 + 4, x1 - 10, 11): c = P[int(r.integers(len(P)))]; h = r.integers(62, 84); d.polygon([(x, y + 4), (x + 9, y + 4), (x + 11, y + h), (x - 1, y + h)], tuple(int(q * r.uniform(.8, 1.1)) for q in c) if max(c) < 230 else c)
    else:
        for y in range(76, 236, 38):
            d.rectangle((14, y + 27, W - 14, y + 32), dark); x = 18.
            while x < W - 34: w = r.uniform(8, 22) if kind != 'bread' else r.uniform(18, 34); h = r.uniform(13, 26); c = P[int(r.integers(len(P)))]; f = r.uniform(.75, 1.05); (d.ellipse if kind == 'bread' else d.rectangle)((x, y + 27 - h, x + w, y + 27), tuple(int(min(255, q * f)) for q in c)); x += w + r.uniform(1, 5)
        for x in np.linspace(14, W - 18, 6): d.rectangle((x, 60, x + 4, 268), dark)
    if kind in ('bread', 'cafe', 'pharmacy', 'sweets'):
        c = dict(bread=(120, 80, 50), cafe=(70, 48, 34), pharmacy=(226, 230, 228), sweets=(214, 196, 190))[kind]; d.rectangle((60, 206, 520, 300), c); d.rectangle((60, 198, 520, 208), tuple(min(255, q + 40) for q in c)); d.rectangle((80, 216, 330, 262), (30, 32, 34)); [d.ellipse((x, 232, x + 20, 250), P[int(r.integers(len(P)))]) for x in range(88, 310, 24)]; d.rectangle((430, 166, 480, 200), (34, 36, 40))
    return shade(im, .75, seed)
def advert(k):
    W, H = 720, 306
    if k == 0:
        im, d = plate(W, H, (18, 64, 92)); [d.polygon([(0, 190 + 22 * i), *[(x, 190 + 22 * i + 9 * math.sin(x / 40 + i * 1.3)) for x in range(0, W + 1, 12)], (W, H), (0, H)], tuple(int(a + (b - a) * i / 5) for a, b in zip((26, 92, 122), (150, 200, 196)))) for i in range(6)]; d.ellipse((520, 40, 640, 160), (246, 196, 88)); text(d, (36, 74), 'O mar começa', 56, (250, 248, 238), 'lm', 'Georgia Bold.ttf'); text(d, (36, 134), 'aqui ao lado.', 56, (250, 248, 238), 'lm', 'Georgia Bold.ttf'); text(d, (36, 280), 'Linha de Cascais  |  todos os dias', 22, (16, 40, 56), 'lm')
    elif k == 1:
        im, d = plate(W, H, (232, 222, 204)); [d.ellipse((470 + 34 * i, 120 - 8 * i, 600 + 34 * i, 250 - 8 * i), c) for i, c in enumerate(((196, 92, 52), (222, 142, 60), (112, 132, 70)))]; text(d, (36, 90), 'Fruta da época', 60, (70, 44, 34), 'lm', 'Georgia Bold.ttf'); text(d, (36, 156), 'colhida ontem, comida hoje', 28, (70, 44, 34), 'lm', 'Georgia.ttf'); text(d, (36, 262), 'MERCEARIA DO CAIS', 24, (150, 62, 40), 'lm')
    else:
        im, d = plate(W, H, (28, 28, 32)); r = np.random.default_rng(9); [d.rectangle((420 + 22 * i, 230 - h, 436 + 22 * i, 230), (226, 74, 66) if i % 3 else (240, 196, 90)) for i, h in enumerate(r.integers(40, 190, 13))]; text(d, (36, 92), 'Noites de', 54, (240, 238, 232), 'lm'); text(d, (36, 152), 'jazz no Tejo', 54, (240, 196, 90), 'lm'); text(d, (36, 262), 'julho e agosto, 21h30, entrada livre', 22, (200, 200, 198), 'lm', 'Arial.ttf')
    return worn(im, .02, 60 + k)
def main():
    S = Sheet(2048)
    for i, k in enumerate(('news', 'bread', 'pharmacy', 'clothes', 'cafe', 'sweets')): S.put(k, room(k, 40 + i))
    for k in range(3): S.put(f'advert{k}', advert(k))
    for n, t, bg, fg, f in (('s_news', 'QUIOSQUE DO CAIS', (150, 26, 32), (250, 246, 240), 'Arial Bold.ttf'), ('s_bread', 'Pão da Ribeira', (72, 44, 28), (240, 214, 160), 'Georgia Bold.ttf'), ('s_pharmacy', 'FARMÁCIA', (238, 242, 238), (20, 130, 70), 'Arial Bold.ttf'), ('s_clothes', 'linho & lã', (30, 32, 36), (236, 232, 224), 'Georgia.ttf'), ('s_cafe', 'Café da Linha', (24, 60, 52), (244, 232, 204), 'Georgia Bold.ttf'), ('s_sweets', 'Doce Maré', (206, 92, 118), (255, 248, 244), 'Georgia Bold.ttf'), ('s_info', 'BILHETES  TICKETS', (18, 96, 62), (240, 246, 240), 'Arial Bold.ttf')):
        im, d = plate(480, 64, bg); text(d, (240, 32), t, 40, fg, f=f); S.put(n, im)
    im, d = plate(300, 600, (236, 237, 234)); y = 44                                                    # white column with arrows (photo 47)
    for t, u, a in (('Comboios', 'Trains', 90), ('Bilheteiras', 'Tickets', 90), ('Metro', 'Underground', 90), ('Terminal Fluvial', 'Ship Terminal', 135), ('Instalações Sanitárias', 'Toilets', 135), ('Lojas', 'Shops', 45), ('Saída', 'Exit', 270)):
        arrow(d, 40, y, 14, a, BLUE); d.rounded_rectangle((70, y - 17, 104, y + 17), 4, None, INK, 2); d.ellipse((80, y - 7, 94, y + 7), INK); text(d, (116, y - 8), t, 17, INK, 'lm'); text(d, (116, y + 11), u, 12, INK, 'lm', 'Arial.ttf'); y += 58
    d.rectangle((90, 462, 210, 566), None, (120, 122, 124), 2); [d.rectangle(q, None, (120, 122, 124), 2) for q in ((104, 476, 150, 552), (150, 476, 196, 510), (150, 510, 196, 552))]; d.ellipse((128, 528, 138, 538), (200, 30, 40)); S.put('totem', worn(im, .03, 70))
    im, d = plate(900, 100, WHITE); arrow(d, 50, 50, 28, 90, BLUE); text(d, (100, 34), 'Comboios', 36, INK, 'lm'); text(d, (100, 74), 'Trains', 24, INK, 'lm', 'Arial.ttf'); tube(d, 396, 50, 72, INK, WHITE); text(d, (452, 34), 'Metro', 36, INK, 'lm'); text(d, (452, 74), 'Underground', 24, INK, 'lm', 'Arial.ttf'); text(d, (690, 34), 'Terminal', 30, INK, 'lm'); text(d, (690, 70), 'Fluvial', 30, INK, 'lm'); arrow(d, 644, 50, 28, 180, BLUE); S.put('guide', worn(im, .03, 71))
    im, d = plate(64, 300, (196, 28, 38)); tube(d, 32, 40, 48, (255, 255, 255), (196, 28, 38)); arrow(d, 32, 110, 22, 270, (255, 255, 255)); S.put('mflag', im)
    a = np.asarray(S.im, float)[::-1] / 255; save(a, 'ph_sheet_c', 88); (TEX / 'hall.json').write_text(json.dumps(S.at)); S.im.resize((1024, 1024)).save(TEX.parent / 'cache/hall.jpg'); print('PAINTED hall', S.y + S.row)
if __name__ == '__main__': main()
