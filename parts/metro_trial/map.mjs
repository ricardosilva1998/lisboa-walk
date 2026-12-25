// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Leaving the station by the menu (a place on the map; Esc and Play) from the platform and from a train: is all of it left behind? After python3 build.py:
// OUT=$PWD/parts/metro_trial/cache/pics ROOT=$PWD/parts/metro_trial/cache/site python3 tools/slot.py --pics node parts/metro_trial/map.mjs
import './macbook.mjs';      // CHROME: draws on the MacBook
import { open, ready, until, sleep, shot, URL0 } from '../sky/usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => { const w = window.walk, a = w.at(); return JSON.stringify([+a[0].toFixed(1), +a[1].toFixed(1), +w.feet.toFixed(2)]); });
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800); };
// every sound of the page also goes to a meter
await p.addInitScript(() => { window.__an = []; const c = AudioNode.prototype.connect; AudioNode.prototype.connect = function (to, ...r) { if (to instanceof AudioDestinationNode) { const a = this.context.createAnalyser(); c.call(this, a); __an.push(a); } return c.call(this, to, ...r); }; });
const loud = async () => { let m = 0; for (let i = 0; i < 6; i++) { m = Math.max(m, await p.evaluate(() => Math.max(0, ...__an.map(a => { const d = new Float32Array(a.fftSize); a.getFloatTimeDomainData(d); return Math.sqrt(d.reduce((s, v) => s + v * v, 0) / d.length); })))); await sleep(150); } return +m.toFixed(4); };
const clock = t => p.evaluate(t => { metroTrains.clock = t; }, t), inside = () => p.evaluate(() => !!window.metroTrains?.rider);
const down = async () => { await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(2000); await p.evaluate(() => { delete window.metroTook; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('never got down'); await sleep(1200); };
const byDoor = async () => { await p.evaluate(() => walk.land({ x: 10097, y: -2.2, z: -7.9, look: [10097, -12, -6.6] })); await sleep(900); await clock(26); await sleep(900); };
try {
  await p.setViewportSize({ width: 960, height: 600 }); await enter(); await p.keyboard.press('Enter'); await p.evaluate(() => localStorage.setItem('lisboa', JSON.stringify({ ...JSON.parse(localStorage.getItem('lisboa') ?? '{}'), hints: false }))); await enter();
  for (const way of ['map', 'play']) for (const from of ['platform', 'standing', 'moving']) {
    const name = `${way}-${from}`; if (process.env.ONLY && process.env.ONLY !== name) continue; await down(); await byDoor();
    if (from !== 'platform') { await p.keyboard.press('e'); await sleep(1500); if (from === 'moving') { await clock(46); await sleep(2500); } } else { await clock(12); await sleep(1500); }
    const before = [await inside(), await loud()];
    await p.keyboard.press('Escape'); await sleep(1000);
    if (way === 'map') await p.evaluate(() => menu.drop({ x: 40, y: -60 })); else await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click());
    await until(p, () => !menu.open && !menu.flight, 60000); await sleep(2500); await shot(p, 'm-' + name);
    const after = await p.evaluate(() => ({ screen: menu.screen, below: walk.below ?? null, at: walk.at().map(v => Math.round(v)), eye: [city.camera.position.x, city.camera.position.y, -city.camera.position.z].map(v => Math.round(v)), sign: [...document.body.children].some(e => e.textContent === 'Metro · Rossio' && !e.hidden) }));
    say(name, 'before [in train, sound]', JSON.stringify(before), 'after', JSON.stringify(after), 'in train', await inside(), 'sound', await loud());
    await down(); await byDoor(); await p.keyboard.press('e'); await sleep(1500); const on = await inside(); await clock(52); await sleep(1000); await clock(125); await sleep(1500); await p.keyboard.press('e'); await sleep(1500);
    say(name, 'again: got on', on, 'got off', !(await inside()), JSON.stringify(await p.evaluate(() => walk.at().map(v => Math.round(v)))));
    await p.evaluate(() => walk.land({ x: 10001.2, y: 0, z: .1, look: [10010, 0, -1] })); await sleep(1000); await p.evaluate(() => { delete window.metroTook; }); await p.keyboard.press('e'); await until(p, () => window.metroTook !== undefined, 60000); await sleep(1000);
  }
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
