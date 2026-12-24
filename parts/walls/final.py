# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/walls/final.py <rows.js or rows.next.js>      a copy of the walk (cache/final2/) with exactly what Rua dos Fanqueiros takes in: the three kits as options of the zone, and the asphalt, no test switches. Nothing live changes."""
import json, subprocess, sys
from trial import ROOT, HERE, changed, links
T = HERE / 'cache/final2'; base = (ROOT / 'parts/chiado' / sys.argv[1]).read_text(); texts = {'parts/chiado/rows.js': base}
for name in ['parts/walls/patches/rows.json', 'parts/windows/rows.json', 'parts/roofs/patches/rows.json']:
    for file, s in list(changed(name, texts)): texts[file] = s
near = (ROOT / 'parts/fanqueiros/near.js').read_text()      # the two changes the street's owner makes by hand
for a, b in [('near: 14, street: 10.6 }', "near: 14, street: 10.6, wear: 1, windows: 10.6, roofs: await json('./data/roofs.json') }"), ('farMesh(part.map((k) => rows.list[k]), defines)', 'farMesh(part.map((k) => rows.list[k]), defines, 10.6)')]:
    if b not in near: assert near.count(a) == 1, a; near = near.replace(a, b)
texts['parts/fanqueiros/near.js'] = near
links(ROOT, T)
for file, s in texts.items():
    d = (ROOT / file).parent.relative_to(ROOT)
    for q in [*reversed(d.parents)][1:] + [d]: links(ROOT / q, T / q)
    q = T / file; q.unlink(missing_ok=True); q.write_text(s); subprocess.run(['node', '--check', q], check=True)
links(ROOT / 'parts/fanqueiros/data', T / 'parts/fanqueiros/data'); r = T / 'parts/fanqueiros/data/roofs.json'; r.unlink(missing_ok=True); r.write_text((ROOT / 'parts/roofs/data/fanqueiros.json').read_text())
print(sys.argv[1], 'all patches fit, parsed:', *texts)
