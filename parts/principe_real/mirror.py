# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the basin mirrors: our own trees, houses and sky seen from its middle, one strip all round -> data/mirror.webp (1024 x 160: azimuth from east over north, tangent of the height 0 to .9). Again whenever trees or fronts round the basin change.
python3 parts/principe_real/mirror.py views FILE.json      adds the eight views m0 to m7 for the picture script;      uv run -q --with numpy --with scipy --with pillow python parts/principe_real/mirror.py FOLDER      their pictures into the strip"""
import json, math, pathlib, sys
C, N, UP, EYE, MM = (-690., 503.2), 8, math.radians(15), 1.6, 24
if sys.argv[1] == 'views':
    f = pathlib.Path(sys.argv[2]); d = json.loads(f.read_text()); d.update({f'm{i}': [*C, [EYE, 66.55], C[0] + 10 * math.cos(i * math.tau / N), C[1] + 10 * math.sin(i * math.tau / N), EYE + 10 * math.tan(UP), MM] for i in range(N)}); f.write_text(json.dumps(d)); sys.exit()
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A = [np.asarray(Image.open(pathlib.Path(sys.argv[1]) / f'm{i}.jpg').convert('RGB')).astype(float) for i in range(N)]; h, w, _ = A[0].shape; a, t = np.meshgrid((np.arange(1024) + .5) / 1024 * math.tau, (1 - (np.arange(160) + .5) / 160) * .9); out, weight = np.zeros((160, 1024, 3)), np.zeros((160, 1024))
for i, im in enumerate(A):
    b = i * math.tau / N; x, y, z = np.sin(b - a), t, np.cos(a - b); z, y = z * math.cos(UP) + y * math.sin(UP), y * math.cos(UP) - z * math.sin(UP); f = MM / 36 * w; u, v = w / 2 + f * x / np.maximum(z, .1), h / 2 - f * y / np.maximum(z, .1); k = np.clip(1 - abs(a - b + math.pi - math.tau * np.floor((a - b + math.pi) / math.tau) - math.pi) / .55, 0, 1) * (z > .1) * (v > 1) * (v < h - 2) + 1e-6
    out += np.stack([nd.map_coordinates(im[..., c], [v, u], order=1, mode='nearest') for c in range(3)], -1) * k[..., None]; weight += k
Image.fromarray(np.uint8(np.clip(out / weight[..., None], 0, 255))).save(pathlib.Path(__file__).resolve().parent / 'data/mirror.webp', quality=82); print('mirror.webp')
