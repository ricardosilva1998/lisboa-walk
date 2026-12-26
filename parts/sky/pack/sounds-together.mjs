// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// 11.6: car, fountain and steps together in the four settings of "Sounds". ROOT=<site folder> OUT=<folder>; CHROME from tools/slot.py
import { start, until, sleep, shot } from '../../../drive/cache/probe/start.mjs';
await start(async ({ p, say, fail }) => {
  await until(p, () => !!walk.car?.enter, 60000); await p.keyboard.press('w');
  await p.evaluate(async () => { const { ears } = await import('/menu/sounds.js'), { A, out } = ears.open(), m = A.createAnalyser(); m.fftSize = 32768; out.connect(m); const d = new Float32Array(m.fftSize); window.level = () => { if (A.state !== 'running') return -200; m.getFloatTimeDomainData(d); return 10 * Math.log10(d.reduce((s, v) => s + v * v, 0) / d.length + 1e-20); };
    window.fastest = 0; const spots = (window.city ?? joined.city).square.town.spots; window.slow = 0; setInterval(() => { const c = walk.car.car; if (walk.car.inside) { fastest = Math.max(fastest, c.speed * 3.6); if (spots.ahead(c.p[0], c.p[1], Math.cos(c.heading()), Math.sin(c.heading())) === false) slow += .1; } }, 100); });
  const menu = () => p.evaluate(() => { document.querySelector('#lisboa-menu').shadowRoot.querySelector('.open').click(); }), name = () => p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-set=sounds] i').textContent), lv = async () => +(await p.evaluate(() => level())).toFixed(1), got = {}; await sleep(9000);
  const foot = (x, y) => p.evaluate(([x, y]) => walk.land({ x, y, look: [.1, -50.5, 1.6] }), [x, y]);
  for (let k = 0; k < 4; k++) {
    const r = {}; await foot(11, -50.5); await sleep(2000); r.fountain = await lv(); await foot(20, 5); await sleep(2000); r.square = await lv(); await p.keyboard.down('w'); await sleep(2500); r.steps = await lv(); await p.keyboard.up('w');
    await foot(-20.8, 14); await p.evaluate(() => walk.car.place(-23.6, 14, -Math.PI / 2)); await sleep(1500); if (!await p.evaluate(() => walk.car.enter())) throw new Error('the car lets nobody in'); await p.evaluate(() => walk.car.place(-27.6, -20, -Math.PI / 2)); await sleep(1500); r.seat = await lv(); await p.keyboard.down('w'); await sleep(3500); r.car = await lv(); r.kmh = Math.round(await p.evaluate(() => walk.car.car.speed * 3.6)); await p.keyboard.up('w');
    await menu(); await sleep(900); r.menu = await lv(); const n = await name(); got[n] = r; say(n, JSON.stringify(r)); if (r.menu > -150) fail('not silent in the menu');
    await p.evaluate(() => { const r = document.querySelector('#lisboa-menu').shadowRoot; r.querySelector('[data-set=sounds]').turn(1); r.querySelector('.resume').click(); }); if (await until(p, () => !menu.open, 20000) < 0) fail('the menu stays'); await sleep(500); await p.keyboard.down('Space'); await sleep(2500); await p.keyboard.up('Space'); if (await p.evaluate(() => walk.car.inside)) { await p.keyboard.press('e'); await sleep(2500); } if (await p.evaluate(() => walk.car.inside)) fail('does not get out'); }
  say('fastest', await p.evaluate(() => fastest.toFixed(1)), 'slow seconds', await p.evaluate(() => slow.toFixed(1)));
  for (const q of ['fountain', 'steps', 'car']) { if (!(got.Off[q] < -120)) fail('Off is not silent: ' + q); if (!(got.Quiet[q] < got.Normal[q] - 4 && got.Normal[q] < got.Loud[q] - 2)) fail('not in order: ' + q); }
});
