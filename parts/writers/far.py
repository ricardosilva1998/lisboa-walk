# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of all five for views from afar, colour in the corner points, one mesh: python3 tools/slot.py uv run -q --offline --python 3.13 --with fast-simplification --with pillow python parts/writers/far.py -> statues_north_far.glb"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('pombal_far', ROOT / 'parts/pombal/far.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.modules.pop('model'); sys.path[:0] = [str(HERE), str(ROOT / 'parts/king_jose')]; import model as M, numpy as np
Q.HERE, Q.M = HERE, M; M.AT, M.TURN = (0, 0), 0; Q.FROM = {k: v[:2] for k, v in M.PIECES.items()}; Q.KEEP = {k: ('statues_north', 1, v[5]) for k, v in M.PIECES.items()}; (HERE / 'tex/round_c.webp').touch(); np.savez(HERE / 'cache/round.npz', v=0); Q.KEEP['round'] = ('statues_north', 1, 0); light = Q.light
def rounds():
    """The four pedestals: ten-sided rings."""
    V, F, C = [], [], []; n = 10; a = np.arange(n) * 2 * np.pi / n
    for who in M.PLACE:
        for r, lo, hi, tone in ((.79, -.3, .13, .36), (.50, .13, .88, .48), (.42, .88, 1.115, .50)):
            v = np.concatenate([np.column_stack([r * np.cos(a), r * np.sin(a), np.full(n, z)]) for z in (lo, hi)]); f = [t for i in range(n) for j in [(i + 1) % n] for t in ((i, j, n + j), (i, n + j, n + i))] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]; F.append(np.array(f) + sum(map(len, V))); V.append(M.city(v, who)); C.append(np.tile([tone, tone * .93, tone * .80], (2 * n, 1)))
    return map(np.concatenate, (V, F, C))
def placed(k, n):
    if k == 'round': return rounds()
    p, f, c = light(k, n); return M.city(p, M.OF[k]), f, c
Q.light = placed; Q.main(); f = HERE / 'far.glb'; b = f.read_bytes(); g = HERE / 'statues_north_far.glb'; g.write_bytes(b.replace(b'pombal_far', b'statue_far')); f.unlink(); (HERE / 'tex/round_c.webp').unlink(); print(g.name, g.stat().st_size // 1000, 'kB')
