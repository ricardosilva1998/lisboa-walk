# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Which files the scripts of a packed site ask for by a fixed name and the package lacks: python3 parts/sky/usability/missing.py <site>"""
import re, sys, pathlib
S = pathlib.Path(sys.argv[1]).resolve(); bad = n = 0
for f in S.rglob('*.js'):
    if 'lib' in f.relative_to(S).parts[:1]: continue
    t = f.read_text(errors='ignore')
    for q in set(re.findall(r'''(?:from\s*|import\s*\(?\s*)["'](\.{1,2}/[^"'`$]+)["']''', t)):
        n += 1
        if not (f.parent / q.split('?')[0]).exists(): bad += 1; print('MISSING', f.relative_to(S), '->', q)
print(n, 'imports,', bad, 'missing')
