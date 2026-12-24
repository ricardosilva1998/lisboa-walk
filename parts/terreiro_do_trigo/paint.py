# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two wall pictures of our own: tex/rubble_c.webp (red and pale stone mosaic of the little palace, photos 12 28) and tex/tiles_c.webp (tiled houses, photos 12 201). Drawn by rule, no photo in them.   ./run.sh paint.py"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.spatial import cKDTree
from study import HERE
(HERE / 'tex').mkdir(exist_ok=True); N = 1024; R = np.random.default_rng(5); y, x = np.mgrid[:N, :N]/N
def noise(k, seed):
    r = np.random.default_rng(seed); s = 0
    for o in range(4): f = k*2**o; p = r.uniform(0, 6.28, 6); a = r.integers(-f, f + 1, (6, 2)); s = s + sum(np.sin(2*np.pi*(u*x + v*y) + q) for (u, v), q in zip(a, p))/2**o/6
    return s
n = 330; p = R.uniform(0, 1, (n, 2))
for _ in range(3):      # even the cells out a little
    q = R.uniform(0, 1, (40000, 2)); t = cKDTree(p, boxsize=1.0000001); i = t.query(q)[1]; d = (q - p[i] + .5) % 1 - .5; p = (p + np.stack([np.bincount(i, d[:, k], n)/np.maximum(np.bincount(i, minlength=n), 1) for k in (0, 1)], 1)) % 1
wx, wy = (x + .006*noise(5, 1)) % 1, (y + .006*noise(5, 2)) % 1; d, i = cKDTree(p, boxsize=1.0000001).query(np.stack([wx, wy], -1).reshape(-1, 2), 2); gap = (d[:, 1] - d[:, 0]).reshape(N, N); i = i[:, 0].reshape(N, N)
pal = np.array([(126, 62, 52), (146, 84, 70), (104, 52, 46), (168, 118, 98), (186, 160, 138), (150, 104, 92)], float)[R.choice(6, n, p=[.28, .24, .16, .14, .08, .10])]*R.uniform(.85, 1.12, (n, 1)); c = pal[i]*(1 + .10*noise(9, 3))[..., None]; k = np.clip((gap - .006)/.007, 0, 1)[..., None]; c = c*k + np.array((206, 192, 170))*(1 + .05*noise(14, 4))[..., None]*(1 - k); Image.fromarray(np.clip(c, 0, 255).astype('u1')).resize((768, 768), 3).save(HERE / 'tex/rubble_c.webp', quality=84)
S = 256; im = Image.new('RGB', (S, S), (214, 212, 196)); d = ImageDraw.Draw(im); m = S/2      # one tile: green rim, blue star, ochre heart
d.polygon([(m, 10), (S - 10, m), (m, S - 10), (10, m)], outline=(58, 104, 92), width=16)
for a in range(4): t = Image.new('L', (S, S)); q = ImageDraw.Draw(t); q.ellipse([m - 16, 46, m + 16, m - 10], fill=255); t = t.rotate(90*a + 45); im.paste((52, 78, 140), mask=t)
d.ellipse([m - 15, m - 15, m + 15, m + 15], fill=(190, 148, 66)); [d.pieslice([cx - 44, cy - 44, cx + 44, cy + 44], 0, 360, fill=(74, 122, 104)) for cx in (0, S) for cy in (0, S)]; [d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=(214, 212, 196)) for cx in (0, S) for cy in (0, S)]
im = im.resize((124, 124), 3); big = Image.new('RGB', (1024, 1024), (178, 174, 160))
for a in range(8):
    for b in range(8): big.paste(Image.fromarray(np.clip(np.asarray(im, float)*R.uniform(.92, 1.05) + R.uniform(-5, 5, 3), 0, 255).astype('u1')), (a*128 + 2, b*128 + 2))
big.save(HERE / 'tex/tiles_c.webp', quality=84); s = Image.new('RGB', (1540, 768)); s.paste(Image.open(HERE / 'tex/rubble_c.webp'), (0, 0)); s.paste(big.resize((768, 768)), (772, 0)); s.save(HERE / 'cache/tex.jpg')

a = np.asarray(Image.open(HERE.parents[1] / 'parts/buildings/tex/plaster_c.webp').convert('RGB').resize((768, 768), 3), float)      # lime wash: the shared plaster without its yellow, half its stains, so a white wall can be white
q = 238 + .5*(a.mean(2, keepdims=True) - a.mean()) + .25*(a - a.mean((0, 1)) - (a.mean(2, keepdims=True) - a.mean())); Image.fromarray(np.clip(q, 0, 255).astype('u1')).save(HERE / 'tex/lime_c.webp', quality=82)
