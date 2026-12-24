# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""White marble busts for the plinths of São Pedro de Alcântara's lower garden: poet (curls, beard) and seafarer (flat cap, beard), draped shoulders, round foot. Invented faces.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/busts_garden.py [look]    -> cache/bust_garden_{poet,seafarer}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the foot's underside, front towards +x, z up (built facing -y). 0.64 m high, foot 0.20 across. Photos: saoroque-639, 737."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, saints as A
from republic import cloud
from sdf import Field, ell, tube, V
F = np.float32
def one(name, vox=.0026):
    f = Field((-.26, -.19, -.01), (.26, .20, .70), vox); X, Y, Z = (a.reshape([-1 if i == j else 1 for j in range(3)]) for i, a in enumerate(f.ax)); q = 1 if name == 'poet' else -1; rid = lambda a: F(1) - np.abs(np.sin(a))
    cloth = lambda x, y, z, U: -(.017 * rid(q * x * 13 + z * 21 + .8 * np.sin(x * 17 + z * 9)) + .008 * rid(q * x * 31 + z * 44 + 1.1 * np.sin(z * 30)) - .006) * np.clip((z - .13) * 14, 0, 1)
    f.add(ell(V(0, .012, .262), V(.212, .122, .118)), .02, disp=cloth); f.add(tube([V(0, .01, .31), V(0, .0, .40)], np.array([.095, .064]), n=6), .05)
    f.d = np.maximum(f.d, F(.155) + F(.9) * X ** 2 - Z).astype(F)      # cut in a bow below
    f.add(tube([V(q * .17, -.055, .325), V(q * .05, -.120, .285), V(-q * .09, -.115, .215), V(-q * .17, -.04, .190)], np.array([.034, .040, .042, .030]), np.array([.020, .022, .022, .016]), V(0, -1, .2), n=12, info=True), .010, disp=lambda x, y, z, U: -.006 * rid(U[1] * 3 + 6 * U[0]))      # the cloak's roll across the breast
    p = np.array([(0, .098), (.022, .100), (.034, .086), (.050, .058), (.075, .046), (.110, .050), (.150, .066), (.185, .090)]); f.d = np.minimum(f.d, np.maximum(np.hypot(X, Y - F(.01)) - np.interp(Z, p[:, 0], p[:, 1]).astype(F), np.maximum(-Z, Z - F(.185)))).astype(F)
    h = A._head('peter' if name == 'poet' else 'knight', 1.68, .845 * 1.68); g = f.like(); P = np.stack([a.ravel() for a in np.broadcast_arrays(X, Y, Z)], 1) - V(0, .005, .390); g.d = h.at(P).reshape(f.n).astype(F)      # its field, not its mesh: that one is open below
    chin = np.sqrt(((X + F(.012 if q > 0 else .02)) / F(.115)) ** 2 + ((Y + F(.045)) / F(.125)) ** 2 + ((Z - F(.470)) / F(.112)) ** 2); chin = (chin - 1) * F(.112); neck = np.hypot(X, Y - F(.02)) - F(.075); face = np.maximum(np.hypot(X, Y + F(.010)) - F(.185), F(.470) - Z)
    g.d = np.maximum(g.d, np.minimum(np.minimum(chin, np.maximum(neck, F(.33) - Z)), face)).astype(F); f.merge(g, .014)      # head from the cheeks up, beard rounded off, neck; no shoulders
    w = np.linspace(0, 2 * math.pi, 25); f.add(tube([V(.098 * math.sin(b), .016 - .088 * math.cos(b), .372 + .012 * math.cos(b) * -1) for b in w], np.full(25, .016), np.full(25, .009), n=3), .006)      # neckline of the tunic
    cx = -.030 if q > 0 else -.018; f.add(ell(V(cx, -.070, .425), V(.060, .062, .066)), .012, disp=lambda x, y, z, U: -.006 * rid((x - cx) * 95 + 1.6 * np.sin(z * 70)))      # beard: fills the open chin
    if q < 0: f.add(ell(V(0, .012, .610), V(.104, .118, .026)), .008); f.add(ell(V(.012, .014, .636), V(.140, .148, .030)), .012, disp=lambda x, y, z, U: -.005 * rid(np.arctan2(y, x) * 5 + 1) * (np.hypot(x, y) > .05))      # flat cap of the seafarers
    return f.mesh()
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/bustg_look'; LK.mkdir(exist_ok=True); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    for j, name in enumerate(('poet', 'seafarer')):
        v, q = one(name); t = O.tris(q); v, t = O.main_pieces(v, t, .002)[:2]; n = O.normals(v, t); a = O.shade(v, t, n, .008); c = V(226, 222, 212) * (1 + .03 * cloud(v, .05, 2))[:, None]; run = np.clip(cloud(v * (1, 1, .2), .03, 4) * .5 + .25 * n[:, 2], 0, 1)[:, None] * .4; c = c + (V(150, 148, 138) - c) * run; col = np.clip(c * (1 - .55 * np.clip(a, 0, 1))[:, None], 4, 255)
        lv, lf, i = O.reduce(v, t, 8000); print(name, 'closed', O.closed(t), v.min(0).round(2), v.max(0).round(2), len(lf))
        if not look: np.savez_compressed(HERE / f'cache/bust_garden_{name}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(n[i]).astype('f4'), col=((col[i] / 255) ** 2.2).astype('f4'))
        for k, eye in enumerate((V(.5, -2.4, .1), V(-2, 1.2, .1))): O.picture(LK / f'{2 * j + k}.png', lv, lf, eye, V(0, 0, .33), .78, 800, .6, n[i], col[i])
