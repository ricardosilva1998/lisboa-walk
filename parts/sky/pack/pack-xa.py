# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""11.3 with Sao Domingos' repaired near.js: python3 -I parts/sky/pack/pack-xa.py <file> <first 12 of its sha256>     (from the project's root)
r34xa = r34x7 + the file, r34xb = r34x9 (fallback) + the file, both with a new version number. The PC's sets get the file too and keep the number of 11.2, which the PC plays them over."""
import hashlib, pathlib, re, shutil, subprocess, sys, time
W = pathlib.Path('parts/sky/cache/w'); src, want = pathlib.Path(sys.argv[1]), sys.argv[2]; F = 'parts/sao_domingos/near.js'; sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(src).startswith(want) and len(want) == 12, 'not the sum that was given'; t = src.read_text(); assert '/node_modules/three' not in t and "has('nobrands')" not in t, 'publish/build.py would change it'
subprocess.run(['node', '--input-type=module', '--check'], stdin=open(src), check=True); STAMP = '?v=' + time.strftime('%Y%m%d%H%M')
for old, new in (('r34x7', 'r34xa'), ('r34x9', 'r34xb')):
    assert not (W / new).exists(), new; subprocess.run(['cp', '-cR', W / old, W / new], check=True); S, B = W / new / '.public/site', W / old / '.public/site'; shutil.copyfile(src, S / F); n = 0
    for f in S.rglob('*'):      # as tools/main/release/ready.sh
        if f.suffix in ('.js', '.html', '.json', '.css') and re.search(r'\?v=\d{12}', s := f.read_text(errors='surrogateescape')): f.write_text(re.sub(r'\?v=\d{12}', STAMP, s), errors='surrogateescape'); n += 1
    plain = lambda f: re.sub(rb'\?v=\d{12}', b'', f.read_bytes()); files = {f.relative_to(S) for f in S.rglob('*') if f.is_file()}; assert files == {f.relative_to(B) for f in B.rglob('*') if f.is_file()}
    other = [str(f) for f in files if sha(S / f) != sha(B / f) and plain(S / f) != plain(B / f)]; assert other == [F], other; print(new, '=', old, '+', F, want, '| version', STAMP, 'in', n, 'files')
for name in ('swap-calm', 'swap-calm4', 'swap-calm256'):
    D = W / 'pc-swap' / name; (D / F).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, D / F); q = W / 'pc-swap' / f'{name}.sums'
    q.write_text(''.join(f'{sha(f)}  {f.relative_to(D)}\n' for f in sorted(D.rglob('*')) if f.is_file())); print(name, len(q.read_text().splitlines()), 'files, sums', q)
