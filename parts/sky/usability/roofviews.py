# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One look from above at the roofs of every place in a package that uses parts/roofs/roofs.js, as VIEWS for compare.mjs: python3 parts/sky/usability/roofviews.py <site>. Aims at the place's densest group of roofs"""
import json, sys, os, glob, re, statistics as st
S = sys.argv[1].rstrip('/'); on = json.load(open(f'{S}/app/places.json')); on = {p if isinstance(p, str) else p.get('folder') for p in (on if isinstance(on, list) else on.get('places', on))}; out = []
for d in sorted(glob.glob(f'{S}/parts/*')):
    n = os.path.basename(d); f = f'{d}/data/roofs.json'
    if on and n not in on: continue
    if not os.path.exists(f):
        if any('addRoofs' in open(j).read() for j in glob.glob(f'{d}/*.js') if not j.endswith(('chiado/rows.js', 'roofs/roofs.js'))): print(n, 'uses roofs.js without data/roofs.json: aim by hand', file=sys.stderr)      # rows.js is the shared house file, not Chiado itself
        continue
    L = json.load(open(f)); L = L if isinstance(L, list) else L.get('roofs', L.get('list', [])); c = [(st.mean(p[0] for p in r['ring']), st.mean(p[1] for p in r['ring']), r['z']) for r in L if isinstance(r, dict) and r.get('ring') and isinstance(r.get('z'), (int, float))]
    if not c: print(n, 'list not understood', file=sys.stderr); continue
    near = lambda a: [b for b in c if abs(a[0] - b[0]) + abs(a[1] - b[1]) < 60]; a = max(c, key=lambda a: len(near(a))); g = near(a); x, y, z = (st.mean(q[i] for q in g) for i in range(3))
    out.append(f'{n}:{x-38:.0f},{y-38:.0f},{z+30:.0f}>{x:.0f},{y:.0f},{z:.0f}')
print(' '.join(out))
