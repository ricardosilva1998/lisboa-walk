// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Down and up five times, with the trains: does anything pile up or stay behind? Run like shots.mjs.
import './macbook.mjs';      // CHROME: draws on the MacBook
import { open, until, sleep, shot, URL0 } from '../sky/usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a);
const trip = async () => { await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('the trip did not end'); await sleep(1500); return p.evaluate(() => `${window.metroTook} ms, long frames ${JSON.stringify(__g.map(g => g[1]))}`); };
const count = () => p.evaluate(() => { let n = 0; city.scenes.forEach(s => s.traverse(o => { if (o.isMesh && o.getWorldPosition(o.position.clone()).x > 9000) n++; })); const m = city.renderer.info.memory; return `meshes below ${n}, geometries ${m.geometries}, textures ${m.textures}`; });
try {
  await p.setViewportSize({ width: 1280, height: 800 });
  await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen');
  await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800);
  for (let i = 1; i <= +(process.env.TRIPS || 5); i++) {
    await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(2500);
    say(i, 'down', await trip(), '|', await count());
    await p.evaluate(() => walk.land({ x: 10070, y: 1.2, z: -7.9, look: [10110, -5, -7.2] })); await sleep(3000); if (i === 1) { await p.evaluate(() => { metroTrains.clock = 14; }); await sleep(800); await shot(p, `train-${i}`); }
    await p.evaluate(() => { __d.length = 0; }); await sleep(2000); say(i, 'fps', await p.evaluate(() => { const d = __d.slice(1); return Math.round(d.length * 1000 / d.reduce((a, c) => a + c, 0)); }), 'trains', await p.evaluate(() => !!window.metroTrains));
    await p.evaluate(() => walk.land({ x: 10001.2, y: 0, z: .1, look: [10010, 0, -1] })); await sleep(1200); say(i, 'up', await trip(), '|', await count());
  }
  await sleep(8000); say('8 s after the last way up', await count());
  // a place picked on the map while below: you are up, and the stair still takes you down
  await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(2000); await trip(); await p.keyboard.press('Escape'); await sleep(1200); await p.evaluate(() => menu.drop({ x: 40, y: -60 })); await until(p, () => !menu.open && !menu.flight, 60000); await sleep(1500);
  say('picked on the map:', await p.evaluate(() => JSON.stringify({ below: walk.below ?? null, at: walk.at().map(v => Math.round(v)), sign: [...document.body.children].some(e => e.textContent === 'Metro · Rossio' && !e.hidden) })));
  await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(2000); say('down again after it', await trip(), JSON.stringify(await p.evaluate(() => walk.at().map(v => Math.round(v)))));
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
