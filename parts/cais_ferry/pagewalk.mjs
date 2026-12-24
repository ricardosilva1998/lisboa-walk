// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks the way to the boat and back in the page, without jumping, then pushes against what must stop. SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/cais_ferry/pagewalk.mjs      (CHROME: slot.py looks for this word)
import { walkPage } from '../../tools/walkpage.mjs';
if (process.argv[2] !== 'only') await import('./pagelight.mjs').catch(e => console.log('light form:', e.message));      // its pictures first, in the same turn
const K = Math.sin(5.26 * Math.PI / 180), C = Math.cos(5.26 * Math.PI / 180), W = ([s, t]) => [-741.8 - C * s + K * t, -782.1 + K * s + C * t], back = (x, y) => { const a = x + 741.8, b = y + 782.1; return [-C * a + K * b, K * a + C * b]; };
const WAY = [[20.9, 45], [20.9, 29], [20.9, 22], [22, 15], [60, 14.2], [82, 13.5], [84.75, 12.5], [84.75, 9], [88, 6], [98, 4.2], [103.2, 4], [103.2, -5], [103.2, -26], [103.2, -40.5], [103.5, -43], [113.7, -43.8], [113.7, -47.9]];
const STOP = { 'river edge at the boarding gap': [[113.7, -46], [113.7, -60], 3.6], 'gallery rail': [[104.5, -12], [118, -12], 3], 'turnstiles': [[88, 13], [88, 2], 2.4], 'river glass': [[90, 5], [90, -8], 3.4], 'corridor wall': [[60, 14], [60, 0], 3.7] };
const w = await walkPage('cais_ferry,cais_do_sodre,santos', { say: t => console.log(t) }), me = async () => { const m = await w.run('({ x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y) })'); return { st: back(m.x, m.y), ...m }; }; let bad = 0;
const face = async to => { const m = await me(), [x, y] = W(to); await w.run(`{ const t = city.square.town, f = ([x, y, z]) => [x, y, z - t.drop(${m.y})]; city.setCamera({ pos: f([${m.x}, ${m.y}, ${m.z + 1.62}]), look: f([${x}, ${y}, ${m.z + 1.62}]), mm: 24 }); }`); return Math.hypot(x - m.x, y - m.y); };
const start = async (a, b) => { const p = W(a), q = W(b); await w.go([...p, -4.8], [...q, -4.8]); const z = await w.run(`city.square.town.spots.ground(${p[0]}, ${p[1]}, ${a[1] < -30 ? -7 : -4})?.z ?? -6.4`); await w.go([...p, z + 1.62], [...q, z + 1.62]); };
try {
  await w.run("city.keys.add('run')");
  for (const [name, l] of [['there', WAY], ['back', [...WAY].reverse()]]) {
    if (name === 'there') await start(l[0], l[1]);
    for (const to of l.slice(1)) { let d = await face(to); for (let i = 0; i < 4 && d > .4; i++) { await w.run(`city.walk('f', ${Math.min(30, d / 4)})`); const n = await face(to); if (n > d - .1) { d = n; break; } d = n; } const m = await me(); if (d > 1.2) bad++; console.log(d > 1.2 ? 'STUCK' : 'ok   ', name, to.join(), d.toFixed(1), 'm beside it, floor', m.z.toFixed(2)); if (d > 1.2) break; }
  }
  await w.run("city.keys.delete('run')");
  for (const [name, [a, b, most]] of Object.entries(STOP)) { await start(a, b); const p = await me(); await face(b); await w.run(`city.walk('f', 6)`); const q = await me(), d = Math.hypot(q.x - p.x, q.y - p.y), wrong = d > most || Math.abs(q.z - p.z) > .5; if (wrong) bad++; console.log(wrong ? 'THROUGH' : 'ok   ', name, 'stops after', d.toFixed(1), 'm at', q.st.map(n => n.toFixed(1)).join(), 'floor', q.z.toFixed(2)); }
} finally { console.log(bad ? bad + ' WRONG' : 'all ok', '| page errors:', JSON.stringify(w.errors)); await w.close(); }
process.exit(bad ? 1 : 0);
