#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Do the three hand-in checks notice a fault? Puts one fault at a time into a copy of a package and runs the checks that promise to see it:     python3 tools/faults.py [fault ...]     (WALK=<package site>: another package than the newest)
The undamaged copy goes first. CAUGHT: every check named for the fault ended with an error and said a line it does not say about the clean copy. MISSED: at least one did not. LOOK: said, but as something to look at, so the hand-in passes. ?: not measured.
Results so far: docs/way/faults.md. Everything lies in parts/sky/cache/faults/ (a copy on this disk costs no room) and is deleted at the end; the logs of the last run stay in tools/cache/faults/. About 40 minutes, two browser tests at a time."""
import array, concurrent.futures, json, os, pathlib, re, shutil, struct, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parent.parent
HERE, LOGS = ROOT / 'parts/sky/cache/faults', ROOT / 'tools/cache/faults'
V, D = 'cross_vitoria', 'duque'

def glb(file, change):      # change(vertices, triangles) of every floor in a .glb, a vertex being [x, height, -y, whatever else it carries]
    b = file.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); data = bytearray(b[28 + n:])
    def read(a):
        a = j['accessors'][a]; v = j['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; t = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}[a['componentType']]; size = k * array.array(t).itemsize; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); step = v.get('byteStride', size)
        return t, k, array.array(t, b''.join(data[o + i * step:o + i * step + size] for i in range(a['count'])))
    def write(a, t, values):
        data.extend(bytes(-len(data) % 4)); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(data), 'byteLength': len(values) * array.array(t).itemsize}); data.extend(array.array(t, values if t == 'f' else map(round, values)).tobytes()); j['accessors'][a] |= {'bufferView': len(j['bufferViews']) - 1, 'byteOffset': 0}
    for p in (p for m in j['meshes'] for p in m['primitives'] if '_floor_' in j['materials'][p['material']]['name']):
        names = sorted(p['attributes'], key=lambda s: s != 'POSITION'); parts = [read(p['attributes'][s]) for s in names]; rows = [sum((list(v[i * k:i * k + k]) for _, k, v in parts), []) for i in range(len(parts[0][2]) // 3)]; ix = read(p['indices'])[2]
        tri = change(rows, [ix[i:i + 3].tolist() for i in range(0, len(ix), 3)]); at = 0
        for s, (t, k, _) in zip(names, parts): j['accessors'][p['attributes'][s]]['count'] = len(rows); write(p['attributes'][s], t, [x for r in rows for x in r[at:at + k]]); at += k
        j['accessors'][p['attributes']['POSITION']] |= {'min': [min(r[c] for r in rows) for c in range(3)], 'max': [max(r[c] for r in rows) for c in range(3)]}; j['accessors'][p['indices']] |= {'count': 3 * len(tri), 'componentType': 5125}; write(p['indices'], 'I', [i for t in tri for i in t])
    data.extend(bytes(-len(data) % 4)); j['buffers'][0]['byteLength'] = len(data); h = json.dumps(j).encode(); h += b' ' * (-len(h) % 4)
    file.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(data), len(h), 0x4E4F534A) + h + struct.pack('<II', len(data), 0x004E4942) + data)

def hole(x0, x1, y0, y1):
    def change(rows, tri):
        out = []
        while tri:
            t = tri.pop(); p = [(rows[i][0], -rows[i][2]) for i in t]; xs, ys = zip(*p)
            if max(xs) <= x0 or min(xs) >= x1 or max(ys) <= y0 or min(ys) >= y1: out.append(t); continue
            l, k = max((((p[k][0] - p[k - 2][0]) ** 2 + (p[k][1] - p[k - 2][1]) ** 2) ** .5, k) for k in range(3))      # the longest side, k to the one after it
            if l < .1:
                if not (x0 < sum(xs) / 3 < x1 and y0 < sum(ys) / 3 < y1): out.append(t)
                continue
            a, b, c = t[k], t[k - 2], t[k - 1]; rows.append([(u + v) / 2 for u, v in zip(rows[a], rows[b])]); m = len(rows) - 1; tri += [[a, m, c], [m, b, c]]
        return out
    return change
def move(where, by):
    def change(rows, tri):
        for r in rows:
            if where(r[0], -r[2]): r[:3] = [r[0] + by[0], r[1] + by[2], r[2] - by[1]]
        return tri
    return change
def floor(change, place=V): return lambda s: [glb(s / f'parts/{place}/{f}.glb', change) for f in ('floor', 'part')]
def text(file, old, new):
    def do(s): t = (s / file).read_text(); assert old in t, f'{file} has changed: {old}'; (s / file).write_text(t.replace(old, new, 1))
    return do
def data(file, change):
    def do(s): d = json.loads((s / file).read_text()); change(d); (s / file).write_text(json.dumps(d))
    return do
def taller(h): h[0]['top'] += 2
def north(p): p['outline'] = [[x, y + 1] for x, y in p['outline']]
def wall(w): w += [[8, -333, 8, -345, -4.4, 0], [8, -345, 8, -333, -4.4, 0]]

STEP, HOLE, SHUT = r'BAD +step', r'BAD +(gap|nofloor)', r'^BAD '
# fault: place, what is done to it, { check: the line it has to say }. quick: tools/zonecheck.py --no-browser
FAULTS = {
    'lower': (V, 'floor 15 cm lower along the border to Rua Augusta', floor(move(lambda x, y: x > 6, (0, 0, -.15))), {'seams': STEP, 'zonecheck': STEP}),
    'hole': (V, 'hole of 1 x 1 m in the floor at the way in from Rua do Crucifixo', floor(hole(-73.1, -71.98, -338.8, -337.8)), {'seams': HOLE, 'zonecheck': HOLE, 'waysout': SHUT}),
    'pit': (V, 'the same hole, 2 x 2 m', floor(hole(-73.1, -70.98, -339.3, -337.3)), {'seams': HOLE}),
    'wall': (V, 'wall across the way out to Rua Augusta', data(f'parts/{V}/data/walls.json', wall), {'waysout': SHUT, 'zonecheck': r'BAD +ways'}),
    'stair': (D, 'stairs that carry nobody (no collision)', text(f'parts/{D}/near.js', 'ground: low.over(floor)', 'ground: floor'), {'waysout': SHUT}),
    'tall': (D, 'house 2 m too tall', data(f'parts/{D}/data/houses.json', taller), {'quick': SHUT}),
    'outline': (V, 'outline moved 1 m to the north', data(f'parts/{V}/place.json', north), {'quick': r'BAD +outline', 'seams': SHUT}),
    'picture': (V, 'picture of the shop rooms missing', lambda s: (s / 'parts/windows/data/rooms.webp').unlink(), {'zonecheck': r'BAD +(errors|models)'}),
    'model': (V, 'floor.glb missing', lambda s: (s / f'parts/{V}/floor.glb').unlink(), {'quick': r'BAD +models', 'waysout': SHUT}),
    'script': (V, 'script error in near.js', lambda s: (s / f'parts/{V}/near.js').open('a').write('\nundefined.fault;\n'), {'seams': 'did not come|NOT MEASURED', 'zonecheck': r'BAD +errors', 'waysout': SHUT}),
    'plane': (V, 'floor runs 1 m on in the plane of Rua Augusta', floor(move(lambda x, y: x > 9.1, (1, 0, 0))), {'seams': r' twice'}),
}
RUN = "import sys; sys.path.insert(0, 'tools'); import seams, zonecheck; seams.folder = lambda n: sys.argv[2]; sys.exit((seams if sys.argv[1] == 'seams' else zonecheck).main(sys.argv[3:]))"      # with a folder of its own: the pictures of a real check are not overwritten

def run(name, place, check):      # -> exit code, lines, seconds
    env, out, t = {**os.environ, 'WALK': str(HERE / name)}, HERE / 'out' / f'{name}-{place}-{check}', time.time(); out.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(['node', 'tools/waysout.mjs', place] if check == 'waysout' else [sys.executable, '-c', RUN, check, str(out), place, *['--no-browser'] * (check == 'quick')], cwd=ROOT, env=env, capture_output=True, text=True)
    (LOGS / f'{name}-{place}-{check}.log').write_text(r.stdout + r.stderr); return r.returncode, (r.stdout + r.stderr).splitlines(), round(time.time() - t)

def main(names):
    if bad := set(names) - set(FAULTS): sys.exit(f'no such fault: {", ".join(bad)}. There are: {", ".join(FAULTS)}')
    names = names or list(FAULTS); package = pathlib.Path(os.environ.get('WALK') or max((ROOT / 'parts/sky/cache/w').glob('r[0-9]*/.public/site'), key=lambda f: f.stat().st_mtime)).resolve()
    print('package', package, flush=True); shutil.rmtree(LOGS, ignore_errors=True); LOGS.mkdir(parents=True); HERE.mkdir(parents=True)      # HERE exists: another trial runs, or one was killed
    try:
        for n in ('clean', *names): subprocess.run(['cp', '-Rcp', str(package), str(HERE / n)], check=True); subprocess.run(['chmod', '-R', 'u+w', str(HERE / n)], check=True)      # -c: a clone, so nothing here can write into the package; some of its folders are read-only and could not be deleted
        for n in names: FAULTS[n][2](HERE / n)
        jobs = list(dict.fromkeys([('clean', FAULTS[n][0], c) for n in names for c in FAULTS[n][3]] + [(n, FAULTS[n][0], c) for n in names for c in FAULTS[n][3]]))
        with concurrent.futures.ThreadPoolExecutor(2) as pool: got = dict(zip(jobs, pool.map(lambda j: run(*j), jobs)))
    finally: shutil.rmtree(HERE)
    for (n, place, c), (code, _, s) in got.items():
        if n == 'clean': print(f'{"CLEAN " if not code else "NOT CLEAN, exit " + str(code):7} {c} {place}, {s} s')
    missed = 0
    for n in names:
        place, what, _, checks = FAULTS[n]; said = []
        for c, pattern in checks.items():
            code, lines, s = got[n, place, c]; clean, before, _ = got['clean', place, c]; new = [l for l in lines if re.search(pattern, l) and l not in before]
            said.append((c, 'caught' if new and code else 'look' if new else '?' if code == 2 or clean else 'missed', s, new[0].strip()[:150] if new else ''))
        kinds = {s[1] for s in said}; word = 'CAUGHT' if kinds == {'caught'} else 'LOOK' if kinds <= {'caught', 'look'} else 'MISSED'; missed += word == 'MISSED'
        print(f'{word:6} {n:8} {what}: ' + '; '.join(f'{c} {r} ({s} s){" " + l if l else ""}' for c, r, s, l in said), flush=True)
    return int(missed > 0)

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
