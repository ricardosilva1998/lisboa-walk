# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds Ribeira das Naus. From the project folder, after seam.py:
make.py builds it without Blender and uses modules() from here; this Blender way still works: python3 tools/slot.py blender -b --factory-startup -P parts/ribeira_das_naus/build.py [-- --far]"""
import importlib, importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import base
from base import *
HERE = base.HERE; CDS = HERE.parent / 'cais_do_sodre'
def module(n, folder=HERE): s = importlib.util.spec_from_file_location(n, folder / f'{n}.py'); m = importlib.util.module_from_spec(s); sys.modules[n] = m; s.loader.exec_module(m); return m
def modules():
    module('tiles', CDS); g = module('ground', CDS); g.stairs = lambda m: m.add([(-300, -760, -12), (-299.9, -760, -12), (-300, -759.9, -12)], [[0, 1, 2]], 'slabs')      # the station's steps stay with Cais do Sodré; ground.py wants something there, so a speck under the lawn
    t, n, q, c = module('things', CDS), module('navy'), module('quay'), module('terrace'); g.slope = q.slope; return [g, t, n, q, c]
def main():
    b = Build('place'); mods = modules(); [m.pieces(b) for m in mods]; n = b.save(HERE, 'far' if FAR else 'part')
    if FAR: assert n <= 30000, f'light version too heavy: {n}'; return
    assert n <= 1000000, n; w = module('walk', CDS); w.HERE = HERE; w.write(mods)
if __name__ == '__main__': main()
