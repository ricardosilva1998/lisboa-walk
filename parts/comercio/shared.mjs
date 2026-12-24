// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The square in the shared walk (/city/?places=comercio), the page every colour and every step is judged in.
//   python3 tools/slot.py --pics node parts/comercio/shared.mjs --views front,north --shot parts/comercio/cache/r8
//   python3 tools/slot.py --web node parts/comercio/shared.mjs --walk        real keys through every way out; also frame times
//   ... --web ... --bench        ms per picture, triangles and draw calls with and without square, arch and king
//   --views names from views.js, --light: before the detailed version is in, --js code, --swap app/town.js=parts/comercio/cache/town.js,...: tries a changed file without touching it
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
import { VIEWS } from './views.js';
const { values: o } = parseArgs({ options: { views: { type: 'string', default: '' }, shot: { type: 'string', default: 'parts/comercio/cache/shared' }, walk: { type: 'boolean' }, bench: { type: 'boolean' }, light: { type: 'boolean' }, js: { type: 'string' }, swap: { type: 'string' }, only: { type: 'string' }, places: { type: 'string', default: 'comercio' } } }),
  port = 41000 + (process.pid % 8000),
  dir = mkdtempSync(join(tmpdir(), 'comercio-')),
  swaps = (o.swap ?? '').split(',').filter(Boolean).map((q) => q.split('=')),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' }),
  chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1920,1080', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
mkdirSync(o.shot, { recursive: true });
let ok = false,
  failed = false;
// Every way out and round, in true positions: from the first point to the last with the W key, turning towards the next point. A way is whole when each point is reached.
const WAYS = {
  arch_to_square: [[27.4, -600], [26.9, -626], [26.4, -634], [26.4, -650], [-10, -700]],
  arcade_through_arch: [[-20, -633.6], [12.4, -634.25], [26.4, -634.5], [40.4, -634.75], [75, -635.4]],
  rua_do_ouro: [[-30, -650], [-45, -640], [-45, -612], [-45, -585]],
  rua_da_prata: [[85, -650], [99, -640], [99, -612], [99.5, -585]],
  rua_do_arsenal: [[-55, -644], [-75, -644.5], [-96, -645], [-112, -645]],
  rua_da_alfandega: [[110, -645], [120, -648.4], [134, -648.4], [150, -648.4], [160, -648.6]],
  behind_terrace: [[-70.6, -768], [-70.4, -752], [-70, -735]], // between the arches and the planters
  through_terrace: [[-58, -749.8], [-66.3, -749.8], [-66.3, -753]], // in at the opening
  river_road_west: [[-40, -795], [-58, -808], [-66, -813], [-88, -813], [-100, -812]],
  river_road_east: [[95, -812], [120, -815], [136, -815], [150, -815]],
  west_arcade: [[-60, -660], [-74.6, -662], [-74.9, -700], [-75.6, -770]],
  east_arcade: [[112, -664], [125, -663.6], [124.9, -700], [124.4, -770]],
  steps_down: [[21, -815], [21, -838], [21, -855]],
  beach: [[12, -815], [12, -827.5], [-6, -827.5], [-8, -836], [-30, -838], [-60, -832], [-74, -830]],
  round_the_king: [[24, -765], [45, -741], [24, -716], [3, -741], [24, -765]],
};
let said = '';
try {
  const ws = await new Promise((res, rej) => {
      let s = '';
      chrome.stderr.on('data', (d) => ((s += d), (said = s.slice(-900)), s.match(/ws:\/\/\S+/) && res(s.match(/ws:\/\/\S+/)[0])));
      chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s)));
    }),
    page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
    sock = new WebSocket(page.webSocketDebuggerUrl),
    wait = new Map(),
    errors = [];
  await new Promise((r) => (sock.onopen = r));
  sock.onclose = () => { if (!ok && !failed) { console.log('Chrome went away after ' + Math.round(process.uptime()) + ' s: ' + said); server.kill(); process.exit(3); } };
  let id = 0;
  sock.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    wait.get(m.id)?.(m);
    wait.delete(m.id);
    if (m.method === 'Fetch.requestPaused') cmd('Fetch.fulfillRequest', { requestId: m.params.requestId, responseCode: 200, responseHeaders: [{ name: 'content-type', value: /js(\?|$)/.test(m.params.request.url) ? 'text/javascript' : 'application/octet-stream' }], body: readFileSync(swaps.find(([a]) => m.params.request.url.includes('/' + a))[1]).toString('base64') });
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push(m.params.args.map((a) => a.value ?? a.description).join(' ').slice(0, 600));
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
  };
  const cmd = (method, params = {}) => new Promise((r) => (wait.set(++id, r), sock.send(JSON.stringify({ id, method, params })))),
    run = async (e) => {
      const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    },
    until = async (e, s = 120) => {
      const t = Date.now();
      while (!(await run(`!!(${e})`))) {
        if (Date.now() - t > s * 1000) throw new Error(`waited in vain for ${e}: ${errors.join('\n')}`);
        await sleep(200);
      }
    },
    key = (type, code) => cmd('Input.dispatchKeyEvent', { type, code, key: code, windowsVirtualKeyCode: code === 'KeyW' ? 87 : 16 });
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  if (o.swap) await cmd('Fetch.enable', { patterns: swaps.map(([a]) => ({ urlPattern: '*/' + a + '*' })) });
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/?nobrands&places=${o.places}` });
  await until('window.city?.town?.spots');
  // eye at true heights: the street page is flat and leans its camera
  await run(`window.stand = (p, l, mm) => { const t = city.town, d = t.drop(p[1]); city.setCamera({ pos: [p[0], p[1], p[2] - d], look: [l[0], l[1], l[2] - d], mm }); }; window.spot = () => city.town.spots.all.find((p) => p.folder === 'comercio'); document.querySelectorAll('p').forEach((p) => { p.style.display = 'none'; })`);
  await run(`stand([20, -700, -4.8], [26, -640, 2], 22)`);
  await until(o.light ? 'spot().up' : 'spot().full && !city.town.spots.busy', 300);
  await until('!city.town.missing');
  await sleep(4000);
  console.log('stands after', await run('Math.round(performance.now())'), 'ms;', JSON.stringify(await run('(({ fps, triangles, calls }) => ({ fps, triangles, calls }))(city.stats())')));
  if (o.js) console.log(JSON.stringify(await run(o.js)));
  const done = {}; // the same view twice: west.jpg, west-2.jpg
  for (const v of o.views.split(',').filter(Boolean)) {
    const [pos, look, fov] = VIEWS[v];
    await run(`stand(${JSON.stringify(pos)}, ${JSON.stringify(look)}, ${18 / Math.tan((fov * Math.PI) / 360) * (9 / 16)})`);
    await sleep(3500);
    writeFileSync(join(o.shot, `${v}${done[v] ? '-' + ++done[v] : ((done[v] = 1), '')}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
  }
  if (o.bench)
    for (const v of ['north', 'east', 'feet', 'through', 'cais', 'west']) {
      const [pos, look, fov] = VIEWS[v];
      await run(`stand(${JSON.stringify(pos)}, ${JSON.stringify(look)}, ${18 / Math.tan((fov * Math.PI) / 360) * (9 / 16)})`);
      await sleep(2500);
      const [w, n, by] = await run(`(async () => { const t = city.town.scene, ours = t.children.filter((o) => { let q = /^(comercio|arch|king_jose) /.test(o.name); o.traverse((m) => { q ||= /^arch_/.test(m.name); }); return q; });
        const all = await city.bench(90); ours.forEach((o) => t.remove(o)); const bare = await city.bench(90); ours.forEach((o) => t.add(o)); const by = {}; for (const [k, r] of [['square', /^comercio /], ['king', /^king_jose /], ['arch', null]]) { const list = ours.filter((o) => (r ? r.test(o.name) : !/^(comercio|king_jose) /.test(o.name))); list.forEach((o) => t.remove(o)); const q = await city.bench(2); list.forEach((o) => t.add(o)); by[k] = [+((all.triangles - q.triangles) / 1e6).toFixed(2), all.calls - q.calls]; } window.oursNames = ours.map((o) => o.name || '(arch near)'); return [all, bare, by]; })()`);
      console.log(v.padEnd(8), `with ${w.msPerFrame.toFixed(1)} ms, without ${n.msPerFrame.toFixed(1)}; adds ${((w.triangles - n.triangles) / 1e6).toFixed(2)} M triangles, ${w.calls - n.calls} calls (all: ${(w.triangles / 1e6).toFixed(2)} M, ${w.calls}); of it [M, calls] ${JSON.stringify(by)}`);
    }
  if (o.bench) console.log('taken out:', await run('oursNames.join(", ")'));
  if (o.walk) {
    let bad = 0;
    await run(`window.gaps = []; window.deep = []; (function each(b) { requestAnimationFrame((n) => { if (window.going) { gaps.push([n - b, Math.round(city.me.x), Math.round(city.me.y)]); const z = city.me.z + city.town.drop(city.me.y); if (window.was !== undefined && Math.abs(z - was) > .3) deep.push([+(z - was).toFixed(2), +city.me.x.toFixed(1), +city.me.y.toFixed(1)]); window.was = z; } else window.was = undefined; each(n); }); })(performance.now())`);
    for (const [name, points] of Object.entries(WAYS)) {
      if (o.only && !o.only.split(',').includes(name)) continue;
      const [[x, y], ...rest] = points;
      await run(`stand([${x}, ${y}, (city.town.under(${x}, ${y})?.z ?? city.town.ground(${x}, ${y})) + 1.62], [${rest[0]}, -4.8], 22)`);
      await sleep(1500);
      await key('rawKeyDown', 'ShiftLeft');
      await key('rawKeyDown', 'KeyW');
      await run('window.going = true');
      let stop = null;
      for (const [a, b] of rest) {
        let still = 0, last = await run('[city.me.x, city.me.y]');
        for (let i = 0; Math.hypot(last[0] - a, last[1] - b) > 0.8; i++) {
          await run(`(() => { const { x, y } = city.me, z = city.camera.position.y; city.setCamera({ pos: [x, y, z], look: [${a}, ${b}, z] }); })()`);
          await sleep(250);
          const now = await run('[city.me.x, city.me.y]');
          still = Math.hypot(now[0] - last[0], now[1] - last[1]) < 0.05 ? still + 1 : 0;
          last = now;
          if (still > 6 || i > 400) { stop = `stopped at ${last.map((v) => v.toFixed(1))} on the way to ${a}, ${b}`; break; }
        }
        if (stop) break;
      }
      await run('window.going = false');
      await key('keyUp', 'KeyW');
      await key('keyUp', 'ShiftLeft');
      if (stop) bad++;
      const met = stop && (await run(`(() => { const v = city.town.spots.all.find((p) => p.folder === 'vehicles')?.up; return v?.solid?.(city.me.x, city.me.y, .6)?.length ? 'a vehicle stands in the way' : 'no vehicle near'; })()`));
      console.log(stop ? 'NO ' : 'ok ', name, stop ?? '', met ?? '');
    }
    console.log(await run(`(() => { const g = gaps.map((q) => q[0]).sort((a, b) => a - b), at = (q) => g[Math.floor(q * (g.length - 1))].toFixed(1); return 'ms per picture while walking: median ' + at(.5) + ', 95 % ' + at(.95) + ', longest ' + at(1) + ' of ' + g.length + '; slowest places ' + JSON.stringify([...gaps].sort((a, b) => b[0] - a[0]).slice(0, 6).map(([m, x, y]) => [Math.round(m), x, y])) + '; steps over 30 cm ' + JSON.stringify(deep.slice(0, 12)); })()`));
    if (bad) throw new Error(bad + ' ways closed');
  }
  if (errors.length) throw new Error(errors.join('\n'));
  ok = true;
  console.log('OK');
} catch (e) {
  failed = true; // first the reason: the closing line of Chrome, which we end ourselves below, must not hide it
  console.log('FAILED after ' + Math.round(process.uptime()) + ' s: ' + (e.stack ?? e));
} finally {
  chrome.removeAllListeners('exit');
  const gone = new Promise((r) => chrome.once('exit', r));
  chrome.kill();
  server.kill();
  await gone;
  rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(ok ? 0 : 1);
