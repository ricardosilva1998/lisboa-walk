// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node drive/look.mjs [--at x,y,heading] [--query "cars=…"] [--do "js"] [--shot file.jpg] [--res 1600x900]: opens the page in its own Chrome, runs steps, takes pictures.
// --page and --ready: another page, and what must be true there before the steps start.
// --root: another folder to show, such as a copy of the walk.
// --do is run in the page with `drive` and these helpers: hold({W: seconds, A: …}), wait(s), shot(name), real('keyDown', 'KeyW', modifiers) for a key as the browser itself gives it (sound starts only then). Fails on any page error.
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parseArgs } from 'node:util';
const { values: o } = parseArgs({ options: { at: { type: 'string' }, query: { type: 'string', default: '' }, page: { type: 'string', default: '/drive/' }, root: { type: 'string', default: '.' }, ready: { type: 'string', default: '!!window.drive?.ready && window.drive.car.view !== undefined && window.far.stats().missing === 0' }, do: { type: 'string', default: "await shot('start')" }, out: { type: 'string', default: 'drive/shots' }, res: { type: 'string', default: '1600x900' } } }),
  [W, H] = o.res.split('x').map(Number),
  port = 41000 + process.pid % 8000,
  dir = mkdtempSync(join(tmpdir(), 'drive-')),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms)),
  server = spawn('python3', ['tools/serve.py', port, o.root], { cwd: new URL('..', import.meta.url).pathname, stdio: 'ignore' }),
  chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--mute-audio', '--force-device-scale-factor=1', `--window-size=${W},${H}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let ok = false;
mkdirSync(o.out, { recursive: true });
try {
  const ws = await new Promise((res, rej) => {
      let s = '';
      chrome.stderr.on('data', (d) => ((s += d), /ws:\/\/\S+/.test(s) && res(s.match(/ws:\/\/\S+/)[0])));
      chrome.on('exit', (code, signal) => rej(new Error(`Chrome did not start (${code ?? signal}): ${s}`)));
    }),
    page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find((t) => t.type === 'page'),
    sock = new WebSocket(page.webSocketDebuggerUrl),
    waits = new Map(),
    errors = [];
  await new Promise((r) => (sock.onopen = r));
  let id = 0;
  const cmd = (method, params = {}) => new Promise((r) => (waits.set(++id, r), sock.send(JSON.stringify({ id, method, params })))),
    run = async (e) => {
      const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result;
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description);
      return r.result.value;
    };
  sock.onmessage = ({ data }) => {
    const m = JSON.parse(data),
      p = m.params;
    waits.get(m.id)?.(m);
    waits.delete(m.id);
    if (m.method === 'Runtime.bindingCalled' && p.name === 'realKey') {
      const [type, code, modifiers] = JSON.parse(p.payload);
      cmd('Input.dispatchKeyEvent', { type, code, key: code.replace(/^Key/, '').toLowerCase(), windowsVirtualKeyCode: code.length === 4 ? code.charCodeAt(3) : 18, modifiers }).then(() => run('window.keyDone()'));
    } else if (m.method === 'Runtime.bindingCalled') cmd('Page.captureScreenshot', { format: 'jpeg', quality: 86 }).then((r) => (writeFileSync(join(o.out, `${p.payload}.jpg`), Buffer.from(r.result.data, 'base64')), run('window.shotDone()')));
    if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(p.type)) (p.type === 'error' ? errors : { push: (t) => console.log('[warn]', t) }).push(p.args.map((a) => a.value ?? a.description).join(' ').slice(0, 900));
    if (m.method === 'Runtime.exceptionThrown') errors.push(p.exceptionDetails.exception?.description ?? p.exceptionDetails.text);
    if (m.method === 'Log.entryAdded' && p.entry.level === 'error' && !/favicon/.test(p.entry.url)) errors.push(p.entry.text + ' ' + p.entry.url);
  };
  for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
  for (const name of ['takeShot', 'realKey']) await cmd('Runtime.addBinding', { name });
  await cmd('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: 1, mobile: false });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}${o.page}?${[o.at && `at=${o.at}`, o.query].filter(Boolean).join('&')}` });
  for (let i = 0; !(await run(o.ready)); i++) {
    if (errors.length || i > 300) throw new Error('page did not get ready: ' + errors.join('\n'));
    await sleep(200);
  }
  await run(`window.wait = s => new Promise(r => setTimeout(r, s * 1000));
    window.shot = n => new Promise(r => { window.shotDone = r; takeShot(n); });
    window.real = (type, code, modifiers = 0) => new Promise(r => { window.keyDone = r; realKey(JSON.stringify([type, code, modifiers])); });
    window.press = (c, down) => document.body.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code: c, bubbles: true, cancelable: true }));
    window.hold = keys => Promise.all(Object.entries(keys).map(async ([k, s]) => { const c = k.length === 1 ? 'Key' + k : k; press(c, true); await wait(s); press(c, false); }));
    window.tell = () => ({ x: +drive.car.p[0].toFixed(1), y: +drive.car.p[1].toFixed(1), z: +drive.car.p[2].toFixed(2), kmh: +(drive.car.speed * 3.6).toFixed(1), gear: drive.car.gear, sel: drive.car.select, heading: Math.round(drive.car.heading() * 57.3), kinds: drive.car.wheels.map(w => w.kind).join(), fps: Math.round(window.far.stats().fps) });`);
  await sleep(1200);
  const got = await run(`(async () => { ${o.do} })()`);
  if (got !== undefined) console.log(typeof got === 'string' ? got : JSON.stringify(got, null, 1));
  if (errors.length) throw new Error('page errors:\n' + errors.join('\n'));
  ok = true;
} finally {
  chrome.removeAllListeners('exit');
  const gone = new Promise((r) => chrome.once('exit', r));
  chrome.kill();
  server.kill();
  if (chrome.exitCode === null && chrome.signalCode === null) await gone; // it may have ended long ago: then say why
  rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
}
process.exit(ok ? 0 : 1);
