# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run -q --with numpy --with pillow python parts/props/beds.check.py: the mound's dark core samples a solid spot of the leaf picture; scatter() keeps inside, off the edge and apart."""
import math, pathlib, re, numpy as np
from PIL import Image
D = pathlib.Path(__file__).parent; s = (D / 'beds.py').read_text(); a = np.array(Image.open(D / 'tex/trees_beds_leaf.webp').convert('RGBA'))[..., 3]
x, y = map(int, re.search(r'\[\((\d+) / 1024, 1 - (\d+) / 512\)\] \* 4', s).groups()); assert a[y - 12:y + 13, x - 12:x + 13].min() > 250, 'core is see-through'
g = {'math': math, 'np': np}; exec(s[s.index('def scatter'):s.index('SET = {')], g); P = g['scatter']([(0, 0), (8, 0), (8, 2), (0, 2)], .6, 1)
assert len(P) > 15 and all(.3 <= x <= 7.7 and .3 <= y <= 1.7 for x, y, *_ in P) and min(math.dist(p[:2], q[:2]) for i, p in enumerate(P) for q in P[:i]) > .35; print('OK', len(P))
