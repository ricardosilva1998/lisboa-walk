// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The quay edge in the real walk (/city/?places=...). SITE=far/cache/next: with the simple city's next build. Frame taken from parts/carmo_streets/walkview.mjs.
// python3 tools/slot.py --pics node parts/quay/walk.mjs [--out <folder>] [--only a,b] [--walk] [--places ...]      walks the routes and checks the floor where it meets the neighbours, then takes the pictures
import { spawn } from 'node:child_process'; import { existsSync, mkdirSync, readdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, cams: { type: 'string' }, walk: { type: 'boolean' }, cross: { type: 'boolean' }, nocross: { type: 'boolean' }, next: { type: 'boolean' }, light: { type: 'boolean' }, eval: { type: 'string' }, places: { type: 'string', default: 'quay,quay_east,sul_sueste,cebolas,comercio,terreiro_do_trigo' },  res: { type: 'string', default: '1280x853' } } });
const cams = Object.entries(JSON.parse(readFileSync(o.cams ?? new URL('cams.json', import.meta.url)))).filter(c => !o.only || o.only.split(',').includes(c[0]));
// name: [x, y, look x, look y, seconds, metres it must get; negative: at most that far, the water is in the way]
const ROUTES = { 'ferry station, west side': [109, -845, 110.6, -900, 14, 14], 'ferry station, along the water': [150, -922, 200, -922, 14, 14], 'dock, north side': [470, -829.6, 600, -806.1, 14, 14], 'east mole to its light': [600, -867, 540, -879, 14, 14], 'west mole': [424.3, -897.6, 454, -893.5, 14, 14], 'cruise quay': [800, -863.8, 1000, -804, 14, 14], 'corner at Santa Apolónia': [1600, -429.5, 1629, -411, 14, 14], 'into the river from the ferry station': [180, -922, 180, -960, 8, -4], 'into the dock': [560, -813.6, 566, -850, 8, -4], 'into the river from the mole': [600, -867, 596, -900, 8, -9], 'into the river, west mole root': [461.4, -892, 460.6, -900, 8, -6.5], 'into the river from the cruise quay': [800, -863.8, 811, -900, 8, -3] };
const root = new URL('../..', import.meta.url).pathname, places = o.places === 'all' ? readdirSync(join(root, 'parts')).filter(n => existsSync(join(root, 'parts', n, 'place.json'))).join() : o.places;      // --places all: walking gaps are only real with the neighbours there
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'quay-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port, process.env.SITE ?? '.'], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false, bad = 0;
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
  const go = async (x, y) => { await run(`city.setCamera({ pos: [${x}, ${y}, -4.9], look: [${x + 30}, ${y}, -5.5], mm: 24 })`); await until('our place', `['quay', 'quay_east'].every((n) => { const p = city.square.town.spots.all.find((p) => p.folder === n); return !p || p.up || p.d > 250; })`, 90); await sleep(1500); };
  await run(`window.gaps = []; window.worst = 0; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); worst = Math.max(worst, n - last); last = n; requestAnimationFrame(f); })(); }`);
  const pause = async (when) => console.log(`longest pause ${when}: ${Math.round(await run('{ const w = worst; worst = 0; w; }'))} ms`);      // limit: 250 ms more than in a run without the place
  await go(400, -840); console.log('ready'); await pause('while opening');
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8')), null, 1));
  if (o.walk || o.cross) {
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      if (o.cross) break;      // --cross: only over the border
      if (/cruise|Apol/.test(name) && !places.split(',').includes('quay_east')) continue;
      await go(x, y);
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await run(`city.setCamera({ pos: [${x}, ${y}, ${(z ?? 0) + 1.62} - city.square.town.drop(${y})], look: [${u}, ${v}, ${(z ?? 0) + 1.62} - city.square.town.drop(${y})] })`); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); const good = far > 0 ? d >= far : d <= -far; if (!good) bad++;
      console.log(good ? 'ok   ' : far > 0 ? 'STUCK' : 'FELL ', name.padEnd(38), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    // every 4 m along our outline on the land side: our floor and the neighbour's 30 cm apart
    for (const n of o.cross ? [] : ['quay', 'quay_east']) {
      const E = JSON.parse(readFileSync(join(root, 'parts', n, 'place.json'))).outline, P = []; for (let i = 0; i < E.length - 1; i++) { const [a, b] = [E[i], E[i + 1]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = 2; s < l; s += 4) P.push([a[0] + (b[0] - a[0]) * s / l, a[1] + (b[1] - a[1]) * s / l, (b[1] - a[1]) / l, (a[0] - b[0]) / l]); }
      const r = { met: 0, steps: [], alone: 0 }; let last = null;
      for (const [x, y, u, v] of P) { if (!last || Math.hypot(x - last[0], y - last[1]) > 60) { await go(x, y); last = [x, y]; }
        const z = await run(`[-.15, .15].map((d) => { const [x, y] = [${x} + ${u} * d, ${y} + ${v} * d]; return city.square.town.spots.ground(x, y, -5)?.z ?? null; })`);
        if (z.every((q) => q == null)) continue; if (z.some((q) => q == null)) { r.alone++; continue; } r.met++; if (Math.abs(z[0] - z[1]) > .05) r.steps.push([x, y, z[0] - z[1]].map((q) => +q.toFixed(2)).join(' ')); }
      console.log(n, `floor meets a neighbour's at ${r.met} points, no neighbour yet at ${r.alone}, steps over 5 cm: ${r.steps.length}`, r.steps.slice(0, 14).join(' | ')); }
    // across the land edge every 20 m, out of our place into whatever is really online behind it: how far one gets, the largest jump in height
    await run(`window.zs = []; (function f() { zs.push(city.me.z); requestAnimationFrame(f); })()`);
    for (const n of o.nocross ? [] : places.split(',').filter((n) => /^quay/.test(n))) {
      const E = JSON.parse(readFileSync(join(root, 'parts', n, 'place.json'))).outline, area = E.reduce((s, [x, y], i) => s + x * E[(i + 1) % E.length][1] - E[(i + 1) % E.length][0] * y, 0) > 0 ? 1 : -1, r = [0, 0]; let last = null;
      for (let i = 0; i < E.length; i++) { const [a, b] = [E[i], E[(i + 1) % E.length]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = (b[1] - a[1]) / l * area, v = (a[0] - b[0]) / l * area;      // u, v: outwards
        for (let s = Math.min(10, l / 2); s < l; s += 20) { const x = a[0] + (b[0] - a[0]) * s / l, y = a[1] + (b[1] - a[1]) * s / l, X = x - 1.2 * u, Y = y - 1.2 * v; if (!last || Math.hypot(x - last[0], y - last[1]) > 60) { await go(x, y); last = [x, y]; }
          const z = await run(`city.square.town.spots.ground(${X}, ${Y}, -5)?.z ?? null`); if (z == null || z < -8) continue;      // the water side of the outline
          await run(`city.setCamera({ pos: [${X}, ${Y}, ${z + 1.62} - city.square.town.drop(${Y})], look: [${X + 20 * u}, ${Y + 20 * v}, ${z + 1.62} - city.square.town.drop(${Y})] })`); await sleep(300); await run('zs.length = 0');
          const m = await run(`({ ...city.me })`), e = await run(`city.walk('f', 3)`), d = Math.hypot(e.x - m.x, e.y - m.y), [down, up] = await run('[Math.min(...zs) - zs[0], Math.max(...zs) - zs[0]]'), fell = down < -.6;      // the page's heights are shifted against the true ones and glide over a step: only the change from the start counts
          r[0]++; if (fell) bad++; if (d < 2.4) r[1]++; if (fell || down < -.12 || up > .12 || d < 2.4) console.log(fell ? 'FELL ' : d < 2.4 ? 'shut ' : 'step ', n, x.toFixed(0), y.toFixed(0), `${d.toFixed(1)} m, height ${z.toFixed(2)}, down ${down.toFixed(2)}, up ${up.toFixed(2)}`); } }
      console.log(n, `crossed at ${r[0]} points, shut (a wall, a house) at ${r[1]}`); }
    await pause('on all ways, jumps between them included');
    if (bad) console.log(`FAILED ${bad} routes`);
  }
  if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await go(pos[0], pos[1]);
      await run(`{ const down = v => [v[0], v[1], v[2] - city.square.town.drop(${pos[1]})]; city.setCamera({ pos: down(${JSON.stringify(pos)}), look: down(${JSON.stringify(look)}), mm: ${mm} }); }`);
      await sleep(2600); for (let i = 0, still = 0; i < 60 && still < 3; i++) { still = await run('(city.square.pictures?.() ?? city.square.square?.pictures())?.waiting ?? 0') ? 0 : still + 1; await sleep(500); }      // the sharp pictures come one by one after a jump
      // above: the page leans the street, south of Rossio it draws the camera lower than told
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = !bad;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
