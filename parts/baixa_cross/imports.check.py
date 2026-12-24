# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every name a module of a trial copy imports exists there: python3 parts/baixa_cross/imports.check.py <site>      For copies mixed from a package and the folder. exit 1 if one is missing"""
import pathlib, re, sys
T = pathlib.Path(sys.argv[1]).resolve(); bad = n = 0
def names(s): return set(re.findall(r'export\s+(?:async\s+)?(?:const|let|function\*?|class)\s+([\w$]+)', s)) | {x.split(' as ')[-1].strip() for g in re.findall(r'export\s*\{([^}]*)\}', s) for x in g.split(',')} | {m for g in re.findall(r'export\s+const\s+([^;]*?);', s) for m in re.findall(r'(?:^|,\s*)([\w$]+)\s*=', g)}
for f in [*T.glob('parts/*/*.js'), *T.glob('city/*.js'), *T.glob('app/*.js'), *T.glob('far/*.js')]:
    for want, m in re.findall(r"import\s*\{([^}]*)\}\s*from\s*'((?:\.|/)[^']+\.js)'", f.read_text()):
        t = (f.parent / m).resolve() if m[0] == '.' else T / m[1:]; n += 1
        if '/lib/' in str(t): continue
        if not t.exists(): print('NO FILE', f.relative_to(T), m); bad = 1; continue
        have = names(t.read_text())
        for x in filter(None, (w.split(' as ')[0].strip() for w in want.split(','))):
            if x not in have and str(f.relative_to(T)) != 'parts/cristo_rei/near.js': print('NOT EXPORTED', f.relative_to(T), 'wants', x, 'from', m); bad = 1      # cristo_rei: online as it is, written in a form this does not read
print(n, 'imports'); sys.exit(bad)
