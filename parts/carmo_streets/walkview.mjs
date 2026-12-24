// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our place in the real walk (/city/?places=carmo_streets): the page to judge colours in, CONTRACT.md. Frame taken from parts/ccb/walkview.mjs.
// python3 tools/slot.py --pics node parts/carmo_streets/walkview.mjs --out <folder> [--only a,b] [--cams <file.json>] [--next] [--light]      pictures of cams.json
// python3 tools/slot.py --pics node parts/carmo_streets/walkview.mjs --eval <file.js>          runs it in the page, prints the answer
// python3 tools/slot.py --web  node parts/carmo_streets/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
import { spawn } from 'node:child_process'; import { existsSync, mkdirSync, readdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, cams: { type: 'string' }, walk: { type: 'boolean' }, next: { type: 'boolean' }, root: { type: 'string', default: '.' }, light: { type: 'boolean' }, eval: { type: 'string' }, places: { type: 'string', default: 'carmo_streets' },  res: { type: 'string', default: '1280x853' } } });
const cams = Object.entries(JSON.parse(readFileSync(o.cams ?? new URL('cams.json', import.meta.url)))).filter(c => !o.only || o.only.split(',').includes(c[0]));
// name: [x, y, look x, look y, seconds, metres it must get]
const ROUTES = { 'Rossio into the mouth': [-44, -95, -60, -96, 9, 9], 'up from the mouth': [-55.5, -103, -66, -133, 12, 14], 'past the two shops': [-72.5, -139.5, -76.3, -150.5, 8, 8], 'under the walkway': [-78, -166, -83.6, -182, 12, 12], 'lift steps to the street': [-70, -173.6, -84, -173.6, 9, 9], 'upper street': [-96, -219, -108, -254, 12, 14], 'into Rua Garrett': [-114, -272, -121, -292, 14, 14], 'back down': [-116, -278, -104, -243, 12, 14], 'to Rua 1 de Dezembro': [-73.5, -95, -73.5, -80, 9, 9] };
const root = new URL('../..', import.meta.url).pathname, places = o.places === 'all' ? readdirSync(join(root, 'parts')).filter(n => existsSync(join(root, 'parts', n, 'place.json'))).join() : o.places;      // --places all: walking gaps are only real with the neighbours there
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'carmo-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: join(new URL('../..', import.meta.url).pathname, o.root), stdio: 'ignore' });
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
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${places}${o.next ? '&next' : ''}` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await run(`city.setCamera({ pos: [-58, -107, 1.9], look: [-70, -140, 5], mm: 24 })`); const t0 = Date.now(); await until('our place', 'city.square.town.spots.all.find(p => p.folder === "carmo_streets")?.' + (o.light ? 'up != null' : 'full === true'), 90); if (o.light) { await sleep(4000); await run('city.square.town.spots.all.find(p => p.folder === "carmo_streets").up.light()'); } console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8')), null, 1));
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await run(`city.setCamera({ pos: [${x}, ${y}, ${(z ?? 0) + 1.62} - city.square.town.drop(${y})], look: [${u}, ${v}, ${(z ?? 0) + 1.62} - city.square.town.drop(${y})] })`); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); if (!(d >= far)) bad++;
      console.log(d >= far ? 'ok   ' : 'STUCK', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await run(`{ const down = v => [v[0], v[1], v[2] - city.square.town.drop(${pos[1]})]; city.setCamera({ pos: down(${JSON.stringify(pos)}), look: down(${JSON.stringify(look)}), mm: ${mm} }); }`);
      await sleep(2600); for (let i = 0, still = 0; i < 60 && still < 3; i++) { still = await run('(city.square.pictures?.() ?? city.square.square?.pictures())?.waiting ?? 0') ? 0 : still + 1; await sleep(500); }      // the sharp pictures come one by one after a jump
      // above: the page leans the street, south of Rossio it draws the camera lower than told
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
