# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds this part. From the project folder:
python3 tools/slot.py blender -b --factory-startup -P parts/cais_do_sodre/build.py -- --only station      one module on a plain floor: cache/station/part.blend + part.glb, for tools/render.py --parts cais_do_sodre/cache/station
python3 tools/slot.py blender -b --factory-startup -P parts/cais_do_sodre/build.py                        everything: part.blend, part.glb
... -- --far   light version: far.blend, far.glb.   -- --paint   paints all pictures again"""
import importlib, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import *
ALL = ['ground', 'station', 'market', 'pink', 'duke', 'things', 'palace', 'ware', 'port', 'kiosk']
def main():
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None; b = Build(only or 'place'); mods = []
    for n in [only] if only else [n for n in ALL if (HERE / f'{n}.py').exists()]:
        sys.path.insert(0, str(HERE)); mod = importlib.import_module(n); mod.pieces(b)      # ours first again: things.py and pink.py put parts/props in front, which has a quay.py too
        if not only: mods.append(mod)
        if only and getattr(mod, 'FLOOR', None) is not None and not FAR: b.piece('testfloor', lambda m: plate(m, mod.FLOOR_AT, mod.FLOOR - .01, 'paving'), lightmap=False)
    if not only and not FAR: import small; dealt = small.take(b)
    n = b.save(HERE / 'cache' / only if only else HERE, 'far' if FAR else 'part')
    if not only and not FAR: import walk, subprocess; walk.write(mods, dealt); subprocess.run(["python3", str(HERE / "public.py")], check=True)
    if FAR and not only: assert n <= 30000, f'light version too heavy: {n}'
if __name__ == '__main__': main()
