# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 parts/sky/pace.py from to folder...: picture times on one stretch of the walk, also with the computer's load taken out. Yardstick: the fountain's water (picture in river/water.js), the same work in every version
import json, re, subprocess, sys
a, b, *dirs = sys.argv[1:]; rows = []
for d in dirs:
    r = json.load(open(d + '/rec.json')); L = {l[0]: l for l in r['legs']}; F = sorted(f[1] for f in r['rec']['frames'] if L[a][1] <= f[0] < L[b][1]); n = len(F)
    out = subprocess.run(['node', 'parts/sky/loadread.mjs', d, '900', a, b], capture_output=True, text=True).stdout.split('with all they call')[1]
    s = lambda name: sum(float(m[1]) for m in re.finditer(r'^\s*([\d.]+) ' + name + r' .*$', out, re.M)) * 1000 / n
    rows.append((d.split('/')[-1], (L[b][1] - L[a][1]) / 1000, n, F[n // 2], F[int(n * .95)], F[-1], sum(x > 100 for x in F), s('picture'), s('probe'), s('draw'), L[b][2][2]))
base = rows[0][7]
for name, sec, n, med, p95, most, slow, water, probe, draw, there in rows: print(f'{name:18} {sec:5.1f} s {n:5} pictures, middle {med:5.1f} ms, 95 % {p95:5.1f}, longest {most:5.0f}, over 100: {slow:3} | water {water:4.1f} ms, light {probe:4.1f} | load {water / base:4.2f}: middle without it {med * base / water:5.1f} ms' + ('' if there else '  DID NOT GET THERE'))
