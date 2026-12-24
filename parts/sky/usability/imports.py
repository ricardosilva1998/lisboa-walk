# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does a packed site hold every script its scripts ask for? python3 imports.py <site folder>
A place whose near.js asks for a missing file never opens (r25: carmo_streets asked for parts/sao_domingos/near.js). Exit 1 if one is missing."""
import os, re, sys
site, bad, seen = sys.argv[1].rstrip('/') + '/', [], 0
for top, _, files in os.walk(site):
    for f in files:
        if not f.endswith(('.js', '.mjs')): continue
        here = os.path.relpath(os.path.join(top, f), site); seen += 1
        text = re.sub(r'^\s*//.*$', '', open(site + here, errors='replace').read(), flags=re.M)
        for m in re.findall(r"""\b(?:from|import)\s*\(?\s*['"`]([./][^'"`$]+)['"`]""", text):
            want = m[1:] if m[0] == '/' else os.path.normpath(os.path.join(os.path.dirname(here), m))
            if not os.path.exists(site + want.split('?')[0]): bad.append(f'{here} asks for {want}')
assert seen, 'no scripts here: wrong folder?'
print(f'{seen} scripts,', f'{len(bad)} missing:' if bad else 'nothing missing', *sorted(set(bad)), sep='\n  ' if bad else ' ')
sys.exit(bool(bad))
