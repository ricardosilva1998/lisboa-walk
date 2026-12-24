// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of what goes online: the page takes part_public.glb (no brand_ objects) in place of part.glb; one look at each spot where a mark sat. SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/cais_ferry/pagepublic.mjs      -> shots/page/public-*.jpg
import { walkPage } from '../../tools/walkpage.mjs';
const C = Math.cos(5.26 * Math.PI / 180), S = Math.sin(5.26 * Math.PI / 180), W = (s, t, z) => [-741.8 - C * s + S * t, -782.1 + S * s + C * t, z];
const V = JSON.parse(process.argv[2]), w = await walkPage('cais_ferry,cais_do_sodre', { say: t => console.log(t) });
try {
  await w.run(`(() => { const f = window.fetch; window.took = []; window.fetch = (r, o) => { const u = r.url ?? String(r); if (!u.includes('cais_ferry/part.glb')) return f(r, o); const n = u.replace('part.glb', 'part_public.glb'); took.push(n); return f(n, o); }; })()`);
  for (const [n, [a, b, mm]] of Object.entries(V)) { await w.go(W(...a), W(...b), mm); await w.run(`import('/tools/zonecheck.js').then(m => m.loaded('cais_ferry'))`); await w.shot(`parts/cais_ferry/shots/page/public-${n}.jpg`); console.log(n); }
  const took = await w.run('took'); console.log('public file loaded:', JSON.stringify(took)); if (!took.length) process.exitCode = 1;
} finally { console.log('page errors:', JSON.stringify(w.errors)); await w.close(); }
process.exit();
