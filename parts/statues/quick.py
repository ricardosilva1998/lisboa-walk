# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Clay previews of a pool figure in seconds, without Blender and without the queue (plain numpy, well under 1 GB):
/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 parts/statues/quick.py <figure> <out prefix> [voxel mm[/head mm]] [views] [photo folder]
(Blender's own python: it has numpy, openvdb and OpenImageIO.) The body is the skin the last Blender run of that figure froze in cache/skin<sex>.npz (body.Frozen):
after a change of pose or body shape run preview.py or build.py once. Everything else (tail, leaves, hair, shell, locks, plate) is built fresh.
views, separated by commas: six (six sides), a view the figure names with Sculpt.view (skirt, tail, chest, hands, face, ...), az:el:size:x:y:z (degrees, metres;
0 is the front, 90 the figure's left side), a key of PHOTO (231S, ...) or photos (all of them): the clay through the fitted camera of that photo, standing where
the fountain puts it. With a photo folder (reference/refs) the photo views also write <prefix>_<key>_cmp.png (photo crop beside the clay at the same scale, landmarks
on both) and print OFF, how far each landmark is from TARGET in cm; those sheets hold photo pixels and are refused inside the project.
Voxel size 8 (the default) keeps the sculpting near 0.7 GB and each view near 0.5; with a second number (8/4) the head is rebuilt in its finer ball at that size; `last` draws the figure sculpted by the run before (cache/q/parts_<figure>.npz) again, for more views. `import cap` is the project's memory guard (tools/guard.py, 2 GB outside the queue): it ends a run that takes too much. Bigger: python3 parts/statues/q.py && python3 tools/slot.py <that python> parts/statues/quick.py ...
`quick.py --bronze <figure> <prefix> [views]` draws the built game mesh with tex.py's paint from the saved masks instead (see bronze()).
The surface is drawn as points 1.3 mm apart with smooth normals, one light, and shading from the depth picture (hollows dark, edges light)."""
import cap      # memory guard: ends this process over 2 GB outside the queue (tools/guard.py)
import gc, math, pathlib, subprocess, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; mem = lambda: round(sys.modules['guard'].taken() * 1e3)      # MB this process holds, as the guard counts it

# Cameras of the photos. Position and heading are the fits of ORIENTATION.md; height, pitch and (048) focal length were solved so that plate, stone block and the
# 1.65 m from plate bottom to head top land on the photo (within 4 px in all views). key = photo + place: (photo, width, height, x, y, z, heading, pitch in degrees, focal length in px).
# Heights are above our paving datum with the block top at TOP; when the fountain lowered the block by 0.22 m (to 0.82) the cameras came down with it: only the height above the plate is measured.
PHOTO = {'mermaid': {'231S': (231, 1920, 1334, 7.967, -66.895, 1.672, 114.54, 7.89, 1742), '230S': (230, 1920, 1348, -8.221, -67.121, 1.665, 69.23, 6.63, 1547), '48N': (48, 1920, 2888, 5, -43, 1.48, 212., 5.96, 4180), '177S': (177, 1280, 852, 11.992, -52.714, 1.48, 170.77, 11.2, 1049)},
         'triton': {'231E': (231, 1920, 1334, 7.967, -66.895, 1.672, 114.54, 7.89, 1742), '177E': (177, 1280, 852, 11.992, -52.714, 1.48, 170.77, 11.2, 1049), '48W': (48, 1920, 2888, 5, -43, 1.48, 212., 5.96, 4180)}}
PLACE, CX, CY, RAD, TOP = {'triton': 150, 'mermaid': 205}, .1, -50.5, 4.6, .82      # as in build.py: turn; fountain centre, distance, top of the stone block
MARK = dict(jet=(1, 0, 0), head=(1, 1, 0), elR=(0, 1, 1), elL=(.3, .4, 1), fold=(0, 1, 0), tail=(1, .5, 0), fin=(1, 0, 1))
# Where the same landmarks are in the photos (photo pixels, read off enlarged crops with a pixel grid, good to about 3 px): the run prints how far ours are off, in cm.
# tail: the neck at half its height; fin: the middle of the fin. Her fin is hidden behind the body in 231 S.
TARGET = {'mermaid': {'231S': dict(head=(628, 826), elR=(652, 897), elL=(713, 867), jet=(667, 814)), '230S': dict(tail=(1311, 890), fin=(1300, 858)), '48N': dict(tail=(765, 2010), fin=(757, 1795)), '177S': dict(tail=(284, 652), fin=(282, 625))},
          'triton': {'231E': dict(head=(1397, 842), elR=(1340, 866), elL=(1394, 900), jet=(1378, 826), tail=(1330, 955), fin=(1335, 917)), '177E': dict(head=(812, 520), elR=(728, 553), elL=(790, 596), jet=(770, 510), tail=(704, 668), fin=(740, 628))}}

def camera(name, key):
    """Of a photo view: px(points in the figure's own space, metres) -> photo pixels and depth; the crop box round the figure; pixels per metre there."""
    ph, W, H, x, y, z, hd, pt, f = PHOTO[name][key]; t = math.radians(dict(E=0, N=90, W=180, S=270)[key[-1]]); rz = t - math.pi / 2 + math.radians(PLACE[name]); at = np.array([CX + RAD * math.cos(t), CY + RAD * math.sin(t), TOP])
    hd, pt = math.radians(hd), math.radians(pt); d = np.array([math.cos(hd) * math.cos(pt), math.sin(hd) * math.cos(pt), math.sin(pt)]); rt = np.array([math.sin(hd), -math.cos(hd), 0]); up = np.cross(rt, d); eye = np.array([x, y, z])
    Rz = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    def px(p): w = np.atleast_2d(p).astype('f4') @ Rz.T.astype('f4') + (at - eye).astype('f4'); dep = w @ d.astype('f4'); return np.stack([W / 2 + f * (w @ rt.astype('f4')) / dep, H / 2 - f * (w @ up.astype('f4')) / dep], 1), dep
    base, top = px((0, 0, 0))[0][0], px((0, 0, 1.65))[0][0]; m = (base[1] - top[1]) / 1.65
    return px, [int(base[0] - 1.15 * m), int(top[1] - .35 * m), int(base[0] + 1.15 * m), int(base[1] + .25 * m)], m, (Rz.T @ rt, Rz.T @ up, Rz.T @ d), ph

STEP = .0015      # metres between the points of the cloud
def cloud(parts, step=STEP):
    """Points about `step` apart on the meshes (vertices, quads), with smooth normals, float32. Quads much smaller than that (scales, leaves, locks) are thinned at random
    to the same density: memory stays near 30 bytes per square millimetre of surface whatever the meshes are made of."""
    P, N = [], []; rng = np.random.default_rng(1)
    for v, q in parts:
        v = np.asarray(v, 'f4'); a, b, c, d = (v[q[:, i]] for i in range(4)); fn = np.cross(c - a, d - b); vn = np.zeros_like(v)
        for i in range(4): np.add.at(vn, q[:, i], fn)
        vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-12; ar = np.linalg.norm(fn, axis=1) / 2 / step ** 2; n = np.round(np.sqrt(ar)).astype(int).clip(1, 12)      # ar: how many points the quad should get
        keep = (ar >= 1) | (rng.random(len(q)) < ar); del a, b, c, d, fn; 
        for k in np.unique(n[keep]):
            m = keep & (n == k); u = ((np.arange(k) + .5) / k).astype('f4'); s, t = (x.ravel()[None, :, None] for x in np.meshgrid(u, u)); w = [(1 - s) * (1 - t), s * (1 - t), s * t, (1 - s) * t]
            P.append(sum(wi * v[q[m, i]][:, None] for i, wi in enumerate(w)).reshape(-1, 3)); N.append(sum(wi * vn[q[m, i]][:, None] for i, wi in enumerate(w)).reshape(-1, 3))
    return np.vstack(P), np.vstack(N)

def blur(a, r):
    for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge'), ax, dtype='f8'); n = a.shape[ax]; a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)
    return a

def draw(P, N, proj, w, h, ppm, A=None):
    """Clay picture (h x w x 3, 0..1) and its cover. proj(points, normals) gives pixels, depth (metres, larger is further) and normals in view axes (right, up, towards
    the eye). The points go through in pieces of 400,000, so a view costs little memory. With A (linear albedo per point) it is the painted bronze in sun instead of clay."""
    D = np.full((h, w), np.inf, 'f4'); G = np.zeros((h, w, 3), 'f4'); C = None if A is None else np.zeros((h, w, 3), 'f4')
    for s in range(0, len(P), 400000):
        xy, dep, nv = proj(P[s:s + 400000], N[s:s + 400000]); i, j = np.round(xy[:, 1]).astype('i4'), np.round(xy[:, 0]).astype('i4'); k = (i >= 0) & (i < h) & (j >= 0) & (j < w) & (nv[:, 2] > -.2); i, j, dep, nv = i[k], j[k], dep[k], nv[k]
        o = np.argsort(-dep); i, j, dep, nv = i[o], j[o], dep[o], nv[o]; m = dep < D[i, j]; D[i[m], j[m]] = dep[m]; G[i[m], j[m]] = nv[m]
        if A is not None: C[i[m], j[m]] = A[s:s + 400000][k][o][m]      # sorted from far to near: of several points on one pixel the nearest is written last
    for _ in range(max(1, math.ceil(STEP * ppm * 1.3) - 1)):      # points lie further apart than the pixels of a close view: every point grows by a pixel over what is empty or lies more than 4 mm behind it
        D0, G0, C0 = D.copy(), G.copy(), None if C is None else C.copy()
        for sh in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s = np.roll(D0, sh, (0, 1)); m = s < D - .004; D[m] = s[m]; G[m] = np.roll(G0, sh, (0, 1))[m]
            if C is not None: C[m] = np.roll(C0, sh, (0, 1))[m]
    cov = np.isfinite(D); n = G; L = np.array([-.45, .55, .70], 'f4'); L /= np.linalg.norm(L); lam = np.clip(n @ L, 0, 1) * .62 + .30 + .10 * np.clip(n @ np.array([.7, -.2, .3], 'f4'), 0, 1)
    Df = np.where(cov, D, np.nan); far = np.nanmax(Df) if cov.any() else 0; Df = np.where(cov, D, far + .05)
    for r_m, gain in ((.006, 14.), (.03, 3.5), (.12, 1.2)):      # hollows darker, ridges lighter, at three sizes
        r = max(1, int(r_m * ppm)); lam = lam * np.clip(1 + gain * np.clip(blur(Df, r) - Df, -.05, .02), .35, 1.25)
    if C is not None:      # sun from the upper left in front, a blue sky above, the albedo of the paint: rough, but it shows where the dark and the colours sit from 3 and 8 m
        lam = (np.clip(n @ L, 0, 1)[..., None] * np.array([2.3, 2.2, 2.0], 'f4') + (.45 + .35 * n[..., 1:2]) * np.array([.50, .58, .72], 'f4')) * (lam / np.maximum(np.clip(n @ L, 0, 1) * .62 + .30 + .10 * np.clip(n @ np.array([.7, -.2, .3], 'f4'), 0, 1), .05))[..., None] * .42
        global SEEN; SEEN = C[cov]      # the albedo of what this view shows, for bronze()'s shares
        return np.where(cov[..., None], (lam * C).clip(0, 1), .16).astype('f4'), cov
    img = np.where(cov[..., None], (lam[..., None] * np.array([.80, .79, .76])).clip(0, 1), .16).astype('f4'); return img, cov

def save(path, img):
    """PNG written with zlib alone: importing OpenImageIO costs a quarter of a gigabyte."""
    import struct, zlib
    b = np.ascontiguousarray((np.clip(img, 0, 1).astype('f4') ** np.float32(1 / 2.2) * 255 + .5).astype(np.uint8)); h, w = b.shape[:2]; raw = np.concatenate([np.zeros((h, 1), np.uint8), b.reshape(h, w * 3)], 1).tobytes()
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d)); pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 3)) + ch(b'IEND', b''))

def cross(img, p, col, r=7):
    i, j = int(p[1]), int(p[0])
    if 0 <= i < img.shape[0] and 0 <= j < img.shape[1]: img[max(i - r, 0):i + r + 1, max(j - 1, 0):j + 2] = col; img[max(i - 1, 0):i + 2, max(j - r, 0):j + r + 1] = col

def ortho(P, N, az, el, c, size, px, A=None):
    r, e = math.radians(az), math.radians(el); d = np.array([-math.sin(r) * math.cos(e), math.cos(r) * math.cos(e), -math.sin(e)]); rt = np.array([math.cos(r), math.sin(r), 0]); up = np.cross(rt, d); d, rt, up = (x.astype('f4') for x in (d, rt, up)); c = np.asarray(c, 'f4')      # d: the way the camera looks
    def proj(p, n): q = p - c; return np.stack([px / 2 + q @ rt * (px / size), px / 2 - q @ up * (px / size)], 1), q @ d, np.stack([n @ rt, n @ up, -(n @ d)], 1)
    return draw(P, N, proj, px, px, px / size, A)[0]

def bronze(name, pre, views='0:6:2.2:0:0:.83,200:6:2.2:0:0:.83'):
    """The game mesh (cache/<name>.npz) with the paint of tex.py from the saved masks (cache/masks/), as points in sun: <prefix>_bronze_<n>.png per view az:el:size:x:y:z.
    For judging where dark, wet and coloured zones sit before a render is spent. No normal map, no gloss."""
    sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; import tex
    args, ny = tex.masks(name); tex.EXTRA['ny'] = ny; col = tex.patina(name, *args)[0].astype('f4'); del args, ny; gc.collect(); d = np.load(HERE / 'cache' / f'{name}.npz'); v, f, uv = d['v'], d['f'], d['uv']; rng = np.random.default_rng(2)
    a, b, c = (v[f[:, i]] for i in range(3)); fn = np.cross(b - a, c - a); k = np.repeat(np.arange(len(f)), np.maximum(1, np.round(np.linalg.norm(fn, axis=1) / 2 / STEP ** 2)).astype(int)); r1, r2 = rng.random(len(k), 'f4'), rng.random(len(k), 'f4'); fl = r1 + r2 > 1; r1[fl], r2[fl] = 1 - r1[fl], 1 - r2[fl]
    P = (a[k] + (b[k] - a[k]) * r1[:, None] + (c[k] - a[k]) * r2[:, None]).astype('f4'); U = uv[k, 0] + (uv[k, 1] - uv[k, 0]) * r1[:, None] + (uv[k, 2] - uv[k, 0]) * r2[:, None]; N = (fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12))[k].astype('f4')
    A = col[np.clip(((1 - U[:, 1]) * col.shape[0]).astype(int), 0, col.shape[0] - 1), np.clip((U[:, 0] * col.shape[1]).astype(int), 0, col.shape[1] - 1)]; del col, U, a, b, c; gc.collect()
    for i, vw in enumerate(views.split(',')):
        z, e, sz, *c = map(float, vw.split(':')); save(f'{pre}_bronze_{i}.png', ortho(P, N, z, e, c, sz, 1100, A)); lum = SEEN @ np.array([.2126, .7152, .0722], 'f4')
        print('BRONZE', vw, 'of what shows: pale (albedo over .38)', round(float((lum > .38).mean()), 3), 'dark (under .16)', round(float((lum < .16).mean()), 3), 'median of the pale', np.median(SEEN[lum > .38], 0).round(3), mem(), 'MB', flush=True)

def sculpt(name, out, h, fine):
    """Sculpts the figure and leaves its meshes, marks and views in the file `out`. Runs as a process of its own: what sculpting leaves behind in memory is gone before the drawing starts."""
    sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; import figures
    b = getattr(figures.module(name), name)(h, fine=fine); v, q = figures.join(b.parts()); np.savez(out, v=v.astype('f4'), q=q.astype('i4'), meta=np.array(dict(marks=b.marks, land=b.land, views=b.views), object)); print('SCULPTED', mem(), 'MB', flush=True)

def main(a):
    """Sculpts in one process, then draws each view in a process of its own: memory a process has used once is not given back, so views in a row would add up to more than 1 GB."""
    name, pre = a[0], a[1]; vox = a[2] if len(a) > 2 else '8'; views = a[3].split(',') if len(a) > 3 else ['six']; pathlib.Path(pre).parent.mkdir(parents=True, exist_ok=True); keep = HERE / 'cache' / 'q' / f'parts_{name}.npz'; keep.parent.mkdir(parents=True, exist_ok=True)
    if vox != 'last': h, fine = [float(x) / 1000 for x in vox.split('/') + ['0']][:2]; subprocess.run([sys.executable, __file__, '--sculpt', name, str(keep), str(h), str(fine)], check=True)
    for v in [k for x in views for k in (PHOTO[name] if x == 'photos' else [x])]: subprocess.run([sys.executable, __file__, '--draw', name, pre, v, *a[4:5]], check=True)

def view(name, pre, v, refs=None):
    t0 = time.time(); d = np.load(HERE / 'cache' / 'q' / f'parts_{name}.npz', allow_pickle=True); meta = d['meta'].item(); P, N = cloud([(d['v'], d['q'])]); del d; gc.collect(); b = type('B', (), meta)
    if True:
        if v == 'six': c = (P.min(0) + P.max(0)) / 2; s = (P.max(0) - P.min(0)).max() * 1.04; save(f'{pre}_six.png', np.vstack([np.hstack([ortho(P, N, z, 0, c, s, 640) for z in r]) for r in ((0, 60, 120), (180, 240, 300))]))
        elif v in b.views: *c, s, az = b.views[v]; save(f'{pre}_{v}.png', np.hstack([ortho(P, N, z, e, c, s, 720) for z, e in az]).astype('f4'))
        elif ':' in v: z, e, s, *c = map(float, v.split(':')); save(f'{pre}_{v.replace(":", "_")}.png', ortho(P, N, z, e, c or (0, 0, .8), s, 1100))
        elif v in PHOTO[name]:
            px, box, m, (rt, up, d), ph = camera(name, v); zoom = max(1, round(1000 / (box[3] - box[1]))) if box[3] - box[1] < 1300 else .5; rt, up, d = (x.astype('f4') for x in (rt, up, d)); w, hh = int((box[2] - box[0]) * zoom), int((box[3] - box[1]) * zoom); o = np.array(box[:2], 'f4')      # a big photo (048) is drawn at half size o = np.array(box[:2], 'f4')
            def proj(p, n): xy, dep = px(p); return (xy - o) * zoom, dep, np.stack([n @ rt, n @ up, -(n @ d)], 1)
            img, cov = draw(P, N, proj, w, hh, m * zoom); mk = {k: (px(p)[0][0] - box[:2]) * zoom for k, p in b.land.items()}; clean = img.copy()
            for k, p in mk.items(): cross(img, p, MARK[k])
            save(f'{pre}_{v}.png', img); print('OFF cm', name, v, {k: round(float(np.linalg.norm(mk[k] / zoom + box[:2] - t)) / m * 100) for k, t in TARGET[name].get(v, {}).items()}, 'px per m', round(m * zoom), flush=True)
            if refs:
                out = pathlib.Path(f'{pre}_{v}_cmp.png').resolve(); assert HERE.parents[1] not in out.parents, 'sheets with photo pixels stay out of the project'; bw, bh = box[2] - box[0], box[3] - box[1]
                raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', str(pathlib.Path(refs) / f'{ph:03d}.jpg'), '-vf', f'format=rgb24,crop={bw}:{bh}:{box[0]}:{box[1]}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
                pp = (np.frombuffer(raw, np.uint8).reshape(bh, bw, 3).astype('f4') / 255) ** 2.2; pp = np.repeat(np.repeat(pp, zoom, 0), zoom, 1) if zoom >= 1 else pp[::2, ::2][:hh, :w]; over = pp.copy()
                edge = cov & ~(np.roll(cov, 2, 0) & np.roll(cov, -2, 0) & np.roll(cov, 2, 1) & np.roll(cov, -2, 1)); over[edge] = (1, .9, 0)
                for k, t in TARGET[name].get(v, {}).items(): cross(pp, (np.array(t) - box[:2]) * zoom, MARK[k])
                for k, p in mk.items(): cross(over, p, MARK[k])
                tick = (np.arange(hh) % max(int(m * zoom / 10), 1) < 2)[:, None] & (np.arange(w) < 10)[None]; over[tick] = (1, 1, 1); save(out, np.hstack([pp, clean, over]))      # ticks every 10 cm down the left edge
        print('VIEW', v, round(time.time() - t0, 1), 's', mem(), 'MB', {k: np.round(x, 3) for k, x in b.marks.items()} if v == 'six' else '', flush=True)

if __name__ == '__main__': sculpt(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5])) if sys.argv[1] == '--sculpt' else view(*sys.argv[2:]) if sys.argv[1] == '--draw' else bronze(*sys.argv[2:]) if sys.argv[1] == '--bronze' else main(sys.argv[1:])
