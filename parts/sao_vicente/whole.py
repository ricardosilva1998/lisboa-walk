# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""São Vicente by plain code, without Blender, in seconds: shape.py's faces and floor.py's ground, cut, weathered and written as glTF with the tools of parts/panteao/whole.py and ground.py.
uv run -q --with numpy --with pillow --with mapbox-earcut python parts/sao_vicente/whole.py [--far]        -> part.glb, or far.glb and floor.glb. First floor.py. All in one: make.sh"""
import importlib.util, math, pathlib, sys, types
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; P = HERE.parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(P / 'carmo'), str(P / 'alfama')]
sys.modules['shape'] = types.ModuleType('shape'); spec = importlib.util.spec_from_file_location('church_tools', P / 'panteao/whole.py'); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)          # it brings the stand-ins for bpy; its own shape.py stays out
del sys.modules['shape']; sys.path.insert(0, str(HERE)); import shape
from kit import FAR, Mesh
from ground import Glb
# material: picture, metres per sheet, roughness, tint (linear, multiplies the picture). The front is nearly white (photo sao-vicente-343)
STEP = ('alfama/tex/church_step', 3., .75, (1, 1, 1)); TILE = ('alfama/tex/se_tile', 3., .8, (1, 1, 1))
ROOF = (*TILE[:3], (.62, .60, .57))          # darker and browner than the Se's (photo alfama-castle-1179)
LOOK = dict(stone=('panteao/tex/stone', 6., .8, (1, .995, .98)), trim=('carmo/tex/dressed', 2.2, .8, (1, 1, 1)), niche=('carmo/tex/dressed', 2.2, .85, (.62, .61, .60)), dome=('panteao/tex/stone', 6., .8, (.93, .93, .92)), plaster=('alfama/tex/church_plaster', 4., .85, (.86, .84, .79)),
    paving=STEP, terrace=STEP, tile=ROOF, roof=ROOF, roofdark=ROOF, figure=(None, 1, .85, (.62, .585, .52)), red=(None, 1, .45, (.10, .012, .014)), glass=(None, 1, .1, (.028, .032, .036)), dark=(None, 1, .7, (.018, .018, .018)), wood=(None, 1, .5, (.035, .018, .014)), iron=(None, 1, .5, (.018, .019, .021)), railing=(None, 1, .5, (.03, .03, .033)), white=(None, 1, .5, (.72, .72, .70)), bronze=(None, 1, .55, (.05, .035, .028)))
LOOK['lead'] = (None, 1, .6, (.36, .36, .345)); LOOK['leaded'] = (None, 1, .15, (.075, .085, .09))          # the church's dark lattice windows: another name, so that glaze() in near.js puts rooms and curtains only behind the monastery's
FLAT = dict(red=(.12, .02, .02), figure=(.62, .59, .52), stone=(.72, .675, .58), trim=(.64, .59, .49), niche=(.40, .37, .32), dome=(.67, .64, .565), paving=(.48, .44, .37), glass=(.035, .037, .04), dark=(.03, .03, .03), wood=(.045, .025, .02), iron=(.03, .03, .033), railing=(.30, .30, .29), bronze=(.06, .05, .045), plaster=(.80, .775, .715), white=(.8, .8, .78), tile=(.15, .080, .062), roof=(.15, .080, .062), leaded=(.10, .11, .115), roofdark=(.16, .07, .045), terrace=(.48, .44, .37))
FLOOR = dict(terrace=STEP, wall=('panteao/tex/stone', 6., .9, (.90, .87, .82)), step=STEP, white=('alfama/tex/church_plaster', 4., .85, (.84, .83, .80)), rubble=('carmo/tex/rubble', 3., .95, (.78, .60, .42)), curb=('carmo/tex/dressed', 2.2, .85, (.92, .90, .86)), cubes=('alfama/tex/cubes', 2., .75, (.95, .95, .95)), yard=('carmo/tex/gravel', 3., .95, (.80, .78, .72)), road=('jeronimos/tex/asphalt', 6., .92, (.9, .9, .9)))
C, S = (f(math.radians(shape.PLACE[2])) for f in (math.cos, math.sin)); R = np.array([[C, S, 0], [-S, C, 0], [0, 0, 1]]); AT = np.array([*shape.PLACE[:2], 0.])
def uv(p, n, size):
    """Pictures laid on by the way a face looks, in the building's own frame."""
    side = np.where((abs(n[:, 0]) > abs(n[:, 1]))[:, None], p[..., 1] * np.sign(n[:, :1]), -p[..., 0] * np.sign(n[:, 1:2])); flat = (abs(n[:, 2]) > .75)[:, None]; return np.stack([np.where(flat, p[..., 0], side), -np.where(flat, p[..., 1], p[..., 2])], -1) / size
def unit(P): n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-20)
def crust(p, church):
    """Grey-black where the rain stands: on and under the cornices of the church, on parapets and pinnacles; the white monastery only gets streaks under belts and eaves (photo alfama-castle-1179)."""
    u, _, z = p.T; q = np.where(u < -44, 1.35, 1.) * np.interp(z, [69.4, 70.2, 77.5, 80.9, 81.7, 82.6, 83.5, 84.7, 88.1, 89.4, 90.5, 91.7, 93.8, 95.9, 99.6, 101.], [.25, .08, .05, .30, .55, .35, .5, .35, .15, .35, .5, .45, .2, .12, .35, .4]) if church else 1.35 * np.interp(z, [66., 67.4, 67.8, 72.4, 73.6, 74.1, 74.3], [.0, .22, .05, .05, .22, .3, 0])
    return np.clip(q * np.clip(.5 + .55 * K.noise(p * (1, 1, .2), 6, 11) + .3 * K.noise(p, 4, 12), 0, 1.2), 0, .75)[:, None] * (.90, .95, 1.)
def saints():
    """The seven figures of parts/statues in the niches that shape.py left (front only): origin at the back of the niche, front outwards (parts/statues/SAINTS.md)."""
    z = np.load(P / 'statues/cache/saints.npz'); size = dict(deacon=1.06, bishop=.95, martyr=1.02, anthony=1.18, priest=1.21, founder=1.38, abbot=1.28); A, B = [], []; assert sorted(n for n, *_ in shape.SAINTS) == sorted(size), shape.SAINTS
    for name, y, foot in shape.SAINTS: v = z['v_' + name] * size[name]; A.append(np.c_[shape.U0 + .60 - v[:, 0], shape.VN - y - v[:, 1], foot + v[:, 2]][z['f_' + name]]); B.append(z['uv_' + name])          # the front looks to -u, its right hand is -v
    c = np.load(P / 'statues/cache/crest_vicente.npz'); return np.concatenate(A).astype(float), np.concatenate(B), c
def main():
    G = Glb(); G.full = not FAR; total = 0; groups = {}
    for part, fns in shape.PARTS.items():
        m = Mesh(); [f(m) for f in fns]; p, t, mat, sm = K.triangles(m); mat = np.where((mat == 'trim') & ~sm & (np.ptp(p[..., 2], axis=1) > 2.2) & (part == 'church'), 'stone', mat); mat = np.where((mat == 'glass') & (part == 'church'), 'leaded', mat); size = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) / 2; print(part, len(p), end='  ')
        if FAR: keep = size > .024; p, t, mat, sm = p[keep], t[keep], mat[keep], sm[keep]; t = np.array([FLAT[k] for k in mat])[:, None] * t; t[unit(p)[:, 2] < -.8] *= .62; groups.setdefault('far', []).append((p, t / .717, sm, part))
        else: [groups.setdefault(k, []).append((p[mat == k], t[mat == k], sm[mat == k], part)) for k in dict.fromkeys(mat)]
    for k, rows in groups.items():
        pic, size, rough, tint = LOOK[k] if not FAR else ('panteao/tex/far', 6., .85, (1, 1, 1)); PP, CC, NN = [], [], []
        for p, t, sm, part in rows:
            if k in ('stone', 'plaster', 'tile'): a, b = K.finer(p[~sm], t[~sm], 2.6); p, t, sm = np.concatenate([a, p[sm]]), np.concatenate([b, t[sm]]), np.r_[np.zeros(len(a), bool), np.ones(sm.sum(), bool)]          # walls need corners for the slow changes of tone
            q = p.reshape(-1, 3); w = (1 + .05 * K.noise(q, 9, 1) + .03 * K.noise(q, 3, 2))[:, None] * (1 - crust(q, part == 'church')) if pic else np.ones_like(q); PP.append(p); CC.append(t * np.array(tint) * w.reshape(p.shape)); NN.append(K.normals(p, sm, None))
        p, c, n = map(np.concatenate, (PP, CC, NN)); total += G.mesh('sao_vicente_' + k, p @ R + AT, c, 'sao_vicente_' + k, rough, uv(p, unit(p), size) if pic else None, pic, normal=n @ R)
    if not FAR:
        p, w, c = saints(); one = np.ones(len(p), bool); total += G.mesh('sao_vicente_saints', p @ R + AT, np.full(p.shape, .97), 'sao_vicente_saints', .8, w, 'statues/tex/saints', normal=K.normals(p, one, None) @ R)
        v = c['v'][c['f']].astype(float); a = np.array([956.8, -216.6, 67.75]) - AT; at = R @ a; p = np.stack([at[0] - v[..., 0], at[1] - v[..., 1], at[2] + v[..., 2]], -1); total += G.mesh('sao_vicente_arms', p @ R + AT, np.full(p.shape, .97), 'sao_vicente_arms', .8, c['uv'], 'statues/tex/crest_vicente', normal=K.normals(p, np.ones(len(p), bool), None) @ R)          # royal arms over the monastery gate (parts/sao_vicente/ORDERS.md)
    save(G, 'far' if FAR else 'part', total, *((25500, 1.8) if FAR else (450000, 25)))
    if FAR: ground()
def ground():
    G = Glb(); n = 0
    for k, t in np.load(HERE / 'cache/floor.npz').items():
        p = (t.astype(float) - AT) @ R.T; pic, size, rough, tint = FLOOR[k]; q = p.reshape(-1, 3); w = 1 + .07 * K.noise(q * (1, 1, 0), 9, 3) + .05 * K.noise(q * (1, 1, 0), 2.5, 4); f = unit(p); c = np.array(tint) * w.reshape(-1, 3, 1)
        if k == 'step': top = p[..., 2] > p[..., 2].min(1)[:, None] + .05; c = c * np.where(abs(f[:, 2])[:, None] > .5, 1.05, np.where(top, .22, .80))[..., None]          # risers: dark under the nose of the step above, paler at the foot; from the square one sees nothing but risers
        n += G.mesh('sao_vicente_' + k, t.astype(float), c, 'sao_vicente_' + k, rough, uv(p, f, size), pic, smooth=k in ('road', 'cubes', 'yard'))
    save(G, 'floor', n, 6000, 3)
def save(G, name, n, most, big): f = HERE / f'{name}.glb'; G.save(f); mb = f.stat().st_size / 1e6; print(f'\n{f.name}: {n} triangles, {mb:.2f} MB'); assert n < most and mb < big, 'over budget'
if __name__ == '__main__': main()
