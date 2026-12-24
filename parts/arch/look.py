# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Check the shape in seconds, without Blender: draws the model with a small z-buffer from the camera of a photo and lays its edges over the photo. Pictures go to a scratch folder, never into the project.
uv run -q --with numpy --with pillow python parts/arch/look.py <photo file, or - > <camera, or u,v,z:u,v,z:mm> <out.jpg> [--fine] [--only tower,wings,...] [--crop x0,y0,x1,y1] [--wide 1000]"""
import argparse, json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import figures      # before geo.py puts ../buildings in front, which has a figures.py too
from geo import *; import model as M; from solve import proj; from PIL import Image
GREY = dict(field=.42, pane=.12, iron=.08, white=.85, tile_old=.25, tile_new=.40, bronze=.1, wreath=.12, floor=.5, mark=.25, plaster=.6); SUN = np.array([-.766, -.025, .643])
def whole(f, only=None):
    P = dict(tower=M.tower, vault=M.vault, fronts=M.fronts, wings=M.wings, figures=figures.all_figures, floor=lambda m, f: M.floor(m)); m = Mesh()
    for k, fn in P.items():
        if not only or k in only: fn(m, f)
    if not only or 'caps' in only:
        C = {}; [put(m, C.setdefault((w, h), M.capital(f, w, h)), at, face) for w, h, at, face in M.capitals(m, f)]
    if not only or 'clock' in only: put(m, M.clock(f), (0, M.VN, 0), 'N')
    return m
def draw(m, cam, wh, box, wide):
    s = wide / (box[2] - box[0]); high = round((box[3] - box[1]) * s); v = np.array(m.v, float); T = np.array([(f[0], f[i], f[i + 1], k) for k, f in enumerate(m.f) for i in range(1, len(f) - 1)]); u, vv, e, h, p = cam[:5]; fw = np.array([math.sin(h) * math.cos(p), math.cos(h) * math.cos(p), math.sin(p)])
    A, B, C = (v[T[:, i]] for i in range(3)); N = np.cross(B - A, C - A); L = np.linalg.norm(N, axis=1); ok = L > 1e-10; T, N, A = T[ok], N[ok] / L[ok, None], A[ok]; d = (v - cam[:3]) @ fw; q = (proj(cam, np.where(d[:, None] > .3, v, np.array(cam[:3]) + fw), wh) - box[:2]) * s; ok = d[T[:, :3]].min(1) > .3; T, N, A = T[ok], N[ok], A[ok]
    back = ((A - cam[:3]) * N).sum(1) > 0; col = np.array([GREY.get(m.m[k], .72) for k in T[:, 3]]) * (.42 + .22 * N[:, 2] * .5 + .5 * np.maximum(0, N @ SUN) + .10 * np.abs(N[:, 1])) * np.array(m.t)[T[:, :3]].mean((1, 2)); Z = np.full((high, wide), 1e9); I = np.full((high, wide), -1); P = q[T[:, :3]]; lo, hi = np.floor(P.min(1)).astype(int), np.ceil(P.max(1)).astype(int); inv = 1 / d[T[:, :3]]
    for i in np.nonzero((hi[:, 0] >= 0) & (hi[:, 1] >= 0) & (lo[:, 0] < wide) & (lo[:, 1] < high))[0]:
        x0, y0 = max(lo[i, 0], 0), max(lo[i, 1], 0); x1, y1 = min(hi[i, 0], wide - 1), min(hi[i, 1], high - 1); (ax, ay), (bx, by), (cx, cy) = P[i]; D = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(D) < 1e-9: continue
        X, Y = np.arange(x0, x1 + 1)[None] + .5, np.arange(y0, y1 + 1)[:, None] + .5; a = ((by - cy) * (X - cx) + (cx - bx) * (Y - cy)) / D; b = ((cy - ay) * (X - cx) + (ax - cx) * (Y - cy)) / D; c = 1 - a - b; z = 1 / np.maximum(a * inv[i, 0] + b * inv[i, 1] + c * inv[i, 2], 1e-6); W = np.s_[y0:y1 + 1, x0:x1 + 1]; w = (a >= -1e-6) & (b >= -1e-6) & (c >= -1e-6) & (z < Z[W]); Z[W][w] = z[w]; I[W][w] = i
    rgb = np.repeat(np.clip(col, 0, 1)[:, None], 3, 1); rgb[back] = (1, 0, 1); img = np.vstack([rgb, (.55, .7, .95)])[I]; nm = np.vstack([N, (0, 0, 0)])[I]; E = np.zeros(I.shape, bool)
    for ax in (0, 1): S = [slice(None)] * 2; S[ax] = slice(0, -1); E[tuple(S)] |= (np.abs(np.diff(nm, axis=ax)).sum(-1) > .3) | (np.abs(np.diff(np.log(Z), axis=ax)) > .008)
    return img, E, back.sum()
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('photo'); a.add_argument('cam'); a.add_argument('out'); a.add_argument('--fine', action='store_true'); a.add_argument('--only'); a.add_argument('--crop'); a.add_argument('--wide', type=int, default=1000); o = a.parse_args(); m = whole(o.fine, o.only and o.only.split(','))
    if ':' in o.cam: p, q, mm = o.cam.split(':'); p, q = (np.array([float(x) for x in t.split(',')]) for t in (p, q)); d = q - p; wh = (1500, 1000); cam = [*p, math.atan2(d[0], d[1]), math.atan2(d[2], math.hypot(*d[:2])), 0, float(mm) / 36 * 1500, 0]
    else: c = json.loads((HERE / 'cams.json').read_text())[o.cam]; cam, wh = c['cam'], c['size']
    box = tuple(map(float, o.crop.split(','))) if o.crop else (0, 0, *wh); img, E, bk = draw(m, cam, wh, box, o.wide); r = Image.fromarray((np.clip(img, 0, 1) ** .7 * 255).astype(np.uint8))
    if o.photo != '-': ph = Image.open(o.photo).convert('RGB').resize(r.size, 3, box=box); x = np.asarray(ph).copy(); x[E] = (0, 90, 255); z = Image.new('RGB', (2 * r.width, r.height)); z.paste(r, (0, 0)); z.paste(Image.fromarray(x), (r.width, 0)); r = z
    r.save(o.out, quality=90); print(o.out, tris(m), 'triangles; the camera sees', bk, 'backs in all')
