// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The docks in the real walk (/city/?places=docas): the page to judge colours in, CONTRACT.md. From parts/maat/walkview.mjs. Its river is still a flat stand-in; the real water: view.mjs --page city.html
// python3 tools/slot.py --pics node parts/docas/walkview.mjs --out <folder> [--only a,b]      pictures of views.json, or photo<number>
// python3 tools/slot.py --web  node parts/docas/walkview.mjs --eval <file.js>      asks the running page (the file's last expression). --root <folder>: another copy of the walk, e.g. the sky session's
// --places docas,bridge: more places up at once
// python3 tools/slot.py --web  node parts/docas/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, eval: { type: 'string' }, places: { type: 'string', default: 'docas' }, root: { type: 'string', default: '.' }, res: { type: 'string', default: '1280x853' } } });
const T = 5.7248 * Math.PI / 180, xy = (o, u) => [-3778.63 + u * Math.cos(T) + o * Math.sin(T), -436.114 + u * Math.sin(T) - o * Math.cos(T)], json = f => JSON.parse(readFileSync(new URL(f, import.meta.url)));      // row frame of build.py: o out to the water, u along the row
const solved = json('cameras.json').cameras, photo = n => { const { cam: [u, v, z0, yaw, pitch, , f] } = solved[n], z = z0 + (n === '37' ? 1.04 : 0); return { eye: [-v, u, z], look: [-v - 10 * Math.cos(yaw) * Math.cos(pitch), u + 10 * Math.sin(yaw) * Math.cos(pitch), z + 10 * Math.sin(pitch)], mm: 36 * f }; };
const views = json('views.json'), cams = (o.only ? o.only.split(',') : Object.keys(views)).map(n => { const c = n.startsWith('photo') ? photo(n.slice(5)) : views[n]; return [n, [[...xy(c.eye[0], c.eye[1]), c.eye[2]], [...xy(c.look[0], c.look[1]), c.look[2]], c.mm]]; });
// name: [o, u, look o, look u, seconds, metres it must get]
const ROUTES = Object.fromEntries(Object.entries({ 'promenade west to east': [6.9, 30, 6.9, 200, 12, 14], 'promenade, fast through the middle': [6.9, 120, 6.9, 240, 12, 14], 'into the city at the east end': [4, 250, 2, 300, 14, 16], 'out at the west end': [4, 6, 3, -40, 14, 14], 'terrace deck by the rail': [13.6, 60, 13.6, 100, 9, 3], 'gangway down to the pontoon': [13.9, 229.4, 21.5, 222, 9, 7], 'along the first pontoon': [21.3, 200, 21.3, 100, 14, 16], 'long pontoon': [49, 200, 49, 120, 14, 12], 'against a front (must stop)': [4, 60, -6, 60, 5, 2], 'over the edge of a pontoon (must stop)': [21.3, 150, 10, 150, 5, 0] }).map(([n, [a, b, c, d, ...r]]) => [n, [...xy(a, b), ...xy(c, d), ...r]]));
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'docas-')), sleep = ms => new Promise(r => setTimeout(r, ms));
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
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${o.places}` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await see([...xy(6.9, 100), -4.9], [...xy(6.9, 150), -4.9], 24); const t0 = Date.now(); await until('the places', `${JSON.stringify(o.places.split(','))}.every(f => city.square.town.spots.all.find(p => p.folder === f)?.full)`, 120); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, -4)?.z ?? null`);
      await see([x, y, (z ?? -6) + 1.62], [u, v, (z ?? -6) + 1.62]); await sleep(500); await run('gaps.length = 0');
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
