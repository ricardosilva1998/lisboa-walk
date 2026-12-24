# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our files for a release. r34-files.txt: "<sha256, first 12>  <file in the repo>  [-> path in the package, where it differs]".
python3 parts/santa_apolonia/deliver.py list > parts/santa_apolonia/r34-files.txt      python3 parts/santa_apolonia/deliver.py into <package's site>      (checks every sum, then copies)"""
import hashlib, pathlib, re, shutil, sys
R = pathlib.Path(__file__).resolve().parents[2]; ME = 'parts/santa_apolonia/'; TXT = R / ME / 'r34-files.txt'; sha = lambda p: hashlib.sha256((R / p).read_bytes()).hexdigest()[:12]
FILES = [ME + n for n in ('place.json', 'near.js', 'floor.glb', 'ground.glb', 'station_public.glb', 'station_far.glb', 'sides.glb', 'sides_far.glb', 'hall.glb', 'blocks.glb', 'blocks_far.glb', 'things.glb', *(f'data/{d}.json' for d in ('blocks', 'hall_things', 'houses', 'roofs', 'solid', 'things', 'trees_placed')))] + [
    (ME + 'museum_public.glb', 'parts/museu_militar/museum.glb'), 'parts/museu_militar/museum_far.glb', *(f'parts/cebolas/trees_{n}.glb' for n in ('far', 'mid', 'near')), 'parts/props/station_hall.glb', 'parts/props/station_lines.glb', 'parts/vehicles/out/train2_public.glb', 'parts/vehicles/out/alfa_public.glb', 'parts/roofs/roofs.js']
if sys.argv[1] == 'list':
    for f in FILES: a, b = f if isinstance(f, tuple) else (f, None); assert (R / a).suffix != '.glb' or b'"name":"brand_' not in (R / a).read_bytes() and b'"brand_' not in (R / a).read_bytes(), a + ' holds logos'; print(sha(a), a + (f'  -> {b}' if b else ''), sep='  ')
else:
    site = pathlib.Path(sys.argv[2]); assert (site / 'app/places.json').exists(), site; rows = [re.split(r'\s{2,}', l.strip()) for l in TXT.read_text().splitlines() if l and l[0] != '#']
    for s, a, *to in rows: assert sha(a) == s, f'{a} is no longer {s}'
    for s, a, *to in rows: t = site / (to[0][3:] if to else a.replace('_public.glb', '.glb')); t.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(R / a, t)
    print(len(rows), 'files into', site)
