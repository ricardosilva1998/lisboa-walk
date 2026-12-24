# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version for views from afar: far.glb, at most 2,000 triangles, colours on the corners, same origin as part.glb. After paint.py: python3 tools/slot.py uv run -q --offline --python 3.13 --with fast-simplification --with pillow python parts/eca/tools/far.py <part>"""
import importlib.util, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.dont_write_bytecode = True; part = sys.argv[1]; HERE = ROOT / 'parts' / part
_s = importlib.util.spec_from_file_location('pombal_far', ROOT / 'parts/pombal/far.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.modules.pop('model'); sys.path[:0] = [str(HERE), str(ROOT / 'parts/king_jose')]; import model
Q.HERE, Q.M = HERE, model; Q.KEEP = {k: (part, 1, v[5]) for k, v in model.PIECES.items()}; Q.FROM = {k: v[:2] for k, v in model.PIECES.items()}; model.AT, model.TURN = (0, 0), 0
if (HERE / 'panel.py').exists():      # Sá da Bandeira: stone from blocks, letters on a panel
    import numpy as np, stone; v = stone.far(); np.savez(HERE / 'cache/stone.npz', v=v[0]); Q.KEEP['stone'] = (part, 1, len(v[1])); light = Q.light; Q.light = lambda k, n: v if k == 'stone' else light(k, n)
if hasattr(model, 'MORE'):
    import numpy as np; whole = Q.light
    def light(k, n):
        L = [whole(k, n)]; at = Q.FROM.get(k)
        for fn, m in model.MORE.get(k, []): Q.FROM[k] = (at[0], fn); L.append(whole(k, m))
        if at: Q.FROM[k] = at
        o = np.cumsum([0] + [len(p) for p, _, _ in L]); return np.concatenate([p for p, _, _ in L]), np.concatenate([f + i for (_, f, _), i in zip(L, o)]), np.concatenate([c for _, _, c in L])
    Q.light = light
assert sum(v[2] for v in Q.KEEP.values()) + sum(m for v in getattr(model, 'MORE', {}).values() for _, m in v) <= 2000, Q.KEEP
Q.main(); f = HERE / 'far.glb'; b = f.read_bytes(); assert b'pombal_far' in b; f.write_bytes(b.replace(b'pombal_far', b'statue_far'))      # same length
