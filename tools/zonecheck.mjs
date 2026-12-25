// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The one browser run of tools/zonecheck.py: borders (tools/seams.js), ways and reach (tools/zonecheck.js), views with what the place adds, page errors. (CHROME: see walkpage.mjs, so slot.py sends it to the MacBook.)
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert';
import { parseArgs } from 'node:util';
import { execFileSync } from 'node:child_process';
import { inHouse } from './zonecheck-rules.js';
import { walkPage } from './walkpage.mjs';
const { values: o } = parseArgs({ options: { test: { type: 'boolean' }, houses: { type: 'string' }, place: { type: 'string' }, places: { type: 'string' }, out: { type: 'string' }, views: { type: 'string', default: '24' } } });
if (o.test) { (await import('./zonecheck-rules.js')).test(assert); console.log('ZONECHECK RULES OK'); process.exit(0); }
const root = new URL('..', import.meta.url).pathname;
const housed = found => { const at = found.filter(f => f.bad && (f.kind === 'gap' || f.kind === 'nofloor')).flatMap(f => [f.from, f.to]); return at.length ? inHouse(found, JSON.parse(execFileSync('uv', ['run', '-q', '--with', 'numpy', '--with', 'shapely', 'python', 'tools/houses.py'], { cwd: root, input: JSON.stringify(at), maxBuffer: 1e8 })), JSON.parse(readFileSync(join(root, 'far/cache/ways.json')))) : []; };
if (o.houses) { const f = JSON.parse(readFileSync(o.houses)).seams.found, out = housed(f); console.log(`${out.length} of ${f.filter(q => q.bad).length} faults run inside mapped houses`); for (const i of out) console.log(' ', f[i].kind, f[i].next, f[i].from.map(Math.round).join(), 'to', f[i].to.map(Math.round).join()); process.exit(0); }      // --houses report.json: an old report, without a browser
const report = { failed: {} }, save = () => writeFileSync(join(o.out, 'report.json'), JSON.stringify(report, null, 1));
const w = await walkPage(o.places, { site: process.env.WALK, say: t => console.log(t) }), name = JSON.stringify(o.place);
const ask = (file, call) => w.run(`import('/tools/${file}').then(m => m.${call})`);
const step = async (key, work) => { const t = Date.now(); try { await work(); } catch (e) { report.failed[key] = String(e.message ?? e).split('\n')[0].slice(0, 300); console.log(key, 'failed:', e.message ?? e); } console.log(key, ((Date.now() - t) / 1000).toFixed(0), 's'); report.errors = w.errors; save(); };
try {
  await step('seams', async () => {
    const r = await ask('seams.js', `measure(${name}, t => console.log(t))`);
    report.seams = r; save();      // kept even if the look for walls fails
    for (const i of await ask('zonecheck.js', `walls(${name}, ${JSON.stringify(r.found)})`)) Object.assign(r.found[i], { bad: false, wall: true });
    try { for (const i of housed(r.found)) Object.assign(r.found[i], { bad: false, wall: true, house: true }); } catch (e) { console.log('mapped houses not read, nothing excused:', String(e.message).split('\n')[0]); }
    for (const [i, f] of r.found.filter(f => f.bad).slice(0, 6).entries()) { f.picture = `border-${i + 1}-${f.kind}.jpg`; await w.shot(join(o.out, f.picture), f.camera.pos, f.camera.look); }
    report.seams = r;
  });
  await step('ways', async () => {
    const r = await ask('zonecheck.js', `ways(${name}, t => console.log(t))`);
    for (const [i, b] of r.blocked.slice(0, 8).entries()) { b.picture = `blocked-${i + 1}.jpg`; await w.shot(join(o.out, b.picture), b.pos, b.look, 20); }
    report.ways = r;
  });
  await step('views', async () => {
    const own = [`parts/${o.place}/cams.json`, `parts/${o.place}/data/cams.json`].filter(existsSync).slice(0, 1).flatMap(f => Object.entries(JSON.parse(readFileSync(f))).map(([name, c]) => Array.isArray(c) ? { name, pos: c[0], look: c[1], mm: c[2] } : { name, ...c })).filter(c => Array.isArray(c.pos) && Array.isArray(c.look));
    const most = +o.views, ins = await ask('zonecheck.js', `entrances(${name}, ${JSON.stringify(report.ways?.entries ?? [])}, ${Math.max(8, most - own.length)})`);
    report.views = [];
    for (const c of [...own.slice(0, most - ins.length), ...ins]) {
      await w.go(c.pos, c.look, c.mm ?? 24);
      await ask('zonecheck.js', `loaded(${name})`);
      const picture = `view-${c.name}.jpg`; await w.shot(join(o.out, picture));
      const n = await ask('zonecheck.js', `adds(${name})`);
      report.views.push({ name: c.name, picture, ...n });
      console.log(c.name, (n.triangles / 1e6).toFixed(2), 'M', n.calls, 'draws; with mirror', (n.mirrored[0] / 1e6).toFixed(2), n.mirrored[1], '; whole frame', (n.frame[0] / 1e6).toFixed(2), n.frame[1], n.there ? '' : 'PLACE NOT THERE'); save();
    }
  });
  report.done = true; save();
} finally { await w.close(); }
process.exit(0);
