# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Two of the plan's paths overlap at the upper end (s 808 to 919), so place.py set their furniture twice: takes out every second copy and the benches a lamp stands in, with their posts and walls. Changes nothing the second time.
python3 parts/avenida/doubles.py [data/things.json]      after place.py (which writes the file anew) and before gaps.py"""
import json, math, os, pathlib, sys
F = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent / 'data/things.json'
D = json.loads(F.read_text()); T, P, W = D['things'], D['posts'], D['walls']; clash = lambda o, L: any(math.dist(o[:2], q[:2]) < .6 for q in L); before = len(P), len(W); out = {}
for k in ('lamp', 'bench', 'mast', 'bin_', 'panel', 'sign'):
    keep = []
    for o in T[k]:
        if not clash(o, keep) and not (k == 'bench' and clash(o, T['lamp'])): keep.append(o); continue
        out[k] = out.get(k, 0) + 1
        if k == 'bench':       # its two walls follow each other, .45 m and .35 m from the middle; of two copies the later one
            far = lambda w: math.dist(((w[0] + w[2]) / 2, (w[1] + w[3]) / 2), o[:2]); i = max(i for i in range(len(W) - 1) if abs(far(W[i]) - .45) < .02 and abs(far(W[i + 1]) - .35) < .02); del W[i:i + 2]
        else: i = max(i for i, p in enumerate(P) if math.dist(p[:2], o[:2]) < .012); n = 3 if k == 'panel' else 1; assert all(math.dist(p[:2], o[:2]) < .52 for p in P[i:i + n]); del P[i:i + n]      # a panel has three posts
    T[k] = keep
L = [(k, o) for k in ('lamp', 'bench', 'mast', 'bin_', 'panel', 'sign') for o in T[k]]; bad = [(a, b, o) for i, (a, o) in enumerate(L) for b, q in L[:i] if math.dist(o[:2], q[:2]) < .6]; assert not bad, bad
print('taken out', out, 'posts', before[0] - len(P), 'walls', before[1] - len(W))
new = F.with_suffix('.new'); new.write_text(json.dumps(D)); os.replace(new, F)      # in one go: other sessions' pages read this file
