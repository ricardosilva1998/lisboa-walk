# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Upload only what is new. Railway refused a 223 MB upload with "413 Payload Too Large"; 203 MB went through (23 December 2026).
    python3 publish/upload.py <package .public> <.public of the version that is online>
writes .public/cache/upload/: the new and changed files as site.tar.xz, and a Dockerfile that fetches the rest from the live
address and stops the build unless every file has its sha256. A stopped build leaves the live version as it is. Then, to deploy:
    cd .public && railway up cache/upload --path-as-root --detach --no-gitignore --service lisboa-walk
If even that is too large it writes STEP 1 instead: the live site plus some of the new files, so the game does not change.
Deploy it, then run the same command again.
Test: python3 publish/upload.check.py [package live]. The same file runs inside the build (--assemble)."""
import concurrent.futures, hashlib, json, lzma, pathlib, shutil, sys, tarfile, time, urllib.parse, urllib.request

URL = 'https://lisboa-walk-production.up.railway.app'
ROOT = pathlib.Path(__file__).resolve().parent.parent
FITS = 200e6      # 203 MB was seen to go through, 223 MB not

def sha(data): return hashlib.sha256(data).hexdigest()

def hashes(site): return {f.relative_to(site).as_posix(): sha(f.read_bytes()) for f in sorted(site.rglob('*')) if f.is_file()}

def write(out, url, want, fetch, source, config):
    """The upload folder: the site shall hold `want` (path: sha256); `fetch` comes from url, the rest from `source` folders."""
    docker = (config / 'Dockerfile').read_text(); assert docker.count('COPY site /srv\n') == 1, 'the package Dockerfile changed: adapt upload.py'
    send = sorted(set(want) - set(fetch))
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(out / 'site.tar.xz', 'w:xz') as tar:
        for p in send: tar.add(source(p) / p, p)
    (out / 'manifest.json').write_text(json.dumps({'url': url, 'files': want, 'fetch': fetch}))
    shutil.copyfile(__file__, out / 'upload.py'); shutil.copyfile(config / 'Caddyfile', out / 'Caddyfile')
    (out / 'Dockerfile').write_text('FROM python:3-alpine AS site\nCOPY upload.py manifest.json site.tar.xz /build/\n'
        'RUN python /build/upload.py --assemble /build /srv\n' + docker.replace('COPY site /srv\n', 'COPY --from=site /srv /srv\n'))
    return send, sum(f.stat().st_size for f in out.iterdir())

def pack(package, live, out, url=URL, fits=FITS):
    import files      # not there inside the build, and not needed there
    package, live, out = map(pathlib.Path, (package, live, out)); site = package / 'site'
    want, have = hashes(site), hashes(live / 'site'); assert want and have, 'both folders need a site/ with files in it'
    raw = [p for p in want if p.endswith('.js') and "has('nobrands')" in (site / p).read_text()]      # copied by hand, not through build.py (r31b, 23 December 2026)
    assert not raw, f'real names would show, the switch nobrands is not always on in: {raw}'
    # what an earlier step put on the server is in its list; the server is asked below, and every sha256 again in the build
    record = out / 'manifest.json'; before = json.loads(record.read_text())['files'] if record.exists() else {}
    differs = {line.split(': ')[0] for line in files.answers(site, url)[0]}      # the server itself has to answer with the same size
    # Caddy answers .../index.html with a redirect, so those are always uploaded
    fetch = [p for p, h in want.items() if have.get(p, before.get(p)) == h and p not in differs and not p.endswith('index.html')]
    send, size = write(out, url, want, fetch, lambda p: site, package)
    total = lambda names: round(sum((site / p).stat().st_size for p in names) / 1e6)
    print(f'{len(send)} files uploaded ({total(send)} MB unpacked), {len(fetch)} fetched from {url} ({total(fetch)} MB). Upload: {size / 1e6:.1f} MB in {out}')
    if size <= fits: return send, fetch, size
    # too large: first only put new files on the server. Changed ones cannot go ahead, the live game would change
    add, room = [], fits * .9
    for p in send:
        if p in have or p.endswith('index.html'): continue
        room -= len(lzma.compress((site / p).read_bytes(), preset=1))
        if room < 0: break
        add.append(p)
    if not add: sys.exit('TOO LARGE even so: the changed files alone do not fit. Release fewer zones at once.')
    old = [p for p in have if not p.endswith('index.html')]
    step = {**have, **{p: want[p] for p in fetch + add}}
    send, size = write(out, url, step, sorted(set(old + fetch)), lambda p: live / 'site' if p in have else site, live)
    print(f'STEP 1: {size / 1e6:.1f} MB, adds {len(add)} new files, the game does not change. Deploy it, then run the same command again.')
    return send, sorted(set(old + fetch)), size

def assemble(build, site):
    build, site = pathlib.Path(build), pathlib.Path(site)
    m = json.loads((build / 'manifest.json').read_text())
    with tarfile.open(build / 'site.tar.xz') as tar: tar.extractall(site, filter='data')
    def get(p):
        for attempt in range(3):
            try:
                ask = urllib.request.Request(f"{m['url']}/{urllib.parse.quote(p)}", headers={'Accept-Encoding': 'identity'})
                with urllib.request.urlopen(ask, timeout=120) as r: data = r.read()
                if sha(data) == m['files'][p]: (site / p).parent.mkdir(parents=True, exist_ok=True); (site / p).write_bytes(data); return
                why = 'the live file is not the one in the package'
            except Exception as e: why = str(e)
            time.sleep(attempt)
        return f'{p}: {why}'
    with concurrent.futures.ThreadPoolExecutor(8) as pool: bad = [x for x in pool.map(get, m['fetch']) if x]
    if bad: sys.exit(f'{len(bad)} files could not be fetched:\n' + '\n'.join(bad[:20]))
    if hashes(site) != m['files']: sys.exit('the site put together is not the package')
    print(len(m['files']), 'files, every sha256 right')

if __name__ == '__main__':
    if sys.argv[1:2] == ['--assemble']: assemble(*sys.argv[2:4])
    elif len(sys.argv) == 3: pack(sys.argv[1], sys.argv[2], ROOT / '.public/cache/upload')
    else: sys.exit(__doc__)
