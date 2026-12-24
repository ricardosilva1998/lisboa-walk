# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Clay picture of the sculpted figures (cache/fig_*.npz) with the monument behind them, in seconds, without Blender or a browser.
uv run -q --python 3.13 --with scipy --with pillow python parts/padrao/look_figs.py <out.png> <names with commas | all> [view ...] [--px 520] [--box x0,y0,x1,y1] [--crop 0,0,1,.3] [--beside <folder of the photos>] [--marks]
view: 33 or 1 (solved photo cameras), 23 (photo 23, fitted roughly on the heads), walk:<degrees>:<metres> (a walker's eye; 0 = from the south, 90 = from the west), level:<degrees>:<metres> (the same at the figures' height),
or eye:target:f in the own frame (u,v,z:u,v,z:focal length / width); several views are put side by side.
--box = a part of the photo in its pixels (width as in measure/fit.py SIZE); without it, the box round the named figures. --beside pastes that part of photo <folder>/<view>.jpg on the left (keep such pictures out of the project)."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import json, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE / 'measure')]
import look, model
from fit import SIZE, axes, project
KIND = 'fig'      # --kind rel: the figures traced with relief.py
CLAY = np.array([.80, .76, .70])
SIZE = dict(SIZE); SIZE[23] = (1920, 1280); CAMS = {int(k): np.array(v) for k, v in json.loads((HERE / 'measure/cams.json').read_text()).items()}
CAMS[23] = np.array([-36.9, -41.5, -5.2, .873, .327, -.012, .93, 0, 0])      # set by fit23() below

def load(names):
    """Triangles, corner normals and shade of the figures, then the monument (flat, no shade of its own)."""
    T, N, S = [], [], []
    for f in sorted((HERE / 'cache').glob(KIND + '_*.npz')):
        if names != ['all'] and f.stem[4:] not in names: continue
        d = np.load(f); t = d['f'].astype(int); T.append(d['v'][t].astype(float)); N.append(d['n'][t].astype(float)); S.append(d['ao'][t].astype(float))
    n = sum(len(t) for t in T)
    for a, v, t in model.bodies():
        if a in ('prow', 'tower') or a.startswith('sail'): p = v[t]; m = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12; T.append(p); N.append(np.repeat(m[:, None], 3, 1)); S.append(np.ones((len(t), 3)))
    return np.vstack(T), np.vstack(N), np.vstack(S), n
def view(a, mid):
    if a.isdigit(): return CAMS[int(a)], SIZE[int(a)]
    if a.startswith(('walk', 'level')):      # walk:<degrees round from south over west>:<metres away> = a walker's eye 1.7 m above the paving; level: the same at the figures' own height
        k, az, d = a.split(':'); az = np.radians(float(az)); e = mid + float(d) * np.array([-np.sin(az), -np.cos(az), 0]); e[2] = -4.65 if k == 'walk' else mid[2]; a = ','.join(map(str, e)) + ':' + ','.join(map(str, mid)) + ':1'
    e, t, f = a.split(':'); e, t = (np.array([float(v) for v in x.split(',')]) for x in (e, t)); d = t - e; return np.array([*e, np.arctan2(d[1], d[0]), np.arctan2(d[2], np.hypot(d[0], d[1])), 0, np.log(float(f)), 0, 0]), (1200, 1200)
def shoot(T, N, S, nfig, c, wh, box, px):
    """One picture of the part `box` of the camera's frame, px pixels on its longer side."""
    k = px / max(box[2] - box[0], box[3] - box[1]); w, h = int((box[2] - box[0]) * k), int((box[3] - box[1]) * k); fw = axes(*c[3:6])[2]
    def cam(P): return (project(c, P, wh) - box[:2]) * k, (P - c[:3]) @ fw
    q = np.stack([cam(T[:, i])[0] for i in range(3)], 1); see = (q.min(1) < [w, h]).all(1) & (q.max(1) > 0).all(1) & (((T - c[:3]) @ fw) > .5).all(1); i0 = np.nonzero(see)[0]; I, B, _ = look.draw(T[i0], np.clip(q[i0], -w, 2 * w), cam, w, h); hit = I >= 0; j = i0[I[hit]]; B = B[hit]
    n = np.einsum('ij,ijk->ik', B, N[j]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; ao = (B * S[j]).sum(1); p = np.einsum('ij,ijk->ik', B, T[j])
    # clay light: from the upper left of every view
    rt, up, _ = axes(*c[3:6]); sun = -.55 * rt + .62 * up - .56 * fw; look.SUN = sun / np.linalg.norm(sun); look.shade(T, .02); lit = np.clip(n @ look.SUN, 0, 1) * look.sunlit(p + n * .06); col = np.where((j < nfig)[:, None], CLAY, CLAY * [.72, .74, .80]); out = np.ones((h * w, 3)) * [.62, .70, .82]
    out[hit] = col * (lit[:, None] * .80 + (ao ** 1.5 * (.20 + .10 * n[:, 2]))[:, None] * np.array([.9, .95, 1.05])); return Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(h, w, 3))
def fit23(heads):
    """Camera of photo 23 from head pixels and head places: {name: (x, y)} and figs.spots(). Prints the nine numbers for CAMS[23]."""
    from scipy.optimize import least_squares
    import figs
    sp = figs.spots(); P = np.array([sp[n]['head'] for n in heads]); q = np.array(list(heads.values()), float); r = least_squares(lambda c: (project(np.r_[c, 0, 0], P, SIZE[23]) - q).ravel(), CAMS[23][:7], loss='soft_l1', f_scale=8); print(np.round(r.x, 4).tolist(), 'pixels off', np.abs(r.fun).reshape(-1, 2).max(1).round(0))
def main():
    a = sys.argv[1:]; opt = {}; rest = []
    while a:
        x = a.pop(0)
        if x == '--marks': opt['marks'] = 1
        elif x.startswith('--'): opt[x[2:]] = a.pop(0)
        else: rest.append(x)
    globals()['KIND'] = opt.get('kind', KIND); out, names, views = rest[0], rest[1].split(','), rest[2:] or ['33']; T, N, S, nfig = load(names); lo, hi = T[:nfig].min((0, 1)) - 9, T[:nfig].max((0, 1)) + 9; m = ((T > lo) & (T < hi)).all(2).any(1); m[:nfig] = True; T, N, S = T[m], N[m], S[m]; px = min(int(opt.get('px', 520)), 1000)      # 1500 needs over 1 GB; use --crop for more detail
    pics = []
    for a in views:
        c, wh = view(a, (T[:nfig].min((0, 1)) + T[:nfig].max((0, 1))) / 2); q = project(c, T[:nfig].reshape(-1, 3), wh); m = .08 * (q.max(0) - q.min(0)).max(); box = np.array([float(v) for v in opt['box'].split(',')]) if 'box' in opt and a.isdigit() else np.r_[q.min(0) - m, q.max(0) + m]
        if 'crop' in opt: f = [float(v) for v in opt['crop'].split(',')]; box = np.r_[box[:2] + (box[2:] - box[:2]) * f[:2], box[:2] + (box[2:] - box[:2]) * f[2:]]      # a part of that box, as fractions: 0,0,1,.3 = the top third
        im = shoot(T, N, S, nfig, c, wh, box, px)
        if 'marks' in opt and a == '33':      # the pixels each figure file marked: red where the photo has them
            import sculpt
            d = ImageDraw.Draw(im); k = px / max(box[2] - box[0], box[3] - box[1])
            for n in names:
                for m in sculpt.FILES:
                    if (HERE / f'{m}.py').exists() and hasattr(__import__(m), 'MARKS'):
                        for x, y in __import__(m).MARKS.get(n, {}).values(): x, y = (x - box[0]) * k, (y - box[1]) * k; d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=(255, 0, 0))
        if 'beside' in opt and a.isdigit(): ph = Image.open(f"{opt['beside']}/{a}.jpg").convert('RGB'); s = ph.width / wh[0]; pics.append(ph.crop([int(v * s) for v in box]).resize(im.size, 3))
        pics.append(im)
    r = Image.new('RGB', (sum(p.width for p in pics) + 6 * (len(pics) - 1), max(p.height for p in pics)), (255, 255, 255)); x = 0
    for p in pics: r.paste(p, (x, 0)); x += p.width + 6
    r.save(out)
if __name__ == '__main__': main()
