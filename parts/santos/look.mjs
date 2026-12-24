// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The riverside in the real walk (CHROME: tools/walkpage.mjs): pictures of cams.json, or the ways of ways.json there and back in the page's own steps.
// SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/santos/look.mjs [names] [--places a,b] [--out folder] or --ways a,b [--once: not back]
// Speed, alone in its queue: python3 tools/slot.py --web node parts/santos/look.mjs [names] --speed [--places without santos]: 6 s with the key held from each camera; limits 18.2 ms a frame, no pause over 250 ms
import { mkdirSync, readFileSync } from 'node:fs'; import { parseArgs } from 'node:util'; import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals: [only] } = parseArgs({ allowPositionals: true, options: { places: { type: 'string', default: 'santos,rocha,cais_do_sodre,cais_platforms,cais_ferry' }, out: { type: 'string', default: 'parts/santos/cache/look' }, ways: { type: 'string' }, once: { type: 'boolean' }, speed: { type: 'boolean' } } });
const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8')), cams = read('cams.json'), w = await walkPage(o.places, o.speed ? { width: 1920, height: 1080 } : { width: 1280, height: 853 }); let bad = 0; mkdirSync(o.out, { recursive: true });
try {
  if (o.speed) {
    await w.run("(() => { let last = performance.now(); const f = now => { (window.frames_ ??= []).push(now - last); last = now; requestAnimationFrame(f); }; requestAnimationFrame(f); })()");
    const take = async () => { const d = (await w.run('window.frames_.splice(0)')).slice(1).sort((a, b) => a - b); return { ms: d.reduce((a, b) => a + b, 0) / d.length, p95: d[Math.floor(d.length * .95)], max: d.at(-1), n: d.length }; };
    for (const n of only?.split(',') ?? ['restaurants', 'avenida', 'garden', 'square-south', 'halt']) {
      const c = cams[n]; await take(); await w.go(c.pos, c.look, 24); const l = await take(); await w.run("city.walk('f', 6)"); const m = await take(), s = await w.run('city.stats()'), slow = m.ms > 18.2 || m.max > 250 || l.max > 250; if (slow) bad++;
      console.log(slow ? 'SLOW' : 'ok  ', n.padEnd(14), `walking ${m.ms.toFixed(1)} ms a frame, 95 % under ${m.p95.toFixed(1)}, longest ${m.max.toFixed(0)} (${m.n} frames); loading longest ${l.max.toFixed(0)};`, (s.triangles / 1e6).toFixed(2), 'M triangles', s.calls, 'calls');
    }
  } else if (!o.ways) for (const n of Object.keys(cams).filter(n => !only || only.split(',').includes(n))) {
    await w.shot(`${o.out}/${n}.jpg`, cams[n].pos, cams[n].look, cams[n].mm); const s = await w.run('city.stats()');
    console.log(n.padEnd(14), (s.triangles / 1e6).toFixed(2), 'M triangles', s.calls, 'calls', await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : '')).join(' ')`));
  }
  if (o.ways) for (const [n, way] of Object.entries(read('ways.json')).filter(([n]) => o.ways.split(',').includes(n))) for (const back of o.once ? [0] : [0, 1]) {
    const p = back ? [...way].reverse() : way, g = (x, y) => w.run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? -6`), z0 = await g(...p[0]);
    await w.go([p[0][0], p[0][1], z0 + 1.62], [p[1][0], p[1][1], z0 + 1.62]); await w.run("city.keys.add('run')"); let ok = true, m;
    for (const [x, y] of p.slice(1)) {
      for (let i = 0; i < 40; i++) {
        m = await w.run('({ x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y) })'); const d = Math.hypot(x - m.x, y - m.y); if (d < 2) break;
        await w.run(`{ const t = city.square.town, d = t.drop(${m.y}); city.setCamera({ pos: [${m.x}, ${m.y}, ${m.z} + 1.62 - d], look: [${x}, ${y}, ${m.z} + 1.62 - d], mm: 24 }); }`);
        const e = await w.run(`(async () => { await city.walk('f', ${Math.min(d / 4, 6)}); return { x: city.me.x, y: city.me.y }; })()`); if (Math.hypot(e.x - m.x, e.y - m.y) < .3) break;
      }
      if (Math.hypot(x - m.x, y - m.y) >= 2) { ok = false; console.log('STUCK', n, back ? 'back' : 'there', `at ${m.x.toFixed(1)}, ${m.y.toFixed(1)}, height ${m.z.toFixed(2)}, on the way to ${x}, ${y}`); break; }
    }
    if (ok) console.log('ok', n, back ? 'back' : 'there', m.z.toFixed(2)); else bad++; await w.run("city.keys.delete('run')");
  }
  if (w.errors.length) { console.log([...new Set(w.errors)].join('\n')); bad++; }
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
