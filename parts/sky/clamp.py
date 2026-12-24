# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/sky/clamp.py <package>/.public/site [--check]     mirrors that may give "no number": pow(1. - cosine, n), where rounding makes the cosine a little more than 1.
Sets the limit in every .js of the package; --check only looks. Fails when a pow(1. - ...) is left that it cannot tell to be safe. The teams' own files get the same change later, then there is nothing left to do here."""
import pathlib, re, sys
DOT = r'dot\([^()]*(?:\([^()]*\)[^()]*)*\)'
CURES = [(rf'(pow\(1\. - )(abs\({DOT}\))(,)', r'\1min(\2, 1.)\3'), (rf'(pow\(1\. - )max\(({DOT}), \.?0\.?0?\)(,)', r'\1clamp(\2, 0., 1.)\3'),
         (rf'(\b(?:cosV|c) = )(abs\({DOT}\))(?=[,;])', r'\1min(\2, 1.)'), (rf'(\b(?:up|cosine) = )max\(({DOT}), \.?0\.?0?\)(?=[,;])', r'\1clamp(\2, 0., 1.)')]
SAFE = re.compile(r'(clamp|saturate|min|smoothstep)\(')

def cure(s):
    n = 0
    if re.search(r'pow\(1\. - ', s):
        for a, b in CURES: s, k = re.subn(a, b, s); n += k
    left = []
    for m in re.finditer(r'(?<!Math\.)pow\(1\. - (\w+)(\(?)', s):
        name, call = m.groups()
        if call and SAFE.match(name + '('): continue
        if not call and re.search(rf'\b{name} = (clamp|saturate|min)\(', s): continue
        left.append(s[m.start():m.end() + 50].split('\n')[0])
    return s, n, left

for a, b in (('pow(1. - abs(dot(V, N)), 5.)', 'pow(1. - min(abs(dot(V, N)), 1.), 5.)'), ('pow(1. - max(dot(-v, n), 0.), 5.)', 'pow(1. - clamp(dot(-v, n), 0., 1.), 5.)'),
             ('float up = max(dot(-V, N), 0.), F = pow(1. - up, 4.)', 'float up = clamp(dot(-V, N), 0., 1.), F = pow(1. - up, 4.)')): assert cure(a) == (b, 1, []) and cure(b) == (b, 0, []), cure(a)
assert cure('pow(1. - x, 5.)')[2]
if __name__ == '__main__':
    site, look, bad = pathlib.Path(sys.argv[1]), '--check' in sys.argv, 0
    for f in sorted(site.rglob('*.js')):
        if 'vendor' in f.parts or 'node_modules' in f.parts: continue
        s = f.read_text(errors='surrogateescape'); t, n, left = cure(s)
        if n and not look: f.write_text(t, errors='surrogateescape')
        if n or left: print(f.relative_to(site), n, 'to limit' if look else 'limited', *(f'\n   NOT SAFE: {x}' for x in left)); bad += len(left) + (n if look else 0)
    sys.exit(bad > 0)
