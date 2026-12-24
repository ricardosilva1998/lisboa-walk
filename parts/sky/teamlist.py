# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A team's list for a package -> lists for batch.sh, sums compared: python3 parts/sky/teamlist.py <name> <list>      writes cache/w/batch/<name>.txt and .sums
A line: "<first 12 of sha256>  <file in the repo> [-> <place in the package>]". x_public.glb is served as x.glb, as publish/build.py does. Anything else but comments and empty lines stops it."""
import hashlib, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
def line(l):
    m = re.match(r'^([0-9a-f]{12})\s+(\S+)(?:\s+->\s+(\S+))?\s*(?:#.*)?$', l); assert m, f'not understood: {l}'
    to = m[3] or m[2]; to = to + m[2].rsplit('/', 1)[1] if to.endswith('/') else to; to = re.sub(r'_public\.glb$', '.glb', to)
    assert '/cache/' not in to and not to.startswith('/') and '..' not in to, f'no place in a package: {to}'; return m[1], m[2], to
if __name__ == '__main__':
    assert line('0123456789ab  a/b_public.glb') == ('0123456789ab', 'a/b_public.glb', 'a/b.glb') and line('0123456789ab  a/cache/x.js -> a/x.js')[2] == 'a/x.js'
    name, f = sys.argv[1:3]; rows = [line(l.strip()) for l in open(f) if l.strip() and l.strip()[0] != '#']; assert len({t for *_, t in rows}) == len(rows), 'one place twice'
    bad = [s for h, s, _ in rows if not (R / s).is_file() or hashlib.sha256((R / s).read_bytes()).hexdigest()[:12] != h]
    if bad: sys.exit('sum differs or file missing: ' + ' '.join(bad))
    B = R / 'parts/sky/cache/w/batch'; (B / f'{name}.sums').write_text(''.join(f'{h} {s}\n' for h, s, _ in rows)); (B / f'{name}.txt').write_text(''.join(f'{t} < {s}\n' for _, s, t in rows)); print(name, len(rows), 'files, all sums right')
