#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 -I parts/sky/pack/first-make.py <site folder> <record.json>... [--also name,name] [--check]      app/first-data.js from the records of record.mjs: every shader first drawn after the menu, those of the first record first.
--also: these too, although they were drawn before the landing (vehicles: they are late when the loading page does not wait for them); needs a record with ALL=1.
--keys <first-data.js>: and every shader of that list which these records have too (another package's list, made from more runs).
--check writes nothing: fails if a shader in first-data.js has other texts than a record of today, for a recording made with window.ALL (record.mjs, ALL=1)."""
import json, sys
from pathlib import Path
args = [a for a in sys.argv[1:] if a != '--check']; also = args.pop(args.index('--also') + 1).split(',') if '--also' in args else []; args = [a for a in args if a != '--also']; old = args.pop(args.index('--keys') + 1) if '--keys' in args else None; args = [a for a in args if a != '--keys']; site, records = Path(args[0]), [json.loads(Path(a).read_text()) for a in args[1:]]; file = site / 'app/first-data.js'
clean = lambda t: [l for l in t.split('\n') if not l.startswith(('#version', '#define SHADER_NAME', '#define SHADER_TYPE'))]      # three.js writes these itself
if '--check' in sys.argv:
    a, b = file.read_text().split('\n')[1:3]; now = {q['key']: q for q in json.loads(a[len('export const list = '):-1])}; lines = json.loads(b[len('export const lines = '):-1]); bad = same = 0
    for q in (q for r in records for q in r if q.get('fs') and q['key'] in now):
        ok = all([lines[i] for i in now[q['key']][k]] == clean(q[k]) for k in ('vs', 'fs')); same += ok; bad += not ok
        if not ok: print('BAD ', q['name'], 'has another text now')
    print(same, 'the same,', bad, 'changed,', len(now), 'in the file'); sys.exit(bool(bad) or not same)
played = lambda r: min((q['t'] for q in r if q['covered']), default=1e12)
flight = {q['key'] for r in records for q in r if q.get('key') and not q['covered'] and q['t'] > played(r)}      # in view: the flight down after the loading page, then the street
if old: flight |= {q['key'] for q in json.loads(Path(old).read_text().split('\n')[1][len('export const list = '):-1])} & {q['key'] for r in records for q in r if q.get('key') and q.get('fs')}
table, lines, out = {}, [], {}
def number(l):
    if l not in table: table[l] = len(lines); lines.append(l)
    return table[l]
for r in records:
    for q in r:
        if not q.get('fs') or not (q['late'] or q['key'] in flight or q.get('name') in also) or q['key'] in out: continue
        assert q['color'] in (5126, 35863), q      # half float picture, or the shadow map
        out[q['key']] = {'name': q['name'], 'key': q['key'], 'at': {n: a for n, a in q['at'].items() if a}, **({'blend': q['blend']} if q['blend'] else {}), **({'shadow': 1} if q['color'] == 35863 else {}), 'vs': [number(l) for l in clean(q['vs'])], 'fs': [number(l) for l in clean(q['fs'])]}
dump = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
file.write_text('// Made by parts/sky/pack/first-make.py, not by hand. Shaders for app/first.js: numbers are lines of `lines`\nexport const list = ' + dump(list(out.values())) + ';\nexport const lines = ' + dump(lines) + ';\n')
print('without a text, record again with ALL=1:', len(flight - set(out)))
print(len(out), 'shaders,', len(lines), 'lines,', file.stat().st_size // 1000, 'kB'); print(', '.join(q['name'] or '?' for q in out.values()))
