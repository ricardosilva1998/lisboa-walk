// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our places in the real walk (/city/?places=maat): the page to judge colours in, CONTRACT.md. From parts/ccb/walkview.mjs. Another place in PLACES: --place cordoaria
// python3 tools/slot.py --pics node parts/maat/walkview.mjs --out <folder> [--only a,b]      pictures of views.json (free views; photo views stand where the photo's camera stood, level)
// python3 tools/slot.py --web  node parts/maat/walkview.mjs --eval <file.js>      asks the running page (the file's last expression). --root <folder>: another copy of the walk, e.g. the sky session's
// python3 tools/slot.py --web  node parts/maat/walkview.mjs --walk                           walks the routes below, measures pauses and the floor's steps
// python3 tools/slot.py --web  node parts/maat/walkview.mjs --speed [--only a,b] --res 1920x1080      what the place adds and frames a second; limits +1.0 M triangles, +250 draws, 55 fps
// SLOT_LIMIT=900 python3 tools/slot.py --web node parts/maat/walkview.mjs --place municipio --pause [--bare] --res 1920x1080      one long walk (approach) from outside the loading distance through the place, frame by frame; --bare: the same without the place. Run both, each has a fresh Chrome
import { spawn } from 'node:child_process'; import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, speed: { type: 'boolean' }, place: { type: 'string', default: 'santa_catarina' }, eval: { type: 'string' }, pause: { type: 'boolean' }, bare: { type: 'boolean' }, root: { type: 'string', default: '.' }, res: { type: 'string', default: '1280x853' } } });
// own frame: turn in degrees, origin; arrive: [u, v, z] of the eye and of what it looks at. Routes: [u, v, look u, look v, seconds, metres it must get, metres it may get (a wall must stop it)]
const PLACES = { santa_catarina: {"turn":0,"at":[0,0],"arrive":[[-846,-205,36.8],[-828,-236,37.5]],"routes":{}},
  municipio: { approach: [[33, -130], [32, -250], [31, -372], [26, -388], [25.5, -520], [26, -585], [-60, -585.5], [-112, -585.5], [-152, -586], [-182, -635], [-190, -640], [-230, -640], [-292, -642]], again: true, turn: 0, at: [0, 0], arrive: [[-205, -625, -4.4], [-150, -606, 0]], routes: { 'across the square': [-196, -600, -165, -625, 9, 9], 'city hall must stop': [-160, -614, -140, -614, 9, 0, 14], 'to Largo de São Julião': [-151, -580, -151, -540, 9, 9], 'on into the north': [-151, -552, -151, -530, 9, 9], 'north lane, to comercio': [-112, -585.5, -85, -585.5, 9, 9], 'arsenal, to comercio': [-112, -643, -85, -644, 9, 9], 'arsenal, west end': [-280, -642, -305, -642, 9, 9], 'arsenal, middle': [-200, -640, -230, -639, 9, 9], 'beside the ministry': [-262, -640, -262, -650, 9, 0, 99], 'pillory must stop': [-196, -613.1, -180, -613.1, 9, 0, 14], 'round the kiosk': [-212, -590, -195, -586, 9, 9], 'ramp must stop': [-205, -610, -217, -610, 9, 0, 9.78] } },
  maat: { turn: -17.6, at: [-5250, -400], arrive: [[100, -20, -4.8], [150, 5, -4]], routes: { 'promenade east': [20, -33, 90, -13, 9, 9], 'under the front': [150, 0, 190, 9, 9, 9], 'roof from the east': [262, 40, 235, 40, 9, 9], 'roof to the top': [150, 28, 175, 24, 9, 9], 'roof to the footbridge': [122, 41, 100, 50, 9, 9], 'gate of the station': [-11, -36, -11, -15, 9, 9], 'behind the station': [20, 48, -20, 48, 9, 9], 'west along the river': [-60, -42, -100, -42, 9, 9] },
    // walked in one go, there and back: a jump onto a bridge sets you down on the lowest floor there, under it. [u, v, height of the ground]
    way: [[122, 41, -.6], [112, 45, -1.2], [100, 50, -1.2], [90, 55.5, -.7], [80, 62.5, -.1], [70, 72, .4], [63, 83, .5], [56, 93, .4], [52, 101, .1], [49, 110, -.1], [47, 120, -.3], [45.7, 127, -.6], [44, 137, -.7]] },
  cordoaria: { turn: -6.45, at: [-4759.98, -359.66], arrive: [[-20, -14, -5], [0, 0, -4]], routes: { 'river front, west': [-184, -9, -120, -9, 9, 9], 'river front, middle': [-20, -9, 40, -9, 9, 9], 'river front, east': [120, -9, 190, -9, 9, 9], 'along the wing wall': [-60, -2, -20, -2, 9, 9], 'west side': [-206, 0, -206, 40, 9, 9], 'east side': [206, 0, 206, 40, 9, 9], 'street, low wall': [-100, 71, -150, 71, 9, 9], 'street, naval house': [60, 71, 120, 71, 9, 9], 'between the columns': [84, 67.6, 104, 67.6, 9, 9], 'into the garden': [0, 76, 0, 45, 14, 14], 'out of the garden': [0, 48, 0, 76, 14, 14], 'against the wing': [-150, -7, -150, 20, 9, 3, 7.5], 'against the west gate': [-188.8, -9, -188.8, 20, 9, 3, 7.5], 'against the naval door': [93, 73, 93, 40, 9, 3, 9], 'against the low wall': [-120, 71, -120, 40, 9, 3, 7] } },
};
const { turn, at, arrive, routes, way, again, approach } = PLACES[o.place], T = turn * Math.PI / 180, xy = (u, v) => [at[0] + u * Math.cos(T) - v * Math.sin(T), at[1] + u * Math.sin(T) + v * Math.cos(T)], json = f => JSON.parse(readFileSync(new URL(`../${o.place}/${f}`, import.meta.url)));
const photo = n => { const solved = json('cams.json'), [u, v, z, yaw, pitch, , f] = solved[n].cam, a = yaw * Math.PI / 180, b = pitch * Math.PI / 180; return [[u, v, z], [u + 10 * Math.cos(a) * Math.cos(b), v + 10 * Math.sin(a) * Math.cos(b), z + 10 * Math.sin(b)], 36 * f / solved[n].w]; };
const cams = Object.entries({"v01":[[-846,-205,36.8],[-828,-236,37.5],24],"v04":[[-839,-233,36.3],[-1400,-480,20],28],"v11":[[-872,-179,32.4],[-820,-200,41],24],"v16-verride-south":[[-757.5,-240,30.2],[-772,-249,41],20],"v17-tree":[[-852,-187.5,35.6],[-840,-187,37],24]}).filter(c => !o.only || o.only.split(',').includes(c[0])).map(([n, c]) => { const [e, l, mm] = c.length === 1 ? photo(c[0]) : c; return [n, [[...xy(e[0], e[1]), e[2]], [...xy(l[0], l[1]), l[2]], mm]]; });
const ROUTES = Object.fromEntries(Object.entries(routes).map(([n, [u, v, a, b, ...r]]) => [n, [...xy(u, v), ...xy(a, b), ...r]]));
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), `${o.place}-`)), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port, resolve(new URL('../..', import.meta.url).pathname, o.root)], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const root = resolve(new URL('../..', import.meta.url).pathname, o.root), page_ = existsSync(join(root, 'city/index.html')) ? null : Buffer.from(readFileSync(new URL('../../city/index.html', import.meta.url), 'utf8').replaceAll('/node_modules/three/', '/lib/three/')).toString('base64');      // a packed site has no test page: the browser gets ours, everything else comes from the package
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { sock.onopen = r; });
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Fetch.requestPaused') cmd('Fetch.fulfillRequest', { requestId: m.params.requestId, responseCode: 200, responseHeaders: [{ name: 'Content-Type', value: 'text/html; charset=utf-8' }], body: page_ }); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map(a => a.value ?? a.description).join(' ')); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const until = async (what, e, s) => { for (const t0 = Date.now(); !(await run(e)); await sleep(300)) if (Date.now() - t0 > s * 1000) throw new Error(`${what} not after ${s} s: ${errors.join('\n').slice(0, 1500)}`); };
  // city.setCamera counts heights from Rua Augusta's sloping page: down here true heights would put the eye under the ground
  const see = (pos, look, mm = 24) => run(`{ const t = city.square.town, f = ([x, y, z]) => [x, y, z - t.drop(${pos[1]})]; city.setCamera({ pos: f(${JSON.stringify(pos)}), look: f(${JSON.stringify(look)}), mm: ${mm} }); }`);
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); if (page_) await cmd('Fetch.enable', { patterns: [{ urlPattern: '*/city/*', resourceType: 'Document' }] });
  if (o.bare) await cmd('Page.addScriptToEvaluateOnNewDocument', { source: `{ const was = window.fetch; window.fetch = async (...a) => { const r = await was(...a); return String(a[0]?.url ?? a[0]).endsWith('/app/places.json') ? Response.json((await r.json()).filter(n => n !== '${o.place}')) : r; }; }` });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=santa_catarina,bairro_alto,bica` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  if (o.pause) {      // turns like a hand on the mouse and keeps the key down: a jump of the camera does all its light work in one frame
    const has = await run(`city.square.town.spots.all.some(p => p.folder === '${o.place}')`); if (has === !!o.bare) throw new Error(o.bare ? 'the place is still in the list' : 'the place is not in the list');
    const P = approach.map(p => xy(...p)), z = await run(`city.square.town.under(${P[0]})?.z ?? 0`); await see([...P[0], z + 1.62], [...P[1], z + 1.62]); await sleep(15000);
    const w = await run(`new Promise(done => { const P = ${JSON.stringify(P)}, spots = city.square.town.spots, canvas = document.querySelector('canvas'), F = [], stuck = [], t0 = performance.now(), full = {}; let last = t0, i = 1, best = 1e9, since = t0, yaw = Math.atan2(P[1][0] - P[0][0], P[1][1] - P[0][1]); const near = a => Math.atan2(Math.sin(a), Math.cos(a));
      requestAnimationFrame(function step(now) { const { x, y } = city.me, dt = now - last; last = now; F.push([dt, x, y]); for (const p of spots.all) if (p.full && !(p.folder in full)) full[p.folder] = [Math.round((now - t0) / 1000), Math.round(x), Math.round(y)];
        const d = Math.hypot(P[i][0] - x, P[i][1] - y); if (d < best - .3) { best = d; since = now; } if (d < 1.5 || now - since > 6000) { if (d >= 1.5) stuck.push([Math.round(x), Math.round(y)]); best = 1e9; since = now; if (++i >= P.length) { city.keys.clear(); return done({ F: F.slice(2), stuck, full, s: (now - t0) / 1000 }); } }
        const off = near(Math.atan2(P[i][0] - x, P[i][1] - y) - yaw), most = 2.6 * Math.min(dt, 250) / 1000, px = Math.round(Math.max(-most, Math.min(most, off)) / .0018); if (px) { canvas.dispatchEvent(new MouseEvent('mousemove', { bubbles: true, buttons: 1, movementX: px })); yaw += px * .0018; }
        if (Math.abs(off) < 1.2) { city.keys.add('f'); city.keys.add('run'); } else city.keys.clear(); requestAnimationFrame(step); }); })`);
    const slow = w.F.filter(f => f[0] > 50).sort((a, b) => b[0] - a[0]), m = w.F.reduce((n, f, i) => n + (i ? Math.hypot(f[1] - w.F[i - 1][1], f[2] - w.F[i - 1][2]) : 0), 0);
    console.log(o.bare ? 'WITHOUT' : 'WITH', o.place, `${m.toFixed(0)} m in ${w.s.toFixed(0)} s | longest ${Math.round(Math.max(...w.F.map(f => f[0])))} ms, over 50 ms ${slow.length}, over 250 ms ${slow.filter(f => f[0] > 250).length} | at`, slow.slice(0, 10).map(f => f.map(Math.round).join(',')).join('  '), '| in full after s, at', JSON.stringify(w.full), '| stuck', JSON.stringify(w.stuck));
    if (w.stuck.length) errors.push('the walk was blocked'); if (!o.bare && !w.full[o.place]) errors.push('the place never came in full');
  } else {
  const come = () => see(...arrive.map(([u, v, z]) => [...xy(u, v), z]), 24); await come(); const t0 = Date.now(); await until(o.place, `city.square.town.spots.all.find(p => p.folder === '${o.place}')?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  const onFoot = async list => {      // walks the routes; how many went wrong
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far, most = 99]] of list) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await see([x, y, (z ?? -6) + 1.62], [u, v, (z ?? -6) + 1.62]); await sleep(500); await run('gaps.length = 0');
      const true_ = 'z: city.me.z + city.square.town.drop(city.me.y)', a = await run(`({ ...city.me, ${true_} })`), b = await run(`(async () => { await city.walk('f', ${s}); return { ...city.me, ${true_} }; })()`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); if (!(d >= far && d <= most)) bad++;
      console.log(d < far ? 'STUCK' : d > most ? 'THROUGH' : 'ok   ', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
      if (d < far) console.log('  in the way:', JSON.stringify(await run(`(() => { const me = city.me, t = city.square.town, z = me.z + t.drop(me.y), l = Math.hypot(${u} - ${x}, ${v} - ${y}); return [0, .15, .3, .5, .8].map(m => { const X = me.x + (${u} - ${x}) / l * m, Y = me.y + (${v} - ${y}) / l * m; return { m, ground: t.under(X, Y, z + 1.1)?.z, house: t.far.indoors(X, Y, z), shut: t.shut(X, Y, z), of: t.spots.all.filter(p => p.up).flatMap(p => [...p.solid(X, Y, .45), ...p.up.solid?.(X, Y, .45) ?? []].map(w => [p.folder, w])) }; }); })()`)));      // who stops you there
    }
    return bad;
  };
  if (o.speed) {      // the same views with the place and without it, one Chrome (city.bench draws without waiting for the screen)
    const measure = async () => { const out = {}; for (const [name, [pos, look, mm]] of cams) { await see(pos, look, mm); await sleep(4000); out[name] = await run('city.bench(90)'); } return out; };
    const on = await measure(); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?x` }); await sleep(1000); await until('page', '!!window.city?.ready', 90); await until('town', '!!window.city.square?.town?.spots', 90); await come(); await sleep(9000);
    const off = await measure(), worst = [0, 0, 1e9];
    for (const [n, a] of Object.entries(on)) { const b = off[n], row = [(a.triangles - b.triangles) / 1e6, a.calls - b.calls, 1000 / a.msPerFrame]; worst.forEach((w, i) => { worst[i] = i < 2 ? Math.max(w, row[i]) : Math.min(w, row[i]); });
      console.log(n.padEnd(24), `added ${row[0].toFixed(2)} M, ${row[1]} draws | ${row[2].toFixed(0)} fps with, ${(1000 / b.msPerFrame).toFixed(0)} without | total ${(a.triangles / 1e6).toFixed(2)} M, ${a.calls} draws`); }
    console.log(`worst: ${worst[0].toFixed(2)} M triangles added, ${worst[1]} draws added, ${worst[2].toFixed(0)} fps (${W}x${H})`); if (worst[0] > 1 || worst[1] > 250 || worst[2] < 55) throw new Error('over the limits');
  } else if (o.walk) {
    let bad = await onFoot(Object.entries(ROUTES));
    for (const [name, l] of way ? [['the way there', way], ['the way back', [...way].reverse()]] : []) {
      const p = l.map(([u, v, z]) => [...xy(u, v), z]); if (name.endsWith('there')) await see([p[0][0], p[0][1], p[0][2] + 1.62], [p[1][0], p[1][1], p[1][2] + 1.62]); await sleep(500); await run("city.keys.add('run')");
      for (const [i, [x, y, z]] of p.entries()) { if (!i) continue; const m = await run('({ ...city.me, z: city.me.z + city.square.town.drop(city.me.y) })'); await see([m.x, m.y, m.z + 1.62], [x, y, m.z + 1.62]); await run(`city.walk('f', ${Math.hypot(x - m.x, y - m.y) / 4})`); await sleep(400);
        const e = await run('({ ...city.me, z: city.me.z + city.square.town.drop(city.me.y) })'), off = Math.hypot(e.x - x, e.y - y), good = off < 2 && Math.abs(e.z - z) < .6; if (!good) bad++; console.log(good ? 'ok   ' : 'WRONG', name, l[i].slice(0, 2).join(), `${off.toFixed(1)} m beside it, height ${e.z.toFixed(2)}, should be ${z}`); if (!good) break; }
      await run("city.keys.delete('run')");
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await see(pos, look, mm); await sleep(3000); await until('houses of ' + name, 'city.square.town.spots.all.every(p => !p.up?.busy?.())', 25); await sleep(7000);
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (o.out && !o.walk && !o.speed && !o.only && again && await onFoot(Object.entries(ROUTES))) errors.push('routes blocked');
  }
  if (errors.length) throw new Error([...new Map(errors.map(e => [e.split('\n')[0].slice(0, 80), e])).values()].map(e => e.slice(0, 1800)).join('\n---\n')); ok = true;      // each kind once: a repeated one must not hide the others
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
