# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Brings the project folder up to a release: python3 parts/sky/live.py [--go]      the teams' r33 set folders go live, then the shared lists of the package. Without --go it only says what it would do.
Files newer in the folder stay (a team is working on them), every replaced file is kept in cache/w/before-r33go/. The teams' own scripts come with their sets, those of far/ do not (City)"""
import hashlib, pathlib, shutil, sys, time
P = pathlib.Path; go = '--go' in sys.argv; W = P('parts/sky/cache/w'); S = W / 'r33go/.public/site'; KEEP = W / 'before-r33go'
h = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
SETS = [('parts/alecrim/cache/r33set4', 'parts/alecrim', ''), ('parts/avenida/cache/next/r33_work/parts/avenida', 'parts/avenida', ''), ('parts/avenida/cache/next/r33_work/parts/avenida_water', 'parts/avenida_water', ''),
    ('parts/sao_domingos/next', 'parts/sao_domingos', 'place.json walk.json'), ('parts/sao_domingos/cache/r33/parts/sao_domingos', 'parts/sao_domingos', 'place.json walk.json full.mjs'), ('parts/sao_domingos/cache/r33/with_santo_antao', 'parts/sao_domingos', ''),
    ('parts/cais_do_sodre/cache/r33root/parts/cais_do_sodre', 'parts/cais_do_sodre', ''), ('parts/cais_do_sodre/cache/r33root/parts/ribeira_das_naus', 'parts/ribeira_das_naus', ''),
    ('far/cache/next/far-2200/data', 'far/data', ''), ('far/cache/next/far-2200/tiles', 'far/tiles', '')]
ONE = [('far/cache/next/far-2200/above.js', 'far/above.js'), ('far/cache/next/far-2200/tiles.js', 'far/tiles.js'), (S / 'app/places.json', 'app/places.json'), (S / 'app/walls.json', 'app/walls.json')]
todo = []
for a, b, skip in SETS:
    a, b = P(a), P(b); assert a.is_dir(), a
    for f in sorted(a.rglob('*')):
        r = f.relative_to(a)
        if f.is_symlink() or not f.is_file() or r.parts[0] in ('cache', '__pycache__') or str(r) in skip.split() or any((a / x).is_symlink() for x in r.parents if str(x) != '.'): continue
        todo.append((f, b / r))
n = kept = 0
for f, to in todo + [(P(a), P(b)) for a, b in ONE]:
    if to.exists() and h(to) == h(f): continue
    if to.exists() and to.stat().st_mtime > f.stat().st_mtime and to.parts[0] == 'parts': print('newer here, stays:', to, time.strftime('%d %H:%M', time.localtime(to.stat().st_mtime))); kept += 1; continue
    n += 1
    if to.parts[:2] != ('far', 'tiles'): print('->', to)
    if go:
        if to.exists(): (KEEP / to).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(to, KEEP / to)
        to.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(f, to)
gone = [f for f in P('far/tiles').iterdir() if f.is_file() and not (P('far/cache/next/far-2200/tiles') / f.name).exists()]
print(n, 'files', 'copied' if go else 'to copy', '|', kept, 'newer here |', len(gone), 'tiles of the old city that the new one does not have', [f.name for f in gone[:3]])
