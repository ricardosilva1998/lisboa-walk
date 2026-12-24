// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our place in the real walk (/city/?places=sao_domingos): the page to judge colours in, CONTRACT.md. From parts/maat/walkview.mjs.
// python3 tools/slot.py --pics node parts/sao_domingos/walkview.mjs --out <folder> [--only a,b] [--res 960x960]      pictures of views.json: name: [[eye], [look], mm of 36], heights above the ground
// python3 tools/slot.py --web  node parts/sao_domingos/walkview.mjs --walk                           walks the routes below, over every border, measures pauses
// --split                                                                                             with every view: how much of it is ours, by file and by mesh
// --place lavra: another place of this team, with its own views.json; --high: heights in views.json are true heights, not above the ground
// --bare: the walk without our place, for what the place adds; --plain: without real names, as the public sees it; --with figueira: another place beside ours, for the borders
// --eval <file.js>: asks the running page (the file's last expression); --probe <file.js>: the same at every view (who.js: which scene draws what, in which pass, and what of it is hidden)
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join, resolve } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { out: { type: 'string' }, only: { type: 'string' }, walk: { type: 'boolean' }, split: { type: 'boolean' }, eval: { type: 'string' }, probe: { type: 'string' }, bare: { type: 'boolean' }, plain: { type: 'boolean' }, with: { type: 'string' }, place: { type: 'string', default: 'sao_domingos' }, high: { type: 'boolean' }, root: { type: 'string', default: process.argv.includes('--only') && process.argv.includes('--walk') ? 'parts/sao_domingos/cache/r32_root' : '.' }, res: { type: 'string', default: '1280x853' } } });
const VIEWS = 'condes';      // before a walk with --out: these pictures too
const cams = Object.entries(JSON.parse(readFileSync(new URL(`../${o.place}/views.json`, import.meta.url)))).filter(c => o.walk || !o.only || o.only.split(',').includes(c[0]));
// name: [x, y, look x, look y, seconds, metres it must get, height of the start where the ground is the simple city's]. --only takes them by name, --out: a picture at the start and the end of each
const ROUTES = {"Beco de Sao Luis, up": [6.8, 275, 13.4, 261.8, 10, 12], "Beco de Sao Luis, down": [13.4, 261.8, 7.7, 273.2, 10, 12, 3.92], "Beco, round the bend": [14.6, 260.4, 24.1, 259.7, 8, 9, 4.6], "Beco, the steps": [29.7, 262, 60.6, 268.3, 12, 14, 7.8], "Beco, the upper steps": [64, 273.9, 76.1, 321.2, 12, 14, 19.9], "Beco, the top": [90, 322.8, 113.6, 320.8, 14, 16, 35.2], "Beco, down the steps": [60.6, 268.3, 29.7, 262, 12, 14, 18.1], "from Rossio beside the theatre": [45, 96, 66, 108, 10, 14], "past the Ginjinha": [52, 93, 68, 96, 9, 10], "to the church door": [70, 95, 84, 78, 9, 10], "Rossio corner to Figueira": [70, 80, 79, 58, 12, 14], "Rua Barros Queiros": [100, 103, 124, 97, 12, 14], "up the ramp": [58, 117, 80, 121, 12, 12], "behind the theatre": [45, 120, 27, 131, 12, 12], "into the street": [40, 122, 32, 150, 14, 18], "Travessa do Forno": [19, 206, 8, 203, 9, 8], "Jardim do Regedor": [8, 238, -4, 231, 9, 8], "Santo Antao": [-3, 268, -14, 264, 9, 8], "Rua dos Condes": [-38, 378, -50, 376, 9, 8], "past the Coliseu": [-8, 290, -20, 322, 14, 18], "north end": [-45, 392, -51, 410, 12, 12]};
// counts once the picture has come to rest: the smallest of 40 pictures (the sun maps, drawn again now and then, count extra), the same twice, at most 20 s. The page stops drawing after 150 equal pictures, so the camera is set again
const COUNT = `(async () => { let was = null; for (let k = 0; k < 24; k++) { cam(); let best = null; for (let i = 0; i < 40; i++) { await new Promise(requestAnimationFrame); const { triangles, calls } = city.stats(); if (i > 3 && triangles && (!best || triangles < best.triangles)) best = { triangles, calls }; } if (was && Math.abs(best.triangles - was.triangles) < 2000 && !city.square.town.busy) return best; was = best; } return { ...was, moving: true }; })()`;
const MINE = `const T = city.square.town, us = T.spots.all.find(p => p.folder === '${o.place}'), mine = [...us.mine].filter(o => o.parent);`;
const HIDE = only => `{ ${MINE} window.wasOn = mine.map(o => [o, o.visible]); for (const o of mine) if (!${!!only} || o.name === 'rows') o.visible = false; }`, SHOW = `for (const [o, v] of wasOn) o.visible = v;`;
const OURS = `(async () => { ${MINE} const T3 = await import('three'), f = new T3.Frustum().setFromProjectionMatrix(new T3.Matrix4().multiplyMatrices(T.camera.projectionMatrix, T.camera.matrixWorldInverse)), out = [];
  for (const r of mine) { let t = 0, c = 0; const list = [], pics = new Set(); if (!r.visible) continue; r.traverseVisible(o => { if (!o.isMesh || o.isInstancedMesh && !o.count) return; for (const k in o.material) if (o.material[k]?.isTexture) pics.add(o.material[k].source); if (o.frustumCulled && !f.intersectsObject(o)) return; const g = o.geometry, n = (g.index?.count ?? g.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1); t += n; c++; list.push([Math.round(n / 1e3), (o.name || '-') + '/' + (o.material.name || '-')]); });
    out.push((r.name || '?') + ': ' + Math.round(t / 1e3) + ' k, ' + c + ' calls, ' + pics.size + ' pictures: ' + list.sort((a, b) => b[0] - a[0]).slice(0, 14).map(l => l.join(' ')).join(', ')); } return out; })()`;
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'domingos-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', [new URL('../../tools/serve.py', import.meta.url).pathname, port], { cwd: resolve(new URL('../..', import.meta.url).pathname, o.root), stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
try {
  const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s))); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => { sock.onopen = r; });
  let id = 0; const wait = new Map(), errors = [];
  sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push([m.params.args.map(a => a.value ?? a.description).join(' '), ...(m.params.stackTrace?.callFrames ?? []).slice(0, 6).map(f => `    ${f.functionName} ${f.url.replace(/^.*?:\d+/, '')}:${f.lineNumber + 1}:${f.columnNumber}`)].join('\n')); if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
  const until = async (what, e, s) => { for (const t0 = Date.now(); !(await run(e)); await sleep(300)) if (Date.now() - t0 > s * 1000) throw new Error(`${what} not after ${s} s: ${errors.join('\n').slice(0, 1500)}`); };
  // city.setCamera counts heights from Rua Augusta's sloping page: down here true heights would put the eye under the ground
  const see = (pos, look, mm = 24) => run(`{ const t = city.square.town, f = ([x, y, z]) => [x, y, z - t.drop(${pos[1]})]; window.cam = () => city.setCamera({ pos: f(${JSON.stringify(pos)}), look: f(${JSON.stringify(look)}), mm: ${mm} }); cam(); }`);
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/${o.bare ? '' : '?places=' + o.place + (o.with ? ',' + o.with : '') + (o.plain ? '&nobrands' : '')}` });
  await until('page', '!!window.city?.ready', 90); await until('place list', '!!window.city.square?.town?.spots?.all.length', 90);
  await (o.high ? see(...cams[0][1]) : see([66, 98, 1.6], [80, 90, 3], 24)); const t0 = Date.now(); await sleep(o.bare ? 3000 : 0); await until('the Largo', o.bare ? '!city.square.town.busy' : `city.square.town.spots.all.find(p => p.folder === '${o.place}')?.full === true && ${JSON.stringify(o.with?.split(',') ?? [])}.every(n => city.square.town.spots.all.find(p => p.folder === n)?.real)`, 90).catch(async e => { throw new Error(e.message + ' ' + await run(`JSON.stringify(city.square.town.spots.all.filter(p => p.up || p.e < 400).map(p => [p.folder, !!p.up, p.real, p.full, Math.round(p.e), p.tries]))`)); }); console.log('ready', ((Date.now() - t0) / 1000).toFixed(1), 's after arriving'); await sleep(4000);
  await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  if (o.eval) console.log(JSON.stringify(await run(readFileSync(o.eval, 'utf8'))));
  if (o.walk) {
    await run(`window.gaps = []; { let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); last = n; requestAnimationFrame(f); })(); }`);
    let bad = 0;
    const shot = async f => o.out && /^Beco|^[a-z0-9]+$/.test(f) && (mkdirSync(o.out, { recursive: true }), writeFileSync(join(o.out, f + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64')));
    for (const [name, [pos, look, mm]] of o.out ? cams.filter(c => VIEWS.split(',').includes(c[0])) : []) { const z = await run(`city.square.town.spots.ground(${pos[0]}, ${pos[1]}, 90)?.z ?? 0`); await see([pos[0], pos[1], pos[2] + z], [look[0], look[1], look[2] + z], mm); await sleep(3500); await shot(name); const s = await run(COUNT); console.log(name.padEnd(24), (s.triangles / 1e6).toFixed(2), 'M /', s.calls); }
    for (const [name, [x, y, u, v, s, far, z0]] of Object.entries(ROUTES).filter(r => !o.only || o.only.split(';').includes(r[0]) || o.out && r[0] === 'north end')) {
      const z = z0 ?? await run(`city.square.town.spots.ground(${x}, ${y}, 90)?.z ?? null`);
      await see([x, y, (z ?? 0) + 1.62], [u, v, (z ?? 0) + 1.62]); await sleep(500); if (o.out && /^Beco/.test(name)) await sleep(2000); await shot(name + ' 1'); await run('gaps.length = 0');
      const a = await run('({ ...city.me })'), b = await run(`city.walk('f', ${s})`), d = Math.hypot(b.x - a.x, b.y - a.y), g = await run('gaps.sort((a, b) => a - b), [gaps[gaps.length >> 1], gaps.at(-1)].map(Math.round)'); await shot(name + ' 2'); if (!(d >= far)) bad++;
      console.log(d >= far ? 'ok   ' : 'STUCK', name.padEnd(28), d.toFixed(1), 'm, height', a.z?.toFixed(2), '->', b.z?.toFixed(2), 'at', b.x.toFixed(1), b.y.toFixed(1), '| frame', g[0], 'ms, longest', g[1]);
    }
    if (bad) throw new Error(`${bad} routes blocked`);
  } else if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of cams) {
      const z = o.high ? 0 : await run(`city.square.town.spots.ground(${pos[0]}, ${pos[1]}, 90)?.z ?? 0`); await see([pos[0], pos[1], pos[2] + z], [look[0], look[1], look[2] + z], mm); await sleep(2600);
      const m = (s) => `${(s.triangles / 1e6).toFixed(2)} M / ${s.calls}${s.moving ? ' (not at rest)' : ''}`, s = await run(COUNT); console.log(name.padEnd(24), m(s));
      writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
      if (o.probe) { console.log(await run(readFileSync(o.probe, 'utf8')).catch(e => '  probe failed: ' + e.message.slice(0, 300))); await run('cam()'); await sleep(2600); }
      if (o.split) { const less = []; for (const only of [true, false]) { await run(HIDE(only)); less.push(m(await run(COUNT))); await run(SHOW); } console.log(`   without our row houses ${less[0]}, without us ${less[1]}; ours in view:\n    `, (await run(OURS)).join('\n     ')); await run('cam()'); await sleep(2600); }
    }
  }
  if (errors.length) throw new Error([...new Map(errors.map(e => [e.split('\n')[0].slice(0, 80), e])).values()].map(e => e.slice(0, 1800)).join('\n---\n'));
  ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
