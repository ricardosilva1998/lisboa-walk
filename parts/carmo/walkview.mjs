// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Carmo in the real walk (/city/?places=carmo,lift,carmo_streets). Frame from parts/carmo_streets/walkview.mjs.
// python3 tools/slot.py --pics node parts/carmo/walkview.mjs --out <folder> [--only a,b] [--light] [--places carmo]      pictures of data/views.json (true heights)
// python3 tools/slot.py --web  node parts/carmo/walkview.mjs --walk                                                      walks ROUTES as a visitor, then measures the speed
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, views: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, places: { type: 'string', default: 'carmo,lift,carmo_streets' }, light: { type: 'boolean' }, eval: { type: 'string' }, res: { type: 'string', default: '1280x853' } } });
const all = JSON.parse(readFileSync(o.views ?? new URL('data/views.json', import.meta.url))), cams = Object.entries(all).filter(c => c[0] !== '_early').filter(c => !o.only || o.only.split(',').includes(c[0]));
// name: points [x, y] to walk through; the first is where one is set down
const W3 = (u, v) => { const a = 7.85 * Math.PI / 180; return [-168.05 + u * Math.cos(a) - v * Math.sin(a), -153 + u * Math.sin(a) + v * Math.cos(a)]; }, HO = (p, q) => [-96.2 + .949 * p - .316 * q, -167.3 - .316 * p - .949 * q], // church and house frames of terrace.py
  UP = [W3(20, -19), W3(34, -19), W3(46, -27.5), W3(62, -28), HO(-.6, 6.25), HO(1., 6.25), HO(1., 1.1), HO(7., 1.07), HO(7.4, 2.6), HO(8.2, 5.2)], ROOF = [-86.0, -176.72], LIFT = [[-80.5, -176.85], [-74, -177.0], [-67.2, -177.2]];
const ROUTES = { 'square into the churchyard': [W3(-16, -19), W3(-4, -19), W3(20, -19)], 'churchyard to the square': [W3(12, -19), W3(-4, -19), W3(-15, -19)], 'along the front': [W3(-5, -30), W3(-5, -10), W3(-5, 10), W3(-5, 19)], 'from the door westwards': [W3(-3, -3), W3(-9, -3), W3(-14, -9), W3(-20, -9)], 'square to the roof terrace': [W3(-4, -19), ...UP], 'roof terrace to the lift': [HO(8.2, 5.2), ROOF, ...LIFT], 'lift to the square': [LIFT[2], LIFT[0], ROOF, ...UP.slice().reverse(), W3(-14, -19)], 'lower terrace': [[-91.6, -161.6], [-94.4, -161.6], [-94.4, -155.0], [-95.6, -154.4], [-95.6, -153.4], [-94.0, -153.2], [-93.8, -152.0], [-91.4, -152.0], [-90.2, -150.8], [-90.8, -148.2], [-88.6, -148.0], [-88.6, -145.2], [-86.8, -145.0], [-86.6, -143.4], [-88.8, -142.0], [-88.2, -140.4], [-89.4, -139.2], [-98.0, -137.6], [-97.2, -135.8], [-97.8, -134.6], [-99.6, -134.4], [-100.2, -130.0], [-101.4, -129.4], [-102.2, -126.2], [-96.4, -126.2], [-87.0, -124.6], [-85.8, -113.0]], 'square into the nave': [W3(-5, -2), W3(3, -2), W3(10, -2.6), W3(30, -3), W3(42, -3)], 'nave to the square': [W3(12, -3), W3(10, -3.8), W3(3, -3.8), W3(-6, -3.8)], 'under the walkway': [[-78, -166], [-83.6, -182]] };
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'carmo-')), sleep = ms => new Promise(r => setTimeout(r, ms));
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
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${o.places}` });
  if (all._early) await cmd('Emulation.setCPUThrottlingRate', { rate: all._early.cpu ?? 1 }); await until('page', '!!window.city?.ready', 90);
  const early = all._early; if (early) {      // the first minute after landing: { cpu, at: [seconds], probe: file, views }
    mkdirSync(o.out, { recursive: true }); await cmd('Emulation.setCPUThrottlingRate', { rate: early.cpu ?? 1 }); const from = Date.now(), look = readFileSync(early.probe, 'utf8');
    for (const s of early.at) for (const [name, [pos, to, mm, first]] of Object.entries(early.views)) {
      await run(`city.setCamera(${JSON.stringify({ pos, look: to, mm })})`); await sleep(Math.max(700, s * 1000 - (Date.now() - from))); if (first) { await run(first); await sleep(900); } console.log('early', name, ((Date.now() - from) / 1000).toFixed(0) + ' s', JSON.stringify(await run(look)));
      writeFileSync(join(o.out, `early-${name}-${s}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
    await cmd('Emulation.setCPUThrottlingRate', { rate: 1 });
    for (const [name, [pos, to, mm, first]] of Object.entries(early.late ?? {})) {      // and once everything has loaded
      await until('Rossio', 'city.loading?.whole === true', 180); await run(`city.setCamera(${JSON.stringify({ pos, look: to, mm })})`); await sleep(6000); if (first) { await run(first); await sleep(1500); } console.log('late', name, JSON.stringify(await run(look)));
      writeFileSync(join(o.out, `late-${name}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (!early || cams.length) {
  await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await run(`city.setCamera({ pos: [-172, -170, 32], look: [-150, -150, 34], mm: 24 })`); const t0 = Date.now(); await until('our place', 'city.square.town.spots.all.find(p => p.folder === "carmo")?.' + (o.light ? 'up != null' : 'full === true'), 90); if (o.light) { await sleep(4000); await run('city.square.town.spots.all.find(p => p.folder === "carmo").up.light()'); } console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8')), null, 1));
  if (o.walk) {
    let bad = 0;
    await run(`window.go = async points => { const c = city, drop = y => c.square.town.drop(y), t = c.square.town, z = t.spots.ground(...points[0], 90)?.z ?? t.ground(...points[0]), cam = (x, y, z, to) => c.setCamera({ pos: [x, y, z + 1.62], look: [...to, z + 1.62] }); cam(...points[0], z - drop(points[0][1]), points[1]); await new Promise(r => setTimeout(r, 400));
      const log = []; for (const p of points.slice(1)) { let d = 1e9, still = 0; while ((d = Math.hypot(p[0] - c.me.x, p[1] - c.me.y)) > .2 && still < 12) { cam(c.me.x, c.me.y, c.me.z, p); await c.walk('f', Math.min(2, Math.max(.25, (d - .1) / 1.5))); still = d - Math.hypot(p[0] - c.me.x, p[1] - c.me.y) < .05 ? still + 1 : 0; } log.push([d <= .2, c.me.x, c.me.y, c.me.z + drop(c.me.y)]); if (d > .2) break; } return log; }`);
    for (const [name, points] of Object.entries(ROUTES).filter(([n]) => !o.only || n.includes(o.only))) { const log = await run(`go(${JSON.stringify(points)})`), end = log.at(-1), good = end[0] && log.length === points.length - 1; if (!good) bad++; console.log(good ? 'ok   ' : 'STUCK', name.padEnd(28), 'heights', log.map(l => l[3].toFixed(2)).join(' '), 'end', end.slice(1, 3).map(v => v.toFixed(1)).join(' '), good ? '' : 'on the way to ' + points[log.length].map(v => v.toFixed(1))); }
    for (const [name, [pos, look, mm]] of cams) { await run(`{ const down = v => [v[0], v[1], v[2] - city.square.town.drop(${pos[1]})]; city.setCamera({ pos: down(${JSON.stringify(pos)}), look: down(${JSON.stringify(look)}), mm: ${mm} }); }`); await sleep(1500); const m = await run('city.bench(60)'); console.log('speed', name.padEnd(12), m.msPerFrame.toFixed(1), 'ms,', (m.triangles / 1e6).toFixed(2), 'M triangles,', m.calls, 'calls'); }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm, folder]] of cams) {      // folder: wait until that place stands in full
      await run(`{ const down = v => [v[0], v[1], v[2] - city.square.town.drop(${pos[1]})]; city.setCamera({ pos: down(${JSON.stringify(pos)}), look: down(${JSON.stringify(look)}), mm: ${mm} }); }`); if (folder) await until(folder, `city.square.town.spots.all.find(p => p.folder === '${folder}')?.full === true`, 120); await sleep(2600);      // south of Rossio the page draws the camera lower than told: hence drop()
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  }
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
