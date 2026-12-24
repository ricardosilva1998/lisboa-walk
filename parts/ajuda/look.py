# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain pictures of our triangles without browser or Blender (numpy only, z-buffer).   sh parts/ajuda/run.sh look.py detail|plain|galo [view ...] -> cache/look_<what>_<view>.png"""
import sys, math, pathlib, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent
COL = dict(aj_stone=(225, 224, 208), aj_rust=(200, 196, 180), aj_white=(240, 240, 236), aj_tile=(158, 88, 66), aj_grey=(130, 130, 128), ajuda_west_glass=(97, 127, 145), aj_iron=(60, 60, 60), aj_galo=(214, 204, 184), aj_dark=(40, 40, 42), aj_bronze=(80, 90, 74), aj_copper=(96, 140, 118), aj_rust_iron=(110, 80, 60), aj_earth=(222, 192, 158), aj_grass=(92, 110, 54), aj_hedge=(70, 96, 36), aj_field=(215, 210, 198), aj_sett=(150, 142, 132), aj_road=(90, 90, 92), aj_park=(140, 137, 131), aj_soil=(120, 92, 66), aj_water=(80, 120, 140), aj_flag=(190, 185, 172), aj_court=(96, 98, 88), aj_pink=(214, 170, 150), aj_wall=(214, 206, 190), aj_front=(255, 255, 255), aj_steps=(222, 220, 206), aj_plain=(255, 255, 255))
def pictures(): return {m: np.asarray(Image.open(HERE / f'tex/{f}.webp').convert('RGB'), float) for m, f in dict(aj_front='front', ajuda_palace_glass='window').items()}
def draw(items, eye, aim, name, fov=50., W=1400, H=900, back=True):
    """back: faces seen from behind are painted magenta, so a wall that is inside out shows at once."""
    eye, aim = np.array(eye, float), np.array(aim, float); f = aim - eye; f /= np.linalg.norm(f); r = np.cross(f, [0, 0, 1]); r /= np.linalg.norm(r); u = np.cross(r, f); k = H / 2 / math.tan(math.radians(fov) / 2); img = np.zeros((H, W, 3)) + (176, 200, 224); zb = np.zeros((H, W)); sun = np.array([-.35, -.55, .76]) if False else np.array([.55, -.5, .67]); pic = pictures()
    for it in items:
        P = np.asarray(it['P'], float); C = np.stack([(P - eye) @ r, (P - eye) @ u, (P - eye) @ f], -1); ok = (C[..., 2] > .15).all(1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; away = np.einsum('ij,ij->i', n, eye - P[:, 0]) < 0
        base = np.array(COL.get(it['mat'], (255, 0, 0)), float); tex = pic.get(it['mat']); t = it.get('tint')
        S = np.stack([W / 2 + k * C[..., 0] / np.maximum(C[..., 2], .01), H / 2 - k * C[..., 1] / np.maximum(C[..., 2], .01)], -1); lo, hi = np.floor(S.min(1)), np.ceil(S.max(1)); ok &= (hi[:, 0] >= 0) & (lo[:, 0] < W) & (hi[:, 1] >= 0) & (lo[:, 1] < H)
        for i in np.nonzero(ok)[0]:
            (ax, ay), (bx, by), (cx, cy) = S[i]; D = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
            if abs(D) < 1e-6: continue
            x0, y0 = max(int(lo[i, 0]), 0), max(int(lo[i, 1]), 0); x1, y1 = min(int(hi[i, 0]) + 1, W), min(int(hi[i, 1]) + 1, H); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); v = ((X - ax) * (cy - ay) - (Y - ay) * (cx - ax)) / D; w = ((bx - ax) * (Y - ay) - (by - ay) * (X - ax)) / D; q = 1 / C[i, :, 2]; iz = q[0] * (1 - v - w) + q[1] * v + q[2] * w; m = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6) & (iz > zb[y0:y1, x0:x1])
            if not m.any(): continue
            nn = -n[i] if away[i] else n[i]; l = .42 + .16 * nn[2] + .55 * max(0., float(nn @ sun))
            if tex is not None: g = it['uv'][i] * q[:, None]; uv = (g[0] * (1 - v - w)[m][:, None] + g[1] * v[m][:, None] + g[2] * w[m][:, None]) / iz[m][:, None]; h_, w_ = tex.shape[:2]; c = tex[((1 - uv[:, 1]) % 1 * h_).astype(int) % h_, (uv[:, 0] % 1 * w_).astype(int) % w_]
            else: c = base * (np.asarray(t[i]).mean(0) if t is not None else 1)
            if back and away[i]: c = np.array([255., 0, 255])
            zb[y0:y1, x0:x1][m] = iz[m]; img[y0:y1, x0:x1][m] = np.clip(c * l, 0, 255)
    o = HERE / f'cache/look_{name}.png'; Image.fromarray(img.astype('uint8')).save(o); print(o.name)
import land
V = lambda u, v, z: (*map(float, land.W(u, v)), z)
VIEWS = dict(east=(V(64, -75, 82), V(64, 0, 92)), corner=(V(-35, -45, 84), V(15, 5, 90)), portico=(V(58, -14, 80.6), V(65, 5, 87)), court=(V(50, 44, 80.6), V(72, 90, 88)), way=(V(64.6, 4, 80.6), V(64.6, 40, 81)), west=(V(35, 150, 84), V(72, 108, 92)), air=(V(-70, -90, 170), V(64, 55, 85)), south=(V(-70, 60, 78), V(5, 60, 88)), galo=(V(160, -20, 82), V(175, 0, 99)))
if __name__ == '__main__':
    import palace; from shape import Bag
    what = sys.argv[1]
    if what == 'galo':
        c = land.GALO.centroid; m = Bag(); palace.galo(m); draw(m.items('g'), (c.x + 30, c.y - 22, 83), (c.x, c.y, 99), 'galo', 52, 800, 1000)
    else:
        i = getattr(palace, what)().items(what)
        for v in sys.argv[2:]: draw(i, *VIEWS[v], f'{what}_{v}')
