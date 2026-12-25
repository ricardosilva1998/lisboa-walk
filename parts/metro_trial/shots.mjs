// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Down into Rossio station and up again, with pictures and the checks main asked for. After python3 build.py:
// OUT=$PWD/parts/metro_trial/cache/pics ROOT=$PWD/parts/metro_trial/cache/site python3 tools/slot.py --pics node parts/metro_trial/shots.mjs
import { open, ready, until, sleep, shot, URL0 } from '../sky/usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => { const w = window.walk, a = w.at(); return JSON.stringify([+a[0].toFixed(1), +a[1].toFixed(1), +w.feet.toFixed(2)]); });
const walkTo = async (x, name, ms = 25000) => { await p.keyboard.down('Shift'); await p.keyboard.down('w'); const t = await until(p, x => walk.at()[0] > x, ms, x); await p.keyboard.up('w'); await p.keyboard.up('Shift'); say(name, t < 0 ? 'NOT reached' : 'reached', await at()); await sleep(400); await shot(p, name); };
const look = async (name, spot) => { await p.evaluate(s => walk.land(s), spot); await sleep(1200); await shot(p, name); };
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800); };
const goDown = async () => { await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(2500); await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never arrived'); await sleep(700); say('below after ms', await p.evaluate(() => window.metroTook), await at(), 'long frames', await p.evaluate(() => JSON.stringify(__g.map(g => g[1])))); };
try {
  await p.setViewportSize({ width: 1280, height: 800 }); await enter();
  await p.keyboard.press('Enter'); await p.evaluate(() => { try { const s = JSON.parse(localStorage.getItem('lisboa')) ?? {}; localStorage.setItem('lisboa', JSON.stringify({ ...s, hints: false })); } catch {} });
  await look('0-post', { x: 40.4, y: -11, look: [41.7, -18.7, 3.2] });
  await goDown(); await shot(p, '1-stair-top');
  await walkTo(10016, '2-hall'); await walkTo(10027, '3-gates'); await walkTo(10040, '4-past-gates'); await walkTo(10056, '5-platform');
  await look('6-platform-along', { x: 10070, y: 1.2, z: -7.9, look: [10110, -5, -7.2] });
  await look('7-platform-across', { x: 10092, y: 1.5, z: -7.9, look: [10098, -17, -7] });
  await look('8-hall-back', { x: 10043, y: 1, z: -3.9, look: [10020, -5, -2.6] });
  await look('12-gates-near', { x: 10028.6, y: 0.62, z: -3.9, look: [10033, 0, -4.7] });
  await look('13-like-photo', { x: 10140, y: -1, z: -7.9, look: [10110, -13.4, -3.2] });
  say('name chip', await p.evaluate(() => [...document.body.children].filter(e => e.textContent === 'Metro · Rossio').map(e => !e.hidden).join()));
  await sleep(6000); say('trams heard', await p.evaluate(() => window.metroHeard ?? 0));
  await p.evaluate(() => { __d.length = 0; }); await sleep(3000); say('fps below', await p.evaluate(() => { const d = __d.slice(1); return Math.round(d.length * 1000 / d.reduce((a, c) => a + c, 0)); }), 'where', await p.evaluate(() => { const w = walk.where(); return [w.x, w.y].map(v => +v.toFixed(1)).join(); }));
  await p.keyboard.press('Escape'); await sleep(1200); await shot(p, '9-menu-below'); say('menu', await p.evaluate(() => `${menu.open} ${menu.screen}`));
  await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=map]')?.click()); await sleep(2500); await shot(p, '10-map-below'); say('map', await p.evaluate(() => `${menu.open} ${menu.screen}`), 'still below', await at());
  await enter(); say('after reload', await at(), 'below', await p.evaluate(() => JSON.stringify(walk.below ?? null)));
  await goDown(); await look('x', { x: 10001.2, y: 0, z: .1, look: [10010, 0, -1] }); await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e');
  if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never came up'); await sleep(1000); await shot(p, '11-up-again'); say('up after ms', await p.evaluate(() => window.metroTook), await at(), 'long frames', await p.evaluate(() => JSON.stringify(__g.map(g => g[1]))));
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
