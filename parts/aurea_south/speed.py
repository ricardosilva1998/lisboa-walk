# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reads speed.sh's numbers: python3 parts/aurea_south/speed.py cache/speed.txt; ends with 1 if a view is over 1 ms slower with us."""
import json, sys
runs = {'with': [], '--bare': []}; k = None; bad = 0
for l in open(sys.argv[1]):
    if l.startswith('== '): k = l[3:].strip()
    elif l.startswith('{'): runs[k].append(json.loads(l))
    elif 'FAILED' in l: print(k, l.strip()[:300])
if not all(runs.values()): sys.exit('no numbers for one side')
for v in runs['with'][0]:
    a, b = (min((r[v] for r in runs[k]), key=lambda q: q['ms']) for k in ('with', '--bare')); d = a['ms'] - b['ms']; bad += d > 1
    print(f"{'SLOWER' if d > 1 else 'ok    '} {v:14} {a['ms']:6.2f} ms, {b['ms']:6.2f} without, {d:+.2f} | {a['M']} M, {a['draws']} draws, {b['M']} M, {b['draws']} without | full {a['full']} / {b['full']}")
sys.exit(bad > 0)
