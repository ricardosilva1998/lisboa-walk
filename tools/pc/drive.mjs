// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The car from Rossio to the river, measured in a real window like walk.mjs. Only what Node has built in; Windows or Mac:  node drive.mjs <stand|drive|walk> [name] [address]
// stand: 60 s beside the parked car · drive: in the car down Rua Áurea to the river, with W, S and the arrow keys · walk: the same way on foot (Rua Augusta, walk.mjs' way, has posts against cars)
// Opens a Chrome of its own (CHROME=path) with an empty profile in this folder, closes only that one, writes <name>.json and pictures into results/
// SWAP=folder: the online page with the files in that folder (.js, .glb, .css, .html) instead of its own; R.swapped names them. Without it, online: the page as it is, for "stand" and "walk" also without a car
// ARGS=--one --two: more arguments for Chrome
// shortcut: how Chrome is opened and spoken to is a copy from walk.mjs, so that the PC needs only this file; a repair there belongs here too
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

export const PARKED = [-23.6, 14], TOP = 45, WAY = [[-25, 6], [-27.6, -5], [-27.9, -40], [-28.2, -57], [-29.2, -66], [-30.4, -75.5], [-31.3, -79.5], [-33, -85], [-34.4, -90.5], [-35.4, -97], [-35.6, -110], [-37, -177.5], [-38.5, -252], [-40.2, -338.5], [-41.8, -419], [-43.2, -492.4], [-44.1, -535.6], [-45.1, -586.4], [-45.7, -619], [-45, -640], [-40, -656], [-28, -667], [0, -674], [28, -680], [50, -694], [61, -715], [62, -740], [62, -782]];
const { hypot, atan2, sin, cos, atan, abs, min, max, ceil, PI } = Math, wrap = a => atan2(sin(a), cos(a));
export const line = [WAY[0]]; for (let i = 1; i < WAY.length; i++) { const [a, b] = WAY[i - 1], [c, d] = WAY[i], n = ceil(hypot(c - a, d - b)); for (let k = 1; k <= n; k++) line.push([a + (c - a) * k / n, b + (d - b) * k / n]); }      // a point every metre
// which keys a driver holds at point i of the line (as drive/tour.js): [i, W, S, left, right]
export function keys([x, y, h, v, spin, wheel], i) {
  while (i < line.length - 1 && hypot(line[i][0] - x, line[i][1] - y) < 4 + abs(v) * .55) i++;
  const to = line[i], e = wrap(atan2(to[1] - y, to[0] - x) - h), turned = e - atan(wheel) * .7 - spin * .18; let bend = 0;
  for (let j = i, room = 0; j < line.length - 6 && room < v * v * .14 + 8; j++, room++) { const at = k => atan2(line[k + 5][1] - line[k][1], line[k + 5][0] - line[k][0]); bend = max(bend, abs(wrap(at(j) - at(max(0, j - 5)))) / max(1, room / 14)); }
  const want = max(12, TOP * (1 - min(.85, max(bend, abs(e)) * .9))) / 3.6;
  return [i, v < want, v > want * 1.25 + 1, turned > .045, turned < -.045];
}
export const there = ([x, y]) => hypot(line.at(-1)[0] - x, line.at(-1)[1] - y) < 8;

async function main() {
  const HERE = dirname(fileURLToPath(import.meta.url)), MODE = process.argv[2], NAME = (process.argv[3] ?? MODE + '1').replace(/[^\w-]/g, ''), URL0 = process.argv[4] ?? 'https://lisboa-walk-production.up.railway.app/menu/', OUT = join(HERE, 'results'), sleep = ms => new Promise(r => setTimeout(r, ms));
  if (!['stand', 'drive', 'walk'].includes(MODE)) { console.log('node drive.mjs <stand|drive|walk> [name] [address]'); process.exit(1); }
  const EXE = process.env.CHROME ?? (process.platform === 'win32' ? 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' : '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome');
  const TYPE = { js: 'text/javascript', glb: 'model/gltf-binary', css: 'text/css', html: 'text/html', json: 'application/json' }, SWAP = process.env.SWAP && resolve(HERE, process.env.SWAP), files = SWAP ? readdirSync(SWAP, { recursive: true }).map(f => String(f).replaceAll('\\', '/')).filter(f => TYPE[f.split('.').pop()]) : [];
  if (SWAP && !files.length) { console.log('nothing to swap in', SWAP); process.exit(1); }
  mkdirSync(OUT, { recursive: true }); const dir = mkdtempSync(join(HERE, 'profile-'));
  const chrome = spawn(EXE, ['--no-first-run', '--no-default-browser-check', '--window-position=0,0', '--window-size=1936,1168', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--remote-debugging-port=0', `--user-data-dir=${dir}`, ...(process.env.ARGS?.split(' ') ?? []), ...(process.env.HEADLESS ? ['--headless=new', '--use-angle=metal', '--enable-gpu'] : []), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const gone = new Promise(r => chrome.once('exit', r)), end = async code => { chrome.kill(); await Promise.race([gone, sleep(5000)]); await sleep(500); try { rmSync(dir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch { console.log('the profile folder could not be removed:', dir); } process.exit(code); };
  setTimeout(() => { console.log('STOPPED after 9 minutes'); end(1); }, 540000);
  try {
    const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.once('exit', () => rej(new Error('Chrome did not start: ' + s.slice(-300)))); setTimeout(() => rej(new Error('Chrome gave no address in 30 s')), 30000); });
    const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl), waiting = new Map(), errors = []; let id = 0;
    await new Promise(r => (sock.onopen = r)); sock.onclose = () => { console.log('Chrome went away'); end(3); };
    sock.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.method === 'Fetch.requestPaused') swap(m.params); waiting.get(m.id)?.(m); waiting.delete(m.id); if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).slice(0, 200)); };
    const cmd = (method, params = {}) => new Promise(r => { waiting.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
    const swapped = new Set(), swap = ({ requestId, request }) => { const f = new URL(request.url).pathname.slice(1).replace(/^$|\/$/, '$&index.html'); if (!files.includes(f)) return cmd('Fetch.continueRequest', { requestId }); swapped.add(f); return cmd('Fetch.fulfillRequest', { requestId, responseCode: 200, responseHeaders: [{ name: 'content-type', value: TYPE[f.split('.').pop()] }], body: readFileSync(join(SWAP, f)).toString('base64') }); };
    const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true, userGesture: true })).result; if (!r || r.exceptionDetails) throw new Error(r?.exceptionDetails?.exception?.description ?? 'no answer'); return r.result.value; };
    const KEY = { W: ['W', 'KeyW', 87], S: ['S', 'KeyS', 83], left: ['ArrowLeft', 'ArrowLeft', 37], right: ['ArrowRight', 'ArrowRight', 39], shift: ['Shift', 'ShiftLeft', 16], enter: ['Enter', 'Enter', 13] }, down = new Set();
    const press = async (k, on) => { if (on === down.has(k)) return; down[on ? 'add' : 'delete'](k); const [key, code, vk] = KEY[k]; await cmd('Input.dispatchKeyEvent', { type: on ? (k === 'enter' ? 'keyDown' : 'rawKeyDown') : 'keyUp', key, code, windowsVirtualKeyCode: vk, modifiers: down.has('shift') ? 8 : 0, ...(on && k === 'enter' ? { text: '\r' } : {}) }); };
    const shot = async n => writeFileSync(join(OUT, `${NAME}-${n}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 80 })).result.data, 'base64'));
    const until = async (e, s) => { const t = Date.now(); while (Date.now() - t < s * 1000) { if (await run(e).catch(() => false)) return (Date.now() - t) / 1000; await sleep(100); } throw new Error('waited in vain for ' + e); };
    for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
    // __p, __d: pauses and pictures since the last clearing, as in walk.mjs; the fifth number of a pause: programs on the graphics card. __q: every pause since the page opened; __car: when the car came, and whether the menu or the loading picture still covered the street
    await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `window.__long = []; try { new PerformanceObserver(l => { for (const e of l.getEntries()) if (e.duration > 90) __long.push([Math.round(e.startTime), Math.round(e.duration), ...e.scripts.filter(s => s.duration > 20).map(s => Math.round(s.duration) + ' ms ' + s.invoker.slice(0, 60) + ' ' + s.sourceURL.split('/').slice(-2).join('/') + ':' + s.sourceFunctionName)]); }).observe({ type: 'long-animation-frame' }); } catch {} performance.setResourceTimingBufferSize(9000); window.__d = []; window.__p = []; window.__q = []; window.__car = null; { let l = performance.now(); const t = n => { const g = n - l; __d.push(g); if (g > 50) { let w = null; try { w = walk.where(); } catch {} const p = [Math.round(l), Math.round(g), w && Math.round(w.x), w && Math.round(w.y), window.joined?.city?.renderer?.info?.programs?.length]; __p.push(p); __q.push(p); } try { if (!__car && window.walk?.car) __car = [Math.round(n), !!(menu.open || walk.covered)]; } catch {} l = n; requestAnimationFrame(t); }; requestAnimationFrame(t); }` });
    for (const f of (process.env.EXTRA ?? '').split(',').filter(Boolean)) await cmd('Page.addScriptToEvaluateOnNewDocument', { source: readFileSync(f, 'utf8') });      // cold.js: like a first visit
    if (files.length) await cmd('Fetch.enable', { patterns: files.map(f => ({ urlPattern: `*://${new URL(URL0).host}/${f.replace(/(^|\/)index\.html$/, '$1')}${/index\.html$/.test(f) ? '' : '*'}` })) });
    await cmd('Page.navigate', { url: URL0 }); const R = { name: NAME, mode: MODE, url: URL0, when: new Date().toISOString(), node: process.version };
    R.menu_s = await until(`!!(window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'))`, 180);
    await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').focus()`); await press('enter', true); await press('enter', false);
    R.play_to_square_s = await until('!menu.open', 180);
    R.card = await run(`(() => { const g = document.createElement('canvas').getContext('webgl2'), e = g?.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : null; })()`); R.window = await run('[innerWidth, innerHeight, devicePixelRatio]');
    // without: the longest pause outside Chrome's own check of the card, about 119 s after the page opens
    const stats = `(() => { const d = __d.slice(1).sort((a, b) => a - b), s = d.reduce((a, b) => a + b, 0), q = f => +d[Math.floor((d.length - 1) * f)].toFixed(1), over = m => d.filter(x => x > m).length, own = p => p[0] + p[1] > 116000 && p[0] < 122000; return { seconds: +(s / 1000).toFixed(1), pictures_a_second: +(d.length * 1000 / s).toFixed(1), median_ms: q(.5), p95_ms: q(.95), p99_ms: q(.99), longest_ms: q(1), over50: over(50), over100: over(100), over200: over(200), longest_without_116_to_122s: Math.max(0, ...__p.filter(p => !own(p)).map(p => p[1])), pauses: __p.slice() }; })()`, clear = '__d.length = 0; __p.length = 0';
    // the same 20 s for every run: the car comes in them, or came behind the menu
    await run(clear); await sleep(20000); R.first_20s = await run(stats); if (MODE === 'drive') await until('!!walk.car', 60);
    R.long = await run('__long.filter(e => e[0] > performance.now() - 26000)');      // what the page was busy with in pictures over 90 ms. A pause that is not here was the graphics card
    R.car = await run(`__car && { came_at_ms: __car[0], behind_the_menu: __car[1], longest_in_15s_ms: Math.max(0, ...__q.filter(p => p[0] + p[1] >= __car[0] && p[0] <= __car[0] + 15000).map(p => p[1])), pauses: __q.filter(p => p[0] + p[1] >= __car[0] && p[0] <= __car[0] + 15000) }`);
    const [x0, y0] = MODE === 'walk' ? WAY[0] : [PARKED[0] + 2.8, PARKED[1]], [lx, ly] = MODE === 'walk' ? WAY[2] : PARKED;
    await run(`walk.land({ x: ${x0}, y: ${y0}, look: [${lx}, ${ly}] }), 0`); await sleep(5000); await shot('1-beside');
    if (MODE === 'drive') { if (!await run('walk.car.enter()')) throw new Error('the car lets nobody in'); await sleep(2000); await shot('2-inside'); await sleep(1000); }
    await run(clear); const t0 = Date.now(); R.stuck = null;
    if (MODE === 'stand') await sleep(60000);
    if (MODE === 'drive') for (let i = 0, best = 0, when = Date.now(), moved = when, top = 0; ;) {
      const c = await run('(() => { const { car } = walk.car; return [car.p[0], car.p[1], car.heading(), car.speed, car.w[2], car.steer, walk.car.inside]; })()'); top = max(top, c[3]); R.top_kmh = Math.round(top * 3.6); if (there(c)) break;
      const [n, ...on] = keys(c, i); i = n; if (i > best) { best = i; when = Date.now(); } if (abs(c[3]) > .3) moved = Date.now(); if (!c[6] || Date.now() - when > 90000) { R.stuck = [...c.slice(0, 2).map(Math.round), i]; break; }
      // nose to nose with a tram each waits for the other: back a little and let it go, as a person would
      if (Date.now() - moved > 6000) { (R.gave_way ??= []).push(c.slice(0, 2).map(Math.round)); for (const k of ['W', 'left', 'right']) await press(k, false); await press('S', true); await sleep(3000); await press('S', false); await sleep(8000); moved = Date.now(); continue; }
      for (const [j, k] of ['W', 'S', 'left', 'right'].entries()) await press(k, on[j]); await sleep(15); }
    // on foot with Shift, turned like the mouse does
    if (MODE === 'walk') { await press('shift', true); for (const [x, y] of WAY.slice(1)) { let best = 1e9, when = Date.now(); while (true) { const w = await run('(() => { const w = walk.where(); return [w.x, w.y, w.dx, w.dy]; })()'), d = hypot(x - w[0], y - w[1]); if (d < 1.5) break; if (d < best - .3) { best = d; when = Date.now(); } if (Date.now() - when > 30000) { R.stuck = [...w.slice(0, 2).map(Math.round), x, y]; break; }
      const r = wrap(atan2(x - w[0], y - w[1]) - atan2(w[2], w[3])); await run(`city.renderer.domElement.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, buttons: 1, movementX: ${Math.round(max(-.25, min(.25, r)) / .0018)} })), 0`); await press('W', abs(r) < .7); await sleep(60); } if (R.stuck) break; } }
    R.run_s = Math.round((Date.now() - t0) / 1000); R.run = await run(stats); R.extra = await run('window.__extra ?? null'); R.long_run = await run('__long.slice(-40)'); for (const k of [...down]) await press(k, false);
    R.end = await run('(() => { const w = walk.where(); return [Math.round(w.x), Math.round(w.y)]; })()'); await shot('3-end'); R.loaded_MB = await run(`Math.round(performance.getEntriesByType('resource').reduce((a, e) => a + (e.encodedBodySize || 0), 0) / 1e6)`); R.errors = [...new Set(errors)].slice(0, 8);
    if (SWAP) { R.swapped = [...swapped]; R.not_asked_for = files.filter(f => !swapped.has(f)); }
    writeFileSync(join(OUT, NAME + '.json'), JSON.stringify(R, null, 1)); delete R.first_20s.pauses; R.run.pauses = R.run.pauses.filter(p => p[1] > 80); console.log(JSON.stringify(R)); sock.onclose = null; await end(R.stuck ? 2 : 0);
  } catch (e) { console.log('STOPPED:', String(e?.message ?? e).slice(0, 400)); await end(1); }
}
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
