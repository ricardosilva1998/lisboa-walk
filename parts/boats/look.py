# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The boats with sun and shadow, without Blender or browser (depth buffer of parts/panteao/look.py). First check.mjs, which writes what stands where.
uv run -q --with numpy --with pillow python parts/boats/look.py out.png kit | scene.json x,y,z,lookx,looky,lookz,mm [--width 1200] [--belem | --with place.glb]"""
import json, math, pathlib, struct, sys
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(HERE.parent / 'panteao'))
import look as PL
def boats():
    b = (HERE/'boats.glb').read_bytes(); n, = struct.unpack('<I', b[12:16]); J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = {}
    def acc(i): a = J['accessors'][i]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; v = J['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5125: 'u4', 5121: 'u1', 5120: 'i1'}[a['componentType']]; x = np.frombuffer(B[v.get('byteOffset', 0):][:v['byteLength']], t); return x.reshape(-1, 4 if v.get('byteStride') == 4 and k == 3 else k)[:a['count'], :k].astype(float)
    for m in J['meshes']: a = m['primitives'][0]['attributes']; i = acc(m['primitives'][0]['indices'])[:, 0].astype(int); out[m['name']] = [acc(a[k])[i].reshape(-1, 3, w)/d for k, w, d in (('POSITION', 3, 1), ('NORMAL', 3, 127), ('COLOR_0', 4, 255), ('_LOOK', 4, 255))]
    return out
def grime(c, y, h, hull, metal, age):
    """The same as GRIME in addBoats.js."""
    a, b = .5 + .5*np.sin(7.3*y + 2.1*np.sin(3.7*y)), .5 + .5*np.sin(11*y + 4*np.sin(2.3*y))*np.sin(17.7*y + 1); line = hull*np.exp(-np.maximum(h - .05, 0)/(.05 + .20*age*(.5 + a)))*(.35 + .65*age); streak = hull*age*.5*b**6; mix = lambda t, k: 1 + (np.array(t) - 1)*k[..., None]
    return c*mix((.40, .39, .25), line)*(1 - .5*streak)[..., None]*mix((.74, .72, .64), (1 - metal)*age*(.6 + .4*a))
def placed(rows):
    S = boats(); P, N, C = [], [], []
    for r in rows:
        p, n, c, k = S[r['mesh']]; g = np.round(k[:, 0, 3]*16).astype(int); ok = (g == 0) | ((r['gear'] >> g) & 1 == 1); p, n, c, k = p[ok].copy(), n[ok], c[ok, :, :3], k[ok]; which = np.round(k[..., 0]*8).astype(int); c = grime(c*np.array(r['paint'])[which], -p[..., 2], p[..., 1], which == 1, k[..., 2], r.get('age', .2)); high = p[..., 1] > 3; p[..., 1] = np.where(high, 3 + (p[..., 1] - 3)*r.get('mast', 1), p[..., 1]); M = np.array(r['matrix']).reshape(4, 4).T; q = p @ M[:3, :3].T + M[:3, 3]; m = n @ np.linalg.inv(M[:3, :3]); m /= np.linalg.norm(m, axis=2, keepdims=True) + 1e-9
        P.append(np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1)); N.append(np.stack([m[..., 0], -m[..., 2], m[..., 1]], -1)); C.append(c)
    return np.concatenate(P), np.concatenate(N), np.concatenate(C)
def draw(P, N, C, tex, U, own, eye, at, mm, W, water=-10., reach=60.):
    """own: number of the picture in tex, -1 none."""
    H = W*2//3; g = np.array([(-900, -900), (900, -900), (900, 900), (-900, 900)], float) + np.array(eye[:2]); G = np.c_[g, np.full(4, water)]; P = np.concatenate([P, G[[[0, 1, 2], [0, 2, 3]]]]); N = np.concatenate([N, np.tile([0, 0, 1.], (2, 3, 1))]); C = np.concatenate([C, np.tile([.030, .060, .052], (2, 3, 1))]); U = np.concatenate([U, np.zeros((2, 3, 2))]); own = np.r_[own, -2, -2]
    a = math.radians(232); e = .62; sun = np.array([math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)]); sx = np.cross((0, 0, 1), sun); sx /= np.linalg.norm(sx); sy = np.cross(sun, sx); f = at - eye; f /= np.linalg.norm(f); mid = eye + f*min(reach*.45, np.linalg.norm(at - eye)); n = 2200; s = n/reach; to = lambda p: ((p - mid) @ sx*s + n/2, (p - mid) @ sy*s + n/2, p @ sun); near = np.linalg.norm(P.mean(1) - mid, axis=1) < reach; near[-2:] = False; shade, _, _ = PL.raster(*to(P[near]), n, n)
    r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); F = W*mm/36; q = P - eye; z = q @ f; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); see = ((z.min(1) > .25) & ((fn*q[:, 0]).sum(1) < 0)); see[-2:] = False; keep = np.flatnonzero(see); zz = z[keep]
    Z, I, K = PL.raster(W/2 + F*(q[keep] @ r)/zz, H/2 - F*(q[keep] @ u)/zz, 1/zz, W, H); hit = I >= 0; t = keep[I[hit]]; w = K[hit]/z[t]; w /= w.sum(1)[:, None]; mix = lambda A: (A[t]*w[..., None]).sum(1); p, m, c, uv = mix(P), mix(N), mix(C), mix(U); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-9; o = own[t]
    X, Y, D = to(p + m*.03); lit = np.zeros(len(p))
    for dx, dy in ((0, 0), (.7, .3), (-.4, .6)): i, j = np.clip((X + dx).astype(int), 0, n - 1), np.clip((Y + dy).astype(int), 0, n - 1); lit += (shade[j, i] < D + .05)/3
    for i, T in enumerate(tex):
        g = o == i
        if g.any(): b = 4 if min(T.shape[:2]) > 900 else 1; V = T[::b, ::b]; a_ = uv[g] % 1; c[g] *= V[(a_[:, 1]*V.shape[0]).astype(int) % V.shape[0], (a_[:, 0]*V.shape[1]).astype(int) % V.shape[1]]
    sky = lambda v: np.where(v[:, 2:] > 0, np.array([.55, .70, .92])*(1 - .55*np.clip(v[:, 2:], 0, 1)) + .10*(1 - np.clip(v[:, 2:], 0, 1))**4, np.array([.10, .14, .13])); view = p - eye; view /= np.linalg.norm(view, axis=1)[:, None]; mir = view - 2*(view*m).sum(1)[:, None]*m
    light = 3.0*lit[:, None]*np.clip(m @ sun, 0, 1)[:, None]*np.array([1, .91, .78]) + (.55 + .30*m[:, 2:])*np.array([.66, .80, 1.]) + .10*np.clip(-m[:, 2:], 0, 1); fres = .04 + .5*(1 - np.clip(-(view*m).sum(1), 0, 1))**5; col = c*light + fres[:, None]*sky(mir)
    yy, xx = np.mgrid[0:H, 0:W]; ray = f + ((xx + .5 - W/2)/F)[..., None]*r - ((yy + .5 - H/2)/F)[..., None]*u; ray /= np.linalg.norm(ray, axis=2)[..., None]; im = sky(ray.reshape(-1, 3)).reshape(H, W, 3); down = ray[..., 2] < -1e-4; d = np.where(down, (water - eye[2])/np.where(down, ray[..., 2], -1), 1e9); wp = eye + ray*d[..., None]; wet = down & (~hit | (1/np.maximum(Z, 1e-9) > d*(ray @ f)))
    rng = np.random.default_rng(1); k = rng.normal(size=(40, 2)); k *= (2*np.pi/np.geomspace(.3, 11, 40)/np.linalg.norm(k, axis=1))[:, None]; h = wp[wet][:, :2] @ k.T + rng.uniform(0, 6, 40); slope = (np.cos(h) @ (k*.006/np.linalg.norm(k, axis=1)[:, None]**.35))*np.clip(30/np.maximum(d[wet], 1), .12, 1)[:, None]; nw = np.c_[-slope, np.ones(len(slope))]; nw /= np.linalg.norm(nw, axis=1)[:, None]
    rw = ray[wet]; mi = rw - 2*(rw*nw).sum(1)[:, None]*nw; mi[:, 2] = abs(mi[:, 2]); fr = (.02 + .98*(1 - np.clip(-(rw*nw).sum(1), 0, 1))**5)[:, None]; im2 = np.zeros((H, W, 3)); im2[hit] = col; full = np.where(hit[..., None], im2, im); q_ = wp[wet] + mi*6.; qz = (q_ - eye) @ f; ix = (W/2 + F*((q_ - eye) @ r)/qz).astype(int); iy = (H/2 - F*((q_ - eye) @ u)/qz).astype(int); ok = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H); re = sky(mi)
    good = ok.copy(); good[ok] = hit[iy[ok], ix[ok]]; re[good] = im2[iy[good], ix[good]]; full[wet] = np.array([.022, .060, .055])*(1 - fr) + re*fr*.9; full = 1 - np.exp(-1.25*full*.72); return Image.fromarray((np.clip(full, 0, 1)**(1/2.2)*255).astype('u1'))
def main():
    out, what, *rest = sys.argv[1:]; W = int(sys.argv[sys.argv.index('--width') + 1]) if '--width' in sys.argv else 1200
    if what == 'kit':
        import subprocess; js = "import {place} from './parts/boats/addBoats.js';const l=[];const B=[%s];console.log(JSON.stringify(B.map(([k,x,y,t,g,...c])=>({mesh:(g<0?'middle_':'whole_')+k,gear:Math.abs(g),paint:[[1,1,1],...c],matrix:place({x,y,z:-10,turn:t,kind:k,scale:[1,1,1],rocks:false,phase:0,slow:1}).toArray()}))))"
        w, blue, red, gold, dark, sand = [.88, .87, .82], [.012, .042, .24], [.26, .012, .012], [.36, .19, .05], [.010, .012, .035], [.58, .45, .26]; row = [['sail_11', 0, 0, .5, 2 | 16 | 32 | 4, w, blue, blue, sand, dark], ['sail_8', 6, -1, .5, 2**8 | 2**6, dark, blue, w, w, red], ['cabin', 11, -2.5, .5, 16, w, sand, blue, w, dark], ['covered', 15.5, -4, .5, 0, w, blue, red, w, dark], ['rib', 11.5, -8.5, .9, 2**9, sand, sand, blue, w, dark], ['open', 19, -6, .5, 0, w, blue, blue, w, dark], ['tagus', -7, 3, .5, 16, [.012, .009, .008], sand, [.5, .035, .012], [.20, .035, .012], red]]
        rows = json.loads(subprocess.run(['node', '--input-type=module', '-e', js % ','.join(map(json.dumps, row))], capture_output=True, text=True, cwd=HERE.parents[1], check=True).stdout); e = np.array([float(a) for a in rest[0].split(',')]) if rest and ',' in rest[0] else np.array([16, -26, -5.5, 5, 0, -8, 32])
    else: rows = json.loads(pathlib.Path(what).read_text()); e = np.array([float(a) for a in rest[0].split(',')])
    P, N, C = placed(rows); away = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])*(P[:, 0] - e[:3])).sum(1) > 0; P[away] = P[away][:, ::-1]; C[away] = C[away][:, ::-1]; N[away] = -N[away][:, ::-1]      # both sides are drawn, as in the browser
    U = np.zeros((len(P), 3, 2)); own = np.full(len(P), -1); tex = []
    more = [HERE.parent/f'belem_river/{f}.glb' for f in ('near', 'floor')] if '--belem' in sys.argv else [pathlib.Path(sys.argv[sys.argv.index('--with') + 1])] if '--with' in sys.argv else []
    if more:
        for f in more:
            for p, n, c, uv, t in PL.load(f):
                k = np.linalg.norm(p.mean(1)[:, :2] - e[:2], axis=1) < 320; t is not None and tex.append(t); P, N, C, U, own = np.concatenate([P, p[k]]), np.concatenate([N, n[k]]), np.concatenate([C, c[k]]), np.concatenate([U, uv[k]]), np.r_[own, np.full(k.sum(), len(tex) - 1 if t is not None else -1)]
    draw(P, N, C, tex, U, own, e[:3], e[3:6], e[6], W).save(out)
main()
