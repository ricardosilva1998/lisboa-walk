// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/metro_trial/up.mjs with the entrance taken from the page (walk.metro): it moved after that script was written
// The way up: what it waits for, and whether every way is open where one comes out. CHROME (the MacBook). After build.py.
import '../../metro_trial/macbook.mjs';
import { open, until, sleep, shot, URL0 } from '../usability/lib.mjs';
const { b, p } = await open(); const say = (...a) => console.log(...a), at = () => p.evaluate(() => walk.at().map(v => +v.toFixed(1)));
try {
  await p.setViewportSize({ width: 960, height: 600 });
  const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 120000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 120000) < 0) throw new Error('never landed'); await p.mouse.click(480, 300); await sleep(1000); };
  await enter(); await p.evaluate(() => localStorage.setItem('lisboa', JSON.stringify({ ...JSON.parse(localStorage.getItem('lisboa') ?? '{}'), hints: false }))); await enter(); await sleep(8000);
  for (const i of [1, 2]) {
    await p.evaluate(() => walk.land(walk.metro)); await sleep(3000); await p.evaluate(() => { delete window.metroTook; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 90000) < 0) throw new Error('never got down'); say(i, 'down ms', await p.evaluate(() => window.metroTook)); await sleep(i === 1 ? 4000 : 20000);
    await p.evaluate(() => { delete window.metroTook; window.__up = []; const t0 = performance.now(); const id = setInterval(() => { const j = walk.paused && walk.prepare(walk.metro.x, walk.metro.y); if (j) __up.push([Math.round(performance.now() - t0), j.what, +j.v.toFixed(2), +j.progress.toFixed(2), j.files]); if (window.metroTook !== undefined) clearInterval(id); }, 500); });
    await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 90000) < 0) throw new Error('never came up'); say(i, 'up ms', await p.evaluate(() => window.metroTook), 'waiting on', await p.evaluate(() => { const out = []; for (const r of __up) if (!out.length || out.at(-1)[1] !== r[1]) out.push(r); out.push(__up.at(-1)); return JSON.stringify(out); })); await p.evaluate(() => { __g.length = 0; }); const s = await at(); await p.keyboard.down('w'); await sleep(3000); await p.keyboard.up('w'); await sleep(3000); const e = await at(); say(i, 'straight ahead after coming up', Math.hypot(e[0] - s[0], e[1] - s[1]).toFixed(1), 'm; frames over 200 ms', await p.evaluate(() => JSON.stringify(__g.map(g => g[1])))); await shot(p, 'up-' + i);
  }
  const from = { x: 39, y: -6 }, ways = [];
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; await p.evaluate(([x, y, a]) => walk.land({ x, y, look: [x + 10 * Math.cos(a), y + 10 * Math.sin(a), 1.6] }), [from.x, from.y, a]); await sleep(600); const s = await at(); await p.keyboard.down('Shift'); await p.keyboard.down('w'); await sleep(3000); await p.keyboard.up('w'); await p.keyboard.up('Shift'); await sleep(300); const e = await at(); ways.push(`${k * 45}: ${Math.hypot(e[0] - s[0], e[1] - s[1]).toFixed(1)} m to ${e}`); }
  say('from', JSON.stringify(from), ways.join(' | '));
} catch (e) { say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 6)));
await b.close(); process.exit(0);
