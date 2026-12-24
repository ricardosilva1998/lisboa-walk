# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square's ordinary pavement, whiter with grey joints: the Avenida's picture (sandy, joints almost black) drained of colour and lifted -> tex/field_c.webp. Relief and gloss stay the Avenida's.
uv run -q --with numpy --with pillow python parts/restauradores/calcada.py"""
import pathlib
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
a = np.asarray(Image.open(HERE.parent / 'avenida/tex/field_c.webp').convert('RGB'), np.float32); grey = a @ [.2126, .7152, .0722]
c = 115 + .87 * (grey[..., None] + .3 * (a - grey[..., None]) - 60); out = np.clip(c, 0, 255)
assert out.mean() > a.mean() + 30 and out.std() < a.std()
Image.fromarray(out.astype('u1')).save(HERE / 'tex/field_c.webp', quality=88)
