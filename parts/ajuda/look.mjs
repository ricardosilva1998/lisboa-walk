// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures and walks of our place in the real walk page (CHROME: tools/walkpage.mjs).   SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/ajuda/look.mjs [name,name] [--walk]      --walk: all pictures, then these ways; without a name: everything as far as the time reaches
// Views: views.json, true heights. --walk: follows ways.json (near.check.mjs --ways) in the page's own steps; of legs over 45 m both ends. Says where it stops.
import { mkdirSync, readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8')), only = process.argv.slice(2).find((a) => !a.startsWith('--'))?.split(','), walk = process.argv.includes('--walk'), out = 'parts/ajuda/cache/page';
const pick = (o) => Object.entries(o).filter(([n]) => !only || only.some((k) => n.startsWith(k)));
mkdirSync(out, { recursive: true });
const w = await walkPage('ajuda', { width: 1280, height: 853 }); let bad = 0;
const ground = (x, y, top) => w.run(`city.square.town.spots.ground(${x}, ${y}, ${top})?.z ?? null`), here = () => w.run('({ x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y) })');
try {
  for (const [n, [pos, at, mm]] of walk ? Object.entries(read('views.json')) : pick(read('views.json'))) { await w.shot(`${out}/${n}.jpg`, pos, at, mm); console.log(n, JSON.stringify(await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : ''))`))); }
  const left = []; if (walk || !only) for (const [n, way] of pick(read('ways.json'))) {
    if (performance.now() > 1000 * (process.env.SLOT_LIMIT ? process.env.SLOT_LIMIT - 60 : 600)) { left.push(n); continue; }
    let z = (await ground(...way[0], 90)) ?? 80, m, ok = true; const [a, b] = way; await w.go([...a, z + 1.62], [...(b ?? a), z + 1.62]); await w.run("city.keys.add('run')");
    for (const [i, [x, y]] of way.slice(1).entries()) { const near = i === way.length - 2 ? 1.2 : 0.6; for (let k = 0; ; k++) {
      m = await here(); const d = Math.hypot(x - m.x, y - m.y); if (d < near) break;
      if (k > 30) { ok = false; break; }
      const e = await w.run(`(async () => { const t = city.square.town, d = t.drop(${m.y}); city.setCamera({ pos: [${m.x}, ${m.y}, ${m.z} + 1.62 - d], look: [${x}, ${y}, ${m.z} + 1.62 - d], mm: 24 }); await city.walk('f', ${Math.min(d / 4, 5)}); return { x: city.me.x, y: city.me.y }; })()`);
      if (Math.hypot(e.x - m.x, e.y - m.y) < 0.05 && k > 2) { ok = false; break; } }
      if (!ok) { console.log('STUCK', n, `at ${m.x.toFixed(1)}, ${m.y.toFixed(1)}, height ${m.z.toFixed(2)}, on the way to ${x}, ${y}`); bad++; break; } }
    if (ok) console.log('ok', n, m?.z.toFixed(2)); await w.run("city.keys.delete('run')");
  }
  if (left.length) console.log('no time left for:', left.join(','));
  if (w.errors.length) { console.log('page errors:', w.errors.slice(0, 8).join('\n')); bad++; }
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
