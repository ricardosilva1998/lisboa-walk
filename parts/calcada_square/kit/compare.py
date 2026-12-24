# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo from above beside the kit's ring -> shots/kit-marques.jpg (the photo is only looked at)."""
import math, kit, look
from PIL import Image
k = 12.21; x, y = 993.65, 671.48; im = Image.open(kit.ROOT / 'reference/refs/avenida/avenida-756.jpg').convert('RGB').crop((int(x - 46 * k), int(y - 46 * k), int(x + 46 * k), int(y + 46 * k))).resize((1000, 1000), 3)
s = Image.new('RGB', (2010, 1000), 'white'); s.paste(im); s.paste(look.view(*kit.marques(0, 0, math.pi / 2), -46, -46, 46, 46, 17.4).rotate(180).resize((1000, 1000)), (1010, 0)); s.save(kit.HERE.parent / 'shots/kit-marques.jpg', quality=88)
