# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sets the seated women that stand (parts/statues/cache/mon_<name>.npz and tex/mon_<name>*.webp) on their seats, without Blender (seconds): in a copy of part.glb, or in the trial file named, which `cache/pack.sh swap` then publishes. Never in part.glb itself.
  uv run --with numpy --with pillow python parts/monument/women_put.py [justice ...]      -> cache/part_women_trial.glb
  uv run --with numpy --with pillow python parts/monument/women_put.py justice parts/monument/cache/trial/part_king.glb      -> that file, changed in place.   Seats: WOMEN.md"""
import pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import king_put as K
ST, OUT, Q, Z = HERE.parent / 'statues', HERE / 'cache' / 'part_women_trial.glb', 2.312, 2.205
SEATS = dict(justice=(45, (Q, -Q, Z)), fortitude=(-45, (-Q, -Q, Z)), prudence=(-135, (-Q, Q, Z)), temperance=(135, (Q, Q, Z)))
a = sys.argv[1:]; f = [pathlib.Path(x).resolve() for x in a if x.endswith('.glb')]
if f: OUT = f[0]; assert OUT != HERE / 'part.glb', 'never in part.glb: trial file first, then cache/pack.sh swap'
else: shutil.copy(HERE / 'part.glb', OUT)
for n in [x for x in a if not x.endswith('.glb')] or SEATS:
    t, at = SEATS[n]; K.put(OUT, OUT, f'monument_{n}', (f'mon_{n}', f'mon_{n}_n', f'mon_{n}_orm'), ST / 'tex', mesh=ST / 'cache' / f'mon_{n}.npz', turn=t, at=at)
