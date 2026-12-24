# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hill-shaded picture of a carved surface with cast shadows, in a second and without Blender: shade.py out.jpg gable | garland | laurel | string | capital | capital_fine [zoom]
(uv run --with numpy --with scipy --with pillow python ...). Same light from the upper left as in photo 246."""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent)); sys.dont_write_bytecode = True
import carve, ornament
from PIL import Image
def shade(H, px):
    H = np.maximum(H, -.002); gy, gx = np.gradient(H, px); n = np.dstack([-gx, -gy, np.ones_like(H)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array([-.55, .6, .58]); lit = np.ones(H.shape)
    for k in range(1, 45): dx, dy = round(-L[0] * k), round(L[1] * k); lit = np.where(np.roll(H, (-dy, dx), (0, 1)) > H + np.hypot(dx, dy) * px * L[2] / np.hypot(*L[:2]) + .0005, 0, lit)      # something towards the light stands higher
    return Image.fromarray((np.clip(.25 + .75 * np.clip(n @ L, 0, 1) * lit, 0, 1) ** (1 / 1.8) * 255).astype(np.uint8)[::-1])
row = lambda t, n: np.tile(t[:, :-1], (1, n))
WHAT = dict(gable=lambda: (carve.gable_tile(), .0035), garland=lambda: (row(carve.garland_tile(1.602), 2), .0032), laurel=lambda: (row(carve.laurel_tile(.383), 4), .0032), string=lambda: (row(carve.string_tile(.247, .08), 5), .0025),
            capital=lambda: (ornament.side_heights(False)[0], .004), capital_fine=lambda: (ornament.side_heights(True)[0], .004))
if __name__ == '__main__':
    out, what = sys.argv[1:3]; z = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6; H, px = WHAT[what](); im = shade(H, px); im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS).save(out, quality=92); print(H.shape, 'highest', H.max())
