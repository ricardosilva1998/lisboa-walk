# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Blender kit of parts/cais_do_sodre (shapes, cds_ materials and pictures: one look, pictures shared), with this part's own folder. Imported, not changed."""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; CAIS = HERE.parent / 'cais_do_sodre'; sys.path.append(str(CAIS))
_s = importlib.util.spec_from_file_location('cais_base', CAIS / 'base.py'); cais = importlib.util.module_from_spec(_s); _s.loader.exec_module(cais)
globals().update({k: v for k, v in vars(cais).items() if not k.startswith('__') and k != 'HERE'})
for p in (str(CAIS), str(HERE)): sys.path.remove(p) if p in sys.path else None
sys.path[:0] = [str(HERE), str(CAIS)]
