# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After the page walk: python3 parts/ribeira_das_naus/ready.py "<result in one line>"      checks every file of the draft against the side folder, then writes r33-files.txt into both places' folders. The name means "ready", so only when the walk is through."""
import hashlib, pathlib, sys, time
P = pathlib.Path(__file__).resolve().parents[1]; M = P / 'cais_do_sodre/cache/r33root'; t = (P / 'cais_do_sodre/cache/r33-files.draft.txt').read_text(); n = 0
for l in t.splitlines():
    if l.startswith('#'): continue
    s, f = l.split(); p = M / f; p = p.with_name('part_public.glb') if f == 'parts/cais_do_sodre/part.glb' else p; n += 1
    assert hashlib.sha256(p.read_bytes()).hexdigest()[:12] == s, f'{f} is not the walked file'
assert n and len(sys.argv) == 2, __doc__
for d in ('cais_do_sodre', 'ribeira_das_naus'): (P / d / 'r33-files.txt').write_text(t.replace('@WHEN@', time.strftime('%d %B %H:%M')).replace('@RESULT@', sys.argv[1]))
print(n, 'files, both lists written')
