// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The way onto the Santa Justa lift's walkway from the Carmo side, walked with the W key and the mouse as a visitor does: no jumps, set down once per route.
//   python3 tools/slot.py --pics node parts/lift/walkway.mjs [--only pattern of route names] [--places carmo,lift: as the release has it] [--root far/cache/next: the simple city to come]
//   another place: --routes file.json = { place, start: setCamera's argument, routes: { name: [[x, y], ...] } } with --places (parts/bica/routes.py)
//   --look 'x,y,u,v,up;...' [--out path]: afterwards one picture each, at a walker's eye in (x, y) towards (u, v), up metres higher. In the routes file: look: 'x,y,...'; fast: words of routes that are only run, not walked (a browser job ends after 20 minutes)
// The way itself (churchyard, door, stairs, roof) is the Carmo part's: its terrace.py, data/walk.json.
import { spawn } from 'node:child_process'; import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { root: { type: 'string', default: '.' }, only: { type: 'string' }, places: { type: 'string', default: 'carmo,lift,carmo_streets' }, routes: { type: 'string' }, look: { type: 'string' }, out: { type: 'string', default: 'parts/lift/cache/look' } } });
const other = o.routes && JSON.parse(readFileSync(o.routes, 'utf8'));
const W3 = (u, v) => { const a = 7.85 * Math.PI / 180; return [-168.05 + u * Math.cos(a) - v * Math.sin(a), -153 + u * Math.sin(a) + v * Math.cos(a)]; }, H = (p, q) => [-96.2 + .949 * p - .316 * q, -167.3 - .316 * p - .949 * q]; // church and house frames of carmo/terrace.py
// s: how far off the middle of the door a visitor comes in (opening 1.6 m, H q 5.45..7.05)
const up = (s = 0) => [H(-1.5, 6.25 + s), H(1, 6.25 + s), H(1, 1.1), H(7, 1.07), H(7.4, 2.6), H(8.2, 5.2), [-86, -176.72], [-80.5, -176.85], [-74, -177]];
const LARGO = [W3(-16, -19), W3(-4, -19), W3(20, -19), W3(34, -19), W3(46, -27.5), W3(62, -28)], STAIRS = [H(1, 6.25), H(1, 1.1), ...up().slice(3)];
// beside the tower, from the terrace up to Rua do Carmo; u, v: tower frame of NOTES.md
const AT = (u, v) => [-79.25 + (u + 21) * .9997 - .0292 * (4.8 - v), -172.08 - .0298 * (u + 21) - .999 * (4.8 - v)], SIDE = v => [AT(3, v), AT(-6, v), AT(-14, v), AT(-18.5, v), AT(-22.5, v)];
const ROUTES = other?.routes ?? {
  'Largo to the walkway': [...LARGO, ...up()], 'walkway to the Largo': [...LARGO, ...up()].reverse(),
  'stairs to the walkway': STAIRS, 'walkway to the stairs': [...STAIRS].reverse(),
  'door, 60 cm left': [W3(62, -28), ...up(-.6)], 'door, 60 cm right': [W3(62, -28), ...up(.6)],
  'northern steps up': SIDE(3.4), 'northern steps down': SIDE(3.4).reverse(), 'southern steps up': SIDE(-3.4), 'southern steps down': SIDE(-3.4).reverse(),
  'northern steps slantwise': [[-79.5, -173.5], [-64, -174]], 'pavement across the steps': [[-76.6, -169.5], [-77.6, -178.5]], // where the Carmo part's own walk stopped short on 23 December
  'scripted visitor of round 4': [[-120, -174], ...up()],
};
// where the scripted visitors of the usability round got caught (heights: the highest floor there)
const CAUGHT = [[-96.5, -173.4], [-89.8, -171.7], [-89.4, -175.6]];
const [WIDE, TALL] = [640, 400], port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'walkway-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: join(new URL('../..', import.meta.url).pathname, o.root), stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${WIDE},${TALL}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { sock.onopen = r; });
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.method === 'Fetch.requestPaused') faster(m.params); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const faster = ({ requestId }) => { const from = "(keys.has('run') ? 4 : 1.5)", js = readFileSync(new URL('../../city/main.js', import.meta.url), 'utf8'); if (!js.includes(from)) errors.push('speed line of city/main.js has changed'); cmd('Fetch.fulfillRequest', { requestId, responseCode: 200, responseHeaders: [{ name: 'Content-Type', value: 'text/javascript' }], body: Buffer.from(js.replace(from, "(keys.has('run') ? 6 : 1.5)")).toString('base64') }); };      // 6 m/s: the online walk's running speed (publish/build.py)
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const until = async (what, e, s) => { for (const t0 = Date.now(); !(await run(e)); await sleep(300)) if (Date.now() - t0 > s * 1000) throw new Error(`${what} not after ${s} s: ${errors.join('\n').slice(0, 1500)}`); };
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Fetch.enable', { patterns: [{ urlPattern: '*/city/main.js' }] });
  await cmd('Emulation.setDeviceMetricsOverride', { width: WIDE, height: TALL, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${o.places}` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await run(`city.setCamera(${JSON.stringify(other?.start ?? { pos: [-172, -170, 32], look: [-150, -150, 34], mm: 24 })})`); const t0 = Date.now(); await until('our place', `city.square.town.spots.all.find(p => p.folder === "${other?.place ?? 'carmo'}")?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  await run(`window.pause = { ms: 0, all: [] }; { let last = performance.now(); const tick = now => { const ms = now - last; last = now; if (ms > 100) pause.all.push(Math.round(ms)); if (ms > pause.ms) Object.assign(pause, { ms, at: [city.me.x, city.me.y] }); requestAnimationFrame(tick); }; requestAnimationFrame(tick); }`);      // longest time without a new picture
  await run(`window.visit = async (points, fast) => { const c = city, t = c.square.town, drop = y => t.drop(y), canvas = c.renderer.domElement, sleep = ms => new Promise(r => setTimeout(r, ms));
    const key = (type, code) => dispatchEvent(new KeyboardEvent(type, { code })), dir = new c.camera.position.constructor();
    const face = p => { c.camera.getWorldDirection(dir); let turn = Math.atan2(-(p[0] - c.me.x), p[1] - c.me.y) - Math.atan2(-dir.x, -dir.z); turn = Math.atan2(Math.sin(turn), Math.cos(turn)); canvas.dispatchEvent(new MouseEvent('mousemove', { buttons: 1, movementX: -turn / .0018, bubbles: true })); };
    const z = t.spots.ground(...points[0], 90)?.z ?? t.ground(...points[0]); c.setCamera({ pos: [...points[0], z - drop(points[0][1]) + 1.62], look: [...points[1], z - drop(points[0][1]) + 1.62] }); await sleep(600);
    if (fast) key('keydown', 'ShiftLeft'); key('keydown', 'KeyW'); let i = 1, mark = [c.me.x, c.me.y], n = 0, since = performance.now();
    try { while (i < points.length) { const p = points[i], a = points[i - 1], d = Math.hypot(p[0] - c.me.x, p[1] - c.me.y); if (d < (fast ? .55 : .3) || (c.me.x - p[0]) * (p[0] - a[0]) + (c.me.y - p[1]) * (p[1] - a[1]) > 0 && d < 1) { i++; mark = [c.me.x, c.me.y]; since = performance.now(); n = 0; continue; }
      face(p); await sleep(15); if (Math.hypot(c.me.x - mark[0], c.me.y - mark[1]) > .5) { mark = [c.me.x, c.me.y]; since = performance.now(); n = 0; } else if (++n > 250 && performance.now() - since > 6000) break;      // both: a slow first frame is not a stall
      } }
    finally { key('keyup', 'KeyW'); key('keyup', 'ShiftLeft'); }
    const out = {}; if (i < points.length) { const p = points[i], d = Math.hypot(p[0] - c.me.x, p[1] - c.me.y), X = c.me.x + (p[0] - c.me.x) / d * .5, Y = c.me.y + (p[1] - c.me.y) / d * .5, z = c.me.z + drop(c.me.y); out.ahead = { me: z, floor: t.under(X, Y, z + 1.1)?.z, far: t.far.under(X, Y, z + 1.1)?.z, house: t.far.indoors(X, Y, z), solid: t.spots.solid(X, Y, .4).map(w => [w.ax, w.ay, w.bx, w.by, w.x, w.y, w.r, w.z0, w.z1].filter(v => v !== undefined).map(v => +v.toFixed(1)).join(' ')) }; }      // half a metre on: what is there?
    if (i < points.length) for (const k of 'SAD') { const was = [c.me.x, c.me.y]; key('keydown', 'Key' + k); await sleep(900); key('keyup', 'Key' + k); await sleep(300); out[k] = +Math.hypot(c.me.x - was[0], c.me.y - was[1]).toFixed(1); }      // stalled: can one still get away with the keys?
    await sleep(500); return { ok: i === points.length, out, next: points[i], x: c.me.x, y: c.me.y, z: c.me.z + drop(c.me.y) }; };
  window.loose = async p => { const c = city, t = c.square.town, sleep = ms => new Promise(r => setTimeout(r, ms)), z = t.spots.ground(...p, 90)?.z ?? t.ground(...p), far = [];
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4, Z = z - t.drop(p[1]) + 1.62; c.setCamera({ pos: [...p, Z], look: [p[0] + Math.cos(a), p[1] + Math.sin(a), Z] }); await sleep(100); await c.walk('f', 1.5); await sleep(400); far.push(+Math.hypot(c.me.x - p[0], c.me.y - p[1]).toFixed(1)); }
    return { z: +z.toFixed(2), far }; }`);
  await run('pause.ms = 0, pause.all = [], 0');
  let bad = 0; const f = v => v.map(n => n.toFixed(1)).join(' ');
  for (const fast of [false, true]) for (const [name, points] of Object.entries(ROUTES).filter(([n]) => (!o.only || new RegExp(o.only).test(n)) && (fast || !other?.fast?.some(w => n.includes(w))))) { const r = await run(`visit(${JSON.stringify(points)}, ${fast})`); if (!r.ok) bad++; console.log(r.ok ? 'ok   ' : 'STUCK', fast ? '6.0' : '1.5', name.padEnd(28), 'end', f([r.x, r.y]), 'height', r.z.toFixed(2), r.ok ? '' : 'on the way to ' + f(r.next)); if (!r.ok) console.log('      got away with S, A, D (m):', JSON.stringify(r.out)); }
  if (!o.only && !other) for (const p of CAUGHT) { const r = await run(`loose(${JSON.stringify(p)})`), free = r.far.filter(d => d > 1).length; if (!free) bad++; console.log(free ? 'ok   ' : 'TRAP ', 'out of', f(p), JSON.stringify(r)); }
  { const p = await run('pause'); console.log('longest pause', Math.round(p.ms), 'ms at', p.at ? f(p.at) : '-', '; over 100 ms:', p.all.length ? p.all.join(' ') : 'none'); }
  const looks = (o.look ?? other?.look ?? '').split(';').filter(Boolean).map(l => l.split(',').map(Number));
  if (looks.length) await cmd('Emulation.setDeviceMetricsOverride', { width: 1280, height: 800, deviceScaleFactor: 1, mobile: false });
  for (const [i, [x, y, u, v, up = 0]] of looks.entries()) {
    await run(`{ const t = city.square.town, z = (t.spots.ground(${x}, ${y}, 90)?.z ?? t.ground(${x}, ${y})) - t.drop(${y}) + 1.62; city.setCamera({ pos: [${x}, ${y}, z], look: [${u}, ${v}, z + ${up}], mm: 24 }); }`); await sleep(5000);
    const { result } = await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 88 }); writeFileSync(`${o.out}-${i}.jpg`, Buffer.from(result.data, 'base64')); console.log('picture', `${o.out}-${i}.jpg`);
  }
  if (bad) throw new Error(`${bad} failures`);
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
