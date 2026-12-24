# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The round pedestal the four writers share, exact rings instead of a sculpted shape, and a curved plate with each name; painted with the lioz of the King José.
zsh parts/arch_men/tools/py.sh parts/writers/pedestal.py -> tex/pedestal_{c,n,r}.webp (1024 x 512) and tex/names_{c,n,r}.webp (512 x 512, four strips). solid() and plate(name) -> vertices, triangles, uv per corner."""
import importlib.util, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/writers'; N = 32
# profile from the ground up: radius, height (model.ROUND with worn edges and the moulding of the photos)
LINE = np.array([(.79, -.32), (.79, .115), (.775, .13), (.545, .135), (.545, .185), (.505, .215), (.49, .24), (.49, .872), (.482, .88), (.44, .882), (.44, .972), (.432, .98), (.40, .982), (.40, 1.107), (.392, 1.115), (.0, 1.117)])
D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(LINE, axis=0), axis=1))]; D /= D[-1]
NAMES = dict(garrett=[('ALMEIDA GARRETT', .53, .765, .050), ('1799 - 1854', .28, .690, .036)], herculano=[('ALEXANDRE HERCULANO', .64, .765, .050), ('1810 - 1877', .28, .690, .036)],
             castilho=[('ANTONIO FELICIANO', .51, .775, .046), ('DE CASTILHO', .34, .715, .046), ('1800 - 1875', .28, .660, .034)], martins=[('OLIVEIRA MARTINS', .52, .765, .050), ('1845 - 1894', .28, .690, .036)])      # text, width, foot, height
PLATE = (.72, .652, .832, .4925)      # width along the round, bottom, top, radius: 2.5 mm before the drum
def around(s, r, z): a = s / .49 - np.pi / 2; return np.stack([r * np.cos(a), r * np.sin(a), z], -1)      # s: metres to the right of the middle of the front
def solid():
    a = np.linspace(-1.5 * np.pi, .5 * np.pi, N + 1); R, Z = LINE.T; v = np.concatenate([np.column_stack([R[i] * np.cos(a), R[i] * np.sin(a), np.full(N + 1, Z[i])]) for i in range(len(LINE))]); u = np.concatenate([np.column_stack([np.linspace(0, 1, N + 1), np.full(N + 1, D[i])]) for i in range(len(LINE))]); q = lambda i, j: i * (N + 1) + j
    f = [t for i in range(len(LINE) - 1) for j in range(N) for t in ((q(i, j), q(i, j + 1), q(i + 1, j + 1)), (q(i, j), q(i + 1, j + 1), q(i + 1, j)))[:1 if i == len(LINE) - 2 else 2]]; f = np.array(f); return v, f, u[f]
def plate(name, n=14):
    w, lo, hi, r = PLATE; s = np.linspace(-w / 2, w / 2, n + 1); v = np.concatenate([around(s, r, np.full(n + 1, z)) for z in (lo, hi)]); k = list(NAMES).index(name); t = np.linspace(0, 1, n + 1); u = np.concatenate([np.column_stack([t, np.full(n + 1, 1 - (k + 1 - e) / 4)]) for e in (0, 1)]); f = np.array([q for j in range(n) for q in ((j, j + 1, n + 2 + j), (j, n + 2 + j, n + 1 + j))]); return v, f, u[f]
if __name__ == '__main__':
    _s = importlib.util.spec_from_file_location('king_paint', ROOT / 'parts/king_jose/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX = HERE / 'tex'
    def stone(p, n, cut):
        cut = np.zeros(len(p), 'f4') if cut is None else cut
        o = np.ones(len(p), 'f4'); ao = np.clip(.55 + 3.5 * np.abs(p[:, 2] - .24), 0, 1).astype('f4') * o; c, r, m = P.lioz(p.astype('f4'), n.astype('f4'), ao, ao, .5 * o, .55, .12); st = P.noise(p, .10, 3, 41, 12.); wall = P.ss(.75, .35, np.abs(n[:, 2]))
        c = P.lerp(c, P.C(.33, .33, .31), .35 * P.ss(.7, 1.9, st) * wall); c = P.lerp(c, P.C(.25, .26, .20), .45 * P.ss(.16, -.05, p[:, 2] + .05 * P.noise(p, .12, 3, 45))); return P.lerp(c, P.C(.24, .22, .18), .40 * cut), r, m - .003 * cut
    def put(name, p, n, shape, mm, cut=None):
        c, r, h = stone(p, n, cut); H = h.reshape(shape); dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * mm[0]); dy = np.gradient(H, axis=0) / mm[1]; q = np.stack([-dx, -dy, np.ones_like(H)], 2); q /= np.linalg.norm(q, axis=2, keepdims=True)
        P.save(name + '_c', P.srgb(c).reshape(*shape, 3), 82); P.save(name + '_n', q * .5 + .5, 60); r = np.broadcast_to(r, len(p)).reshape(shape); P.save(name + '_r', np.stack([0 * r + 1, r, 0 * r], 2), 78)
    H, W = 512, 1024; t = (np.arange(H) + .5) / H; R, Z = np.interp(t, D, LINE[:, 0]), np.interp(t, D, LINE[:, 1]); i = np.clip(np.searchsorted(D, t) - 1, 0, len(LINE) - 2); d = np.diff(LINE, axis=0)[i]; d /= np.linalg.norm(d, axis=1, keepdims=True); a = -1.5 * np.pi + 2 * np.pi * (np.arange(W) + .5) / W; ca, sa = np.cos(a), np.sin(a)
    p = np.stack([np.outer(R, ca), np.outer(R, sa), np.repeat(Z[:, None], W, 1)], -1).reshape(-1, 3); n = np.stack([np.outer(d[:, 1], ca), np.outer(d[:, 1], sa), np.repeat(-d[:, :1], W, 1)], -1).reshape(-1, 3); put('pedestal', p, n, (H, W), (.0030, .0045))
    G = []
    for k in list(NAMES)[::-1]:      # save() turns the picture over: first name on top
        w, lo, hi, r = PLATE; S, V = np.meshgrid((np.arange(512) + .5) / 512 * w - w / 2, lo + (np.arange(128) + .5) / 128 * (hi - lo)); S, V = S.ravel(), V.ravel(); q = around(S, .49, V); G.append((q, np.column_stack([q[:, 0], q[:, 1], 0 * V]) / .49, P.letters(S, V, [(x, b, 0, z, h) for x, b, z, h in NAMES[k]], 1200)))
    put('names', *[np.concatenate([g[j] for g in G]) for j in (0, 1)], (512, 512), (.0014, .0014), np.concatenate([g[2] for g in G])); print('pedestal', len(solid()[1]), 'plate', len(plate('martins')[1]), 'triangles')
