// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// python3 tools/slot.py --pics node parts/river/shaders.check.mjs [--next] [--keep: houses walked away from keep their material, to test one cause] [--out folder]
// Which shaders are made while somebody walks? The real start (/menu/, PLAY, landing in Rossio), then six stops down Rua Augusta to the river. Counts programs and the time spent waiting for them; the count does not depend on how busy the computer is.
// Each new program: type, its own key, and what sets it apart from the most similar one that was there; 'made again' = the same key existed and had been thrown away. Fails if the river makes any on foot.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { next: { type: 'boolean' }, keep: { type: 'boolean' }, out: { type: 'string' } } }),
  root = new URL('../..', import.meta.url).pathname,
  port = 41000 + (process.pid % 8000),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port], { cwd: root, stdio: 'ignore' }),
  STOPS = [['mouth', 36, -112], ['Augusta', 35, -180], ['Augusta south', 33, -420], ['arch', 30, -640], ['square', 30, -720], ['Cais', 30, -790]],
  probe = `{ const P = window.made = { inside: 0, list: [], when: {}, play: false }, g = WebGL2RenderingContext.prototype;
    for (const k of ['getProgramInfoLog', 'linkProgram']) { const f = g[k]; g[k] = function (...a) { const t = performance.now(), r = f.apply(this, a); P.list.push([k, performance.now() - t, P.inside]); if (k === 'linkProgram') { const w = window.walk, at = !P.play ? 'before PLAY' : w?.covered ? 'behind the screen' : w?.paused ? 'in the flight' : 'on foot'; (P.when[at] ??= [0, 0])[P.inside]++; } return r; }; }
    const hook = setInterval(() => { const r = window.city?.town?.river; if (!r) return; clearInterval(hook); const u = r.update; r.update = (...a) => { P.inside = 1; try { return u.apply(r, a); } finally { P.inside = 0; } }; }, 5);
    let last = 0; P.frames = []; (function f() { const t = performance.now(); if (last) P.frames.push(t - last); last = t; requestAnimationFrame(f); })(); }`;
if (o.out) mkdirSync(o.out, { recursive: true });
async function once() {
  const dir = mkdtempSync(join(tmpdir(), 'river-')),
    chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--no-first-run', '--window-size=1280,720', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank']);
  try {
    const ws = await new Promise((res, rej) => {
        let s = '';
        chrome.stderr.on('data', (d) => ((s += d), s.match(/ws:\/\/\S+/) && res(s.match(/ws:\/\/\S+/)[0])));
        chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s)));
      }),
      tab = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
      sock = new WebSocket(tab.webSocketDebuggerUrl),
      wait = new Map(),
      errors = [];
    await new Promise((r) => (sock.onopen = r));
    let id = 0;
    const cmd = (method, params = {}) => new Promise((r) => (wait.set(++id, r), sock.send(JSON.stringify({ id, method, params }))));
    sock.onmessage = ({ data }) => {
      const m = JSON.parse(data);
      wait.get(m.id)?.(m);
      wait.delete(m.id);
      if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
      if (m.method === 'Fetch.requestPaused') {
        const city = m.params.request.url.includes('/city/main.js'), was = ' dirt.dispose(); m.dispose(); };';
        let code = readFileSync(join(root, city ? 'city/main.js' : 'parts/river/water-next.js'), 'utf8');
        if (city && !code.includes(was)) errors.push('city/main.js has changed: --keep finds nothing to swap');
        if (city) code = code.replace(was, ' dirt.dispose(); };');
        cmd('Fetch.fulfillRequest', { requestId: m.params.requestId, responseCode: 200, responseHeaders: [{ name: 'content-type', value: 'text/javascript' }], body: Buffer.from(code).toString('base64') });
      }
    };
    const run = async (e) => {
        const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
        if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
        return r.result.value;
      },
      until = async (e, s) => {
        const t = Date.now();
        while (!(await run(`!!(${e})`))) {
          if (Date.now() - t > s * 1000) throw new Error(`waited in vain for ${e} ${errors.join(' ')}`);
          await sleep(200);
        }
      };
    for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
    if (o.next || o.keep) await cmd('Fetch.enable', { patterns: [...(o.next ? [{ urlPattern: '*/parts/river/water.js' }] : []), ...(o.keep ? [{ urlPattern: '*/city/main.js' }] : [])] });
    await cmd('Page.addScriptToEvaluateOnNewDocument', { source: probe });
    await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/menu/` });
    await until('window.walk?.progress?.() >= 1 && window.joined?.filled', 240);
    await run('made.play = true, 0');
    await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()`);
    await until('!walk.paused', 240);
    console.log('  programs made [normal picture, river]:', JSON.stringify(await run('made.when')));
    let left = 0;
    for (const [name, x, y] of STOPS) {
      const r = await run(`(async () => { made.list.length = made.frames.length = 0; const G = city.renderer.info.programs, had = new Set(G); const z = city.town.ground(${x}, ${y}) ?? 0, d = city.town.drop(${y}); city.jump({ pos: [${x}, ${y}, z + 1.62 - d], look: [${x - 2}, ${y - 60}, z + 1.2 - d] }); for (let t = performance.now(), n = -1, still = t; performance.now() - t < 5000 && (performance.now() - t < 1200 || performance.now() - still < 600); ) { if (made.list.length !== n) (n = made.list.length), (still = performance.now()); await new Promise((r) => setTimeout(r, 50)); } const own = made.list.filter((q) => q[2]), all = made.list, ms = (l) => Math.round(l.reduce((s, q) => s + q[1], 0)), n = (l) => l.filter((q) => q[0] === 'linkProgram').length;
        const parts = (p) => p.cacheKey.split(','), fresh = G.filter((p) => !had.has(p)).map((p) => { const k = parts(p); let best = null, d = 1e9; for (const q of had) { if (q.type !== p.type) continue; const l = parts(q), c = l.length === k.length ? k.reduce((n, v, i) => n + (v !== l[i]), 0) : 1e6; if (c < d) (d = c), (best = l); } return [p.type, k.filter((v) => /^[A-Za-z]\\w{2,}$/.test(v)).slice(-3).join(' '), d === 0 ? 'made again' : d < 1e6 ? k.map((v, i) => (v === best[i] ? 0 : [i, String(best[i]).slice(0, 60), v.slice(0, 60)])).filter(Boolean).slice(0, 5) : 'like nothing before: ' + p.cacheKey.slice(0, 160)]; });
        return { fresh, inView: city.town.river.inView, river: [n(own), ms(own)], everything: [n(all), ms(all)], longest: made.frames.sort((a, b) => b - a).slice(0, 3).map(Math.round) }; })()`);
      if (r.river[0]) left++;
      console.log(' ', name.padEnd(14), JSON.stringify(r));
      if (o.out) writeFileSync(join(o.out, `${name.replace(' ', '-')}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 88 })).result.data, 'base64'));
    }
    if (errors.length) throw new Error(errors.join('\n'));
    return left;
  } finally {
    chrome.removeAllListeners('exit');
    const gone = new Promise((r) => chrome.once('exit', r));
    chrome.kill();
    await gone;
    rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
  }
}
let code = 0;
try {
  if (await once()) (console.log('FAIL: the river makes programs while somebody walks'), (code = 1));
} catch (e) {
  console.error(e);
  code = 1;
}
server.kill();
process.exit(code);
