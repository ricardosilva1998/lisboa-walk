// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The version after r35: coming up at the open end, the metro's sign on the map, no loading job left behind, the bus's sign, the line for who holds up a tram. ROOT=<site folder, absolute> OUT=<folder> python3 tools/slot.py --pics node parts/metro_trial/after.mjs
import './macbook.mjs';      // CHROME: draws on the MacBook
import { open, until, sleep, shot, URL0 } from '../sky/usability/lib.mjs';
const { b, p } = await open(); let bad = 0; const say = (...a) => console.log(...a), test = (ok, ...a) => { if (!ok) bad++; say(ok ? 'good' : 'BAD ', ...a); };
const at = () => p.evaluate(() => walk.at().map(v => +v.toFixed(2))), hint = () => p.evaluate(() => document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('.hud')?.innerText?.replace(/\s+/g, ' ') ?? ''), left = () => p.errs.filter(e => /landing without/.test(e)).length;
const enter = async () => { await p.goto(URL0, { waitUntil: 'commit' }); if (await until(p, () => window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'), 90000) < 0) throw new Error('no start screen'); await p.evaluate(() => document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()); if (await until(p, () => !menu.open, 90000) < 0) throw new Error('never landed'); };
const trip = async () => { await p.evaluate(() => { delete window.metroTook; }); await p.keyboard.press('e'); if (await until(p, () => window.metroTook !== undefined, 60000) < 0) throw new Error('E did nothing: ' + await hint()); await sleep(1200); };
try {
  await p.setViewportSize({ width: 1280, height: 800 }); await enter(); await p.keyboard.press('Enter'); await p.evaluate(() => localStorage.setItem('lisboa', JSON.stringify({ ...JSON.parse(localStorage.getItem('lisboa') ?? '{}'), hints: false }))); await enter(); await sleep(1500);
  if (!process.env.ONLY || process.env.ONLY === 'metro') {
    // the sign on the map: put there as the menu does it
    await p.keyboard.press('m'); await sleep(2000); await p.evaluate(() => menu.drop({ ...walk.metro, z: 0, name: 'Metro', stop: 'metro' })); await until(p, () => !menu.open && !menu.flight, 60000); await sleep(1500); say('by a click at the sign\'s place', await at()); await shot(p, 'a1-by-map');
    await p.evaluate(() => walk.land({ ...walk.metro })); await sleep(1500); await shot(p, 'a2-stair'); say('at the stair', await at(), await hint()); test(/go down to the metro/.test(await hint()), 'the line of E at the stair');
    await trip(); test(await p.evaluate(() => !!walk.below), 'below'); await trip(); test(await p.evaluate(() => !walk.below), 'up', await at()); await shot(p, 'a3-up'); await sleep(2500); await shot(p, 'a4-up-later');
    // forwards out of the place where one lands: nothing in the way
    const from = await at(); await p.keyboard.down('w'); await sleep(2500); await p.keyboard.up('w'); const to = await at(); test(Math.hypot(to[0] - from[0], to[1] - from[1]) > 2.5, 'walks straight on', to);
    const was = left(); await sleep(62000); await p.keyboard.press('m'); await sleep(6000); await shot(p, 'a5-map'); test(left() === was, '"landing without" after the next map opening:', left() - was); await p.keyboard.press('Escape'); await sleep(1500); if (await p.evaluate(() => menu.open)) { await p.keyboard.press('Escape'); await sleep(1500); }
  }
  if (!process.env.ONLY || process.env.ONLY === 'traffic') {
    const V = `window.city.square.town.spots.all.find(q => q.folder === 'vehicles').up`;
await p.evaluate(() => walk.land({ x: 38.2, y: -22, look: [30, -14, 2.4] })); await until(p, `!!${V}`, 30000);
    // on the rails before a 28, until it waits
    for (const kind of ['28', 'b12']) { const o = await p.evaluate(`(() => { const u = ${V}, o = u.trams.filter(o => o.n === '${kind}' && o.t.stands === 0 && o.t.v > 2).find(o => { const T = o.T(), [x, y] = T.at(o.t.s + 25), g = walk.ground(x, y); return g && walk.spot(x, y); }); if (!o) return null; const T = o.T(), [x, y] = T.at(o.t.s + 25), [a, b] = T.at(o.t.s); walk.land({ x, y, look: [a, b, walk.ground(x, y).z + 1.6] }); window.__o = o; return { line: o.t.line, s: o.t.s, x, y }; })()`); if (!o) { test(false, 'no', kind, 'to stand before'); continue; }
      const w = await until(p, () => __o.t.waits > 4.6, 40000); { const h = await p.evaluate(`(() => { const h = ${V}.ride.held(...walk.at()); return h && { ...h, off: Math.hypot(h.at[0] - walk.at()[0], h.at[1] - walk.at()[1]) }; })()`); test(h?.off > 2 && h.off < 9 && !h.car, kind, 'held', JSON.stringify(h)); } say(kind, JSON.stringify(o), 'waited after', w, 'ms', await p.evaluate(() => JSON.stringify([__o.t.waits, __o.t.v, __o.d]))); const h = await hint(); await shot(p, 'c-' + kind); test(/Step aside, so that the \d+ can pass/.test(h), kind, 'line:', h);
      await p.evaluate(() => { const [u, v] = __o.u, [x, y] = walk.at(); for (const k of [3.2, -3.2]) if (walk.spot(x - v * k, y + u * k)) return walk.land({ x: x - v * k, y: y + u * k, look: [x, y] }); }); const g = await until(p, () => __o.t.v > .5 && !__o.t.waits, 15000); await sleep(400); test(g >= 0 && !/Step aside/.test(await hint()), kind, 'goes on after', g, 'ms, line gone'); }
  }
  if (!process.env.ONLY || process.env.ONLY === 'sign') {
    // a bus passes, nothing else moves: does the page's blend over time follow it (else its sign shows its text twice)? Before a visit below, and after it with a train left on its way out
    const V = `window.city.square.town.spots`, bus = `${V}.all.find(q => q.folder === 'vehicles').up.trams.find(o => o.n === 'b12' && o.car && o.p && o.t.v > 2 && Math.hypot(o.p[0] - 33, o.p[1] + 17) < 7)`;
    for (const when of ['before', 'after']) {
      if (when === 'after') { await p.evaluate(() => walk.land({ ...walk.metro })); await sleep(1500); await trip(); await p.evaluate(() => { metroTrains.clock = 46; }); await sleep(1500); say('a train moves below:', await p.evaluate(`!!${V}.mover`)); await trip(); }
      await p.evaluate(() => walk.land({ x: 38.5, y: -26, look: [32.7, -12, 2.6] })); await sleep(3000); const c = () => p.evaluate(() => window.metroTrains?.clock); const c0 = await c(); await sleep(2000); say(when, 'clock of the trains', c0, await c());
      if (await until(p, `(() => { const go = !!(${bus}); if (go && window.metroTrains && '${when}' === 'after') metroTrains.clock = 48; return go; })()`, 240000) < 0) { test(false, when, 'no bus came'); continue; } await sleep(300);      // a train leaves below at the very moment
      // at the moment its sign is drawn: is it marked, and does it stand where the page took its movement from?
      const drawn = await p.evaluate(`(async () => { const up = ${V}.all.find(q => q.folder === 'vehicles').up, o = ${bus}; if (!o) return null; let asked = null; const list = [], d = Object.getOwnPropertyDescriptor(up, 'mover'), signs = []; Object.defineProperty(up, 'mover', { configurable: true, get() { const m = d.get.call(up); asked = m === o.car.group.matrixWorld ? [m.elements[12], m.elements[14]] : null; return m; } });
        o.car.group.traverse(q => { if (q.isMesh && q.material.name === 'sign_side') { signs.push(q); q.onBeforeRender = () => { const e = o.car.group.matrixWorld.elements; list.push([o.car.frame.marks.value, asked ? Math.hypot(e[12] - asked[0], e[14] - asked[1]) : -1]); }; } }); await new Promise(r => setTimeout(r, 700)); Object.defineProperty(up, 'mover', d); for (const q of signs) q.onBeforeRender = () => {}; return { pictures: list.length, marked: list.filter(q => q[0]).length, notAsked: list.filter(q => q[1] < 0).length, off: +Math.max(...list.map(q => q[1])).toFixed(3) }; })()`);
      test(drawn && drawn.pictures && drawn.marked === drawn.pictures && !drawn.notAsked && drawn.off < .002, when, 'drawn', JSON.stringify(drawn));
      await shot(p, 's-' + when); const q = await p.evaluate(`(() => { const m = ${V}.mover, all = ${V}.all.find(q => q.folder === 'vehicles').up.trams, o = all.find(o => o.car && o.car.group.matrixWorld === m); return { follows: o ? o.t.line : m ? 'something else' : 'nothing', train: ${V}.all.find(q => /metro/.test(q.folder))?.up?.mover ? 'reported' : 'not reported' }; })()`); test(q.follows === '736' || q.follows === '759', when, JSON.stringify(q));
    }
  }
} catch (e) { bad++; say('STOPPED', String(e.message ?? e).slice(0, 300)); }
say('page errors', JSON.stringify([...new Set(p.errs.filter(e => !e.startsWith('NAV')))].slice(0, 8))); say(bad ? `${bad} BAD` : 'PASS'); await b.close(); process.exit(bad ? 1 : 0);
