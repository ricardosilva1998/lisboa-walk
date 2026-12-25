// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A church of the east in the real page: finds a way on foot (1 m grid, the page's own step), walks it both ways, takes pictures at eye level.
//   ROOT=$PWD/parts/alfama/cache/page SLOT_LIMIT=900 python3 tools/slot.py --pics node parts/panteao/placewalk.mjs panteao|sao_vicente [none]      reads parts/<place>/page.json, writes cache/page-ways.json and cache/page/*.jpg      CHROME: tools/slot.py looks for this word
import { sleep, tell, until, URL0 } from '../sky/usability/lib.mjs'; import { launch } from '../sky/usability/s5lib.mjs'; import fs from 'fs';
const place = process.argv[2], dir = new URL(`../${place}/`, import.meta.url), { views, ways } = JSON.parse(fs.readFileSync(new URL('page.json', dir))), out = new URL('cache/page/', dir).pathname, errs = []; fs.mkdirSync(out, { recursive: true });
const b = await launch(), p = await (await b.newContext({ viewport: { width: 1600, height: 900 } })).newPage(); tell(p, errs); p.on('pageerror', (e) => errs.push(e.message.slice(0, 300)));
await p.goto(URL0, { waitUntil: 'commit' }); await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 180000);
await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 300000) < 0) throw new Error('never landed');
const land = ([x, y, u, w, h = 0]) => p.evaluate(([x, y, u, w, h]) => walk.land({ x, y, look: [u, w, (walk.spot(x, y)?.z ?? walk.where().z ?? 0) + 1.6 + h] }), [x, y, u, w, h]);
const full = () => until(p, (n) => (window.city ?? window.joined.city).square.town.spots.all.find((q) => q.folder === n)?.full, 90000, place);
await land(Object.values(views)[0]); const ok = await full(); console.log(place, ok < 0 ? 'NOT FULL' : `full after ${ok} ms`, await p.evaluate(() => (window.city ?? window.joined.city).square.town.spots.all.filter((q) => q.real).map((q) => q.folder).join())); await sleep(4000);
const r = await p.evaluate((ways) => {
  const T = (window.city ?? window.joined.city).square.town, res = {}, no = () => false;
  const line = (P, z0) => { let [x, y] = P[0], z = T.ground(x, y, z0); if (z === null) return 'NO GROUND'; for (const [u, w] of P.slice(1)) for (let i = 0; ; i++) { const d = Math.hypot(u - x, w - y); if (d < .2) break; const k = Math.min(.15, d), s = i < 1500 && T.step(x, y, (u - x) / d * k, (w - y) / d * k, z, no); if (!s || Math.hypot(s[0] - x, s[1] - y) < .004) return 'STUCK ' + [x, y, z].map((v) => v.toFixed(2)); [x, y, z] = s; } return 'there ' + z.toFixed(2); };
  for (const [name, { from, to, z }] of Object.entries(ways)) {      // from cell to cell with real steps: the first way found, then the same walked back
    const key = (i, j) => i + ',' + j, z0 = T.ground(...from, z), seen = new Map([[key(0, 0), null]]), queue = [[0, 0, z0]]; let end = null, best = [1e9, from];
    if (z0 === null) { res[name] = { bad: 'NO GROUND' }; continue; }
    for (let n = 0; n < queue.length && n < 60000 && !end; n++) { const [i, j, h] = queue[n], x = from[0] + i, y = from[1] + j, d = Math.hypot(x - to[0], y - to[1]); if (d < best[0]) best = [d, [x, y, h]]; if (d < 1) { end = [i, j]; break; }
      for (const [a, c] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = key(i + a, j + c); if (seen.has(k) || Math.hypot(x + a - from[0], y + c - from[1]) > 400) continue; let q = [x, y, h], good = true; for (let m = 0; m < 8 && good; m++) { const s = T.step(q[0], q[1], a / 8, c / 8, q[2], no); good = s && Math.hypot(s[0] - q[0] - a / 8, s[1] - q[1] - c / 8) < .03; q = s; } if (good) { seen.set(k, [i, j]); queue.push([i + a, j + c, q[2]]); } } }
    if (!end) { res[name] = { bad: `NO WAY, nearest ${best[1].map((v) => v.toFixed(1))}, ${best[0].toFixed(1)} m short, ${seen.size} cells` }; continue; }
    const P = []; for (let c = end; c; c = seen.get(key(...c))) P.unshift([from[0] + c[0], from[1] + c[1]]);
    const Q = P.filter((q, i) => !i || i === P.length - 1 || (q[0] - P[i - 1][0]) !== (P[i + 1][0] - q[0]) || (q[1] - P[i - 1][1]) !== (P[i + 1][1] - q[1])), there = line(Q, z), h = +there.split(' ')[1]; res[name] = { cells: seen.size, metres: P.length - 1, there, back: line([...Q].reverse(), h), path: Q };
  } return res; }, ways);
fs.writeFileSync(new URL('cache/page-ways.json', dir), JSON.stringify(r)); let bad = 0;
for (const [n, w] of Object.entries(r)) { const good = w.there?.startsWith('there') && w.back?.startsWith('there'); bad += !good; console.log(good ? 'ok  ' : 'BAD ', n, w.bad ?? `${w.metres} m, ${w.there}, back ${w.back}`); }
if (process.argv[3] !== 'none') { let first = true; for (const [n, v] of Object.entries(views)) { await land(v); await full(); await sleep(5000); if (first) { first = false; await p.addStyleTag({ content: 'body *:not(canvas){visibility:hidden!important} canvas{visibility:visible!important}' }); } await p.screenshot({ path: out + n + '.jpg', type: 'jpeg', quality: 92 }); console.log('shot', n, JSON.stringify(await p.evaluate(() => { const w = walk.where(); return [w.x, w.y, w.z].map((v) => +v.toFixed(1)); }))); } }
console.log('ways', Object.keys(r).length, 'bad', bad, 'errors', JSON.stringify([...new Set(errs)].slice(0, 6))); await b.close(); process.exit(bad || errs.length || ok < 0 ? 1 : 0);
