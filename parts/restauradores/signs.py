# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lettering of the ticket kiosk, one picture: uv run -q --with pillow python signs.py -> tex/kiosk_c.webp"""
import pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
im = Image.new('RGB', (2048, 128), (22, 62, 48)); d = ImageDraw.Draw(im); f = ImageFont.truetype('/System/Library/Fonts/Supplemental/GillSans.ttc', 92)
for x, t in ((512, 'AGÊNCIA DE BILHETES'), (1536, 'ESPECTÁCULOS')):
    w = sum(d.textlength(c, f) + 7 for c in t); u = x - w / 2
    for c in t: d.text((u, 66), c, (236, 226, 196), f, anchor='lm'); u += d.textlength(c, f) + 7
im.save(HERE / 'tex/kiosk_c.webp', quality=90); print('tex/kiosk_c.webp', im.size)
# the metro lift: red M above, the station's name on a blue band below (photo 274)
im = Image.new('RGB', (1024, 512), (24, 40, 138)); d = ImageDraw.Draw(im); g = lambda n: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', n)
d.rectangle((0, 0, 255, 255), fill=(200, 24, 36)); d.text((512, 448), 'Restauradores', (255, 255, 255), g(96), anchor='mm')
# the logo on the red panel: a picture and an object of its own (brand_), the public version shows the plain panel
m = Image.new('RGB', (256, 256), (200, 24, 36)); q = ImageDraw.Draw(m); q.text((128, 58), 'metro', (255, 255, 255), g(58), anchor='mm'); q.text((128, 165), 'M', (255, 255, 255), g(170), anchor='mm'); m.save(HERE / 'tex/lift_logo_c.webp', quality=90)
# the lower stop of the Glória lift (gloria.py), in the free part of the same picture
d.rectangle((300, 10, 619, 369), fill=(238, 196, 22)); d.rectangle((312, 22, 607, 357), outline=(20, 20, 20), width=5)
for y, t, n in ((95, 'Ascensor', 66), (170, 'da Glória', 66), (262, 'Restauradores', 34), (310, 'S. Pedro de Alcântara', 27)): d.text((460, y), t, (20, 20, 20), g(n), anchor='mm')
im.save(HERE / 'tex/lift_c.webp', quality=90); print('tex/lift_c.webp', im.size)
