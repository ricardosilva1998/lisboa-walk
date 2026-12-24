// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our place in the real walk (/city/?places=cristo_rei): the page to judge colours in, CONTRACT.md. From parts/maat/walkview.mjs. Views and routes in the monument's own frame (shape.py), heights of the project.
// python3 tools/slot.py --pics node parts/cristo_rei/walkview.mjs --out <folder> [--only a,b]      pictures of views.json (free views; photo views stand where the photo's camera stood, level)
// python3 tools/slot.py --web  node parts/cristo_rei/walkview.mjs --eval <file.js>      asks the running page (the file's last expression). --root <folder>: another copy of the walk, e.g. the sky session's
// python3 tools/slot.py --web  node parts/cristo_rei/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
// python3 tools/slot.py --web  node parts/cristo_rei/walkview.mjs --speed                          frames per second, milliseconds a frame, triangles and draw calls of forecourt, platform, lawn and the view to the bridge
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, speed: { type: 'boolean' }, eval: { type: 'string' }, root: { type: 'string', default: '.' }, res: { type: 'string', default: '1280x853' } } });
const T = -18.1 * Math.PI / 180, xy = (u, v) => [-3853.1 + u * Math.cos(T) - v * Math.sin(T), -2850.9 + u * Math.sin(T) + v * Math.cos(T)];
const VIEWS = { lawn: [[4, 98, 103], [0, 20, 128], 20], north: [[0, 40, 104.6], [0, 0, 122], 20], edge: [[5.5, 41, 103.9], [2.6, 30, 103.1], 24], gravel: [[-20, -56, 103.0], [-45, -95, 100], 22], cliff: [[-150, 560, -4], [-60, 330, 38], 40], door: [[1, 21, 105.3], [0, 11, 107], 28], luke: [[17.5, 17.5, 105.2], [12.9, 12.9, 106], 50], olives: [[-24, 40, 104.4], [-31, 26, 104.5], 28], south: [[8, -70, 103.2], [0, -10, 125], 20], house: [[14, -120, 102.2], [4, -165, 106], 24],
  platform: [[-6.2, 6, 181.5], [6, -4, 182], 20], bridge: [[-5.5, 6, 181.9], [-900, 900, 60], 28], cacilhas: [[5.5, 6, 181.9], [900, 900, 60], 28], down: [[0, -7.9, 182.9], [0, -170, 100], 24], air: [[150, 150, 190], [0, 0, 150], 30] };
const cams = Object.entries(VIEWS).filter(c => !o.only || o.only.split(',').includes(c[0])).map(([n, [e, l, mm]]) => [n, [[...xy(e[0], e[1]), e[2]], [...xy(l[0], l[1]), l[2]], mm]]);
// name: [u, v, look u, look v, seconds, metres it must get]
const ROUTES = Object.fromEntries(Object.entries({ 'from the lawn to the door': [-6, 90, 0, 30, 9, 9], 'up the red path': [0, 48, 0, 12, 9, 9], 'round the base': [18, 18.5, -18, 18.5, 9, 9], 'down the south steps': [0, -30, 0, -50, 9, 9], 'to the pilgrims house': [20, -110, 20, -160, 9, 9], 'east car park': [60, 20, 100, 10, 9, 9] }).map(([n, [a, b, c, d, s, m]]) => [n, [...xy(a, b), ...xy(c, d), s, m]]));
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'cristo-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: resolve(new URL('../..', import.meta.url).pathname, o.root), stdio: 'ignore' });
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
  // city.setCamera counts heights from Rua Augusta's sloping page: down here true heights would put the eye under the ground
  const see = (pos, look, mm = 24) => run(`{ const t = city.square.town, f = ([x, y, z]) => [x, y, z - t.drop(${pos[1]})]; city.setCamera({ pos: f(${JSON.stringify(pos)}), look: f(${JSON.stringify(look)}), mm: ${mm} }); }`);
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=cristo_rei` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await see([...xy(4, 60), 103.4], [...xy(0, 0), 110], 24); const t0 = Date.now(); await until('Cristo Rei', `city.square.town.spots.all.find(p => p.folder === 'cristo_rei')?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  if (o.speed) for (const name of ['north', 'platform', 'lawn', 'bridge']) {
    await see(...cams.find(c => c[0] === name)[1]); await sleep(4000);
    const s = await run('city.stats()'), b = await run('city.bench(120)');
    console.log(name.padEnd(10), `${s.fps.toFixed(0)} fps, ${b.msPerFrame.toFixed(1)} ms a frame at full speed, ${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls, ${s.width} x ${s.height}`);
  }
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 108)?.z ?? null`);
      await see([x, y, (z ?? 102) + 1.62], [u, v, (z ?? 102) + 1.62]); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); if (!(d >= far)) bad++;
      console.log(d >= far ? 'ok   ' : 'STUCK', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await see(pos, look, mm); await sleep(2600);
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (errors.length) throw new Error([...new Map(errors.map(e => [e.split('\n')[0].slice(0, 80), e])).values()].map(e => e.slice(0, 1800)).join('\n---\n'));      // each kind once: a repeated one must not hide the others
  ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
