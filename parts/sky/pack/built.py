# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 -I parts/sky/pack/built.py <old.json> <new.json>: for each step of built.mjs what the new package builds that the old one never builds (shader: its text is new; format, layout, blend: same shader, another picture or mesh)"""
import json, sys, collections
old, new = (json.load(open(f)) for f in sys.argv[1:3]); key = lambda q: (q[1], q[4], q[5], q[6])
O = {key(q) for q in old['setups']}; P = {q[1] for q in old['setups']}
print('cards', old['card'][:60], '|', new['card'][:60])
def step(R, t): return ([n for a, n in R['steps'] if a <= t] or ['start'])[-1]
for name, R in (('old', old), ('new', new)):
    c = collections.OrderedDict((n, collections.Counter()) for n in ['start'] + [n for _, n in R['steps']])
    for q in R['setups']: c[step(R, q[0])][q[3] + ('' if q[7] == 'walking' else ' covered')] += 1
    print(name, *(f'\n   {n}: {dict(v)}  longest {max([l[2] for l in R["long"] if l[0] == n and not l[3]] or [0])} ms, waits {sum(w[1] for w in R["waits"] if step(R, w[0]) == n)} ms' for n, v in c.items()))
print('ONLY IN THE NEW ONE, seen while walking:'); was = None
for q in new['setups']:
    if q[7] != 'walking' or key(q) in O: continue
    n = step(new, q[0])
    if n != was: was = n; print('', n)
    kind = 'new shader' if q[1] not in P and q[3] == 'shader' else 'known shader, first ' + q[3] if q[1] in P else 'new shader, first ' + q[3]
    print('    ', q[0], kind, '|', q[1].split('+')[-1].split('#')[0], '|', q[4], '|', q[6])
