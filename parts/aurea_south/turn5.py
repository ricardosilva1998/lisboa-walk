# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Longest pause and frames over 50 ms per street of the joint walk: python3 parts/aurea_south/turn5.py cache/t5-ours.json cache/t5-online.json"""
import json, sys
def street(x, y): return 'Rossio, Áurea north' if x < -30 and y > -198 else 'Áurea south' if x < -30 and y > -483 else 'Conceição' if y < -483 else 'Sapateiros south' if x < 0 and y < -342 else 'Vitória' if x < 139 else 'Douradores'
for f in sys.argv[1:]:
    S = {}
    for dt, x, y in json.load(open(f))['F']: S.setdefault(street(x, y), []).append((dt, x, y))
    print(f.split('/')[-1]); [print(f'  {n:20} longest {max(l)[0]:5.0f} ms at ({max(l)[1]:.0f},{max(l)[2]:.0f}), over 50 ms {sum(q[0] > 50 for q in l):3}, middle frame {sorted(l)[len(l)//2][0]:.1f} ms, {len(l)} frames') for n, l in S.items()]
