# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 parts/sky/cause.py <folder> [last leg]: what a recorded walk (walkrec.mjs) had to do besides drawing: files fetched, shaders made, pictures and shapes sent. These do not depend on how busy the computer is
import json, sys
from collections import defaultdict
r = json.load(open(sys.argv[1] + '/rec.json')); L = r['legs']; t0 = L[0][1]; end = next((t for k, t, *_ in L if len(sys.argv) > 2 and k == sys.argv[2]), L[-1][1])
F = [f for f in r['rec']['frames'] if t0 <= f[0] < end]; v = sorted(f[1] for f in F); q = lambda p: round(v[int(p * (len(v) - 1))])
print(f"{(end - t0) / 1000:.0f} s, {len(v)} frames, middle {q(.5)} ms, 95 % {q(.95)}, 99 % {q(.99)}, longest {q(1)}; over 100 ms: {sum(x > 100 for x in v)}")
files = [f for f in r['files'] if t0 < f[1] < end or t0 < f[2] < end]; print(f"files fetched on the way: {len(files)}, {sum(f[3] for f in files) / 1e6:.1f} MB")
ops = defaultdict(lambda: [0, 0, 0, 0])
for f in F:
    for k, (n, ms, b) in (f[2] or {}).items(): o = ops[k]; o[0] += n; o[1] += ms; o[2] += b; o[3] = max(o[3], ms)
for k, (n, ms, b, m) in sorted(ops.items(), key=lambda x: -x[1][1])[:9]: print(f"  {k:22} x{n:<8} {ms:7.0f} ms, most in one frame {m:5.0f} ms, {b / 1e6:7.1f} MB")
