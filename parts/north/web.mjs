// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the theatre in the real browser page, one run for all views:
// python3 tools/slot.py --web node parts/north/web.mjs --out parts/north/cache/web [--views ramp,portico] [--parts north,road,calcada_square] [--res 1280x853]
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import assert from 'node:assert'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, views: { type: 'string', default: 'ramp,windows,plinth,portico,arcade,attic,front90' }, res: { type: 'string', default: '1280x853' }, parts: { type: 'string', default: 'north,road,calcada_square' }, glb: { type: 'string' } } });      // --glb parts/north/cache/x.glb: a trial file in place of part.glb; several with commas: one run for all, pictures 0-<view>, 1-<view>
const [W, H] = o.res.split('x').map(Number), root = '', port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'rossio-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: root, stdio: 'ignore' });
server.on('exit', () => { console.error(`port ${port} is taken: the page would come from another folder`); chrome.kill(); process.exit(1); });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => sock.onopen = r);
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id);
    if (m.method === 'Runtime.consoleAPICalled') { const t = m.params.args.map(a => a.value ?? a.description).join(' '); console.log(`[${m.params.type}]`, t); if (m.params.type === 'error') errors.push(t); }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text + ' ' + m.params.entry.url); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async expression => { const r = (await cmd('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await cmd('Network.enable'); await cmd('Network.setCacheDisabled', { cacheDisabled: true });
  const models = (o.glb ?? 'parts/north/part.glb').split(',');
  await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `const real = fetch, glb = new URLSearchParams(location.search).get('glb'); window.fetch = (u, q) => real(typeof u === 'string' ? u.replace('/parts/north/part.glb', '/' + glb) : u, q);` });
  for (const [k, glb] of models.entries()) {
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/?stats&glb=${glb}${o.parts && '&parts=' + o.parts}` });
  for (let i = 0; !(await run(`!!window.rossio?.ready && location.search.includes('glb=${glb}&') `)); i++) { if (errors.length || i > 240) throw new Error('page did not get ready: ' + errors.join('\n')); await sleep(500); }
  await run(`document.querySelectorAll('p').forEach(p => p.style.display = 'none')`);
  const V = { ramp: [[-12,70,1.7],[-11,94,1.2],80], windows: [[13,88,1.7],[14.3,99.6,3.2],50], steps: [[3.2,89.6,1.65],[.6,95,.9],28], corner60: [[6,-50,1.7],[.8,99.6,11],60], portico: [[29.4,80.3,1.75],[11,99.6,7.6],28.6],
    plinth: [[-26,95.5,1.7],[-28.5,99.6,2],28], arcade: [[-40,112,1.7],[-34,116,2.6],28], west2: [[-47.6,114,1.7],[-29.9,114.5,9],31.7], attic: [[-14,72,1.7],[-18,99.6,14],70], front90: [[-.8,9.8,1.75],[1.1,99.6,6.1],36.6], garland: [[20,88,1.7],[22,99.5,10.5],85], walk: [[21,95.5,1.7],[26,99.6,3],28], pavilion: [[14,84,1.7],[19,99.6,4.2],32], roof: [[-5,62,30],[-2,108,20],30], back: [[-6,160,1.7],[-10,129,7],30],
    lamp: [[24,83,1.7],[15.72,94.94,3.75],72], dots80: [[.8,16,1.7],[.8,94,13.5],75], wings80: [[-20,22,1.7],[-22,99.6,13],75], cols5: [[5.5,88.6,1.7],[2.4,94.6,8.5],24],
    far150: [[.8,-50,1.7],[.8,99.6,9],90], far200: [[.8,-100,1.7],[.8,99.6,9],120], wing20: [[20,79,1.7],[22,99.6,7],28], frieze20: [[-20,79,1.7],[-21,99.6,12.4],60], arcade4: [[-38.4,111,1.7],[-34,114,2.4],26], blocks4: [[12.6,89.6,1.7],[11.2,95,1],24], banner20: [[7,76,1.7],[1,95,7.6],36], wall3: [[21.5,96.4,1.7],[23.2,99.6,1.5],26], pier2: [[-36.6,112.2,1.7],[-34.1,112.4,1.7],30], capital: [[20.5,85,1.7],[19.7,99.4,11.1],260], colcap: [[4,84,1.7],[2.4,94.6,11.1],200], side20: [[-54,112,1.7],[-34,114,7],30], corner: [[-38.5,117.6,1.7],[-34,121.6,2.2],28] };
  mkdirSync(o.out, { recursive: true });
  for (const n of o.views.split(',')) { const [pos, look, mm] = V[n];
    await run(`rossio.setCamera(${JSON.stringify({ pos, look, mm })})`); await run('rossio.bench(40)'); await sleep(2500); const s = await run('rossio.stats()'); console.log(n, s.fps.toFixed(0), 'fps', (s.triangles / 1e6).toFixed(2), 'M tris', s.calls, 'calls');
    writeFileSync(join(o.out, (models.length > 1 ? k + '-' : '') + n + '.png'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
  }
  }
  assert.deepEqual(errors, []); ok = true; console.log('OK');
} finally { chrome.removeAllListeners('exit'); server.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
