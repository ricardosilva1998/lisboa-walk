// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// python3 tools/slot.py --web node parts/comercio/check.mjs [--views shore,above] [--shot folder] [--old] [--bench] [--lost] [--sleep] [--zoom x,y,w,h] [--js code] [--pre code, before the pictures]
// Opens the test page in its own Chrome, takes the views, fails on any page error. --bench: milliseconds per picture without and with the square, its draw calls and triangles. --lost: graphics card reset. --sleep: ten seconds asleep.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { views: { type: 'string', default: 'shore,above,steps,air' }, shot: { type: 'string' }, near: { type: 'boolean' }, river: { type: 'boolean' }, bench: { type: 'boolean' }, lost: { type: 'boolean' }, sleep: { type: 'boolean' }, film: { type: 'string' }, js: { type: 'string' }, pre: { type: 'string' } } }),
  port = 41000 + process.pid % 8000,
  dir = mkdtempSync(join(tmpdir(), 'river-')),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' }),
  chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1920,1080', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
if (o.shot) mkdirSync(o.shot, { recursive: true });
let ok = false;
try {
  const ws = await new Promise((res, rej) => {
      let s = '';
      chrome.stderr.on('data', (d) => ((s += d), s.match(/ws:\/\/\S+/) && res(s.match(/ws:\/\/\S+/)[0])));
      chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s)));
    }),
    page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
    sock = new WebSocket(page.webSocketDebuggerUrl),
    wait = new Map(),
    errors = [];
  await new Promise((r) => (sock.onopen = r));
  let id = 0;
  sock.onmessage = ({ data }) => {
    const m = JSON.parse(data);
    wait.get(m.id)?.(m);
    wait.delete(m.id);
    if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) {
      const t = m.params.args.map((a) => a.value ?? a.description).join(' ');
      if (!/Context Lost|Context Restored/.test(t)) (console.log(`[${m.params.type}]`, t.slice(0, 2500)), errors.push(t.slice(0, 200)));
    }
    if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text);
  };
  const cmd = (method, params = {}) => new Promise((r) => (wait.set(++id, r), sock.send(JSON.stringify({ id, method, params })))),
    run = async (e) => {
      const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    },
    until = async (e) => {
      for (let i = 0; !(await run(e)); i++) {
        if (errors.length || i > 250) throw new Error(`waited in vain for ${e}: ${errors.join('\n')}`);
        await sleep(200);
      }
    },
    picture = async (name) => o.shot && writeFileSync(join(o.shot, `${name}.jpg`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64'));
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  const views = o.views.split(',');
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/parts/comercio/?view=${views[0].split(':')[0]}${o.near ? '&near' : ''}${o.river ? '&river' : ''}` });
  await until('!!window.test && far.ready');
  await run(`document.querySelectorAll('.over').forEach(p => p.style.visibility = 'hidden')`);
  if (o.pre) await run(o.pre);
  for (const v of views) {
    const [place, only] = v.split(':'); // air:dark = the view air, only the shader's number dark
    await run(`test.view('${place}')`);
    await until('far.stats().missing === 0');
    await sleep(2500); // the charts take a few pictures
    await picture(v.replace(':', '-'));
    if (o.film) for (let i = 1; i < +o.film; i++) (await sleep(350), await picture(`${v}-${i}`));
    if (o.bench) {
      const t = await run(`(async () => { const near = far.scene.getObjectByName('comercio near') ?? far.scene.getObjectByName('comercio far'), t = [[], []], n = [];
        for (let i = 0; i < 7; i++) for (const k of [0, 1]) { near.visible = !!k; await far.bench(4); t[k].push(await far.bench(12)); n[k] = [far.stats().calls, far.stats().triangles]; }
        return { ms: t.map((v) => v.sort((a, b) => a - b)[3]), n }; })()`);
      console.log(v.padEnd(8), `without the square ${t.ms[0].toFixed(2)} ms, with it ${t.ms[1].toFixed(2)} ms; the square: ${t.n[1][0] - t.n[0][0]} draw calls, ${((t.n[1][1] - t.n[0][1]) / 1e6).toFixed(2)} M triangles`);
    }
  }
  if (o.lost) {
    await picture('lost-before');
    await run(`(() => { const x = far.renderer.getContext().getExtension('WEBGL_lose_context'); x.loseContext(); setTimeout(() => x.restoreContext(), 500); })()`);
    await sleep(5000);
    await picture('lost-after');
    const px = await run(`(async () => { await far.bench(2); const g = far.renderer.getContext(), p = new Uint8Array(4); g.readPixels(960, 100, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p); return [...p]; })()`);
    assert(px[0] + px[1] + px[2] > 30, `water is black after a graphics reset: ${px}`);
    console.log('graphics reset OK', px);
  }
  if (o.sleep) {
    const a = await run('river.river.material.uniforms.time.value');
    await cmd('Page.setWebLifecycleState', { state: 'frozen' });
    await sleep(6000);
    await cmd('Page.setWebLifecycleState', { state: 'active' });
    const b = await run(`new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(river.river.material.uniforms.time.value))))`);
    await run(`(() => { const t = performance.now(); while (performance.now() - t < 3000); })()`);
    const c = await run(`new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => r(river.river.material.uniforms.time.value))))`);
    assert(b - a < 1.5 && c - b < 0.5, `time jumps: ${b - a} s after 6 s asleep, ${c - b} s after a 3 s pause`);
    console.log(`sleep OK: 6 s asleep moved the water ${(b - a).toFixed(2)} s, a 3 s pause ${(c - b).toFixed(2)} s`);
  }
  if (o.js) console.log(JSON.stringify(await run(o.js)));
  assert.deepEqual(errors, []);
  ok = true;
  console.log('OK');
} finally {
  chrome.removeAllListeners('exit');
  const gone = new Promise((r) => chrome.once('exit', r));
  chrome.kill();
  server.kill();
  await gone;
  rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(ok ? 0 : 1);
