# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The paved ground round the monument: outline, heights, quay walls and bank, in project metres. Shared by the far and the near version, no Blender."""
import json, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent
PICTURE = (-6240., -372., 214., 160.5)      # west and south edge, width and height of far.webp in metres (art.py, far.js)
STREET = [(-6040, -232.29), (-6050, -231.47), (-6100, -227.21), (-6150, -222.81), (-6200, -218.25), (-6204.5, -217.83)]      # border: back of the south kerb of Avenida Brasilia, points of the CCB session from the laser (parts/ccb/NOTES.md)
north = lambda x: np.interp(x, *np.array(STREET[::-1]).T)
# paved outline against the clock: river edge from the west, pier head, basin of the Doca de Belem, border, shallow basin (Espelho de Agua)
RIVER = [(-6236, -347.0), (-6200, -350.6), (-6185, -352.4), (-6172, -354.3), (-6160, -355.2), (-6150, -356.0), (-6124, -358.6), (-6100, -361.4), (-6076, -363.6), (-6052, -365.2), (-6040, -366.0)]
HEAD = [(-6034.5, -364.6), (-6031.0, -361.0), (-6029.6, -356.0), (-6030.4, -351.0), (-6033.6, -347.2), (-6038.5, -345.6)]
DOCK = [(-6046, -345.2), (-6124.5, -338.2), (-6129.4, -337.6), (-6131.0, -335.6), (-6133.2, -250.0), (-6132.2, -247.0), (-6129.4, -245.6), (-6040, -251.0)]
POND = [(-6203.7, -234.0), (-6197.4, -234.5), (-6192.2, -241.2), (-6209.6, -317.2), (-6230.7, -315.3), (-6231.7, -325.4), (-6236.0, -325.0)]      # the map's line (w19648010, OpenStreetMap contributors, ODbL), checked in photo 55; see espelho.md
OUTLINE = np.array(RIVER + HEAD + DOCK + STREET + POND, float)
HOLE = np.array([(-6154.5, -229.1), (-6146.3, -229.1), (-6146.3, -224.9), (-6154.5, -224.9)], float)      # south mouth of the tunnel under the railway: outer edge of the parapet, both by the CCB session; one steps out of it to the west

def distance(x, y, poly=OUTLINE, closed=True):
    p = np.stack([np.asarray(x, float), np.asarray(y, float)], -1)[..., None, :]; a = poly; b = np.roll(poly, -1, 0)
    if not closed: a, b = a[:-1], b[:-1]
    d = b - a; t = np.clip(((p - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); return np.linalg.norm(p - a - t[..., None] * d, axis=-1).min(-1)
def within(x, y, poly=OUTLINE):
    x, y = np.asarray(x, float)[..., None], np.asarray(y, float)[..., None]; a, b = poly, np.roll(poly, -1, 0); c = (a[:, 1] > y) != (b[:, 1] > y); return (c & (x < a[:, 0] + (y - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1]))).sum(-1) % 2 == 1
def inland(x, y): return np.where(within(x, y), distance(x, y), -distance(x, y))      # metres from the edge, negative outside
_L = None
def level(x, y):
    """Height of the paving, bilinear on a 4 m grid from the laser (measure/levels.py)."""
    global _L
    if _L is None: _L = json.loads((HERE / 'measure/levels.json').read_text()); _L['z'] = np.array(_L['z'])
    z = _L['z']; i, j = (np.asarray(x, float) - _L['x0']) / _L['d'], (np.asarray(y, float) - _L['y0']) / _L['d']; i, j = np.clip(i, 0, z.shape[1] - 1.001), np.clip(j, 0, z.shape[0] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b
    h = z[b, a] * (1 - u) * (1 - v) + z[b, a + 1] * u * (1 - v) + z[b + 1, a] * (1 - u) * v + z[b + 1, a + 1] * u * v; k = np.clip((np.asarray(y, float) - north(x) + 3) / 3, 0, 1); return h * (1 - k) + np.interp(x, *BORDER) * k
BORDER = ([-6204, -6172, -6140, -6116, -6092, -6052], [-6.69, -6.66, -6.80, -6.79, -6.69, -6.73])      # heights agreed with the road

def paving(step=6.):
    """Corners (project metres) and triangles of the paved top."""
    from scipy.spatial import Delaunay
    def walk(poly): q = np.vstack([poly, poly[:1]]); return np.vstack([a + (b - a) * np.linspace(0, 1, max(int(np.ceil(np.linalg.norm(b - a) / step)), 1), endpoint=False)[:, None] for a, b in zip(q, q[1:])])
    rim = walk(OUTLINE); hole = walk(HOLE); gx, gy = np.meshgrid(np.arange(-6240, -6026, step), np.arange(-372, max(y for _, y in STREET), step)); k = (inland(gx, gy) > step * .5) & (distance(gx, gy, HOLE) > step * .4) & ~within(gx, gy, HOLE); p = np.unique(np.vstack([rim, hole, np.column_stack([gx[k], gy[k]])]).round(4), axis=0)
    t = Delaunay(p).simplices; c = p[t].mean(1); a = p[t]; area = np.cross(np.column_stack([a[:, 1] - a[:, 0], np.zeros(len(a))]), np.column_stack([a[:, 2] - a[:, 0], np.zeros(len(a))]))[:, 2]; t = np.where(area[:, None] > 0, t, t[:, ::-1])[(abs(area) > 1e-4) & within(*c.T) & ~within(*c.T, HOLE)]
    return np.column_stack([p, level(*p.T)]), t
def skirt(line, out, low, step=6.):
    """Strip from an edge of the paving down to `low`, `out` metres further out for every metre down (0 = wall). The line runs with the paving on its left."""
    line = np.array(line, float); q = np.vstack([a + (b - a) * np.linspace(0, 1, max(int(np.ceil(np.linalg.norm(b - a) / step)), 1), endpoint=False)[:, None] for a, b in zip(line, line[1:])] + [line[-1:]]); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.column_stack([d[:, 1], -d[:, 0]]); z = level(*q.T)
    m = len(q); v = np.vstack([np.column_stack([q, z]), np.column_stack([q + n * (out * (z - low))[:, None], np.full(m, low)])]); i = np.arange(m - 1); return v, np.vstack([np.column_stack([i, m + i, m + i + 1]), np.column_stack([i, m + i + 1, i + 1])])
def edges(): return [('bank', *skirt(RIVER + HEAD[:1], 2., -12.)), ('bank', *skirt(HEAD, 1.2, -12.)), ('quay', *skirt(HEAD[-1:] + DOCK, 0., -12.)), ('rim', *skirt(POND + RIVER[:1], 0., -8.))]
if __name__ == '__main__':
    v, t = paving(); p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); assert (n[:, 2] > 0).all(); area = n[:, 2].sum() / 2; size = lambda a: (a[:, 0] * np.roll(a, -1, 0)[:, 1] - np.roll(a, -1, 0)[:, 0] * a[:, 1]).sum() / 2; real = size(OUTLINE) - size(HOLE); assert abs(area - real) < 1, (area, real); print(len(t), 'triangles', round(area), 'm2, heights', v[:, 2].min().round(2), v[:, 2].max().round(2))
