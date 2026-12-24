# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bands in a finished pavement: the Baixa's black key pattern, and gutters of dark basalt. For places whose floor is cache/floors.npz (T, M, uv) and parts/crucifixo/glb.py.
  put(H, keys=[...], gutters=[...])   cuts the bands out of the kind 'cubes' and names them 'key' and 'gutter'; heights stay. A band is (x0, y0, x1, y1, width): its edge at the road, the pavement on the left of the way 0 to 1.
  src = source(src); exec ...; kinds(g); g['main']()   teaches glb.py the two kinds.      Test: uv run -q --with numpy python parts/ground/strips.py"""
import pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[2]; FROM, WIDE, LONG = .37, 1.56, 2.4      # Rua Aurea's picture is 3 m across; the keys start at .37 of it and are 1.56 m wide, one takes 2.4 m
def cut(T, n, d):      # triangles on both sides of the line n.p = d, seen from above: (n.p >= d, n.p < d)
    s = T[:, :, :2] @ n - d; s[np.abs(s) < 1e-4] = 0; a, b = (s >= 0).all(1), (s <= 0).all(1); yes, no = [T[a]], [T[b & ~a]]
    for t, q in zip(T[~a & ~b], s[~a & ~b]):
        for sign, to in ((1, yes), (-1, no)):
            p = [v for k in range(3) for v in ([t[k]] if sign*q[k] >= 0 else []) + ([t[k] + (t[(k + 1) % 3] - t[k])*q[k]/(q[k] - q[(k + 1) % 3])] if q[k]*q[(k + 1) % 3] < 0 else [])]
            to.append(np.array([[p[0], p[k], p[k + 1]] for k in range(1, len(p) - 1)]))
    return np.concatenate(yes), np.concatenate(no)
def band(T, x0, y0, x1, y1, wide):      # (inside, outside, metres along, metres across)
    a = np.array([x0, y0]); d = np.array([x1, y1]) - a; long = np.hypot(*d); d = d/long; n = np.array([-d[1], d[0]]); lines = (d, d @ a), (-d, -(d @ a) - long), (n, n @ a), (-n, -(n @ a) - wide)
    clear = np.any([(T[:, :, :2] @ m <= c + 1e-4).all(1) for m, c in lines], axis=0); rest, T = [T[clear]], T[~clear]      # wholly beside the band: not cut
    for m, c in lines: T, out = cut(T, m, c); rest.append(out)
    return T, np.concatenate(rest), (T[:, :, :2] - a) @ d, (T[:, :, :2] - a) @ n, long
def put(H, keys=(), gutters=()):
    f = pathlib.Path(H)/'cache/floors.npz'; Z = np.load(f); T, M, U = Z['T'].astype(float), Z['M'].astype(object), Z['uv'].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2] > 1e-6
    assert not np.isin(M, ['key', 'gutter']).any(), f'{H}: has its bands already, make the floor anew first'; mine = n & (M == 'cubes'); rest, out = T[mine], []
    for kind, list_ in (('key', keys), ('gutter', gutters)):
        for q in list_:
            t, rest, along, across, long = band(rest, *q); assert len(t), f'{H}: no pavement under {q}'; s = q[4]/WIDE; k = max(1, round(long/LONG/s))      # the pattern fills the pavement and ends with a whole key
            uv = np.stack([FROM + across/s/3, along/long*k], -1) if kind == 'key' else np.stack([across, along], -1)/3; out.append((t, np.full(len(t), kind, object), uv)); print(kind, q, f'{long:.1f} m', f'{k} keys' if kind == 'key' else '', len(t), 'triangles')
    out += [(rest, np.full(len(rest), 'cubes', object), np.zeros((len(rest), 3, 2))), (T[~mine], M[~mine], U[~mine])]; T, M, U = (np.concatenate([o[k] for o in out]) for k in range(3))      # glb.py makes the uv of 'cubes' itself
    np.savez_compressed(f, T=T.astype('f4'), M=M.astype('U8'), uv=U.astype('f4'))
def source(src):
    for a, b, n in (("if k == 'step': uv", "if k in ('key', 'gutter'): uv = U[m]\n        if k == 'step': uv", 1), ("'asphalt', 'sett', 'cubes', 'face', 'step')", "'asphalt', 'sett', 'cubes', 'key', 'gutter', 'face', 'step')", 1), ("k in ('asphalt', 'sett', 'cubes'))", "k in ('asphalt', 'sett', 'cubes', 'key', 'gutter'))", 2)): assert src.count(a) == n, f'crucifixo/glb.py changed: {a}'; src = src.replace(a, b)
    return src
def kinds(g): g['M'].update(key=('calcada_key', str(R/'parts/aurea_south/tex/key'), .86, (1, 1)), gutter=('sett_gutter', str(R/'parts/ground/tex/basalt'), .9, (3, 3))); g['FLAT'].update(key=(.27, .26, .235), gutter=(.065, .067, .07))
if __name__ == '__main__':
    import tempfile
    H = pathlib.Path(tempfile.mkdtemp()); (H/'cache').mkdir(); q = np.array([[0, 0, 0], [20, 0, 1], [20, 5, 1], [0, 5, 0.]]); T = np.array([q[[0, 1, 2]], q[[0, 2, 3]]]); area = lambda t: np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2].sum()/2
    np.savez(H/'cache/floors.npz', T=T, M=np.array(['cubes']*2), uv=np.zeros((2, 3, 2))); put(H, [(2, 1, 14, 1, 1.56)], [(18, 4, 2, 4, .5)]); Z = np.load(H/'cache/floors.npz'); T, M, U = Z['T'], Z['M'], Z['uv']
    assert abs(area(T) - 100) < 1e-3 and abs(area(T[M == 'key']) - 12*1.56) < 1e-3 and abs(area(T[M == 'gutter']) - 8) < 1e-3; assert np.abs(T[:, :, 2] - T[:, :, 0]/20).max() < 1e-5      # nothing lost, heights kept
    k = U[M == 'key']; assert abs(k[..., 0].min() - .37) < 1e-4 and abs(k[..., 0].max() - .89) < 1e-4 and abs(k[..., 1].max() - 5) < 1e-4; assert T[M == 'gutter'][:, :, 1].max() <= 4.0001      # pavement on the left of the way
    print('STRIPS OK'); (H/'cache/floors.npz').unlink(); (H/'cache').rmdir(); H.rmdir()
