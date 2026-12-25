// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What is fetched for the station and when, and the first way down on a slow line. After python3 build.py:
// OUT=$PWD/parts/metro_trial/cache/pics ROOT=$PWD/parts/metro_trial/cache/site python3 tools/slot.py --pics node parts/metro_trial/load.mjs
import { open, ready, until, sleep, shot, URL0 } from '../sky/usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => { const w = window.walk, a = w.at(); return JSON.stringify([+a[0].toFixed(1), +a[1].toFixed(1), +w.feet.toFixed(2)]); });
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); await p.mouse.click(640, 400); await sleep(800); };
const got = []; let stage = 'start';
p.on('requestfinished', async r => { const s = stage; try { got.push({ s, url: r.url().replace(/^https?:\/\/[^/]+\//, ''), n: (await r.sizes()).responseBodySize }); } catch {} });
const metro = u => /metro/i.test(u), sum = l => Math.round(l.reduce((a, c) => a + c.n, 0) / 1024);
try {
  await p.setViewportSize({ width: 1280, height: 800 }); await enter(); await sleep(4000);
  stage = 'walk'; await p.keyboard.press('Enter'); await p.evaluate(() => walk.land({ x: 40.4, y: -19.3, look: [40.4, -10, .2] })); await sleep(8000);
  for (const k of ['start', 'walk']) say(k, 'all', sum(got.filter(g => g.s === k)), 'kB, station files', JSON.stringify(got.filter(g => g.s === k && metro(g.url)).map(g => `${g.url} ${g.n}`)));
  const c = await p.context().newCDPSession(p); await c.send('Network.enable'); await c.send('Network.emulateNetworkConditions', { offline: false, latency: 60, downloadThroughput: 20e6 / 8, uploadThroughput: 5e6 / 8 });
  stage = 'down'; await p.evaluate(() => { delete window.metroTook; __g.length = 0; }); await p.keyboard.press('e');
  if (await until(p, () => window.metroTook !== undefined, 90000) < 0) throw new Error('never got down'); await sleep(2000);
  say('down, cold, 20 Mbit/s 60 ms: dark for ms', await p.evaluate(() => window.metroTook), 'longest frames', await p.evaluate(() => JSON.stringify(__g.map(g => g[1]))));
  say('down', sum(got.filter(g => g.s === 'down')), 'kB', JSON.stringify(got.filter(g => g.s === 'down').map(g => `${g.url} ${g.n}`).slice(0, 14)));
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8)));
await b.close(); process.exit(0);
