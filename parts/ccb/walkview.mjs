// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our place in the real walk (/city/?places=ccb): the page to judge colours in, CONTRACT.md. Frame taken from view.mjs.
// python3 tools/slot.py --pics node parts/ccb/walkview.mjs --out <folder> [--only a,b]      pictures of cams.json
// python3 tools/slot.py --web  node parts/ccb/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, speed: { type: 'boolean' }, res: { type: 'string', default: '1280x853' } } });
const cams = Object.entries(JSON.parse(readFileSync(new URL('cams.json', import.meta.url)))).filter(c => !o.only || o.only.split(',').includes(c[0]));
// name: [x, y, look x, look y, seconds, metres it must get]
const ROUTES = { 'main entrance': [-6240, -69, -6300, -69, 9, 9], 'theatre flight': [-6308, -72.6, -6331, -72.6, 14, 20], 'theatre steps': [-6330, -70.05, -6346, -70.05, 10, 12], 'steps from the west': [-6344, -67.35, -6330, -67.35, 10, 11], 'court gate': [-6346, -69, -6400, -69, 8, 8], 'steps of the inner square': [-6284, -70, -6284, -76, 3, 2.5], 'down to the fountain': [-6168, -73, -6130, -73, 8, 8], 'tunnel stairs north': [-6153, -179.4, -6140, -179.4, 7, 6], 'tunnel': [-6143.7, -183, -6147.6, -223, 9, 9], 'stairs to the Padrão': [-6148, -227, -6160, -227, 8, 7], 'north to the Jerónimos': [-6115, 24, -6115, 60, 7, 7], 'west': [-6455, 0, -6500, 0, 7, 7], 'east': [-6020, -60, -5980, -60, 7, 7] };
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'ccb-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { sock.onopen = r; });
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const until = async (what, e, s) => { for (const t0 = Date.now(); !(await run(e)); await sleep(300)) if (Date.now() - t0 > s * 1000) throw new Error(`${what} not after ${s} s: ${errors.join('\n').slice(0, 1500)}`); };
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=ccb` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await run(`city.setCamera({ pos: [-6235, -69, -4.4], look: [-6260, -69, -3], mm: 24 })`); const t0 = Date.now(); await until('the CCB', `city.square.town.spots.all.find(p => p.folder === 'ccb')?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  const cut = await run(`(() => { let n = 0; const t = city.square.town; for (const s of new Set([city.scene, t.scene, t.far?.scene].filter(Boolean))) s.traverse(q => { if (q.name === 'far: land beyond the map') { q.visible = false; n++; } }); return n; })()`); console.log('sheets of coarse land hidden:', cut);      // the simple city's coarse land cuts through Belém until its real tiles are there (asked 00:35)
  if (o.speed) {      // the same views with the place and without it, one Chrome: what it adds, and frames a second (city.bench draws without waiting for the screen)
    const measure = async () => { const out = {}; for (const [name, [pos, look, mm]] of cams) { await run(`city.setCamera(${JSON.stringify({ pos, look, mm })})`); await sleep(2500); out[name] = await run('city.bench(90)'); } return out; };
    const on = await measure();
    await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?x` }); await sleep(1000); await until('page', '!!window.city?.ready', 90); await until('town', '!!window.city.square?.town?.spots', 90); await run(`city.setCamera({ pos: [-6235, -69, -4.4], look: [-6260, -69, -3], mm: 24 })`); await sleep(9000);
    await run(`for (const s of new Set([city.scene, city.square.town.scene, city.square.town.far?.scene].filter(Boolean))) s.traverse(q => { if (q.name === 'far: land beyond the map') q.visible = false; })`);
    const off = await measure(); let tri = 0, draws = 0, slow = 1e9;
    for (const [n, a] of Object.entries(on)) { const b = off[n], t = a.triangles - b.triangles, d = a.calls - b.calls, fps = 1000 / a.msPerFrame; tri = Math.max(tri, t); draws = Math.max(draws, d); slow = Math.min(slow, fps);
      console.log(n.padEnd(24), `added ${(t / 1e6).toFixed(2)} M, ${d} draws | ${fps.toFixed(0)} fps with, ${(1000 / b.msPerFrame).toFixed(0)} without | total ${(a.triangles / 1e6).toFixed(2)} M, ${a.calls} draws`); }
    console.log(`worst: ${(tri / 1e6).toFixed(2)} M triangles added, ${draws} draws added, ${slow.toFixed(0)} fps (${W}x${H})`);
  } else if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    const leaves = `(() => { const a = []; city.square.town.scene.traverse(o => { if (/^door\\d+_[ns]/.test(o.name) && !/^door/.test(o.parent.name)) a.push(Math.abs(o.position.z).toFixed(2)); }); return a.join(' '); })()`;
    for (const [n, x] of [['west', -6333]]) for (const [when, dx] of [['away', 12], ['near', 3]]) {
      const z = await run(`city.square.town.spots.ground(${x - dx}, -70, 90)?.z ?? -5`); await run(`city.setCamera({ pos: [${x - dx}, -70, ${z + 1.62}], look: [${x}, -70, ${z + 1.4}] })`); await sleep(1800);
      console.log('doors', n, when.padEnd(5), 'leaves slid', await run(leaves));
      if (o.out) { mkdirSync(o.out, { recursive: true }); writeFileSync(join(o.out, `door-${n}-${when}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 85 })).result.data, 'base64')); }
    }
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, ${name.startsWith('stairs') || name === 'tunnel' ? -9 : 90})?.z ?? null`);
      await run(`city.setCamera({ pos: [${x}, ${y}, ${(z ?? -6) + 1.62}], look: [${u}, ${v}, ${(z ?? -6) + 1.62}] })`); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); if (!(d >= far)) bad++;
      console.log(d >= far ? 'ok   ' : 'STUCK', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await run(`city.setCamera(${JSON.stringify({ pos, look, mm })})`); await sleep(2600);
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
