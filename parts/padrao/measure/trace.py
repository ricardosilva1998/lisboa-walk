# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outlines on the compass rose's middle disc (land of the world map, leaves and stars), read as polygons in metres from photos 131 and 145, straightened by the 8 arrow tips -> rose_lines.json. Outlines only: colours and stones are drawn by art.py.
uv run -q --with numpy --with scipy --with pillow --with scikit-image python parts/padrao/measure/trace.py <folder with 131.jpg and 145.jpg, 1920 px wide> [<check.png>]
Map frame: x east, y north on the map, middle of the disc (0, 0), metres."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, label, map_coordinates, zoom
from scipy.interpolate import Akima1DInterpolator as smooth
from skimage.measure import approximate_polygon, find_contours
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; R, MAP_TO_ARROWS, HALF, S = 11.5, np.radians(10.2), 8.2, 100
TIPS = {131: ([(483, 35), (873, 105), (1125, 355), (1075, 690), (680, 897), (193, 805), (0, 490), (125, 183)], 1920 / 1200), 145: ([(533, 85), (740, 120), (887, 264), (874, 468), (648, 609), (365, 547), (247, 346), (335, 170)], 1920 / 1163)}
def flat(folder, n):
    a = -MAP_TO_ARROWS + np.arange(8) * np.pi / 4; X = np.column_stack([np.sin(a), np.cos(a)]); Q = np.array(TIPS[n][0], float) * TIPS[n][1]; A = []
    for (x, y), (u, v) in zip(X, Q): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    H = np.linalg.svd(np.array(A))[2][-1].reshape(3, 3); im = np.asarray(Image.open(pathlib.Path(folder) / f'{n}.jpg').convert('RGB')).astype(float); g = np.arange(-HALF, HALF, 1 / S) / R; x, y = np.meshgrid(g, -g); q = H @ np.stack([x.ravel(), y.ravel(), np.ones(x.size)]); q = q[:2] / q[2]; return np.stack([map_coordinates(im[..., c], [q[1], q[0]], order=1) for c in range(3)], -1).reshape(*x.shape, 3)
def lines(f, level, least, tol=.6):
    """Closed outlines (metres) of f > level, on a grid twice as fine; holes run the other way."""
    f = np.pad(zoom(f, 2, order=1), 1, constant_values=-9); out = []
    for c in find_contours(f, level):
        a = np.roll(c, -1, 0); area = abs((c[:, 0] * a[:, 1] - a[:, 0] * c[:, 1]).sum()) / 2 / (2 * S) ** 2
        if area > least and np.allclose(c[0], c[-1]): c = approximate_polygon(c, tol)[-2::-1]; out.append(np.column_stack([(c[:, 1] - 1) / (2 * S) - HALF, HALF - (c[:, 0] - 1) / (2 * S)]).round(3).tolist())
    return out
def curve(n, x, y): g = np.clip(np.arange(n), x[0], x[-1]); k = 7; return np.where(g < x[k], smooth(x[:k + 1], y[:k + 1])(np.minimum(g, x[k])), smooth(x[k:], y[k:])(np.maximum(g, x[k])))      # a cusp in the middle
def main(folder, check=None):
    A, B = flat(folder, 131), np.roll(flat(folder, 145), (1, 5), (0, 1)); blur = lambda a, s: np.stack([gaussian_filter(a[..., c], s) for c in range(3)], -1); n = len(A); yy, xx = np.mgrid[:n, :n]
    def land(a, mid, dark): b = blur(a, 1.); m = b.mean(2); return .5 * (b[..., 0] - b[..., 2]) / m / mid + .5 * (dark[0] - m) / (dark[0] - dark[1])
    la, lb = land(A, .22, (186, 128)), land(B, .36, (215, 150)); box = lambda x0, y0, x1, y1: (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1); top = curve(n, [238, 300, 400, 500, 600, 660, 760, 823, 880, 1000, 1100, 1200, 1300, 1360, 1407], [462, 490, 503, 492, 470, 462, 478, 508, 477, 470, 492, 515, 525, 515, 484]); low = curve(n, [226, 300, 380, 500, 600, 700, 760, 830, 900, 1000, 1100, 1200, 1280, 1340, 1396], [1146, 1114, 1106, 1125, 1152, 1166, 1160, 1130, 1163, 1168, 1148, 1128, 1126, 1140, 1172])
    f = np.where(box(330, 640, 420, 830) | box(1292, 1062, 1345, 1140) | box(1150, 1098, 1225, 1140), lb, la); inmap = (xx > 236) & (xx < 1402) & (yy > top[xx] + 1) & (yy < low[xx] - np.where((xx > 1130) & (xx < 1330), 1, 4)); f = np.where(inmap, f, -1)
    for b in ((670, 660, 745, 745), (1275, 920, 1390, 1032), (990, 1040, 1055, 1110), (640, 1035, 715, 1115), (240, 540, 330, 1000), (240, 830, 395, 1100), (700, 990, 812, 1200), (812, 1072, 960, 1200), (1010, 480, 1095, 535), (560, 755, 640, 815), (1045, 1040, 1130, 1170), (1350, 1050, 1410, 1180), (225, 640, 325, 840), (1330, 1045, 1410, 1180), (872, 1050, 925, 1080), (325, 780, 362, 822)): f[box(*b) & ~box(815, 700, 948, 1072)] = -1
    f = f + .06; m, k = label(f > .5); size = np.bincount(m.ravel()); f[(size[m] < 90) & (f > .5)] = .3
    lum = blur(A, .7).mean(2); d = np.hypot(xx - 819, yy - 813) / S; orn = (d < 6.76) & ~((xx > 224) & (xx < 1410) & (yy > top[xx] - 5) & (yy < low[xx] + 5)); w = lum.copy(); mir = lambda a, c: a[:, np.clip((2 * c - np.arange(n)).round().astype(int), 0, n - 1)]
    side = (xx < 238) & (yy > 480) & (yy < 1120); r = np.roll(mir(lum, 817), 0, 1); w = np.where(side, r, w); w = np.where((yy > 1120) & (xx > 865) & (xx < 1400) & (yy > low[xx]), mir(lum, 809), w); lb2 = blur(B, .7).mean(2) * .85; mid = box(690, 1140, 866, 1250) & orn; w = np.where(mid, np.where(xx < 812, lb2, mir(lb2, 809)), w); w = np.where(orn, w, 0)
    out = dict(land=lines(f, .5, .002), leaves=lines(np.where(orn & ~((d > 6.2) & (xx > 1200) & (yy > 1165)), w, 0), 128, .0006, .5), top=[[(a - n / 2) / S, (n / 2 - top[a]) / S] for a in range(238, 1408, 13)] + [[5.87, 3.36]], low=[[(a - n / 2) / S, (n / 2 - low[a]) / S] for a in range(226, 1397, 13)] + [[5.76, -3.52]])
    out['land'] = [p for p in out['land'] if not (min(q[0] for q in p) > 5.6 or .5 < np.mean([q[0] for q in p]) < 1.05 and np.mean([q[1] for q in p]) < -2.3)]      # stray bits: right edge, feet of visitors
    (HERE / 'rose_lines.json').write_text(json.dumps(out)); print({k: (len(v), sum(map(len, v)) if k in ('land', 'leaves') else '') for k, v in out.items()}, (HERE / 'rose_lines.json').stat().st_size // 1000, 'kB')
    if check:
        im = Image.new('RGB', (n, n), (70, 78, 88)); dr = ImageDraw.Draw(im); px = lambda p: [((x + HALF) * S, (HALF - y) * S) for x, y in p]; dr.polygon(px(out['top'] + out['low'][::-1]), fill=(220, 215, 205))
        for k, c, bg in (('land', (180, 110, 95), (220, 215, 205)), ('leaves', (225, 222, 210), (70, 78, 88))):
            for p in sorted(out[k], key=lambda p: -abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])))): s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])); dr.polygon(px(p), fill=c if s > 0 else bg)
        im.save(check)
if __name__ == '__main__': main(*sys.argv[1:])
