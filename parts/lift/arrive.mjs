// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// How long the walk stands still while the lift and Carmo arrive: from outside their reach into Rua Augusta, then a look at the lift from its foot. Processor slowed 4 times.
//   python3 tools/slot.py --web node parts/lift/arrive.mjs [--with parts/lift/near.js=parts/lift/cache/near.before.js]...
// --places cristo_rei: control, the same jumps with nothing arriving (that place is kilometres away). --slow 1: processor at full speed. --profile: which functions the arrival spends its time in
// --with: serve another file (code or .glb) in place of one. Compare runs made right after each other on the same Mac only.
import { spawn } from 'node:child_process'; import { mkdtempSync, readFileSync, rmSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { with: { type: 'string', multiple: true, default: [] }, places: { type: 'string', default: 'lift,carmo' }, slow: { type: 'string', default: '4' }, profile: { type: 'boolean', default: false } } }), root = new URL('../..', import.meta.url).pathname;
const swap = Object.fromEntries(o.with.map(w => w.split('=')).map(([a, b]) => ['/' + a, readFileSync(root + b)])); swap['/app/places.json'] = '[]';      // only the two asked for in the address: at most two places are whole at once
const port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'arrive-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: root, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1280,800', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { sock.onopen = r; });
  let id = 0; const wait = new Map(), errors = [];
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Fetch.requestPaused') { const body = swap[new URL(m.params.request.url).pathname]; cmd('Fetch.fulfillRequest', { requestId: m.params.requestId, responseCode: 200, responseHeaders: [{ name: 'Content-Type', value: /\.js$/.test(m.params.request.url.split('?')[0]) ? 'text/javascript' : 'application/octet-stream' }], body: Buffer.from(body).toString('base64') }); } if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const until = async (what, e, s) => { for (const t0 = Date.now(); !(await run(e)); await sleep(300)) if (Date.now() - t0 > s * 1000) throw new Error(`${what} not after ${s} s: ${errors.join('\n').slice(0, 1500)}`); };
  for (const d of ['Runtime', 'Page', 'Network']) await cmd(d + '.enable'); await cmd('Network.setCacheDisabled', { cacheDisabled: true });
  if (Object.keys(swap).length) await cmd('Fetch.enable', { patterns: Object.keys(swap).map(p => ({ urlPattern: `*${p}*` })) });
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${o.places}` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  const spot = 'city.square.town.spots', at = (x, y, u, v, up = 0) => `{ const z = city.square.town.ground(${x}, ${y}) - city.square.town.drop(${y}) + 1.62; city.setCamera({ pos: [${x}, ${y}, z], look: [${u}, ${v}, z + ${up}] }); }`;
  await run(at(33, -400, 33, -300)); await until('light versions', `${spot}.all.every(p => p.up || p.d > 400) && !${spot}.busy`, 90); await sleep(8000);
  if (await run(`${spot}.all.some(p => p.full)`)) throw new Error('a place is whole already: start farther away');
  await cmd('Emulation.setCPUThrottlingRate', { rate: +o.slow }); await sleep(2000);
  await run(`window.stood = []; { let was = performance.now(), t0 = was; const f = now => { const d = performance.now() - was; was = performance.now(); if (d > 100) stood.push([Math.round(was - t0), Math.round(d), ${spot}.all.filter(p => p.full).map(p => p.folder).join('+') || '-']); window.beat = requestAnimationFrame(f); }; window.beat = requestAnimationFrame(f); }`);
  const report = async what => { const s = await run('stood.splice(0)'); console.log(what.padEnd(26), 'stops over 100 ms:', String(s.length).padStart(3), ' longest', String(Math.max(0, ...s.map(x => x[1]))).padStart(5), 'ms  together', (s.reduce((a, x) => a + x[1], 0) / 1000).toFixed(2), 's ', s.filter(x => x[1] > 250).map(x => `${(x[0] / 1000).toFixed(1)}s:${x[1]}(${x[2]})`).join(' ')); };
  await sleep(6000); await report('at rest, before');
  if (o.profile) { await cmd('Profiler.enable'); await cmd('Profiler.start'); }
  await run(at(33, -200, 33, -300)); const near = o.places.includes('lift'); if (near) await until('both whole', `${spot}.all.every(p => p.full)`, 200); await sleep(near ? 5000 : 15000); await report(near ? 'lift and Carmo arrive' : 'same jump, nothing arrives');
  if (o.profile) { const { profile: p } = (await cmd('Profiler.stop')).result, own = new Map(), by = new Map(p.nodes.map(n => [n.id, n])); p.samples.forEach((n, i) => own.set(n, (own.get(n) ?? 0) + p.timeDeltas[i] / 1000)); const sum = new Map(); for (const [n, ms] of own) { const c = by.get(n).callFrame, k = `${c.functionName || '(nameless)'} ${c.url.split('/').slice(-2).join('/')}:${c.lineNumber + 1}`; sum.set(k, (sum.get(k) ?? 0) + ms); } for (const [k, ms] of [...sum].sort((a, b) => b[1] - a[1]).slice(0, 16)) console.log(String(Math.round(ms)).padStart(8), 'ms ', k); }
  await run(at(-22, -178.5, -58, -178.5, 14)); await sleep(6000); await report('first look at the lift');
  await run(at(-180, -165, -160, -150, 6)); await sleep(6000); await report('first look at Carmo');
  if (errors.length) throw new Error(errors.join('\n').slice(0, 2000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
