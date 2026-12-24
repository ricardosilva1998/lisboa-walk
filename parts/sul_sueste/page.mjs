// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Sul e Sueste in the real walk, without touching app/places.json (address ?places=sul_sueste). Frame from parts/buildings/cache/walk.mjs.
// SITE=<absolute site folder of a trial copy> PLACES=a,b (default: this folder, sul_sueste,quay,cebolas)
// python3 tools/slot.py --pics node parts/sul_sueste/page.mjs --out parts/sul_sueste/cache/page [--far] "name|x,y,z|x,y,z|mm" ..      --web and --speed: frames per second
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path'; import { parseArgs } from 'node:util';
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { without: { type: 'boolean' }, out: { type: 'string' }, public: { type: 'boolean' }, trial: { type: 'boolean' }, speed: { type: 'boolean' }, share: { type: 'boolean' }, far: { type: 'boolean' }, res: { type: 'string', default: '1280x853' } } });
const cams = positionals.map(v => { const [n, p, l, mm] = v.split('|'); return [n, [p.split(',').map(Number), l.split(',').map(Number), +mm]]; });
// --without: the same copy with quay, quay_east and sul_sueste taken out of its place list, to compare
const inject = o.without ? `{ const f = window.fetch; window.fetch = (u, ...a) => f(u, ...a).then(async r => String(u.url ?? u).split('?')[0].endsWith('/app/places.json') ? new Response(JSON.stringify((await r.json()).filter(n => !['quay', 'quay_east', 'sul_sueste'].includes(n)))) : r); }` : '';
const [W, H] = o.res.split('x').map(Number), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'sul-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', [new URL('../../tools/serve.py', import.meta.url).pathname, port], { cwd: process.env.SITE ?? new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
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
  await cmd('Page.addScriptToEvaluateOnNewDocument', { source: inject });
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false }); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?places=${process.env.PLACES ?? 'sul_sueste,quay,cebolas'}` });
  await until('page', '!!window.city?.ready', 90); await until('square', '!!window.city.square', 90);
  const look = ([pos, to, mm]) => run(`{ const T = city.square.town, d = T.drop(${pos[1]}); city.setCamera({ pos: [${pos[0]}, ${pos[1]}, ${pos[2]} - d], look: [${to[0]}, ${to[1]}, ${to[2]} - d], mm: ${mm} }); }`);      // the page shows the lower town raised by drop(y)
  await until('place list', '!!window.city.square?.town?.spots?.all.length', 90); await run(`fetch('/app/places.json').then(r => r.json()).then(l => { window.others = l; })`);
  const spot = `city.square.town.spots.all.find(p => p.folder === 'sul_sueste')`;
  await look(cams[0][1]); if (o.without) { await sleep(25000); if (await run(`!!${spot}`)) throw new Error('the station is still in the list'); } else await until('light version', `!!${spot}?.up`, 120); if (o.far) await sleep(9000); else if (!o.without) { await until('whole place', `!!${spot}?.full`, 150); await sleep(9000); } await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  for (const [n, [p]] of cams) console.log('floor under', n, await run(`(() => { const T = city.square.town; return [T.ground(${p[0]}, ${p[1]}), T.drop(${p[1]})].map(v => +(+v).toFixed(2)).join(' drop '); })()`));
  if (o.out) mkdirSync(o.out, { recursive: true });
  for (const [name, v] of cams) {
    await look(v); await sleep(2600);
    if (o.speed) { const m = await run('city.bench(90)'); console.log('speed', name.padEnd(12), m.msPerFrame.toFixed(1), 'ms,', (1000 / m.msPerFrame).toFixed(0), 'fps,', (m.triangles / 1e6).toFixed(2), 'M triangles,', m.calls, 'calls'); }
    if (o.share) console.log('share', name, await run(`(async () => { const S = city.scenes.flatMap(q => q.children), R = city.square.roots, l = [], n0 = await city.bench(6), f = m => [(m.triangles / 1e6).toFixed(2), m.calls, m.msPerFrame.toFixed(1)]; l.push(['all', ...f(n0)]);
      const parts = [...Object.entries(R), ...S.filter(c => !Object.values(R).includes(c)).map((c, i) => [(c.name || c.type) + '#' + i, c])];
      for (const [k, r] of parts) { if (!r?.visible) continue; const h = []; r.traverse(m => { if ((m.isMesh || m.isPoints) && m.layers.mask) { h.push([m, m.layers.mask]); m.layers.mask = 0; } }); if (!h.length) continue; const n = await city.bench(4); h.forEach(([m, a]) => { m.layers.mask = a; }); const t = n0.triangles - n.triangles, c = n0.calls - n.calls; if (t > 3e4 || c > 15) l.push([k, (t / 1e6).toFixed(2), c]); }
      return l.sort((a, b) => b[1] - a[1]).map(a => a.join(' ')).join(' | '); })()`));
    if (o.out) writeFileSync(join(o.out, name + '.jpg'), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
  }
  if (errors.length) throw new Error(errors.join('\n').slice(0, 3000)); ok = true;
} catch (e) { console.log('FAILED', e.message); } finally { chrome.removeAllListeners('exit'); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
process.exit(ok ? 0 : 1);
