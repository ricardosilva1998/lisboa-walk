#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Step 5 of docs/workflow.md, the machine check of one zone:     python3 tools/zonecheck.py <zone> [--no-browser] [--with a,b | --alone]     (--test: the rules, seconds)
WALK=<site folder> before it: that test site instead of the project, as in tools/waysout.mjs (models, outline and everything in the browser; near.check.mjs, house rows, windows and names stay those of the project).
One line per check: ok, BAD (with what and where), look (a person has to see it), ?? (could not measure) or none (not run). Exit code 0 no BAD, 1 BAD, 2 something could not be measured.
First without a browser (under a minute): the zone's own near.check.mjs and house rows, the models, the public files, the outline against the simple city, names painted into pictures (a sheet).
Then ONE --pics run (tools/zonecheck.mjs): borders (tools/seams.js), every street in and out, reach from the middle, page errors, triangles and draws the place adds, black or empty pictures.
Not checked: speed (runs alone, its own lane), floating things, anything that only an eye finds (a blocked door, a one-sided chair, a blank wall).
Pictures, sheet.jpg and report.json: tools/cache/zonecheck/<zone>/, with WALK <zone>-site/."""
import re, json, os, pathlib, struct, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import seams
from seams import SITE
BUDGET = 1_000_000, 250      # added by the place in any view
BLOCK = 5.0      # m2 in one piece: simple city left inside the outline, or cut away outside it
DARK, BLACK, FLAT = .05, .35, 6      # share of pixels as good as black: look, BAD; spread of brightness below which a picture is empty
worst = [0]

def say(state, check, text):
    worst[0] = max(worst[0], {'ok': 0, 'look': 0, 'none': 0, '??': 2, 'BAD': 1}[state]) if worst[0] != 1 else 1
    print(f'{state:4} {check:10} {text}', flush=True)

def nodes(f):      # names of the nodes of a .glb; raises when the file is not whole
    b = f.read_bytes()
    if b[:4] != b'glTF' or struct.unpack_from('<I', b, 8)[0] != len(b): raise ValueError('not whole')
    return [x.get('name', '') for x in json.loads(b[20:20 + struct.unpack_from('<I', b, 12)[0]]).get('nodes', [])]

def files(zone, place):
    folder = SITE / 'parts' / zone
    named = re.findall(r"['\"`]([\w-]+/[\w/-]+)\.glb['\"`]", (folder / 'near.js').read_text()) if (folder / 'near.js').exists() else []      # what near.js loads: a missing floor.glb passed as whole (26 December 2026, tools/faults.py)
    listed = {SITE / 'parts' / f'{f}.glb' for f in [*place.get('files', []), *named]}
    bad, brands, stale = [f'{f.relative_to(SITE)} is missing' for f in sorted(listed) if not f.exists()], 0, []
    for f in sorted({*folder.glob('*.glb'), *(f for f in listed if f.exists())}):
        try: brands += sum(n.startswith('brand_') for n in nodes(f)) if not f.stem.endswith('_public') else 0
        except (ValueError, struct.error) as e: bad.append(f'{f.relative_to(SITE)} {e}'); continue
        plain = f.with_name(f.stem.removesuffix('_public') + '.glb')
        if f.stem.endswith('_public') and plain.exists() and plain.stat().st_mtime > f.stat().st_mtime + 60: stale.append(f'{f.name} {(plain.stat().st_mtime - f.stat().st_mtime) / 60:.0f} min older than {plain.name}')
    say('BAD' if bad or not (folder / 'near.js').exists() else 'ok', 'models', '; '.join(bad) or ('near.js is missing' if not (folder / 'near.js').exists() else 'whole'))
    say('look' if stale else 'ok', 'public', ('the release takes the _public file, and these are old: ' + '; '.join(stale)) if stale else f'no old public file ({brands} brand_ objects, build.py takes them out)')

def outline(zone):      # run under uv (numpy, shapely): what parts/martim_moniz/live.py does, for any zone's place in the city
    import gzip, numpy as np, shapely
    place = json.loads((SITE / 'parts' / zone / 'place.json').read_text()); own = shapely.Polygon(place.get('ground', place['outline'])).buffer(0)
    x0, y0, x1, y1 = own.bounds; index = json.loads((SITE / 'far/data/index.json').read_text()); size = index['tile']; tri = []
    for name, x, y in (t[:3] for t in index['tiles']):
        if not (x0 - 50 <= x + size and x <= x1 + 50 and y0 - 50 <= y + size and y <= y1 + 50): continue
        b = gzip.decompress((SITE / f'far/tiles/{name}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
        p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float); i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); q = p[i]
        tri.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y], -1))
    if not tri: return print(json.dumps(None))
    g = shapely.polygons(np.concatenate(tri)); g = g[shapely.area(g) > 1e-4]; mine = shapely.contains(own, shapely.centroid(g))
    near = own.buffer(20); close = g[~mine][shapely.intersects(near, g[~mine])]
    out = {}
    for key, piece in (('cut away outside the outline', shapely.union_all(g[mine]).difference(own)), ('drawn twice inside it', shapely.union_all(close).intersection(own))):
        parts = sorted(getattr(piece, 'geoms', [piece]), key=lambda k: -k.area)
        out[key] = [round(piece.area, 1), [(round(k.area, 1), round(k.representative_point().x), round(k.representative_point().y)) for k in parts[:4] if k.area > BLOCK]]
    print(json.dumps(out))

def quiet(args, **kw): return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, **kw)

def own(zone):      # checks that exist for this zone already: its own near.check.mjs, and the house rows stand on their street
    for check, script, args in (('zone', f'parts/{zone}/near.check.mjs', []), ('rows', 'parts/chiado/rows.check.mjs', [f'parts/{zone}/data/houses.json'])):
        if not all((ROOT / f).exists() for f in (script, *args)): say('none', check, f'no {" or ".join((script, *args))}'); continue
        try: r = quiet(['node', script, *args], timeout=300)
        except subprocess.TimeoutExpired: say('??', check, f'{script} ran over 300 s'); continue
        lines = (r.stdout + r.stderr).strip().splitlines(); why = next((l for l in lines if 'Error' in l), lines[-1] if lines else '')
        say('BAD' if r.returncode else 'ok', check, f'{script}: {why.strip()[:300]}')

def windows(zone):      # windows shut by a neighbour's side wall (session 3's check); under a fifth is often only a moulding or an oblique corner
    script, data = 'parts/windows/closed.mjs', f'parts/{zone}/data/houses.json'
    if not all((ROOT / f).exists() for f in (script, data)): return say('none', 'windows', f'no {script} or {data}')
    try: r = quiet(['node', script, zone], timeout=300)
    except subprocess.TimeoutExpired: return say('??', 'windows', f'{script} ran over 300 s')
    if r.returncode or ' fronts, closed points in ' not in r.stdout: return say('??', 'windows', (r.stderr.strip().splitlines() or ['no answer'])[-1][:300])
    shut = sorted(((int(n) / int(of), f) for f, n, of in re.findall(r'^  (\S+)  (\d+) of (\d+),', r.stdout, re.M)), reverse=True)
    much = [f'{f} ({share:.0%})' for share, f in shut if share >= .2]
    say('look' if much else 'ok', 'windows', f'{len(much)} fronts with a fifth or more shut, {len(shut) - len(much)} with less' + (f': {", ".join(much[:5])}; all: node {script} {zone}' if much else ''))

def cheap(zone, place, out):
    files(zone, place)
    own(zone)
    windows(zone)
    r = quiet(['uv', 'run', '-q', '--with', 'numpy', '--with', 'shapely>=2.1', 'python', __file__, '--outline', zone])
    got = json.loads(r.stdout) if not r.returncode else None
    if got is None: say('??', 'outline', (r.stderr.strip().splitlines() or ['no tile of the simple city here'])[-1])
    else:
        where = '; '.join(f'{k} {a} m2, at ' + ', '.join(f'({x}, {y}) {s} m2' for s, x, y in spots) for k, (a, spots) in got.items() if spots)
        say('BAD' if where else 'ok', 'outline', where or 'against the simple city: ' + ', '.join(f'{k} {a} m2' for k, (a, _) in got.items()))
    sheet = out / 'lettering.jpg'; sheet.unlink(missing_ok=True)
    r = quiet(['uv', 'run', '-q', '--with', 'pillow', 'python', 'tools/main/lettering.py', f'parts/{zone}', str(sheet)])
    if sheet.exists(): say('look', 'names', f'{(r.stdout.strip().splitlines() or [""])[-1]} that could carry lettering: {sheet.relative_to(ROOT)}')
    else: say('ok' if 'cannot write empty image' in r.stderr or 'tile cannot extend' in r.stderr else '??', 'names', 'no picture that could carry lettering' if 'empty' in r.stderr or 'cannot' in r.stderr else (r.stderr.strip().splitlines() or ['lettering.py said nothing'])[-1])

def pixels(paths):      # run under uv (pillow): share of black pixels and spread of brightness of every picture
    from PIL import Image, ImageStat
    out = {}
    for p in paths:
        im = Image.open(p).convert('RGB'); im.thumbnail((480, 480)); r, g, b = im.split()
        from PIL import ImageChops
        top = ImageChops.lighter(ImageChops.lighter(r, g), b).histogram()
        out[p] = [sum(top[:8]) / sum(top), ImageStat.Stat(im.convert('L')).stddev[0]]
    print(json.dumps(out))

def judge(dark, spread): return 'BAD' if dark > BLACK or spread < FLAT else 'look' if dark > DARK else 'ok'

def browser(zone, place, beside, out):
    report = out / 'report.json'; report.unlink(missing_ok=True)
    for old in out.glob('*-*.jpg'): old.unlink()      # pictures of the last run would pass for this one's
    print(f'     browser    {zone} with {", ".join(beside) or "nobody"}, one --pics run', flush=True)
    code = subprocess.call(['python3', 'tools/slot.py', '--pics', 'node', 'tools/zonecheck.mjs', '--place', zone, '--places', ','.join([zone, *beside]), '--out', str(out)], cwd=ROOT, env={'SLOT_LIMIT': '1800', **os.environ}, stdout=(out / 'browser.log').open('w'), stderr=subprocess.STDOUT)
    r = json.loads(report.read_text()) if report.exists() else {}
    if code or 'done' not in r: say('??', 'browser', f'the run ended early, exit code {code}: {(out / "browser.log").relative_to(ROOT)}')
    if s := r.get('seams'):
        bad = [f for f in s['found'] if f['bad']]
        short = not s['judged'] or 'not everything came' in (out / 'browser.log').read_text()      # nothing judged is no pass
        say('BAD' if bad else '??' if short else 'ok', 'borders', f'{s["judged"]} m of {s["border"]} m judged ({s["covered"]} m under things): {len(bad)} faults, {len(s["found"]) - len(bad) - sum("wall" in f for f in s["found"])} to look at, {sum("wall" in f for f in s["found"])} are a house front (look at the pictures: a gap or nofloor at a wall can be false)' + ('; not everything round the border came' if 'not everything came' in (out / 'browser.log').read_text() else ''))
        for f in bad[:8]: print('       ', seams.text(f))
    elif 'seams' in r.get('failed', {}): say('??', 'borders', r['failed']['seams'])
    if w := r.get('ways'):
        say('BAD' if w['blocked'] else 'ok' if w['of'] else '??', 'ways', f'{w["of"] - len(w["blocked"])} of {w["of"]} street crossings walkable both ways' + ('' if w['of'] else ' (no street of far/cache/ways.json crosses the outline)'))
        for b in w['blocked']: print(f'        {b["name"] or b["kind"]}: going {b["dir"]}, {b["why"]} at ({b["at"][0]:.1f}, {b["at"][1]:.1f})   pos {b["pos"]} look {b["look"]}  {b.get("picture", "")}')
        for b in w['house']: print(f'        (not counted: {b["name"] or b["kind"]} runs into a house at ({b["at"][0]:.0f}, {b["at"][1]:.0f}))')
        say('??' if not w['of'] else 'BAD' if w['cut'] else 'ok', 'reach', 'not judged, no street to start from' if not w['of'] else ('cut off from the rest of the zone: ' + '; '.join(f'{c["name"] or c["kind"]} at ({c["at"][0]:.0f}, {c["at"][1]:.0f})' for c in w['cut'])) if w['cut'] else f'every way in is reached on foot from the others ({w["area"]:.0f} m2)')
    elif 'ways' in r.get('failed', {}): say('??', 'ways', r['failed']['ways'])
    views = r.get('views', [])
    if views:
        tri, draws = max(views, key=lambda v: v['triangles']), max(views, key=lambda v: v['calls'])
        over = [v['name'] for v in views if v['triangles'] > BUDGET[0] or v['calls'] > BUDGET[1]]
        mirror = [max(v.get('mirrored', [0, 0])[i] for v in views) for i in (0, 1)]
        gone = [v['name'] for v in views if not v.get('there', True)]
        say('BAD' if over else '??' if gone or 'done' not in r else 'ok', 'budget', f'the place adds at most {tri["triangles"] / 1e6:.2f} M triangles (view {tri["name"]}) and {draws["calls"]} draws ({draws["name"]}), limit {BUDGET[0] / 1e6:.1f} M and {BUDGET[1]}; {len(over)} of {len(views)} views over' + (f' ({", ".join(over[:6])})' if over else '') + (f'; with the river mirror, not counted: {mirror[0] / 1e6:.2f} M, {mirror[1]} draws' if mirror[0] > 1.05 * tri['triangles'] else '') + (f'; the place had not come in {len(gone)} views' if gone else ''))
        got = quiet(['uv', 'run', '-q', '--with', 'pillow', 'python', __file__, '--pixels', *[str(out / v['picture']) for v in views]])
        if got.returncode: say('??', 'pictures', got.stderr.strip().splitlines()[-1])
        else:
            marked = [(judge(*m), pathlib.Path(p).name, m) for p, m in json.loads(got.stdout).items()]
            marked = [m for m in marked if m[0] != 'ok']
            say('BAD' if any(m[0] == 'BAD' for m in marked) else 'look' if marked else 'ok', 'pictures', '; '.join(f'{n}: {d:.0%} black, spread {s:.0f}' for _, n, (d, s) in marked) or f'none black or empty ({len(views)})')
        quiet(['uv', 'run', '-q', '--with', 'pillow', 'python', 'tools/main/sheet.py', str(out / 'sheet.jpg'), '4', *[str(out / v['picture']) for v in views]])
        say('look', 'sheet', f'{(out / "sheet.jpg").relative_to(ROOT)}')
    else: say('??', 'budget', r.get('failed', {}).get('views', 'no view was taken'))
    if r: say('BAD' if r.get('errors') else 'ok', 'errors', ' | '.join(dict.fromkeys(e.splitlines()[0][:200] for e in r.get('errors', [])[:5])) or 'no page errors')

def test():
    assert judge(.0, 40) == 'ok' and judge(.1, 40) == 'look' and judge(.5, 40) == 'BAD' and judge(0, 2) == 'BAD'
    return subprocess.call(['node', 'tools/zonecheck.mjs', '--test'], cwd=ROOT)

def main(a):
    if '--test' in a: return test()
    if a[:1] == ['--outline']: return outline(a[1])
    if a[:1] == ['--pixels']: return pixels(a[1:])
    zone = a[0] if a and not a[0].startswith('-') else ''
    if not seams.found(zone): print(__doc__) if SITE == ROOT else None; return 2
    if SITE != ROOT: print(f'     site       {SITE}', flush=True)
    place = json.loads((SITE / 'parts' / zone / 'place.json').read_text())
    beside = [] if '--alone' in a else a[a.index('--with') + 1].split(',') if '--with' in a else seams.neighbours(zone)
    out = ROOT / 'tools/cache/zonecheck' / seams.folder(zone); out.mkdir(parents=True, exist_ok=True)
    cheap(zone, place, out)
    if '--no-browser' not in a: browser(zone, place, beside, out)
    else: say('none', 'browser', 'left out: borders, ways, reach, budget, pictures, errors')
    say('none', 'floating', 'no check exists')
    say('none', 'speed', 'not part of this: tools/slot.py --web, its own lane')
    print(f'{zone}: ' + ('no fault' if worst[0] == 0 else 'FAULTS' if worst[0] == 1 else 'NOT ALL MEASURED'))
    return worst[0]

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
