#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 -I parts/sky/pack/first-add.py <old first-data.js> <first-data.js>      puts the shaders of the old list, which the new one (first-make.py) does not have, behind the new ones: a recording never meets all of them"""
import json, sys
P, Q = 'export const list = ', 'export const lines = '
def ld(f): t = open(f).read().split('\n'); return t, json.loads(t[1][len(P):-1]), json.loads(t[2][len(Q):-1])
_, a, la = ld(sys.argv[1]); t, b, lb = ld(sys.argv[2]); keys = {q['key'] for q in b}; no = {l: i for i, l in enumerate(lb)}; add = [q for q in a if q['key'] not in keys]
for q in add:
    for k in ('vs', 'fs'):
        for i in q[k]:
            if la[i] not in no: no[la[i]] = len(lb); lb.append(la[i])
        q[k] = [no[la[i]] for i in q[k]]
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':')); t[1] = P + dump(b + add) + ';'; t[2] = Q + dump(lb) + ';'; open(sys.argv[2], 'w').write('\n'.join(t))
_, c, lc = ld(sys.argv[2]); T = lambda q, l: [[l[i] for i in q[k]] for k in ('vs', 'fs')]; now = {q['key']: T(q, lc) for q in c}; _, a, la = ld(sys.argv[1]); fresh = {q['key'] for q in b}; assert all(now[q['key']] == T(q, la) for q in a if q['key'] not in fresh)
print(len(b), 'new list +', len(add), 'from the old =', len(c), '; the same shader with another text now:', sum(now[q['key']] != T(q, la) for q in a if q['key'] in fresh))
