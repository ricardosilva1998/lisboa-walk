// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the riverside in the real walk (CHROME: tools/walkpage.mjs).   SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/alcantara/look.mjs [name,name or part of a name] [--places a,b] [--out folder] [--walk] [--root folder]
// As online today: --places vehicles --root parts/alcantara/cache/pkg/without (compare its far/ with the online package first; the public address opens the menu, not the street page)
// Views: views.json, true heights. --walk [--back]: follows ways.json in the page's own steps (of long legs both ends); says where it stops and the longest pause while walking. For the pause without our places: --root parts/alcantara/cache/pkg/without
// --root: a trial package instead of the working folder (it is served on its own; walkpage.mjs only knows the working folder)
import { spawn } from 'node:child_process'; import { existsSync, mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { parseArgs } from 'node:util'; import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals: [only] } = parseArgs({ allowPositionals: true, options: { places: { type: 'string', default: 'rocha,alcantara,docas,bridge,junqueira,maat,cordoaria' }, out: { type: 'string', default: 'parts/alcantara/cache/look' }, walk: { type: 'boolean' }, back: { type: 'boolean' }, root: { type: 'string' } } });
const read = f => JSON.parse(readFileSync(new URL(f, import.meta.url), 'utf8')), views = read(process.env.VIEWS ?? 'views.json'), names = Object.keys(views).filter(n => !only || only.split(',').some(k => n.startsWith(k))), size = { width: 1280, height: 853 };
if (o.root && !process.argv.includes('--places')) o.places = resolve(o.root).endsWith('without') ? 'vehicles' : 'rocha,alcantara,junqueira';          // r33: docks, bridge, MAAT and Cordoaria are only there from afar
if (o.root && !existsSync(`${o.root}/city/index.html`)) throw new Error(`no city/index.html in ${o.root}`);
const PORT = 50000 + process.pid % 8000, server = o.root && spawn('python3', ['tools/serve.py', PORT, resolve(o.root)], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' }); process.on('exit', () => server?.kill());
const open = async places => {
  const w = await walkPage(places, size); if (!o.root) return w;
  try {
    w.errors.length = 0; await w.run(`location.href = 'http://127.0.0.1:${PORT}/city/?nobrands&places=${places}'`);
    for (let i = 0; !(await w.run(`location.port === '${PORT}' && !!window.city?.square?.town?.spots`).catch(() => false)); i++) { if (i > 600) throw new Error('the package did not get ready: ' + w.errors.join('\n')); await new Promise(r => setTimeout(r, 300)); }
    await w.run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`); return w;
  } catch (e) { await w.close(); throw e; }
};
let w = await open(o.places), bad = 0, worst = 0;
const ready = async v => { await w.go(v.pos, [v.look[0] + .5, v.look[1] + .5, v.look[2]], v.mm); await new Promise(r => setTimeout(r, 1500)); };          // the page averages still pictures: leaves that came late stay half sky until the camera moves once
const DIRT = ['alc-gare', 'alc-rail', 'alc-museum', 'rocha-gare', 'rocha-east'];
mkdirSync(o.out, { recursive: true });
try {
  if (!o.walk) for (const kits of ['', '-kits']) {          // the second time the dirt of the shared kits is on (?kits, stretch.js), only for the views in DIRT
    const some = names.filter(n => !kits || DIRT.includes(n)); if (!some.length) continue;
    if (kits) { if (w.errors.length) console.log('page errors:', w.errors.slice(0, 8).join('\n')); await w.close(); w = await open(`${o.places}&kits`); }
    for (const n of some) { await ready(views[n]); await w.shot(`${o.out}/${n}${kits}.jpg`, views[n].pos, views[n].look, views[n].mm); console.log(n + kits, n, JSON.stringify(await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : ''))`))); }
  }
  else await w.run('window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }');
  if (o.walk) for (const [n, way] of Object.entries(read(process.env.WAYS ?? 'ways.json')).filter(([n]) => !only || only.split(',').some(k => n.startsWith(k)))) for (const back of o.back ? [0, 1] : [0]) {
    const p = back ? [...way].reverse() : way, g = (x, y) => w.run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? -6`), [x0, y0] = p[0]; await w.go([x0, y0, 20], [p[1][0], p[1][1], 20]); for (let i = 0; i < 120 && await w.run(`!city.square.town.spots.ground(${p[1][0]}, ${p[1][1]}, 90)`); i++) await new Promise(r => setTimeout(r, 500)); const z0 = await g(x0, y0); console.log('start', n, 'at', z0.toFixed(2));          // first go there and wait for the place's floor. The page sets a walker down on the LOWEST floor (T.ground in app/around.js): begin a way on the street, never on a deck, and keep legs over a street under 45 m
    await w.go([p[0][0], p[0][1], z0 + 1.62], [p[1][0], p[1][1], z0 + 1.62]); await w.run("city.keys.add('run')"); let ok = true, m, long = 0, where = '';
    for (const [k, [x, y]] of p.slice(1).entries()) {
      const [px, py] = p[k], far = Math.hypot(x - px, y - py); let skip = far > 45;          // the page walks in real time (4 m/s): of a long leg the first and last 15 m, near.check.mjs has tested every 20 cm for walls and steps
      for (let i = 0; i < 40; i++) {
        m = await w.run('({ x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y) })'); const d = Math.hypot(x - m.x, y - m.y); if (d < 2) break;
        if (skip && Math.hypot(px - m.x, py - m.y) > 15) { skip = false; const t = 15 / far, x1 = x + (px - x) * t, y1 = y + (py - y) * t, z1 = await g(x1, y1); await w.go([x1, y1, z1 + 1.62], [x, y, z1 + 1.62]); await w.run("city.keys.add('run')"); continue; }
        await w.run(`{ const t = city.square.town, d = t.drop(${m.y}); city.setCamera({ pos: [${m.x}, ${m.y}, ${m.z} + 1.62 - d], look: [${x}, ${y}, ${m.z} + 1.62 - d], mm: 24 }); }`);
        const e = await w.run(`(async () => { gaps.length = 0; await city.walk('f', ${Math.min(d / 4, skip ? 4 : 6)}); return { x: city.me.x, y: city.me.y, gap: Math.max(0, ...gaps) }; })()`); if (e.gap > long) { long = e.gap; where = `${e.x.toFixed(0)}, ${e.y.toFixed(0)}`; } if (Math.hypot(e.x - m.x, e.y - m.y) < .3) break;
      }
      if (Math.hypot(x - m.x, y - m.y) >= 2) { ok = false; console.log('STUCK', n, back ? 'back' : 'there', `at ${m.x.toFixed(1)}, ${m.y.toFixed(1)}, height ${m.z.toFixed(2)}, on the way to ${x}, ${y}`); break; }
    }
    if (ok) console.log('ok', n, back ? 'back' : 'there', m.z.toFixed(2)); else bad++; console.log(`   longest pause ${long.toFixed(0)} ms near ${where}`); worst = Math.max(worst, long); await w.run("city.keys.delete('run')");
  }
  if (o.walk) console.log(`longest pause of all ${worst.toFixed(0)} ms`);
  if (o.walk) for (const n of ['alc-gare', 'alc-museum', 'alc-museum-w', 'rocha-gare', 'rocha-dry', 'swing-river']) { await ready(views[n]); await w.shot(`${o.out}/${n}-walk.jpg`, views[n].pos, views[n].look, views[n].mm); console.log('picture', n); }          // same page, no second place in the queue
  console.log('page errors:', w.errors.length, w.errors.slice(0, 8).join('\n'));
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
