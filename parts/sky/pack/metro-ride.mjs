// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/metro_trial/ride.mjs with the entrance taken from the page (walk.metro): it moved after that script was written
// One ride on the metro, looking out to all sides on the way: does anything outside the station show? After python3 build.py:
// OUT=$PWD/parts/metro_trial/cache/pics ROOT=$PWD/parts/metro_trial/cache/site python3 tools/slot.py --pics node parts/metro_trial/ride.mjs
import '../../metro_trial/macbook.mjs';      // CHROME: draws on the MacBook
import { open, ready, until, sleep, shot, URL0 } from '../usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => { const w = window.walk, a = w.at(); return JSON.stringify([+a[0].toFixed(1), +a[1].toFixed(1), +w.feet.toFixed(2)]); });
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800); };
const clock = t => p.evaluate(t => { metroTrains.clock = t; }, t);
const turn = px => p.evaluate(px => { const c = city.renderer.domElement; for (let left = Math.abs(px); left > 0; left -= 100) c.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, buttons: 1, movementX: Math.sign(px) * Math.min(100, left) })); }, px);
try {
  await p.setViewportSize({ width: 960, height: 600 }); await enter(); await p.keyboard.press('Enter'); await p.evaluate(() => localStorage.setItem('lisboa', JSON.stringify({ ...JSON.parse(localStorage.getItem('lisboa') ?? '{}'), hints: false }))); await enter();
  await p.evaluate(() => walk.land(walk.metro)); await sleep(2500); await p.evaluate(() => { __g.length = 0; }); await p.keyboard.press('e');
  if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never got down'); await sleep(1500); say('down ms', await p.evaluate(() => window.metroTook), 'long frames', await p.evaluate(() => JSON.stringify(__g.map(g => g[1]))));
  await p.evaluate(() => walk.land({ x: 10097, y: -2.2, z: -7.9, look: [10097, -12, -6.6] })); await sleep(900); await clock(26); await sleep(900); await p.keyboard.press('e'); await sleep(2500); await shot(p, 'r0-inside');
  let n = 1; for (const t of [44, 50, 54, 58, 80, 108, 113, 119]) { await clock(t); await sleep(700); for (const [side, px] of [['other', 0], ['along', 873], ['platform', 873]]) { await turn(px); await sleep(350); await shot(p, `r${n}-${t}-${side}`); } await turn(-1746); n++; }
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
