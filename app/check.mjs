// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// npm run check            page loads, no console errors, frame rate, walking and walls work. Needs Google Chrome.
// npm run check -- --shot /folder/ [--cams waves,fountain] [--res 1280x853]    also saves a picture per layout camera
// npm run check -- --walk    also walks from the street page /city/ into the square and back
// npm run check -- --parts road,signs    with these parts loaded; without it the page is as the owner sees it, parts.json
import { spawn } from 'node:child_process'; import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
import assert from 'node:assert'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { shot: { type: 'string' }, cams: { type: 'string', default: 'waves,fountain,facade,nicola,street,wide' }, res: { type: 'string', default: '1920x1080' }, parts: { type: 'string', default: '' }, walk: { type: 'boolean' } } });
const [W, H] = o.res.split('x').map(Number), root = new URL('..', import.meta.url).pathname, port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'rossio-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: root, stdio: 'ignore' });
server.on('exit', () => { console.error(`port ${port} is taken: the page would come from another folder`); chrome.kill(); process.exit(1); });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => sock.onopen = r);
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id);
    if (m.method === 'Runtime.consoleAPICalled') { const t = m.params.args.map(a => a.value ?? a.description).join(' '); console.log(`[${m.params.type}]`, t); if (m.params.type === 'error') errors.push(t); }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
    if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') errors.push(m.params.entry.text + ' ' + m.params.entry.url); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async expression => { const r = (await cmd('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/?stats${o.parts && '&parts=' + o.parts}` });
  for (let i = 0; !(await run('!!window.rossio?.ready')); i++) { if (errors.length || i > 240) throw new Error('page did not get ready: ' + errors.join('\n')); await sleep(500); }
  await run(`document.querySelectorAll('p').forEach(p => p.style.display = 'none')`);
  for (const cam of o.cams.split(',')) {
    await run(`rossio.setCamera('${cam}')`); const b = await run('rossio.bench(60)'); await sleep(1500);
    const s = await run('rossio.stats()'); console.log(cam.padEnd(9), `${s.fps.toFixed(0)} fps on screen, ${b.msPerFrame.toFixed(1)} ms per frame, ${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls, eye ${(await run('rossio.eyeStops()')).toFixed(2)} stops`); assert(s.fps > 0, 'no frame rate');
    if (o.shot) writeFileSync(join(o.shot, `web-${cam}.png`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
  }
  // real input: click, move the mouse, hold W
  await run(`rossio.setCamera('wide')`); const from = await run('({ ...rossio.me, turn: rossio.camera.rotation.y })'), mouse = (type, x, buttons = 0) => cmd('Input.dispatchMouseEvent', { type, x, y: 300, button: type === 'mouseMoved' && !buttons ? 'none' : 'left', buttons, clickCount: 1 });
  await mouse('mouseMoved', 400); await mouse('mousePressed', 400, 1); await mouse('mouseMoved', 460, 1); await mouse('mouseMoved', 520, 1); await mouse('mouseReleased', 520); await sleep(200);
  const w = { code: 'KeyW', key: 'w', windowsVirtualKeyCode: 87 }; await cmd('Input.dispatchKeyEvent', { type: 'keyDown', ...w }); await sleep(1000); await cmd('Input.dispatchKeyEvent', { type: 'keyUp', ...w }); await sleep(400);
  const to = await run(`({ ...rossio.me, turn: rossio.camera.rotation.y, locked: document.pointerLockElement === document.querySelector('canvas') })`), went = Math.hypot(to.x - from.x, to.y - from.y);
  console.log(`mouse turned the view ${Math.abs(to.turn - from.turn).toFixed(2)} rad, captured: ${to.locked}, W walked ${went.toFixed(1)} m in 1 s`); assert(to.turn !== from.turn && went > 1 && went < 3, 'mouse or keys do not work');
  await run('document.exitPointerLock()');
  // run into the facade, then the basin, then step down the kerb
  await run(`rossio.setCamera({ pos: [-44, -72, 1.82], look: [-60, -72, 1.82] })`); const wall = await run(`rossio.walk('f', 2)`); assert(wall.x > -46.7 && wall.x < -46.2, `facade: x=${wall.x}`);
  await run(`rossio.setCamera({ pos: [-9.5, -50.5, 1.82], look: [0, -50.5, 1.82] })`); const rim = await run(`rossio.walk('f', 2)`); assert(Math.hypot(rim.x - .1, rim.y + 50.5) > 7.9, `basin: ${rim.x}`);
  if (await run('rossio.solid() > 0')) {      // a tree from the layout: walk straight at it, end up beside or in front, never inside
    await run(`rossio.setCamera({ pos: [-16, -53.4, 1.82], look: [-60, -53.4, 1.82] })`);
    const near = await run(`(async () => { let near = 9; const w = rossio.walk('f', 2.5), t = setInterval(() => near = Math.min(near, Math.hypot(rossio.me.x + 19.1, rossio.me.y + 53.4)), 15); await w; clearInterval(t); return near; })()`);
    assert(near > .3 && near < 1.5, `tree: closest ${near}`);
  }
  if (o.parts.includes('buildings')) {      // the cafe tables stand in the way
    await run(`rossio.setCamera({ pos: [-39, -52, 1.74], look: [-45.3, -54.7, 1.74] })`); const cafe = await run(`rossio.walk('f', 4)`); assert(cafe.x > -44.5, `cafe tables: x=${cafe.x}`);
  }
  if (o.parts.includes('signs')) {      // contact shade: less sky under the shelter bench than on the open road
    const [bench, open] = await run('[rossio.shadeAt(-35.3, -39.4), rossio.shadeAt(-28, -60)]'); assert(bench < .9 && open === 1, `contact shade: bench ${bench}, open road ${open}`);
  }
  await run(`rossio.setCamera({ pos: [-21.5, -60, 1.82], look: [-60, -60, 1.82] })`); const road = await run(`rossio.walk('f', 1.5)`); assert(road.x < -22.4 && Math.abs(road.z - 1.62) < .03, `kerb: x=${road.x} z=${road.z}`);
  assert(await run(`(() => { let pool = true; rossio.scene.traverse(o => { if (o.material?.name === 'water_surface') pool = 'RIPPLE' in (o.material.defines ?? {}); }); return pool; })()`), 'pool: water_surface has lost its ripple property');
  if (o.walk) {      // the street page: from Rua Augusta into the square and back, with real steps
    await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/` }); for (let i = 0; !(await run('!!window.city?.square').catch(() => false)); i++) { if (errors.length || i > 240) throw new Error('Rossio did not load on the street page: ' + errors.join('\n')); await sleep(500); }
    await run('city.square.filled'); for (let i = 0; i < 40 && (i < 4 || await run('city.square.pictures().waiting')); i++) await sleep(500);      // sharp pictures near you first
    const all = ['walk', 'later'].flatMap(f => JSON.parse(readFileSync(new URL(f + '.json', import.meta.url)))), there = await run('[...city.square.loaded]'); assert.deepEqual(all.filter(n => !there.includes(n)), [], 'parts of walk.json or later.json are missing');
    const go = async (pos, look, s) => { await run(`city.setCamera(${JSON.stringify({ pos, look })})`); return run(`city.walk('f', ${s})`); };
    const out = await go([33, -105, 1.62], [33, -80, 1.62], 9), back = await go([33, -98, 1.62], [33, -130, 1.62], 9); assert(out.y > -98 && back.y < -104, `the mouth of the street: out to y ${out.y}, back to y ${back.y}`);
    const kerb = await go([0, -80, 1.62], [0, -60, 1.62], 7); { const [top, below] = await run('[city.square.level(0, -73.5), city.square.level(0, -79)]'); assert(kerb.y > -74.6 && Math.abs(kerb.z - await run(`city.square.level(0, ${kerb.y})`)) < .03 && top - below > .03, `kerb: y=${kerb.y} z=${kerb.z}, ${below} up to ${top}`); }
    const front = await go([10, -99, 1.62], [10, -120, 1.62], 4); assert(front.y > -101.6, `south row: y=${front.y}`); const row = await go([44, -40, 1.74], [60, -40, 1.74], 5); assert(row.x < 48.1, `east row: x=${row.x}`); const arch = await go([0, -98, 1.74], [0, -120, 1.74], 5); assert(arch.y > -101.7, `arch: y=${arch.y}`); const column = await go([0, -14, 1.74], [0, 10, 1.74], 6); assert(column.y < -3.9 && column.y > -9, `column: y=${column.y}`); console.log('walk from the street into the square and back OK');
  }
  assert.deepEqual(errors, []); ok = true; console.log('OK');
} finally { chrome.removeAllListeners('exit'); server.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
