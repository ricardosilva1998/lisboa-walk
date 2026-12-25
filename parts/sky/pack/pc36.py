# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The PC set of r36: two versions to lay over the online page (the new one and the one to compare with), only the files that differ, and the car session's drive.mjs with other walks.
python3 -I parts/sky/pack/pc36.py <package> <package to compare with> <new folder> <package online> [another one that may be online by then] [--stamp=202612251130]"""
import hashlib, pathlib, re, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
args = [a for a in sys.argv[1:] if a[0] != '-']; packs = [pathlib.Path(a) for a in (args[0], args[1], *args[3:])]; new, pair, *online = (p / '.public/site' for p in packs); out = pathlib.Path(args[2]); stamp = next((a[8:] for a in sys.argv if a.startswith('--stamp=')), None)
sha = lambda b: hashlib.sha256(b).hexdigest(); TEXT = {'.js', '.html', '.css', '.json'}
num = lambda p: set(re.findall(rb'\?v=(\d{12})', b''.join(f.read_bytes() for f in (p / 'app').glob('*.js')))); mine = num(new)
assert len(mine) == 1, mine; mine = mine.pop(); want = stamp.encode() if stamp else mine
def data(f, root):
    b = (root / f).read_bytes(); return re.sub(rb'\?v=\d{12}', b'?v=' + want, b) if f.suffix in TEXT else b
out.mkdir(parents=True); kinds = set()
for root, folder in ((new, 'swap-r36'), (pair, 'swap-old')):
    files = [f.relative_to(root) for f in sorted(root.rglob('*')) if f.is_file()]; total = n = 0
    for f in files:
        b = data(f, root)
        if all((o / f).is_file() and data(f, o) == b for o in online): continue
        (out / folder / f).parent.mkdir(parents=True, exist_ok=True); (out / folder / f).write_bytes(b); total += len(b); n += 1; kinds.add(f.suffix[1:])
    print(folder, n, 'files,', round(total / 1e6), 'MB')
s = (ROOT / 'tools/pc/drive.mjs').read_text()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
sub("json: 'application/json' }", "json: 'application/json', tile: 'application/octet-stream', webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png', bin: 'application/octet-stream', woff2: 'font/woff2', mp3: 'audio/mpeg' }")
sub("async function main() {", """// WAY=river|garrett|avenida: another way for "walk"; AT=x,y,look x,look y: another place for "stand"
const WALKS = { river: [[4, -63], [24, -88], [36, -106], [35, -150], [32.6, -300], [27.3, -420], [27.3, -455], [27.5, -580], [26.5, -637], [25, -675], [52, -695], [62, -740], [62, -782]],
  garrett: GARRETT,
  avenida: AVENIDA };

async function main() {
  const WALK = process.env.WAY ? WALKS[process.env.WAY] : WAY, AT = process.env.AT?.split(',').map(Number); if (!WALK || AT && (AT.length !== 4 || AT.some(isNaN))) { console.log('WAY is one of', Object.keys(WALKS), 'and AT four numbers'); process.exit(1); }""")
sub("const [x0, y0] = MODE === 'walk' ? WAY[0] : [PARKED[0] + 2.8, PARKED[1]], [lx, ly] = MODE === 'walk' ? WAY[2] : PARKED;", "const [x0, y0] = MODE === 'walk' ? WALK[0] : AT ?? [PARKED[0] + 2.8, PARKED[1]], [lx, ly] = MODE === 'walk' ? WALK[2] : AT?.slice(2) ?? PARKED;")
sub("await run(`walk.land({ x: ${x0}, y: ${y0}, look: [${lx}, ${ly}] }), 0`);", "if (AT || process.env.WAY === 'avenida') { await run(`walk.land({ x: ${x0}, y: ${y0}, look: [${lx}, ${ly}] }), 0`); await sleep(25000); }      // from afar: the first landing comes before the ground, one stands below it\n    await run(`walk.land({ x: ${x0}, y: ${y0}, look: [${lx}, ${ly}] }), 0`);")
sub("for (const [x, y] of WAY.slice(1))", "for (const [x, y] of WALK.slice(1))")
q = (ROOT / 'parts/sky/cache/w/quiet.mjs').read_text(); way = lambda pat: re.search(pat, q)[1]      # the same ways as on the Mac mini
sub('GARRETT,', '[[4, -63], ' + way(r"Garrett, Camões',\[(\[-12,-63\].*?\])\]\)") + '],'); sub('AVENIDA }', (ROOT / 'parts/sky/cache/w/route-avenida.json').read_text().strip() + ' }')
(out / 'drive.mjs').write_text(s); shutil.copy(ROOT / 'tools/pc/cold.js', out)
JOB = """# Job for the Windows test session: speed of r36

`swap-r36/` is the new version, `swap-old/` = """ + packs[1].name + """, the one before it. Both lie over the online page, nobody else sees them. Compare all sums in SUMS.txt first. Nothing else open on the PC, the test window in front, the same ARGS as in every walk so far. **Made for this version online: """ + ' or '.join({'r34w8p': '11.2', 'r34xa': '11.3 (r34xa)'}.get(p.name, p.name) for p in packs[2:]) + """. If another one is online by then, ask for a new set.**

Ten runs, 3 to 5 minutes each, in this order, PowerShell, in this folder. First `$env:EXTRA='cold.js'` (like a first visit; for all ten). "new" = `$env:SWAP='swap-r36'`, "old" = `$env:SWAP='swap-old'`.

| Runs | Before | Command |
|---|---|---|
| river: new, old | `$env:WAY='river'` | `node drive.mjs walk river-new`, then `river-old` |
| Garrett: new, old | `$env:WAY='garrett'` | `node drive.mjs walk garrett-new`, then `garrett-old` |
| Avenida: new, old | `$env:WAY='avenida'` | `node drive.mjs walk avenida-new`, then `avenida-old` |
| hill of Santo Antonio: new, old | `Remove-Item Env:WAY; $env:AT='553,-351.5,520,-357'` | `node drive.mjs stand hill-new`, then `hill-old` |
| drive, Rossio to the river: new, old | `Remove-Item Env:AT` | `node drive.mjs drive drive-new`, then `drive-old` |

Afterwards `Remove-Item Env:SWAP; Remove-Item Env:EXTRA`.

**Send back** for each run the line it prints and its `3-end.jpg`. `stuck` must be null and `errors` empty. `not_asked_for` is long here, that is right: each run sees only part of the city.

**Good enough (proposal, main decides):** hill at least 55 pictures a second (`run.pictures_a_second`). Walks and drive: no pause of ours over 200 ms (`longest_without_116_to_122s`), and not clearly more over 100 ms than the old one.
"""
(out / 'JOB.md').write_text(JOB); (out / 'SUMS.txt').write_text(''.join(f'{sha(f.read_bytes())}  {f.relative_to(out).as_posix()}\n' for f in sorted(out.rglob('*')) if f.is_file()))
kinds -= set(re.findall(r"(\w+): '\w+/[\w-]+'", s)); assert not kinds, f'drive.mjs does not know {kinds}'
print('version number', want.decode(), '(package had', mine.decode() + ')')
