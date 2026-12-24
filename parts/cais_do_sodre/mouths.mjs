// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The places where a street leaves our zone, in the real walk, one after the other in one page (tools/seams.py takes one spot a run, and our whole border of 3.9 km does not fit in 10 minutes). Each result is printed at once.
// SLOT_LIMIT=600 python3 tools/slot.py --pics node parts/cais_do_sodre/mouths.mjs [first,last]
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const M = [['Rua do Alecrim', -541, -533, 25], ['river road to Praca do Comercio', -91, -810, 28], ['Rua do Arsenal, navy block', -376, -686, 32], ['24 de Julho, west', -828, -551, 45], ['24 de Julho, north-west', -790, -474, 32], ['Rua de Sao Paulo, west', -641, -515, 22],
  ['Rua do Arsenal, east', -225, -722, 38], ['Praca do Municipio side', -126, -745, 45], ['street at the market', -663, -556, 20], ['Rua de Sao Paulo, east', -586, -522, 12], ['lane north', -614, -505, 14], ['station west side', -766, -733, 22], ['Rua do Arsenal, middle', -415, -678, 45], ['24 de Julho, south', -837, -595, 25], ['footbridge', -551, -822, 8]];
const [a = 0, b = M.length] = (process.argv[2] ?? '').split(',').filter(Boolean).map(Number), out = 'parts/cais_do_sodre/cache/mouths', all = {}, t0 = Date.now(); mkdirSync(out, { recursive: true });
for (let i = 0; existsSync('parts/cais_do_sodre/cache/building') && i < 150; i++) await new Promise(r => setTimeout(r, 1000));      // a build is still writing our files
console.log('starts', new Date().toTimeString().slice(0, 5)); const w = await walkPage('cais_do_sodre,comercio', { say: () => {} });
try {
  const kerb = async () => {      // the walks over the kerb of Praça do Comércio, the drawn floors along it, three pictures and the speed there
    console.log(await w.run(readFileSync('parts/cais_do_sodre/kerb.city.js', 'utf8'))); const cams = JSON.parse(readFileSync('parts/cais_do_sodre/cams.json'));
    for (const n of ['join_road', 'beach', 'join_east']) { await w.shot(`${out}/${n}.jpg`, ...cams[n]); const q = await w.run('(async () => { const b = await city.bench(60), s = city.stats(); return [b.msPerFrame, s.fps]; })()'); console.log(`  ${n}: ${q[0].toFixed(1)} ms per frame, ${q[1].toFixed(0)} fps`); }
  };
  for (const [i, [name, ...near]] of M.slice(a, b).entries()) {
    if (i === 3) await kerb().catch(e => console.log('KERB JOB FAILED', e.message));
    const r = await w.run(`import('/tools/seams.js').then(m => m.measure('cais_do_sodre', () => {}, ${JSON.stringify(near)}, 0))`); all[name] = r; const bad = r.found.filter(f => f.bad);
    console.log(`${((Date.now() - t0) / 1000).toFixed(0)} s ${name}: ${r.judged} m judged, ${r.covered} m hidden, largest step ${Object.entries(r.neighbours).map(([k, n]) => `${(n.step * 100).toFixed(1)} cm to ${k} at ${n.at}`).join('; ') || 'none'} | BAD ${bad.length}`);
    for (const f of bad) console.log(`     ${f.kind} ${(f.value * 100).toFixed(0)} cm, ${f.metres} m, to ${f.next}, worst at ${f.x.toFixed(1)}, ${f.y.toFixed(1)}`);
    writeFileSync(`${out}/mouths.json`, JSON.stringify(all, null, 1));
  }
  console.log('page errors', JSON.stringify(w.errors)); console.log('ALL MEASURED');
} finally { await w.close(); }
process.exit(0);
