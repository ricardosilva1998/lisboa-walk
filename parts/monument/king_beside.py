# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photos 288, 242, 212 beside our renders king-06, 11, 07, 08 at the same figure height:  uv run --with numpy --with pillow python parts/monument/king_beside.py <folder outside the project>
Writes <folder>/king_final_beside.jpg. Photo pixels never go into the project. Cameras as in king_shot.py (SHOTS): change both together."""
import sys; sys.path.insert(0, 'tools'); import guard
import numpy as np
from PIL import Image
import pathlib
R = str(pathlib.Path(__file__).resolve().parents[2]) + '/'; S = str(pathlib.Path(sys.argv[1]).resolve()) + '/'; assert not S.startswith(R), 'photo pixels stay outside the project'; EYE = 1.7 - .11
# photo, crop box, rows of wreath top and soles in the photo; our shot file, camera, look, lens
P = [('288', (806, 720, 1574, 1958), 804, 1794, 'king-06-like-photo288.jpg', (24.4, -29.1, EYE), (0, .15, 25.6), 320),
     ('242', (384, 0, 1882, 2880), 40, 2560, 'king-11-like-photo242-bright-neutral-sky.jpg', (-3.1, -35.9, EYE), (0.03, .15, 25.65), 320),
     ('242', (384, 0, 1882, 2880), 40, 2560, 'king-07-like-photo242.jpg', (-3.1, -35.9, EYE), (0.03, .15, 25.65), 320),
     ('212', (435, 598, 870, 1341), 678, 1266, 'king-08-side-like-photo212.jpg', (-52., -30., EYE), (0, .15, 25.6), 460)]
cells = []; H = 1000
for n, box, y0, y1, shot, pos, look, mm in P:
    try: g = Image.open(R + 'parts/monument/shots/' + shot)
    except FileNotFoundError: continue
    pos = np.array(pos, float); fw = np.array(look) - pos; fw /= np.linalg.norm(fw); rt = np.cross(fw, (0, 0, 1.)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw)
    row = lambda q: g.height / 2 - mm / 36 * g.height * ((np.array(q) - pos) @ up) / ((np.array(q) - pos) @ fw); col = lambda q: g.width / 2 + mm / 36 * g.height * ((np.array(q) - pos) @ rt) / ((np.array(q) - pos) @ fw)
    r0, r1 = row((.08, .2, 27.5)), row((0, .05, 23.97)); k = (H * .86) / (r1 - r0); cx = col((.03, .2, 25.7))
    g2 = g.resize((int(g.width * k), int(g.height * k)), Image.LANCZOS); x0 = int(cx * k - 300); yy = int(r0 * k - H * .06); g2 = g2.crop((x0, yy, x0 + 600, yy + H))
    ph = Image.open(R + f'reference/refs/{n}.jpg'); kp = (H * .86) / (y1 - y0); c = ph.crop(box); c = c.resize((int(c.width * kp), int(c.height * kp)), Image.LANCZOS); cell = Image.new('RGB', (c.width, H), 'white'); cell.paste(c, (0, int(H * .06 - (y0 - box[1]) * kp)))
    cells += [cell.crop((0, 0, min(cell.width, 640), H)), g2]
W = sum(c.width for c in cells) + 6 * len(cells); out = Image.new('RGB', (W, H), 'white'); x = 0
for c in cells: out.paste(c, (x, 0)); x += c.width + 6
out.save(S + 'king_final_beside.jpg', quality=88); print(out.size)
