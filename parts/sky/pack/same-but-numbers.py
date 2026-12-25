# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 -I parts/sky/pack/same-but-numbers.py <record.json> [late]: shaders of a recording (record.mjs, ALL=1) whose texts are the same but for numbers. A number belongs in a uniform: then they are one shader, and the graphics card builds it once. late: only those first drawn after the loading page"""
import json, re, sys, collections
L = [q for q in json.load(open(sys.argv[1])) if q.get('fs') and q.get('key') and (len(sys.argv) < 3 or q.get('late'))]
text = lambda q: '\n'.join(l.strip() for k in ('vs', 'fs') for l in q[k].split('\n') if l.strip() and 'SHADER_NAME' not in l)
bare = lambda t: re.sub(r'(?<![\w.])-?(\d+\.\d*|\.\d+|\d+)(?![\w.])', '#', t)
G = collections.defaultdict(dict)
for q in L: t = text(q); G[bare(t)].setdefault(t, q)
print(len(L), 'shaders,', sum(len(v) for v in G.values()), 'different texts,', len(G), 'without their numbers')
for v in sorted(G.values(), key=lambda v: -len(v)):
    if len(v) < 2: continue
    T = [t.split('\n') for t in v]; at = [i for i in range(len(T[0])) if len({t[i] for t in T}) > 1]; print(len(v), [q['name'] for q in v.values()], [q.get('where') for q in v.values()][-1]); [print('      ', T[0][i][:150]) for i in at[:3]]
