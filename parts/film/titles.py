# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Titles as clear pictures over the film: uv run --with pillow python3 parts/film/titles.py <width> <height> <folder>"""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; S = min(W, H) / 1080
font = lambda size, bold: ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', round(size * S), index={'heavy': 8, 'bold': 0, 'demi': 2, 'medium': 5}[bold])
def title(name, lines, y):      # lines: text, size, weight, letter spacing; y: middle of the block, share of the height
    im = Image.new('RGBA', (W, H), (255, 255, 255, 0)); d = ImageDraw.Draw(im); rows = [(t, font(s, w), sp * S, s * S) for t, s, w, sp in lines]
    top = y * H - sum(r[3] * 1.22 for r in rows) / 2
    for t, f, sp, s in rows:
        x = (W - sum(f.getlength(c) + sp for c in t) + sp) / 2; assert x > .04 * W, f'{t}: too wide'
        for c in t: d.text((x, top), c, (255, 255, 255, 255), f); x += f.getlength(c) + sp
        top += s * 1.22
    dark = Image.new('RGBA', (W, H), (0, 0, 0, 0)); a = im.getchannel('A'); dark.putalpha(a.filter(ImageFilter.GaussianBlur(14 * S)).point(lambda v: min(255, int(v * .7)))); dark.alpha_composite(im); dark.save(f'{out}/{name}.png')
title('1', [('This is not drone footage.', 66, 'demi', 0)], .8)
title('2', [('It’s Lisbon, in your browser.', 66, 'demi', 0)], .8)
title('3', [('LISBOA', 190, 'heavy', 22), ('Walk it in your browser', 46, 'medium', 2)], .2)
title('4', [('Map data © OpenStreetMap contributors, Direção-Geral do Território, CM Lisboa' if W > H else 'Map data © OpenStreetMap contributors, DGT, CM Lisboa', 22, 'medium', 0)], .955)
