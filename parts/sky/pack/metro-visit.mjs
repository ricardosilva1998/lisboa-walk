// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/metro_trial/visit.mjs with the entrance taken from the page (walk.metro): it moved after that script was written
// One visit as a visitor makes it: down, along the platform, at the edge and the doors of a train, up again. After python3 build.py:
// OUT=$PWD/parts/metro_trial/cache/pics ROOT=$PWD/parts/metro_trial/cache/site python3 tools/slot.py --pics node parts/metro_trial/visit.mjs
import '../../metro_trial/macbook.mjs';      // CHROME: draws on the MacBook
import { open, ready, until, sleep, shot, URL0 } from '../usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => { const w = window.walk, a = w.at(); return JSON.stringify([+a[0].toFixed(1), +a[1].toFixed(1), +w.feet.toFixed(2)]); });
const walkTo = async (x, name, ms = 25000) => { await p.keyboard.down('Shift'); await p.keyboard.down('w'); const t = await until(p, x => walk.at()[0] > x, ms, x); await p.keyboard.up('w'); await p.keyboard.up('Shift'); say(name, t < 0 ? 'NOT reached' : 'reached', await at()); await sleep(400); await shot(p, name); };
const look = async (name, spot) => { await p.evaluate(s => walk.land(s), spot); await sleep(1200); await shot(p, name); };
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800); };
const goDown = async () => { await p.evaluate(() => walk.land(walk.metro)); await sleep(2500); await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never arrived'); await sleep(700); say('below after ms', await p.evaluate(() => window.metroTook), await at(), 'long frames', await p.evaluate(() => JSON.stringify(__g.map(g => g[1])))); };
try {
  await p.setViewportSize({ width: 1280, height: 800 }); await enter();
  await p.keyboard.press('Enter'); await p.evaluate(() => { const s = JSON.parse(localStorage.getItem('lisboa') ?? '{}'); localStorage.setItem('lisboa', JSON.stringify({ ...s, hints: false })); }); await enter();
  await look('v01-square', { x: 40.4, y: -9, look: [40.4, 0, 1.2] });
  await goDown(); await shot(p, 'v02-stair-top'); await walkTo(10016, 'v03-hall'); await walkTo(10040, 'v04-past-gates'); await walkTo(10056, 'v05-platform');
  const clock = t => p.evaluate(t => { metroTrains.clock = t; }, t), push = async (s) => { await p.keyboard.down('w'); await sleep(s); await p.keyboard.up('w'); await sleep(600); };
  const stand = async (name, spot) => { await p.evaluate(s => walk.land(s), spot); await sleep(900); say(name, 'at', await at()); };
  // the edge with no train, then both ends of the platform
  await clock(60); await stand('edge', { x: 10090, y: -1, z: -7.9, look: [10090, -12, -8.5] }); await push(4000); say('after walking at the track', await at()); await shot(p, 'v06-edge');
  await stand('far end', { x: 10146, y: 0, z: -7.9, look: [10170, 0, -7] }); await push(5000); say('after walking past the far end', await at()); await shot(p, 'v07-far-end');
  await stand('near end', { x: 10058, y: 1.5, z: -7.9, look: [10030, 1.5, -7] }); await push(5000); say('after walking back past the near end', await at()); await shot(p, 'v08-near-end');
  await stand('across', { x: 10095, y: -2, z: -7.9, look: [10097, -17, -7.4] }); await shot(p, 'v09-other-platform');
  // a train comes in, stands, leaves
  await stand('watch', { x: 10120, y: -1.2, z: -7.9, look: [10070, -5, -7] }); await clock(13); await sleep(700); await shot(p, 'v10-train-coming');
  await stand('at a door', { x: 10097, y: -1.4, z: -7.9, look: [10099, -6, -7.2] }); await clock(26); await sleep(900); await shot(p, 'v11-doors'); await push(3500); say('after walking at the train', await at()); await shot(p, 'v12-at-the-door');
  await stand('watch leaving', { x: 10075, y: -0.8, z: -7.9, look: [10125, -5, -7] }); await clock(46); await sleep(900); await shot(p, 'v13-leaving');
  await stand('up', { x: 10001.2, y: 0, z: .1, look: [10010, 0, -1] }); await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e');
  if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never came up'); await sleep(1500); await shot(p, 'v14-up-again'); say('up', await at());
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
