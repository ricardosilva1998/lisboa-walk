# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Faces of the street signs, drawn here after the public Portuguese road code (no photo, no maker): tex/signs.webp, 4 x 2 cells of 256.   uv run -q --with pillow python parts/kerb/tex.py"""
import math, pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S, C = 4, 256; BLUE, RED, WHITE, BLACK = (22, 66, 146), (186, 24, 26), (240, 240, 236), (24, 24, 26); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', n * S)
def cell(c): im = Image.new('RGB', (C * S, C * S), c); return im, ImageDraw.Draw(im)
q = lambda *p: [(x * S, y * S) for x, y in p]; ring = lambda d, r, c, x=128, y=128: d.ellipse(q((x - r, y - r), (x + r, y + r)), c); bar = lambda d, a, b, w, c: d.line(q(a, b), c, int(w * S))
def square(): im, d = cell(BLUE); d.rounded_rectangle(q((7, 7), (249, 249)), 14 * S, outline=WHITE, width=5 * S); return im, d
def parking(): im, d = square(); d.text((131 * S, 130 * S), 'P', WHITE, font(196), anchor='mm'); return im
def one_way(): im, d = square(); d.rectangle(q((110, 92), (146, 222)), WHITE); d.polygon(q((128, 30), (190, 108), (66, 108)), WHITE); return im
def no_parking(): im, d = cell(RED); ring(d, 98, BLUE); bar(d, (58, 58), (198, 198), 27, RED); return im
def no_entry(): im, d = cell(RED); d.rectangle(q((30, 104), (226, 152)), WHITE); return im
def stop(): im, d = cell(RED); d.polygon(q(*[(128 + 126 * math.cos(math.pi / 8 + i * math.pi / 4), 128 + 126 * math.sin(math.pi / 8 + i * math.pi / 4)) for i in range(8)]), RED, WHITE, 6 * S); d.text((128 * S, 129 * S), 'STOP', WHITE, font(82), anchor='mm'); return im
def give_way(): im, d = cell(RED); d.polygon(q((42, 27), (214, 27), (128, 178)), WHITE); return im      # points down, its upper edge is the cell's upper edge
def crossing():
    im, d = square(); d.polygon(q((128, 26), (236, 222), (20, 222)), WHITE)
    for x in (52, 84, 116, 148, 180): d.polygon(q((x + 6, 200), (x + 22, 200), (x + 24, 214), (x + 2, 214)), BLACK)
    ring(d, 11, BLACK, 131, 82); bar(d, (128, 98), (122, 140), 19, BLACK)
    for a, b in (((123, 138), (140, 163)), ((140, 162), (146, 192)), ((121, 138), (113, 166)), ((113, 165), (94, 188))): bar(d, a, b, 11, BLACK); ring(d, 5.5, BLACK, *b)
    for a, b in (((131, 102), (148, 124)), ((148, 124), (160, 126)), ((124, 102), (106, 122)), ((106, 122), (102, 138))): bar(d, a, b, 8, BLACK); ring(d, 4, BLACK, *b)
    return im
sheet = Image.new('RGB', (4 * C, 2 * C))
for i, f in enumerate((parking, no_parking, one_way, stop, give_way, crossing, no_entry)): sheet.paste(f().resize((C, C), Image.LANCZOS), (i % 4 * C, i // 4 * C))
sheet.paste((205, 206, 206), (3 * C, C, 4 * C, 2 * C)); out = pathlib.Path(__file__).parent / 'tex/signs.webp'; sheet.save(out, quality=88, method=6); print(out, out.stat().st_size)
