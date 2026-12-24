# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""cache/pubroot: the project as links, with the avenue's (and Restauradores') <name>_public.glb in place of <name>.glb, to see in the real page what visitors get:
python3 parts/avenida/public.root.py; APP=$PWD/parts/avenida/cache/pubroot PAGE='places=avenida&nobrands' python3 parts/avenida/real.py lane,pond"""
import pathlib, shutil
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; OUT = HERE / 'cache/pubroot'; shutil.rmtree(OUT, ignore_errors=True); (OUT / 'parts').mkdir(parents=True); SWAP = ('avenida', 'restauradores')
for f in ROOT.iterdir(): f.name == 'parts' or f.name.startswith('.') or (OUT / f.name).symlink_to(f)
for f in (ROOT / 'parts').iterdir():
    if f.name not in SWAP: (OUT / 'parts' / f.name).symlink_to(f); continue
    (OUT / 'parts' / f.name).mkdir()
    for g in f.iterdir():
        p = g.with_name(g.stem + '_public.glb'); (OUT / 'parts' / f.name / g.name).symlink_to(p if g.suffix == '.glb' and p.exists() else g)
