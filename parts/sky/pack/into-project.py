# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Brings the program files of a released package back into the project: python3 -I parts/sky/pack/into-project.py <package> [--write]     (from the project's root)
Undoes what publish/build.py does to them, does it again and compares with the package byte for byte. Without --write nothing is changed, only the patch is written: parts/sky/pack/<package>.patch (to read, or for: patch -p1).
Stops if the project's own file has changed since r34w8p (somebody else's work would be lost)."""
import difflib, pathlib, re, sys
W = pathlib.Path('parts/sky/cache/w'); new = pathlib.Path(sys.argv[1]) / '.public/site'; old = W / 'r34w8p/.public/site'
FILES = 'app/around.js app/game.js app/places.js app/rossio.js app/town.js city/main.js menu/controls.js menu/index.html menu/loading.js menu/menu.css menu/menu.js parts/chiado/rows.js parts/ground/rest.js parts/sao_domingos/near.js'.split()
three = ('/node_modules/three/', '/lib/three/'); TOUCH = '<script type="module" src="/touch.js"></script>\n'; touch = ('</html>', TOUCH + '</html>')
# project text, public text, how often: what build.py changes in these files
EDITS = {'app/places.js': [("const plain = new URLSearchParams(globalThis.location?.search).has('nobrands');", 'const plain = true;', 1)],
  'city/main.js': [("noBrands = query.has('nobrands')", 'noBrands = true', 1), ("(keys.has('run') ? 4 : 1.5)", "(keys.has('run') ? 6 : 2)", 1)],
  'app/rossio.js': [("'?v=' + Date.now()", "'?v=STAMP'", 2), ('.glb?v=${Date.now()}', '.glb?v=STAMP', 1)], 'menu/index.html': [(*three, 2), (*touch, 1)]}
def stamped(s): return re.sub(r'\?v=\d{12}', '?v=STAMP', s).replace('</html>\n' + TOUCH, TOUCH + '</html>\n')      # r34x3 to r34x9 have the touch line after the end of the page; the same to a browser
def public(f, s):
    for a, b, n in EDITS.get(f, []): assert s.count(a) == n, f'{f}: {a!r} {s.count(a)} times, not {n}'; s = s.replace(a, b)
    return s
def private(f, s):
    for a, b, n in reversed(EDITS.get(f, [])): assert s.count(b) == n, f'{f}: {b!r} {s.count(b)} times, not {n}'; s = s.replace(b, a)
    return s
out = {}
for f in FILES:
    mine = pathlib.Path(f).read_text(); was = stamped((old / f).read_text()); now = stamped((new / f).read_text())
    s = private(f, now); assert public(f, s) == now, f'{f}: there and back is not the same'
    if s == mine: print('there already', f); continue
    assert public(f, mine) == was, f'{f}: the project has other changes than the online 11.2, look by hand'
    assert 'STAMP' not in s, f'{f}: a stamp is left'; out[f] = s; print('takes', f)
pathlib.Path(f'parts/sky/pack/{pathlib.Path(sys.argv[1]).name}.patch').write_text(''.join(l if l.endswith('\n') else l + '\n\\ No newline at end of file\n' for f, s in out.items() for l in difflib.unified_diff(pathlib.Path(f).read_text().splitlines(True), s.splitlines(True), 'a/' + f, 'b/' + f)))
if '--write' in sys.argv:
    for f, s in out.items(): pathlib.Path(f).write_text(s)
    print('written:', len(out))
