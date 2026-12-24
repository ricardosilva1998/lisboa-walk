// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our street in the real walk (/city/?places=sapateiros): the page to judge colours in, CONTRACT.md. From parts/maat/walkview.mjs.
// python3 tools/slot.py --pics node parts/sapateiros/walkview.mjs --out <folder> [--only a,b]      pictures of views.json: name: [[eye], [look], mm of 36, "level"?], true heights
// python3 tools/slot.py --web  node parts/sapateiros/walkview.mjs --walk                           walks the routes below, measures pauses
// --eval <file.js>: asks the running page.  --keep: leaves the old stand-in street of parts/south standing
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, eval: { type: 'string' }, keep: { type: 'boolean' }, root: { type: 'string', default: '.' }, res: { type: 'string', default: '1280x853' } } });
const cams = Object.entries(JSON.parse(readFileSync(new URL('views.json', import.meta.url)))).filter(c => !o.only || o.only.split(',').includes(c[0]));
// name: [x, y, look x, look y, seconds, metres it must get]
const ROUTES = { 'through the arch': [.9, -98, .9, -118, 9, 12], 'down the road': [.8, -116, .3, -150, 9, 12], 'west pavement': [-3.0, -128, -3.3, -150, 9, 12], 'east pavement': [3.3, -128, 3.0, -150, 9, 12], 'to the south end': [0, -150, -.4, -183, 9, 12], 'on into the city': [-.5, -178, -.8, -200, 9, 8], 'Santa Justa west': [-.5, -178, -20, -178, 9, 10], 'Santa Justa east': [-.5, -178, 20, -178, 9, 10], 'back to the square': [.4, -122, .4, -96, 9, 12] };
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'sapateiros-')), sleep = ms => new Promise(r => setTimeout(r, ms));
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
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=sapateiros` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await see([.4, -130, .9], [.4, -112, 2], 24); const t0 = Date.now(); await until('the street', `city.square.town.spots.all.find(p => p.folder === 'sapateiros')?.full === true`, 90); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  const bare = async () => o.keep ? 0 : run(`{ let n = 0, Z = 0; const cut = []; const V = city.camera.position.constructor, v = new V(); city.square.scene.traverse(q => { const g = q.geometry; if (/^A_street/.test(q.name)) { q.visible = false; return; } if (!q.isMesh || q.isInstancedMesh || !g?.index || g.userData.cut ) return; g.userData.cut = 1; g.computeBoundingBox(); if (g.boundingBox.clone().applyMatrix4(q.matrixWorld).max.z < 103.2) return;
    const p = g.attributes.position, a = g.index.array, off = k => { v.fromBufferAttribute(p, k).applyMatrix4(q.matrixWorld); const s = v.z > 112.4 && Math.abs(v.x) < 40, h = v.z > 99.5 && v.x > -3.2 && v.x < 3.6 && v.y < 6.4; Z += v.z; return s ? 2 : h ? 1 : 0; }; let m = 0; for (let i = 0; i < a.length; i += 3) { Z = 0; const k = [off(a[i]), off(a[i + 1]), off(a[i + 2])]; if (!(k.every(s => s === 2) || k.every(Boolean) && Z / 3 > 103)) continue; a[i + 1] = a[i + 2] = a[i]; m++; } if (m) { g.index.needsUpdate = true; n += m; cut.push(q.name + ':' + q.material.name + ':' + m); } }); cut.join('  '); }`);      // the old street and passage in parts/south, until that part drops them (BRIEF section 7)
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    for (const [name, [x, y, u, v, s, far]] of Object.entries(ROUTES)) {
      const z = await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await see([x, y, (z ?? -6) + 1.62], [u, v, (z ?? -6) + 1.62]); await sleep(500); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); if (!(d >= far)) bad++;
      console.log(d >= far ? 'ok   ' : 'STUCK', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      await see(pos, look, mm); await sleep(2600); const cut = await bare(); if (cut) { console.log('cut away: ' + cut); await see(pos, look, mm); await sleep(2000); }
      const s = await run('city.stats()'); console.log(name.padEnd(24), `${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls`);
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
    }
  }
  if (errors.length) throw new Error([...new Map(errors.map(e => [e.split('\n')[0].slice(0, 80), e])).values()].map(e => e.slice(0, 1800)).join('\n---\n'));      // each kind once
  ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
