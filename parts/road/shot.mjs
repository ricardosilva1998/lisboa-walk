// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Eye-height pictures of the road in the walk (/city/).   python3 tools/slot.py --pics node parts/road/shot.mjs [name,name] [--try]
// --try shows the test build parts/road/cache/part.glb in place of part.glb. Pictures go to parts/road/cache/walk/.
import { spawn } from 'node:child_process'; import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';

const CAMS = {      // [camera x, y, z], [look at x, y, z]
  west: [[-34.2, -66, 1.74], [-27, -40, 0]], stop: [[-33.9, -82, 1.74], [-27, -66, 0]], south: [[-16, -76, 1.74], [8, -80, 0]],
  southeast: [[10, -74, 1.74], [28, -90, 0]], betesga: [[38, -92.5, 1.74], [62, -98, 0]], east: [[35.8, -20, 1.74], [28, 10, 0]],
  north: [[18, 72, 1.74], [-12, 80, 0]], northwest: [[-20, 70, 1.74], [-40, 97, 0]], southwest: [[-33, -78, 1.74], [-36, -100, 0]],
  westzebra: [[-30, -14, 1.74], [-28, 4, 0]], westback: [[-30, 14, 1.74], [-28, -4, 0]], westnorth: [[-28, 30, 1.74], [-28, 60, 0]],
  nwseam: [[-28, 80, 1.74], [-40, 100, 0]], swmouth: [[-35, -86, 1.74], [-36, -105, 0]], betend: [[60, -96.5, 1.74], [80, -97, 0]],
  southkerb: [[2, -79.5, 1.62], [8, -83, 0]], eastkerb: [[31.5, -14, 1.62], [34.6, -8, 0]],
  cover: [[-29.2, -53.6, 1.62], [-27.2, -50.4, 0]], grate: [[-31, -47.6, 1.62], [-33.2, -45.4, 0]],
};
const want = process.argv[2] && !process.argv[2].startsWith('--') ? process.argv[2].split(',') : Object.keys(CAMS), test = process.argv.includes('--try');
const [W, H] = [1280, 800], root = new URL('../..', import.meta.url).pathname, out = join(root, 'parts/road/cache/walk'), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'road-')), sleep = ms => new Promise(r => setTimeout(r, ms));
mkdirSync(out, { recursive: true });
const server = spawn('python3', ['tools/serve.py', port], { cwd: root, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => sock.onopen = r);
  let id = 0, swapped = 0; const wait = new Map(), errors = [];
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id);
    if (m.method === 'Fetch.requestPaused') { swapped++; cmd('Fetch.continueRequest', { requestId: m.params.requestId, url: m.params.request.url.replace('/parts/road/part.glb', '/parts/road/cache/part.glb') }); }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const run = async expression => { const r = (await cmd('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  if (test) await cmd('Fetch.enable', { patterns: [{ urlPattern: '*/parts/road/part.glb*' }] });
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/` });
  for (let i = 0; !(await run('!!window.city?.square').catch(() => false)); i++) { if (errors.length || i > 240) throw new Error('Rossio did not load: ' + errors.join('\n')); await sleep(500); }
  await run('city.square.filled'); for (let i = 0; i < 60 && (i < 6 || await run('city.square.pictures().waiting')); i++) await sleep(500);
  await run(`document.querySelectorAll('body > :not(canvas)').forEach(e => e.style.display = 'none')`);
  for (const name of want) {
    const [pos, look] = CAMS[name]; await run(`city.setCamera(${JSON.stringify({ pos, look })})`); await sleep(2500);
    for (let i = 0; i < 20 && await run('city.square.pictures().waiting'); i++) await sleep(500);
    writeFileSync(join(out, `${test ? 'new' : 'now'}-${name}.png`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'png' })).result.data, 'base64')); console.log(name);
  }
  if (test && !swapped) throw new Error('the test build was never asked for');
  if (errors.length) console.log('errors:', errors.join('\n')); ok = true;
} finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
