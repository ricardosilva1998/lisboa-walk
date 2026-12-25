# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The folder for the PC: two sets of files to lay over the online page, "before" (the package without the metro) and "metro" (with it), each = what differs from the version online; sums and job. python3 -I parts/metro_trial/pc.py <name> <online> <before> <metro>  (names in parts/sky/cache/w)  ->  cache/pc-<name>
import filecmp, hashlib, pathlib, shutil, sys
T = pathlib.Path(__file__).resolve().parent; W = T.parent / 'sky/cache/w'; name, *packs = sys.argv[1:5]; B, *sets = [W / p / '.public/site' for p in packs]; O = T / f'cache/pc-{name}'; assert all(p.is_dir() for p in (B, *sets)), packs
shutil.rmtree(O, ignore_errors=True); sums = []
def add(f, n): (O / n).parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, O / n); sums.append(f'{hashlib.sha256(f.read_bytes()).hexdigest()[:12]}  {n}')
for folder, S in zip(('before', 'metro'), sets):
    for f in sorted(S.rglob('*')):
        n = f.relative_to(S)
        if f.is_file() and not ((B / n).is_file() and filecmp.cmp(f, B / n, shallow=False)): add(f, f'{folder}/{n.as_posix()}')
for f in ('up-pc.mjs', 'JOB.md'): add(T / f, f)
(O / 'sums.txt').write_text('\n'.join(sums) + '\n'); print('\n'.join(sums))
