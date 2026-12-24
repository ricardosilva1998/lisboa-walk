# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version for the far arch: far.glb, arch_man_*_far, about 700 triangles each, colours on the corners. After paint.py: SLOT_HERE=1 python3 tools/slot.py uv run -q --python 3.13 --with fast-simplification --with pillow python parts/arch_men/far.py"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('pombal_far', HERE.parent / 'pombal/far.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.modules.pop('model'); sys.path.insert(0, str(HERE)); import model
Q.HERE, Q.M = HERE, model; Q.KEEP = {k: ('arch_man_' + k, 1, 700) for k in model.PLACE}; Q.FROM = {k: ('model', 'man_' + k) for k in model.PLACE}
if __name__ == '__main__':
    model.AT, model.TURN, f = (0, 0), 0, HERE / 'far.glb'; old = f.read_bytes() if f.exists() else None      # each man at his own origin, as in men.glb
    try: Q.main(); model.own_origin(f.read_bytes())
    except BaseException:
        if old: f.write_bytes(old)      # the file that stood there stays
        raise
