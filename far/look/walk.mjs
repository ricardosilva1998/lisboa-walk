// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks straight lines on the page's own steps, both ways: ROOT=$PWD/far/cache/look/r36fix SLOT_LIMIT=600 python3 tools/slot.py --pics node far/look/walk.mjs      CHROME: tools/slot.py looks for this word
import { sleep, tell, until, URL0 } from '../../parts/sky/usability/lib.mjs'; import { launch } from '../../parts/sky/usability/s5lib.mjs';
const LINES = { 'street to lane, up': [[950, -178], [960, -174.5], [965.5, -173], [975, -175], [985, -176.8]], 'along the palace': [[930, -170.2], [945, -172.4], [957, -174.2], [961, -172]], 'paving to the wall': [[961, -175], [962, -170.5]] };
const errs = [], b = await launch(), p = await (await b.newContext({ viewport: { width: 1000, height: 600 } })).newPage(); tell(p, errs); p.on('pageerror', (e) => errs.push(e.message.slice(0, 200)));
await p.goto(URL0, { waitUntil: 'commit' }); await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 180000);
await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 300000) < 0) throw new Error('never landed');
await p.evaluate(() => walk.land({ x: 950, y: -178, look: [965, -173, 56] })); const full = await until(p, () => (window.city ?? window.joined.city).square.town.spots.all.find((q) => q.folder === 'sao_vicente')?.full, 90000); await sleep(4000);
console.log(process.env.ROOT.split('/').pop(), full < 0 ? 'NOT FULL' : 'full', JSON.stringify(await p.evaluate((L) => {
  const T = (window.city ?? window.joined.city).square.town, no = () => false, go = (P) => {
    let [x, y] = P[0], z = T.ground(x, y, 200), top = 0; const z0 = z; if (z === null) return 'NO GROUND';
    for (const [u, w] of P.slice(1)) for (let i = 0; ; i++) { const d = Math.hypot(u - x, w - y); if (d < 0.2) break; const k = Math.min(0.15, d), s = i < 1500 && T.step(x, y, ((u - x) / d) * k, ((w - y) / d) * k, z, no); if (!s || Math.hypot(s[0] - x, s[1] - y) < 0.004) return `STUCK ${x.toFixed(1)},${y.toFixed(1)},${z.toFixed(1)}`; top = Math.max(top, Math.abs(s[2] - z)); [x, y, z] = s; }
    return `ok ${z0.toFixed(1)} -> ${z.toFixed(1)}, highest step ${top.toFixed(2)}`; };
  return Object.fromEntries(Object.entries(L).map(([k, P]) => [k, [go(P), go([...P].reverse())]])); }, LINES), null, 1)); console.log('errors', errs.length, errs.slice(0, 3)); process.exit(0);
