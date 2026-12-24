# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""parts/cais_do_sodre/base.py with this folder's data: its modules (ground, things) come from there and read cache/ground.npz and data/places.json here."""
import importlib.util, pathlib, sys
_here = pathlib.Path(__file__).resolve().parent; _s = importlib.util.spec_from_file_location('cds_base', _here.parent / 'cais_do_sodre/base.py'); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith('__')}); HERE = _here
sys.path[:] = [str(HERE)] + [p for p in sys.path if p != str(HERE)]
