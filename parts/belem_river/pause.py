# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Longest pause walking in from MAAT for the first time: the release team's parts/sky/usability/stutter.mjs with our route (limit 400 ms).
ROOT=<site> python3 tools/slot.py --web node parts/belem_river/cache/pause.mjs belem     after: python3 parts/belem_river/pause.py (writes that file)"""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; U = H.parent / 'sky/usability'; s = (U / 'stutter.mjs').read_text()
A, B = (w['path'] for w in json.loads((H / 'waysout.json').read_text()) if w['name'].startswith('walk in from MAAT')); P = A + B[1:]      # two halves: the gate loads only what is near the middle of a way
s, n = re.subn(r'^const WALKS=.*$', lambda m: 'const WALKS=' + json.dumps({'belem': {'from': P[0], 'to': P[1], 'path': P[1:]}}) + ';', s, flags=re.M); assert n == 1
s = re.sub(r"from '\./(\w+\.mjs)'", lambda m: f"from '{U / m[1]}'", s); (H / 'cache/pause.mjs').write_text('// CHROME (tools/slot.py looks for this word)\n' + s)
