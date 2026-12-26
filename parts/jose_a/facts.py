# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What docs/study/test/jose_two.md says, as numbers: outline G, houses H (survey corners, ground, eave, top), middle line MID with ground heights and widths. Metres of the project."""
import json, pathlib, re
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; TXT = (ROOT / 'docs/study/test/jose_two.md').read_text()
pairs = lambda s: [[float(v) for v in q.split(',')] for q in s.split()]
G = json.loads(re.search(r'`(\[\[.*?\]\])`', TXT).group(1)); H, MID = {}, []
for l in TXT.splitlines():
    c = [q.strip() for q in l.strip('| \n').split('|')]
    if len(c) == 11 and c[0] in ('W', 'E'): H[c[0] + re.match(r'\d+', c[1].replace('about ', '')).group()] = dict(side=c[0], front=float(c[2]), z=[float(v) for v in c[4].split('/')], eave=float(c[5]), top=float(c[7]), p=pairs(c[10]))
    if len(c) == 8 and re.fullmatch(r'\d+', c[0]): MID.append([float(c[0]), *pairs(c[1].replace(', ', ','))[0], *map(float, c[2:5])])
assert len(H) == 15 and len(MID) == 19 and len(G) == 49
