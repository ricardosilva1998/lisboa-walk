# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A trial site for the page (SITE=... view.mjs) and for the offline gate (WALK=... tools/waysout.mjs): a real copy of a finished package (made by the disk without using room) with our two places in it. The package stays as it is.
python3 parts/ribeira_das_naus/site.py <package>/.public/site      -> parts/ribeira_das_naus/cache/site; then, as for every package: parts/sky/walls.py and parts/sky/clamp.py on it
A real copy and no links: those two scripts write into the site, through links they would change the frozen package."""
import json, pathlib, re, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; OUT = pathlib.Path(__file__).resolve().parent / 'cache/site'; MASTER = ROOT / 'parts'
OURS = dict(cais_do_sodre=['trees_far.glb', 'trees_near.glb', 'data/things.json'], ribeira_das_naus=['water.js', 'data/places.json'])
pack = pathlib.Path(sys.argv[1]).resolve(); assert (pack / 'app/town.js').exists() and OUT not in (pack, *pack.parents), f'no walk in {pack}'
if OUT.exists(): shutil.rmtree(OUT)      # our own last copy; links in it are taken away, not followed
subprocess.run(['cp', '-Rc', str(pack), str(OUT)], check=True); assert not [p for p in OUT.rglob('*') if p.is_symlink()]
for n, more in OURS.items():
    a, b = MASTER / n, OUT / 'parts' / n; (b / 'data').mkdir(parents=True, exist_ok=True)
    for f in ['place.json', 'near.js', 'far.glb', 'floor.glb', 'data/walk.json', 'data/houses.json', *more]: shutil.copyfile(a / f, b / f)
    glb = a / 'part_public.glb'; glb = glb if glb.exists() else a / 'part.glb'; assert b'"brand_' not in glb.read_bytes() and not re.search(rb'"[a-z_]*brand_', glb.read_bytes()[:4_000_000]), glb; shutil.copyfile(glb, b / 'part.glb')
f = OUT / 'app/places.json'; L = json.loads(f.read_text()); 'ribeira_das_naus' in L or L.insert(L.index('cais_do_sodre') + 1, 'ribeira_das_naus'); f.write_text(json.dumps(L) + '\n')
(OUT / 'tools').mkdir(exist_ok=True); [shutil.copyfile(ROOT / 'tools' / n, OUT / 'tools' / n) for n in ('seams.js', 'seams-rules.js')]      # the border check of the page
print(OUT, 'from', pack, L)
