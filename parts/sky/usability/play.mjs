// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// (owner)
// python3 tools/slot.py --web node <this file> [--url https://...] [--visit first|again|wait] [--shot folder]
//   no --url: the package in .public/site. first (default): empty cache, PLAY as soon as it can be clicked. again: same, on a second visit. wait: empty cache, 20 s in the menu, then PLAY.
//   Ends with 1 if a part of Rossio is missing when you land, or if the picture still changes afterwards. Look at the pictures too: a wrong picture that never changes is not found by this.
import { spawn } from 'node:child_process'; import { mkdirSync, readdirSync, rmSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
import { open, until, sleep, load } from './lib.mjs';
const arg = (n, d) => { const i = process.argv.indexOf('--' + n); return i < 0 ? d : process.argv[i + 1]; }, visit = arg('visit', 'first'), out = arg('shot', join(import.meta.dirname, 'shots', 'play-' + visit));
const LISBON = '.', PORT = 41000 + process.pid % 8000, server = arg('url') ? null : spawn('python3', ['tools/serve.py', PORT, LISBON + '/.public/site'], { cwd: LISBON, stdio: 'ignore' }), url = arg('url', `http://127.0.0.1:${PORT}`).replace(/\/$/, '') + '/menu/';
const PARTS = ['monument', 'south', 'west', 'east', 'north'], COLOUR = 14, BLOCKS = 3;      // a block (1/32 of the width) has changed when its mean colour moved by COLOUR of 255; BLOCKS of the 576 may do so (fountain, water)
let bad = 0, b; const must = (ok, text) => { console.log(ok ? 'ok  ' : 'BAD ', text); if (!ok) bad++; }, s = ms => (ms / 1000).toFixed(1) + ' s';
try {
  mkdirSync(out, { recursive: true }); for (const f of readdirSync(out)) if (/^after-[\d.]+s\.jpg$/.test(f)) rmSync(join(out, f)); console.log(url, visit, load()); if (server) await sleep(1000);
  let p; ({ b, p } = await open()); const table = await (await b.newContext()).newPage();      // a second page only to compare pictures
  await p.addInitScript(() => {      // in every frame: the camera while flying, and what stands at the first street frame
    const T = window.__t = { play: 0, land: 0, filled: 0, still: 0, parts: null }; let was = null, since = 0;
    const square = () => (window.city ?? window.joined?.city)?.square, have = () => [...square()?.loaded ?? []];
    const f = now => { requestAnimationFrame(f); const q = square(); if (q?.filled && !T.asked) { T.asked = true; q.filled.then(() => { T.filled = performance.now(); }); }
      if (!T.play || T.land) return; const e = window.far?.camera?.position, at = e && [e.x, e.y, e.z].map(v => v.toFixed(2)).join(); if (at !== was) { was = at; since = now; } T.still = Math.max(T.still, now - since);
      if (!window.menu.open) { T.land = performance.now(); T.parts = have(); T.detail = !!window.joined?.inside; } }; requestAnimationFrame(f); });
  const click = () => p.evaluate(() => { __g.length = 0; __t.play = performance.now(); document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click(); });
  const usable = async () => { await p.goto(url, { waitUntil: 'commit' }); const t = await until(p, () => window.menu?.open && menu.screen === 'start' && !!window.walk, 40000); if (t < 0) throw new Error('the menu never became usable'); return t; };
  let menu = await usable(); if (visit === 'again') { await until(p, () => __t.filled, 90000); menu = await usable(); } if (visit === 'wait') await sleep(20000);
  console.log('     menu usable after', s(menu)); await click();
  if (await until(p, () => __t.land, 90000) < 0) throw new Error('PLAY never landed');
  await p.evaluate(() => { document.querySelector('#lisboa-menu').style.opacity = 0; for (const o of document.querySelectorAll('.over')) o.style.opacity = 0; });      // names and hints come and go, only the city counts
  const shots = [], take = async () => {
    const at = await p.evaluate(() => performance.now() - __t.land), d = await p.screenshot({ type: 'jpeg', quality: 85, scale: 'css' }); writeFileSync(join(out, `after-${(at / 1000).toFixed(1).padStart(5, '0')}s.jpg`), d);
    shots.push([at, await table.evaluate(async d => { const i = new Image(); i.src = 'data:image/jpeg;base64,' + d; await i.decode(); const k = new OffscreenCanvas(32, 18).getContext('2d', { willReadFrequently: true }); k.imageSmoothingQuality = 'high'; k.drawImage(i, 0, 0, 32, 18); return [...k.getImageData(0, 0, 32, 18).data]; }, d.toString('base64'))]); };
  const differ = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 4) if (Math.max(...[0, 1, 2].map(j => Math.abs(a[i + j] - b[i + j]))) > COLOUR) n++; return n; };
  for (let i = 0; i <= 15; i++) { const next = Date.now() + 1000; await take(); await sleep(Math.max(0, next - Date.now())); }
  const early = shots.length, end = Date.now() + 60000; let calm = 0;      // then until three pictures in a row, 4 s apart, are the same: that is the finished square
  while (Date.now() < end && calm < 2) { await sleep(4000); await take(); calm = await p.evaluate(() => !!__t.filled) && differ(shots.at(-1)[1], shots.at(-2)[1]) <= BLOCKS ? calm + 1 : 0; }
  if (calm < 2) console.log('     the picture had not settled after 75 s'); const changed = shots.map(x => differ(x[1], shots.at(-1)[1]));
  const t = await p.evaluate(() => ({ ...__t, freeze: Math.max(0, ...__g.filter(g => g[0] < __t.land).map(g => g[1])), after: Math.max(0, ...__g.filter(g => g[0] >= __t.land).map(g => g[1])) }));
  const missing = PARTS.filter(n => !t.parts.includes(n)), worst = Math.max(...changed.slice(0, -1)), last = changed.slice(0, -1).findLastIndex(n => n > BLOCKS);
  console.log('     PLAY to street', s(t.land - t.play), '| longest freeze on the way', s(t.freeze), '| camera stood still at most', s(t.still), '| longest freeze after landing', s(t.after), '|', load());
  must(t.detail, 'you land in the detailed picture'); must(!missing.length, missing.length ? `parts of Rossio not there at the first street frame: ${missing.join(', ')}` : 'all parts of Rossio there at the first street frame');
  must(t.filled && t.filled <= t.land, t.filled ? `Rossio complete ${s(Math.abs(t.filled - t.land))} ${t.filled <= t.land ? 'before' : 'AFTER'} landing` : 'Rossio was never complete');
  must(worst <= BLOCKS, `the picture ${worst <= BLOCKS ? 'does not change' : `was still different ${s(shots[last][0])}`} after landing (changed blocks of 576 against the finished picture, one per second: ${changed.slice(0, early).join(' ')}, then every 4 s: ${changed.slice(early).join(' ')})`);
  must(!p.errs.some(e => e.startsWith('ERR')), 'no page errors ' + p.errs.filter(e => e.startsWith('ERR')).slice(0, 3).join(' | ')); console.log('     pictures:', out);
} catch (e) { must(false, e.message); } finally { await b?.close().catch(() => {}); server?.kill(); }
process.exit(bad ? 1 : 0);
