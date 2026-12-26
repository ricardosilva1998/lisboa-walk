#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The one check for borders: does a place's ground meet its neighbours?     python3 tools/seams.py <place> [--with a,b | --alone] [--near x,y,metres] [--lower .12] [--shots 6]     (WALK=<site folder> before it: that test site instead of the project, as in tools/waysout.mjs; python3 tools/seams.py --test: the rules, no browser)
Opens the walk with the place and every neighbour that is built, looks straight down along the whole border (1 cm a point, as drawn) and compares it with the floor one walks on. Lists with position and camera:
  BAD   nofloor  nothing to walk on beyond the border, or a hole of up to 3 m on our side of it      gap  hole of 3 cm or more      step  10 cm or more that is no kerb
  look  over  the neighbour's floor lies on ours      twice  both drawn at one height: flicker      feet  drawn and walked floor over 5 cm apart      edge  step of 5 to 10 cm      colour  jump in brightness (over 1.3) or hue
--with: only these neighbours, as in a release that brings only them; --alone: against Rossio, the street page and the simple city only. --near: only the border within so many metres of a point. --lower: measures a second time with the place sunk by so much, to see the check find it (seams-sunk.json). Not seen: slits under 3 cm, stone size, and what lies under tables, hedges and cars.
Pictures and seams.json: parts/ground/cache/seams/<place>/, with WALK <place>-site/. Exit code 1 = BAD, 2 = could not measure. Goes through the --pics queue by itself."""
import json, os, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = pathlib.Path(os.environ.get('WALK') or ROOT).resolve()      # the city that is tested
if SITE != ROOT: os.environ['WALK'] = str(SITE)      # the page is started from ROOT
def found(name):
    ok = bool(name) and (SITE / 'parts' / name / 'place.json').is_file() and (SITE == ROOT or (SITE / 'parts' / name / 'near.js').is_file())      # a release holds a place seen only from afar without near.js
    if not ok and SITE != ROOT: print(f'{SITE}: no place "{name}" in it (parts/{name}/place.json and near.js)')
    return ok
def folder(name): return name if SITE == ROOT else name + '-site'      # results of a test site do not replace those of the project
def box(o): return min(p[0] for p in o), min(p[1] for p in o), max(p[0] for p in o), max(p[1] for p in o)
def neighbours(name):      # built places whose outline comes within 40 m; the exact line is the page's business
    own = json.loads((SITE / 'parts' / name / 'place.json').read_text()); a = box(own['outline']); out = []; brings = {f.split('/')[0] for f in own.get('files', [])} | {'vehicles'}      # brings: Praça do Comércio has the arch in itself
    for f in sorted((SITE / 'parts').glob('*/place.json')):
        b = box(json.loads(f.read_text())['outline'])
        if f.parent.name not in {name, *brings} and (f.parent / 'near.js').exists() and b[0] < a[2] + 40 and b[2] > a[0] - 40 and b[1] < a[3] + 40 and b[3] > a[1] - 40: out.append(f.parent.name)
    return out
def text(f):
    cm = f"{f['value'] * 100:+.0f} cm" if f['kind'] in ('step', 'edge', 'feet', 'over') else f"{f['value'] * 100:.0f} cm wide" if f['kind'] in ('gap', 'twice') else f"{f['value']:.2f} x as bright, hue {f['hue']:.2f}" if f['kind'] == 'colour' else ''
    at = lambda p: f'({p[0]:.1f}, {p[1]:.1f})'; c = f['camera']; return f"{'BAD ' if f['bad'] else 'look'} {f['kind']:8}{cm:28} to {f['next']:20} {f['metres']:5.1f} m, {at(f['from'])} to {at(f['to'])}, worst at {at((f['x'], f['y']))}   pos {c['pos']} look {c['look']}  {f.get('picture', '')}"
def main(a):
    if '--test' in a: return subprocess.call(['node', 'tools/seams.mjs', '--test'], cwd=ROOT)
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d; name = a[0] if a else ''
    if not found(name): print(__doc__) if SITE == ROOT else None; return 2
    beside = [] if '--alone' in a else opt('--with').split(',') if '--with' in a else neighbours(name); out = ROOT / 'parts/ground/cache/seams' / folder(name); (out / 'seams.json').unlink(missing_ok=True)
    print(f"{name} with {', '.join(beside) or 'nobody'}" + (f', {SITE}' if SITE != ROOT else ''), flush=True)
    code = subprocess.call(['python3', 'tools/slot.py', '--pics', 'node', 'tools/seams.mjs', '--place', name, '--places', ','.join([name, *beside]), '--out', str(out), '--shots', opt('--shots', '6'), *(['--near=' + opt('--near')] if '--near' in a else []), '--lower', opt('--lower', '0')], cwd=ROOT, env={'SLOT_LIMIT': '600', **os.environ})
    if code or not (out / 'seams.json').exists(): print('NOT MEASURED, exit code', code); return 2
    r = json.loads((out / 'seams.json').read_text()); bad = [f for f in r['found'] if f['bad']]
    print(f"{r['place']}: {r['border']} m of border, {r['judged']} m open and judged, {r['covered']} m hidden under things")
    for k, n in sorted(r['neighbours'].items(), key=lambda i: -i[1]['metres']): print(f"  to {k:20} {n['metres']:6.1f} m, largest step {n['step'] * 100:+.1f} cm at {n['at']}")
    for f in r['found']: print(text(f))
    for e in r['errors']: print('page error:', e)
    print(f'BAD: {len(bad)}, to look at: {len(r["found"]) - len(bad)}' if r['found'] else 'SEAMS OK'); return int(bool(bad))
if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
