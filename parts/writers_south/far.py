# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of all four for views from afar, colour in the corner points, one mesh: python3 tools/slot.py uv run -q --offline --python 3.13 --with fast-simplification --with pillow python parts/writers_south/far.py -> statues_south_far.glb"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('pombal_far', ROOT / 'parts/pombal/far.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.modules.pop('model'); sys.path[:0] = [str(HERE), str(ROOT / 'parts/king_jose')]; import model as M, footings, numpy as np
Q.HERE, Q.M = HERE, M; M.AT, M.TURN, M.Z = (0, 0), 0, 0; Q.FROM = {k: v[:2] for k, v in M.PIECES.items()}; Q.KEEP = {k: ('statues_south', 1, v[5]) for k, v in M.PIECES.items()}; light = Q.light
extra = [HERE / 'tex/stones_c.webp', HERE / 'cache/stones.npz']; extra[0].touch(); np.savez(extra[1], v=0); Q.KEEP['stones'] = ('statues_south', 1, 0)
def placed(k, n):
    if k != 'stones': p, f, c = light(k, n); return M.city(M.fit(p, k), M.OF[k]), f, c
    V, F, C = [], [], []; m = 0
    for who in M.STANDS: v, f, c = footings.far(who); V.append(M.city(v, who)); F.append(f + m); C.append(c); m += len(v)
    return map(np.concatenate, (V, F, C))
Q.light = placed; Q.main(); f = HERE / 'far.glb'; b = f.read_bytes(); g = HERE / 'new_south_far.glb'; g.write_bytes(b.replace(b'pombal_far', b'statue_far')); f.unlink(); [q.unlink() for q in extra]; print(g.name, g.stat().st_size // 1000, 'kB')
