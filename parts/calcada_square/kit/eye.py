# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The kit seen at eye height, flat light, no relief: a quick look without Blender.   ... python parts/calcada_square/kit/eye.py marques|municipio out.png x y z yaw pitch focal(in picture widths) [width height]"""
import math, sys, json
import numpy as np
from PIL import Image
import shapely, kit, look
def eye(black, tile, cells, pos, yaw, pitch, f, W=1280, H=853, ss=3):
    w, h = W * ss, H * ss; px, py = np.meshgrid((np.arange(w) + .5) / w - .5, (.5 - (np.arange(h) + .5) / h) * h / w); fw = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)]); r = np.array([math.sin(yaw), -math.cos(yaw), 0]); u = np.cross(r, fw)
    d = fw + (px[..., None] * r + py[..., None] * u) / f; down = d[..., 2] < -.012; t = -pos[2] / np.where(down, d[..., 2], -1); p = np.stack([pos[0] + d[..., 0] * t, pos[1] + d[..., 1] * t], -1); out = np.full((h, w, 3), 190, np.uint8); q = p[down]
    c = look.sample('white', q / 3); shapely.prepare(black); m = shapely.contains_xy(black, q[:, 0], q[:, 1]); c[m] = look.sample(tile, q[m] / 3)
    for n in cells:
        k, uv = kit.cell(*n); g = shapely.Polygon(k); shapely.prepare(g); m = shapely.contains_xy(g, q[:, 0], q[:, 1]); c[m] = look.sample(kit.CELLS[n[0]][0], uv(q[m]))
    out[down] = c; lin = (out / 255.) ** 2.2 * 1.9; return Image.fromarray((np.clip(lin.reshape(H, ss, W, ss, 3).mean((1, 3)), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
if __name__ == '__main__':
    n, o = sys.argv[1:3]; x, y, z, yaw, pitch, f, *s = map(float, sys.argv[3:]); s = [int(v) for v in s] or [1280, 853]
    if n == 'marques': b, c = kit.marques(0, 0, math.pi / 2); eye(b, 'black', c, (x, y, z), yaw, pitch, f, *s).save(o)
    else: P = {i: L for i, t, L in json.load(open(kit.ROOT / 'parts/municipio/cache/plan.json'))}; eye(kit.municipio(-185., -613.1, .0107, shapely.Polygon(P['w96771431'][0])), 'grey', [], (x, y, z), yaw, pitch, f, *s).save(o)
