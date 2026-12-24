// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The tower in the real walk (/city/?places=torre_belem): the page to judge colours in, CONTRACT.md. From parts/maat/walkview.mjs.
// python3 tools/slot.py --pics node parts/torre_belem/walkview.mjs --out <folder> [--only a,b]      pictures of views.json (free views; photo views stand where the photo's camera stood, level)
// python3 tools/slot.py --web  node parts/torre_belem/walkview.mjs --eval <file.js>      asks the running page (the file's last expression). --root <folder>: another copy of the walk, e.g. the sky session's
// python3 tools/slot.py --web  node parts/torre_belem/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, eval: { type: 'string' }, root: { type: 'string', default: '.' }, res: { type: 'string', default: '1280x853' } } });
const T = -27.6 * Math.PI / 180, xy = (u, v) => [-7079.82 + u * Math.cos(T) - v * Math.sin(T), -264.03 + u * Math.sin(T) + v * Math.cos(T)], json = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));      // own frame of place.py
const solved = json('cams.json').cams, photo = n => { const { cam: [u, v, z, a, b, , lf], wh: [w] } = solved[n]; return [[u, v, z], [u + 10 * Math.cos(a) * Math.cos(b), v + 10 * Math.sin(a) * Math.cos(b), z + 10 * Math.sin(b)], 36 * Math.exp(lf) / w]; };
const cams = Object.entries(json('views.json')).filter(c => !o.only || o.only.split(',').includes(c[0])).map(([n, c]) => { const [e, l, mm] = c.length === 1 ? photo(c[0]) : c; return [n, [[...xy(e[0], e[1]), e[2]], [...xy(l[0], l[1]), l[2]], mm]]; });
// name: [u, v, look u, look v, seconds, metres it must get; below 0: metres it must not pass]
const ROUTES = Object.fromEntries(Object.entries({ 'over the footbridge': [42, 24, 28, 6.5, 8, 9], 'end of the footbridge': [24, 4.3, 13, 3.6, 8, 8], 'to the door': [11.3, 1, 11.3, -1.9, 4, 1.5], 'railing of the footbridge': [36, 16.5, 30, 21.3, 4, -1.3], 'down the steps': [.7, 56, .7, 40, 9, 9], 'over the sand to the tower': [0, 30, 0, 12, 9, 9], 'wall of the tower': [0, 12, 0, 0, 6, -6], 'west quay': [-45, 40, -52, 22, 8, 7], 'steps to the bridge': [40, 42, 46.5, 32, 8, 7] }).map(([n, [u, v, a, b, ...r]]) => [n, [...xy(u, v), ...xy(a, b), ...r]]));
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'belem-')), sleep = ms => new Promise(r => setTimeout(r, ms));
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
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=torre_belem` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await see([...xy(20, 50), -5], [...xy(0, 0), 4], 24); const t0 = Date.now(); await until('the tower', `city.square.town.spots.all.find(p => p.folder === 'torre_belem')?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await see([x, y, (z ?? -6) + 1.62], [u, v, (z ?? -6) + 1.62]); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); const good = far > 0 ? d >= far : d < -far; if (!good) bad++;
      console.log(good ? 'ok   ' : far > 0 ? 'STUCK' : 'PASSED', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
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
