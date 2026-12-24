// First visit and walk from Rossio to the river, measured in a real window. Only what Node has built in; Windows or Mac:  node walk.mjs [name] [address]
// Opens a Chrome of its own (CHROME=path) with an empty profile in this folder, closes only that one, writes <name>.json and pictures into results/
// SETUPS=1: also logs every drawing setup the card meets for the first time (setups.js beside this file); slower, so its times do not count
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const HERE = dirname(fileURLToPath(import.meta.url)), NAME = (process.argv[2] ?? 'run1').replace(/[^\w-]/g, ''), URL0 = process.argv[3] ?? 'https://lisboa-walk-production.up.railway.app/menu/', OUT = join(HERE, 'results');
const EXE = process.env.CHROME ?? (process.platform === 'win32' ? 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe' : '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome');
const sleep = ms => new Promise(r => setTimeout(r, ms)), WAY = [[24, -88], [36, -106], [35, -150], [32.6, -300], [27.3, -420], [27.3, -455], [27.5, -580], [26.5, -637], [25, -675], [52, -695], [62, -740], [62, -782]];
mkdirSync(OUT, { recursive: true }); const dir = mkdtempSync(join(HERE, 'profile-'));
const chrome = spawn(EXE, ['--no-first-run', '--no-default-browser-check', '--window-position=0,0', '--window-size=1936,1168', '--disable-background-timer-throttling', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--remote-debugging-port=0', `--user-data-dir=${dir}`, ...(process.env.HEADLESS ? ['--headless=new', '--use-angle=metal', '--enable-gpu'] : []), 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const gone = new Promise(r => chrome.once('exit', r)), end = async code => { chrome.kill(); await Promise.race([gone, sleep(5000)]); await sleep(500); try { rmSync(dir, { recursive: true, force: true, maxRetries: 10, retryDelay: 300 }); } catch { console.log('the profile folder could not be removed:', dir); } process.exit(code); };
setTimeout(() => { console.log('STOPPED after 8 minutes'); end(1); }, 480000);
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.once('exit', () => rej(new Error('Chrome did not start: ' + s.slice(-300)))); setTimeout(() => rej(new Error('Chrome gave no address in 30 s')), 30000); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl), waiting = new Map(), errors = []; let id = 0;
  await new Promise(r => (sock.onopen = r)); sock.onclose = () => { console.log('Chrome went away'); end(3); };
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); waiting.get(m.id)?.(m); waiting.delete(m.id); if (m.method === 'Runtime.exceptionThrown') errors.push((m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text).slice(0, 200)); };
  const cmd = (method, params = {}) => new Promise(r => { waiting.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true, userGesture: true })).result; if (!r || r.exceptionDetails) throw new Error(r?.exceptionDetails?.exception?.description ?? 'no answer'); return r.result.value; };
  const key = (type, key, code, vk, mod = 0) => cmd('Input.dispatchKeyEvent', { type, key, code, windowsVirtualKeyCode: vk, modifiers: mod, ...(key === 'Enter' && type === 'keyDown' ? { text: '\r' } : {}) });
  const shot = async n => writeFileSync(join(OUT, `${NAME}-${n}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 80 })).result.data, 'base64'));
  const until = async (e, s) => { const t = Date.now(); while (Date.now() - t < s * 1000) { if (await run(e).catch(() => false)) return (Date.now() - t) / 1000; await sleep(100); } throw new Error('waited in vain for ' + e); };
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `performance.setResourceTimingBufferSize(9000); window.__d = []; window.__p = []; { let l = performance.now(); const t = n => { const g = n - l; __d.push(g); if (g > 50) { let w = null; try { w = walk.where(); } catch {} __p.push([Math.round(l), Math.round(g), w && Math.round(w.x), w && Math.round(w.y)]); } l = n; requestAnimationFrame(t); }; requestAnimationFrame(t); }` });
  if (process.env.SETUPS) await cmd('Page.addScriptToEvaluateOnNewDocument', { source: readFileSync(join(HERE, 'setups.js'), 'utf8') });
  await cmd('Page.navigate', { url: URL0 }); const R = { name: NAME, url: URL0, when: new Date().toISOString(), node: process.version };
  R.menu_s = await until(`!!(window.menu?.open && menu.screen == 'start' && window.walk && !document.querySelector('.loading'))`, 180); await shot('1-menu');
  await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').focus()`); await key('keyDown', 'Enter', 'Enter', 13); await key('keyUp', 'Enter', 'Enter', 13);
  R.play_to_square_s = await until('!menu.open', 180); await shot('2-square');
  R.card = await run(`(() => { const g = document.createElement('canvas').getContext('webgl2'), e = g?.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : null; })()`); R.window = await run('[innerWidth, innerHeight, devicePixelRatio]');
  R.loaded_MB = await run(`Math.round(performance.getEntriesByType('resource').reduce((a, e) => a + (e.encodedBodySize || 0), 0) / 1e6)`);
  const stats = `(() => { const d = __d.slice(1).sort((a, b) => a - b), s = d.reduce((a, b) => a + b, 0), q = f => +d[Math.floor((d.length - 1) * f)].toFixed(1), over = m => d.filter(x => x > m).length; return { seconds: +(s / 1000).toFixed(1), pictures_a_second: +(d.length * 1000 / s).toFixed(1), median_ms: q(.5), p95_ms: q(.95), p99_ms: q(.99), longest_ms: q(1), over50: over(50), over100: over(100), over200: over(200), pauses: __p.slice() }; })()`, clear = '__d.length = 0; __p.length = 0';
  await run(clear); await sleep(3000); R.standing = await run(stats);
  // on foot with Shift, turned like the mouse does; stuck = no nearer for 5 s
  await run(clear); const t0 = Date.now(); let held = false, half = false; R.stuck = null; await key('rawKeyDown', 'Shift', 'ShiftLeft', 16, 8);
  for (const [x, y] of WAY) { let best = 1e9, when = Date.now(); while (true) { const w = await run('(() => { const w = walk.where(); return [w.x, w.y, w.dx, w.dy]; })()'), d = Math.hypot(x - w[0], y - w[1]); if (d < 1.5) break; if (d < best - .3) { best = d; when = Date.now(); } if (Date.now() - when > 5000) { R.stuck = [...w.slice(0, 2).map(Math.round), x, y]; break; }
    const a = Math.atan2(x - w[0], y - w[1]) - Math.atan2(w[2], w[3]), r = Math.atan2(Math.sin(a), Math.cos(a)); await run(`city.renderer.domElement.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, buttons: 1, movementX: ${Math.round(Math.max(-.25, Math.min(.25, r)) / .0018)} })), 0`);
    if (Math.abs(r) < .7 !== held) { held = !held; await key(held ? 'rawKeyDown' : 'keyUp', 'W', 'KeyW', 87, 8); } if (!half && w[1] < -400) { half = true; R.first_half = await run(stats); await shot('3-augusta'); } await sleep(60); } if (R.stuck) break; }
  if (held) await key('keyUp', 'W', 'KeyW', 87, 8); await key('keyUp', 'Shift', 'ShiftLeft', 16); R.walk_s = Math.round((Date.now() - t0) / 1000); R.walk = await run(stats); R.end = await run('(() => { const w = walk.where(); return [Math.round(w.x), Math.round(w.y)]; })()'); await shot('4-river'); R.errors = [...new Set(errors)].slice(0, 8);
  if (process.env.SETUPS) writeFileSync(join(OUT, NAME + '-setups.json'), JSON.stringify(await run('SETUPS')));
  writeFileSync(join(OUT, NAME + '.json'), JSON.stringify(R, null, 1)); delete R.first_half?.pauses; delete R.standing.pauses; R.walk.pauses = R.walk.pauses.filter(p => p[1] > 80); console.log(JSON.stringify(R)); sock.onclose = null; await end(R.stuck ? 2 : 0);
} catch (e) { console.log('STOPPED:', String(e?.message ?? e).slice(0, 400)); await end(1); }
