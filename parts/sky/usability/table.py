# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/sky/usability/table.py <folder of s5run.sh>: every run in the order it was made, then new against old for each pair"""
import glob, json, os, sys
runs = [(f, json.load(open(f))) for f in sorted(glob.glob(sys.argv[1] + '/*/s5/*-time*/sum.json'), key=os.path.getmtime)]
print('| Route | Run | load of this Mac | Rossio complete at the landing | PLAY to street s | longest pause ms | pauses over 100 ms | over 200 ms | together s | frames/s | rows of houses not drawn, s | stuck |\n|---|---|---|---|---|---|---|---|---|---|---|---|')
for f, s in runs:
    land = s.get('landing', {}); ok = '?' if 'whole' not in land else 'yes' if land['whole'] and not land['missing'] else 'NO ' + ' '.join(land['missing'])
    print('|', ' | '.join(map(str, [s['route'], f.split('/')[-4], '-'.join(map(str, s.get('load', ['?']))), ok, s['PLAY_to_street'], s['longest_ms'], s['over100'], s.get('over200', '?'), s['over100_s'], s['fps'], ', '.join(f"{k} {g['s']:.1f}" for k, g in s['gone'].items()) or 0, len(s['stuck'])])), '|')
by = {(s['route'], *f.split('/')[-4].split('-')): s for f, s in runs}
print('\nNew minus old, same round (minus is better):')
for (route, n, v), new in by.items():
    if v == 'after' and (old := by.get((route, n, 'before'))): print(f'- {route}, round {n}:', ', '.join(f'{name} {new[k] - old[k]:+.1f}' for name, k in (('PLAY to street s', 'PLAY_to_street'), ('longest pause ms', 'longest_ms'), ('pauses over 100 ms', 'over100'), ('together s', 'over100_s'), ('frames/s (plus is better)', 'fps')) if not isinstance(new[k], str) and not isinstance(old[k], str)))

print('\nWhere (frames/s, longest frame ms), old > new, all rounds together:')
ALL = (-999, 999); STRETCH = {'S': [('Rossio, landing to the south edge', ALL, (-80, 999)), ('mouth of Rua Augusta', ALL, (-130, -80)), ('Rua Augusta to Rua de Santa Justa', ALL, (-170, -130)), ('Santa Justa and beyond', ALL, (-999, -170))],
  'V': [('terrace of Café Nicola', (-60, -25), ALL), ('Rossio south', (-25, 20), ALL), ('Rua Augusta', (20, 45), (-170, -95)), ('Rua de Santa Justa', (20, 72), (-999, -170)), ('Rua dos Correeiros', (68, 82), (-170, -104)), ('Rua da Betesga', (60, 104), (-104, -90)), ('Rua da Prata', (98, 118), (-999, -104))]}
for route in {k[0] for k in by}:
    way = {v: [q for f, s in runs if s['route'] == route and f.split('/')[-4].endswith(v) and os.path.exists(t := os.path.join(os.path.dirname(f), 'track.json')) for q in json.load(open(t))[1:]] for v in ('before', 'after')}
    for name, (w, e), (a, z) in STRETCH.get(route, []):
        fps = [(lambda d: f'{1000 * len(d) / sum(d):.1f}, {max(d):.0f}' if d else '-')([ms for x, y, ms, *_ in way[v] if a <= y < z and w <= x < e]) for v in ('before', 'after')]
        print(f'- {route}, {name}: {fps[0]} > {fps[1]}')
