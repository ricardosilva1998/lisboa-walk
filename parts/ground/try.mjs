// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Before and after lay-next.js (the version to be proven; it replaces lay.js once its picture is good) in the real walk, without touching the place's files (CHROME: tools/walkpage.mjs).   python3 tools/slot.py --pics node parts/ground/try.mjs <place> [name,name] [--use 1] [--out folder]
// Views: parts/ground/views.json, { "<place>": { "with": "neighbours", "views": { "name": { "pos", "look", "mm" } }, "bench": "name", "seams": { "place", "with", "near" }, "then": "next place" } }, true heights. bench: the view whose frame time is measured. seams: a stretch of border to check in the same job.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { parseArgs } from 'node:util';
import { spawnSync } from 'node:child_process';
import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals: [place, only] } = parseArgs({ allowPositionals: true, options: { use: { type: 'string', default: '1' }, out: { type: 'string', default: 'parts/ground/cache/try' } } });
const all = JSON.parse(readFileSync(new URL('views.json', import.meta.url), 'utf8')), began = Date.now(), said = t => console.log(`${((Date.now() - began) / 1000).toFixed(0)} s: ${t}`); mkdirSync(o.out, { recursive: true });
async function proof(place) { const { with: beside, views, bench, seams, then } = all[place], names = only ? only.split(',') : Object.keys(views), w = await walkPage([place, beside].filter(Boolean).join(), { width: 1920, height: 1080 }); said(`${place} open`);
try {
  for (const n of names) await w.shot(`${o.out}/${place}-${n}-before.jpg`, views[n].pos, views[n].look, views[n].mm);
  said(await w.run(`(async () => { const { lay } = await import('/parts/ground/lay-next.js'), p = city.square.town.spots.all.find(p => p.folder === '${place}'), was = new Map(); for (const g of p.mine) g.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) was.set(m, [m.onBeforeCompile, m.customProgramCacheKey]); });
    const t0 = performance.now(), names = [...p.mine].flatMap(g => lay(g, { outline: p.outline, walls: p.up.walls, posts: p.up.posts, use: ${+o.use} })), ms = performance.now() - t0, set = [...was].filter(([m]) => m.userData.laid).map(([m, old]) => [m, old, [m.onBeforeCompile, m.customProgramCacheKey]]);
    window.laid = on => { for (const [m, a, b] of set) { [m.onBeforeCompile, m.customProgramCacheKey] = on ? b : a; m.needsUpdate = true; } }; return names.join(' ') + ', made in ' + Math.round(ms) + ' ms'; })()`));
  for (const n of names) await w.shot(`${o.out}/${place}-${n}-after.jpg`, views[n].pos, views[n].look, views[n].mm);
  if (bench) { await w.go(views[bench].pos, views[bench].look, views[bench].mm);
    const r = await w.run(`(async () => { const out = { before: [], after: [] }; for (let k = 0; k < 20; k++) for (const on of k % 2 ? [true, false] : [false, true]) { laid(on); await city.bench(3); const b = await city.bench(30); out[on ? 'after' : 'before'].push(+b.msPerFrame.toFixed(2)); out.size = [b.width, b.height]; } laid(true); return out; })()`), mid = v => v.toSorted((a, b) => a - b)[v.length >> 1];
    said(`frame time in view ${bench} at ${r.size.join('x')}: before ${mid(r.before)} ms, after ${mid(r.after)} ms, middle of the ${r.before.length} differences ${mid(r.after.map((a, i) => +(a - r.before[i]).toFixed(2)))} ms, best against best ${(Math.min(...r.after) - Math.min(...r.before)).toFixed(2)} ms   ${JSON.stringify(r)}`); writeFileSync(`${o.out}/${place}-bench.json`, JSON.stringify(r)); }
  if (w.errors.length) said('page errors: ' + w.errors.join('\n'));
} finally { await w.close(); }
if (seams && !only) { const out = `parts/ground/cache/seams/${seams.place}`, r = spawnSync('node', ['tools/seams.mjs', '--place', seams.place, '--places', [seams.place, seams.with].join(), '--out', out, '--shots', '4', '--lower', String(seams.lower ?? 0), ...(seams.near ? [`--near=${seams.near}`] : [])], { stdio: 'inherit' }); said(`seams ${seams.place}: exit ${r.status}, ${out}/seams.json`); }
if (then && !only) await proof(then).catch(e => { said(`${then}: ${e.message}`); process.exitCode = 1; }); }
await proof(place); process.exit();
