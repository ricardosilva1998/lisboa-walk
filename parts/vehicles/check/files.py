# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/vehicles/check/files.py <package's site>: what the tested copy (cache/pkg, made by pack.sh) has changed in it, for sky: "<first 12 of sha256>  <path in the package> < <source>" """
import hashlib, os, pathlib, sys
V = pathlib.Path(__file__).resolve().parent.parent; A, B = pathlib.Path(sys.argv[1]).resolve(), V / 'cache/pkg/site'
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()[:12]
files = lambda r: {p.relative_to(r).as_posix() for d, _, n in os.walk(r) for p in (pathlib.Path(d) / k for k in n)}
a, b = files(A), files(B)
for f in sorted(b):
    old, new = A / f, B / f
    if f in a and old.stat().st_size == new.stat().st_size and old.read_bytes() == new.read_bytes(): continue
    if f == 'parts/vehicles/place.json': continue # publish/build.py writes it: ours plus `early`
    own = f.removeprefix('parts/vehicles/'); src = own if own != f else None
    if src and src.endswith('.glb') and (V / (src[:-4] + '_public.glb')).exists(): src = src[:-4] + '_public.glb'
    print(sha(new), '', f, '' if f in a else '(new)', f'< parts/vehicles/{src}' + ('' if (V / src).exists() and sha(V / src) == sha(new) else '  NOT THE SAME AS THE SOURCE') if src else '< patch')
for f in sorted(a - b): print('GONE', f)
