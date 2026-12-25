# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Files of Alfama and its lanes for a package, with sums -> parts/alfama/r35-files.txt.   python3 parts/alfama/files.py [package site]
After any new build run it again. The two go out together: in app/places.json "alfama", "alfama_core"; the castle (with its near version) and terreiro_do_trigo must be in the package."""
import hashlib, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]; S = pathlib.Path(sys.argv[1] if sys.argv[1:] else R / 'parts/sky/cache/w/r34x7/.public/site'); places = (S / 'app/places.json').read_text(); rows = []
for p in ('alfama', 'alfama_core'):
    t = (R / f'parts/{p}/near.js').read_text(); models = [n for l in re.findall(r"(?:FAR|NEAR) = \[([^\]]*)\]", t) for n in re.findall(r"'(\w+)'", l)] + re.findall(rf"kit\.load\('{p}/(\w+)\.glb'\)", t)
    for f in ['place.json', 'near.js', *(f'{m}.glb' for m in dict.fromkeys(models)), *re.findall(r"json\('\./(data/\w+\.json)'\)", t)]:
        b = (R / f'parts/{p}/{f}').read_bytes(); assert b'"brand_' not in b, f'{p}/{f} holds a logo'; rows.append((hashlib.sha256(b).hexdigest()[:12], f'parts/{p}/{f}', len(b)))
assert len(rows) == 16 + 10, len(rows)      # every file the two near.js load; another number: look why
for need in ('castle', 'terreiro_do_trigo'): assert f'"{need}"' in places, need
for need in ('parts/chiado/rows.js', 'parts/windows/glass.js', 'parts/stairs/bars.js', 'parts/roofs/roofs.js', 'parts/walls/wear.js', 'city/build.js'): (S / need).exists() or print('not in the package:', need)
(R / 'parts/alfama/r35-files.txt').write_text(''.join(f'{s}  {f}\n' for s, f, _ in rows)); print(len(rows), 'files', round(sum(n for *_, n in rows)/1e6, 1), 'MB'); print(*(f'{s}  {f}  {n/1e6:.2f} MB' for s, f, n in rows), sep='\n')
