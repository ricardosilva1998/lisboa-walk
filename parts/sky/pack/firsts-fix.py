#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The changes of r34xc, r34xd and r34xe (no long stops on Windows, 25 December) in another version, without a rebuild:
python3 -I parts/sky/pack/firsts-fix.py <site folder, or the project> [--write]      without --write it only says whether every text is found. Runs once per folder: a second time it finds nothing and changes nothing."""
import re
import sys
from pathlib import Path
SAME = Path(__file__).resolve().parent.parent / 'cache/w/r34xe/.public/site'      # the longer lines are read from there, so there is one copy of them


def line(file, begins):
    found = [l for l in (SAME / file).read_text().split('\n') if begins in l]; assert len(found) == 1, (file, begins, len(found)); return found[0]


TURN = 'uniform vec2 groundTurn; uniform float groundUse, groundFine;'
EDITS = {
    'app/rossio.js': [('\nexport const get = ', '\n' + line('app/rossio.js', '// Pictures painted in code') + '\n' + line('app/rossio.js', 'OffscreenCanvas.prototype.getContext = ') + '\nexport const get = ')],
    'menu/menu.css': [('padding: 8px 24px 0 } .meter {', re.search(r'padding: 8px 24px 0 \}.*?\.meter \{', line('menu/menu.css', '.foot::after'))[0])],
    'parts/ground/lay-next.js': [
        ('uniform sampler2D groundFeet, groundGrain; uniform vec4 groundBox;', 'uniform sampler2D groundFeet, groundGrain; uniform vec4 groundBox; ' + TURN),
        ('  for (const m of mine) { m.userData.laid = true; const make', line('parts/ground/lay-next.js', 'const values = { groundUse') + '\n  for (const m of mine) { m.userData.laid = true; const make'),
        ('`ground ${use} ${shade} ${m.name} ${way} ${sharp} ${key}`', '`ground ${shade} ${/kerb/i.test(m.name)} ${/asphalt/i.test(m.name)} ${key}`'),
        ('s.uniforms.groundBox = {', 'Object.assign(s.uniforms, values); s.uniforms.groundBox = {'),
        ('\\n#define groundUse ${use.toFixed(2)}', ''),
        ("\\n#define groundFine ${sharp ? '1.' : '0.'}\\n#define groundTurn vec2(${way.map(v => v.toFixed(5))})", '')],
    'app/places.js': [('all.some(p => !p.up && !p.tries && p.d < OPEN); }', 'all.some(p => !p.up && !p.tries && p.d < OPEN || p.up?.coming); }')],
    'city/main.js': [('\nconst renderer = new THREE.WebGLRenderer(', None),
        ("const dirt = h.dirt.texture(), m = solid(","const dirt = h.pic, m = solid("),
        ("let site = null;      // the house being built: { f, steps }","let site = null;      // the house being built: { f, steps }\nconst painting = new Map();      // built, but its wall is still being painted (build.js): id -> { f, h, pic }"),
        ("  const t = performance.now(); for (;;) {\n    if (!site) { const f = plan.filter(p => !loaded.has(p.id) && !taken.has(p.id)",
         "  for (const [id, { f, h, pic }] of painting) if (pic) { painting.delete(id); h.pic = pic; load(f, h); changed = true; if (budget < 100) break; }      // one a frame\n  const t = performance.now(), on = () => changed ? 'built' : 'more'; for (;;) {\n    if (!site) { const f = plan.filter(p => !loaded.has(p.id) && !painting.has(p.id) && !taken.has(p.id)"),
        ("if (!f) return changed; site = { f, steps: front(f, P) }; }","if (!f) return painting.size ? on() : changed; site = { f, steps: front(f, P) }; }"),
        ("if (s.done) { load(site.f, s.value); site = null; changed = true; break; } if (performance.now() - t > budget) return 'more'; }",
         "if (s.done) { const q = { f: site.f, h: s.value }; painting.set(q.f.id, q); q.h.dirt.texture().then(pic => { q.pic = pic; }); site = null; break; } if (performance.now() - t > budget) return on(); }"),
        ("    if (budget < 100) return 'built';      // at most one new house per frame","    if (budget < 100) return on();      // at most one new house per frame"),
        ("  if (all) { while (stream(1e9) === 'more'); dirty = true; }","  if (all) { stream(1e9); more ||= painting.size > 0; dirty = true; }"),
        ("if (site?.f === f) site = null; loaded.get(f.id)?.free();","if (site?.f === f) site = null; painting.delete(f.id); loaded.get(f.id)?.free();"),
        ("for (const f of plan) if (gone(f)) { loaded.get(f.id)?.free();","for (const f of plan) if (gone(f)) { painting.delete(f.id); loaded.get(f.id)?.free();")],
    'parts/chiado/rows.js': [
        ("painted = '', work = null;","painted = '', work = null; const coming = new Set();      // coming: built, the wall is still being painted\n "),
        ("  async function make(f, c, my, clock) {\n","  async function make(f, c, my, clock, later) {      // later: the pictures of the walls, painted by a worker (city/build.js); with its picture the house comes in\n"),
        ("    const cv = new OffscreenCanvas(Math.max(1, h.dirt.c.width * dirt), Math.max(1, h.dirt.c.height * dirt)); cv.getContext('2d').drawImage(h.dirt.c, 0, 0, cv.width, cv.height); const pic = new THREE.CanvasTexture(cv); pic.colorSpace = THREE.NoColorSpace; pic.anisotropy = 8; const look",
         "    coming.add(f); later.push(h.dirt.texture(dirt).then(pic => { if (my !== job) return pic.dispose(); coming.delete(f); stale = true; const look"),
        ("h.boards.push(o); } h.dirt = null; houses.push(h);\n","h.boards.push(o); } h.dirt = null; houses.push(h); }));\n"),
        ("const up = new Set(houses.map(h => h.f)), l = [];","const up = new Set([...houses.map(h => h.f), ...coming]), l = [];"),
        ("let at = null, l = []; try {","let at = null, l = []; const later = []; try {"),
        ("const f = l.shift(); if (!f) break; await make(f, c, my, clock); stale = true; }","const f = l.shift(); if (f) await make(f, c, my, clock, later); else if (later.length) { await Promise.all(later.splice(0)); at = null; } else break; }"),
        ("{ const clock = { t: performance.now() }; for (const f of list) { await make(f, c, my, clock); if (my !== job) return; } }","{ const clock = { t: performance.now() }, later = []; for (const f of list) { await make(f, c, my, clock, later); if (my !== job) return; } await Promise.all(later); }"),
        ("    light() { job++; for","    light() { job++; coming.clear(); for")],
    'parts/vehicles/near.js': [
        ('        if (d < LOAD) get(o.n);\n', '        if (d < LOAD || land && Math.hypot(x - land.x, y - land.y) < LOAD) get(o.n);\n'),
        ('      for (const n in pool) { pool[n].used = 0;', line('parts/vehicles/near.js', 'const land = ') + '\n      for (const n in pool) { pool[n].used = 0;'),
        ('    get moving() { tick();', line('parts/vehicles/near.js', 'get coming()') + '\n    get moving() { tick();')],
    'parts/vehicles/sign.js': [("b = big.getContext('2d')", "b = big.getContext('2d', { willReadFrequently: true })")],
    'parts/castle/far.js': [("canvas.getContext('2d')", "canvas.getContext('2d', { willReadFrequently: true })")],
    'parts/river/water.js': [("  const g = c.getContext('2d');", "  const g = c.getContext('2d', { willReadFrequently: true });")],
}
root, bad, out = Path(sys.argv[1]), 0, {}
OLD = (SAME.parents[2] / 'r34xa/.public/site/city/build.js').read_text(); now = (root / 'city/build.js').read_text()      # the same in every version so far: taken whole
if now == OLD: out['city/build.js'] = (SAME / 'city/build.js').read_text()
else: bad += 1; print('BAD  city/build.js is not the one of r34xa')
for file, edits in EDITS.items():
    text = (root / file).read_text()
    for old, new in edits:
        n = text.count(old)
        if n != 1: bad += 1; print('BAD ', file, n, 'times:', repr(old[:90])); continue
        if new is None:      # the line after it, whatever that line says in this version
            at = text.index('\n', text.index(old) + 1); text = text[:at + 1] + line(file, 'WEBGL_provoking_vertex') + text[at:]
        else: text = text.replace(old, new)
    out[file] = text
print(root, 'fits' if not bad else 'does NOT fit')
if not bad and '--write' in sys.argv: [(root / f).write_text(t) for f, t in out.items()]; print('written', len(out), 'files')
if not bad and '--same' in sys.argv: print('same as r34xe:', all(t == (SAME / f).read_text() for f, t in out.items()), [f for f, t in out.items() if t != (SAME / f).read_text()])
sys.exit(bool(bad))
