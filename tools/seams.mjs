// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Runs tools/seams.js in the walk for tools/seams.py and takes pictures of the worst findings (CHROME: see walkpage.mjs).   node tools/seams.mjs --test: the rules without a browser
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import assert from 'node:assert';
import { parseArgs } from 'node:util';
import { walkPage } from './walkpage.mjs';
const { values: o } = parseArgs({ options: { test: { type: 'boolean' }, place: { type: 'string' }, places: { type: 'string' }, out: { type: 'string' }, near: { type: 'string' }, lower: { type: 'string', default: '0' }, shots: { type: 'string', default: '6' } } });
if (o.test) { (await import('./seams-rules.js')).test(assert); console.log('SEAM RULES OK'); process.exit(0); }
mkdirSync(o.out, { recursive: true });
const w = await walkPage(o.places, { site: process.env.WALK, say: t => { if (t.startsWith('seams:')) console.log('  ' + t.slice(7)); } });
try {
  const measure = lower => w.run(`import('/tools/seams.js').then(m => m.measure(${JSON.stringify(o.place)}, t => console.log('seams: ' + t), ${JSON.stringify(o.near?.split(',').map(Number) ?? null)}, ${lower}))`), r = await measure(0);
  for (const [i, f] of r.found.slice(0, +o.shots).entries()) { f.picture = `${String(i + 1).padStart(2, '0')}-${f.kind}.jpg`; await w.shot(join(o.out, f.picture), f.camera.pos, f.camera.look); }
  writeFileSync(join(o.out, 'seams.json'), JSON.stringify({ ...r, errors: w.errors }, null, 1));
  if (+o.lower) { const sunk = await measure(+o.lower), bad = f => f.filter(i => i.bad).reduce((s, i) => s + i.metres, 0).toFixed(1); writeFileSync(join(o.out, 'seams-sunk.json'), JSON.stringify(sunk, null, 1)); console.log(`BAD as built: ${bad(r.found)} m, sunk by ${o.lower} m: ${bad(sunk.found)} m of ${sunk.judged} m judged`); }
} finally { await w.close(); }
process.exit(0);
