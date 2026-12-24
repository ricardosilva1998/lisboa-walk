// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Only the page's pictures (tools/zonecheck.py spends its time on the borders first). SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/cais_ferry/pagepics.mjs [view,view] [places]      -> shots/page/<view>.jpg, one line of numbers each
import { mkdirSync, readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const [views, places = 'cais_ferry,cais_do_sodre'] = process.argv.slice(2), C = JSON.parse(readFileSync('parts/cais_ferry/cams.json')), out = 'parts/cais_ferry/shots/page'; mkdirSync(out, { recursive: true });
const w = await walkPage(places, { say: t => console.log(t) }), ask = f => w.run(`import('/tools/zonecheck.js').then(m => m.${f}('cais_ferry'))`);
try {
  for (const n of views && views !== 'all' ? views.split(',') : Object.keys(C)) {
    const [pos, look, mm] = C[n]; await w.go(pos, look, mm ?? 24); await ask('loaded'); await w.shot(`${out}/${n}.jpg`); const a = await ask('adds');
    console.log(n, (a.triangles / 1e6).toFixed(3), 'M', a.calls, 'draws', a.there ? '' : 'PLACE NOT THERE');
  }
} finally { console.log('page errors:', JSON.stringify(w.errors)); await w.close(); }
process.exit(0);
