// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Along a stadium's outline in the real page: the height of its own floor against the small city's ground, 0.3 m to each side, and steps across it both ways.
// ROOT=$PWD/far/cache/look/small SLOT_LIMIT=600 python3 tools/slot.py --pics node far/look/small-seam.mjs luz|alvalade      CHROME: tools/slot.py looks for this word
import { readFileSync } from 'node:fs'; import { sleep, tell, until, URL0 } from '../../parts/sky/usability/lib.mjs'; import { launch } from '../../parts/sky/usability/s5lib.mjs';
const name = process.argv[2], P = JSON.parse(readFileSync(`parts/${name}/place.json`)), M = { luz: [-2401.3, 5325.9], alvalade: [-134, 5580.9] }[name];
const errs = [], b = await launch(), p = await (await b.newContext({ viewport: { width: 1000, height: 600 } })).newPage(); tell(p, errs); p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
await p.goto(URL0, { waitUntil: 'commit' }); await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 180000);
await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 300000) < 0) throw new Error('never landed');
const a = P.outline[0], out = (q, m) => { const d = Math.hypot(q[0] - M[0], q[1] - M[1]); return [q[0] + ((q[0] - M[0]) / d) * m, q[1] + ((q[1] - M[1]) / d) * m]; }, at = out(a, 6);
await p.evaluate(([x, y, z, u, v]) => walk.land({ x, y, look: [u, v, z] }), [...at, P.height[0], ...M]); const full = await until(p, (n) => (window.city ?? window.joined.city).square.town.spots.all.find((q) => q.folder === n)?.full, 120000, name); await sleep(6000);
const pts = P.outline.flatMap((q, i) => { const r = P.outline[(i + 1) % P.outline.length], h = P.height[i], k = P.height[(i + 1) % P.height.length]; return [0, 0.5].map((t) => { const c = [q[0] + (r[0] - q[0]) * t, q[1] + (r[1] - q[1]) * t]; return [...out(c, -0.3), ...out(c, 0.3), h + (k - h) * t, ...out(c, 2), ...out(c, -2)]; }); });
console.log(name, full < 0 ? 'NOT FULL' : 'full', JSON.stringify(await p.evaluate((pts) => {
  const T = (window.city ?? window.joined.city).square.town, no = () => false, gap = [], none = [], steps = [];
  const go = (x, y, u, w, z) => { for (let i = 0; i < 60; i++) { const d = Math.hypot(u - x, w - y); if (d < 0.2) return true; const s = T.step(x, y, ((u - x) / d) * 0.12, ((w - y) / d) * 0.12, z, no); if (!s) return false; [x, y, z] = s; } return false; };
  for (const [a, b, c, d, h, e, f, g, i] of pts) { const s = T.spots.ground(a, b, h + 1)?.z, o = T.ground(c, d, h + 1.2); if (s == null || o == null) { none.push([c.toFixed(0), d.toFixed(0), s == null ? 'in' : 'out']); continue; } gap.push([Math.abs(s - o), c, d, s - h, o - h]);
    if (!go(e, f, g, i, T.ground(e, f, h + 1.5) ?? h) || !go(g, i, e, f, T.spots.ground(g, i, h + 1.2)?.z ?? h)) steps.push([c.toFixed(0), d.toFixed(0)]); }
  gap.sort((a, b) => b[0] - a[0]); return { points: pts.length, over5cm: gap.filter((q) => q[0] > 0.05).length, over15cm: gap.filter((q) => q[0] > 0.15).length, worst: gap.slice(0, 6).map((q) => q.map((v) => +v.toFixed(2))), none, shut: steps }; }, pts))); console.log('errors', errs.length, errs.slice(0, 3)); process.exit(0);
