// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Opens the walk in a Chrome of its own, for tests and pictures: const w = await walkPage('figueira,madalena'); await w.run('js'); await w.shot('a.jpg', pos, look, mm); await w.close();      { site: folder } opens that test site instead of the project
// Start the script that uses it through `python3 tools/slot.py --pics node ...`; it must contain the word CHROME, or slot.py does not send it to the MacBook.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
export async function walkPage(places, { width = 960, height = 640, say = () => {}, site } = {}) {
  const root = new URL('..', import.meta.url).pathname, port = 41000 + (process.pid % 8000), dir = mkdtempSync(join(tmpdir(), 'walkpage-')), sleep = ms => new Promise(r => setTimeout(r, ms));
  const server = spawn('python3', ['tools/serve.py', port, ...site ? [resolve(site), root] : []], { cwd: root, stdio: 'ignore' });
  const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', `--window-size=${width},${height}`, '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  let done = false; const errors = [], close = async () => { done = true; const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await Promise.race([gone, sleep(5000)]); rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); };
  process.on('exit', () => { chrome.kill(); server.kill(); });
  try {
    const ws = await new Promise((res, rej) => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); chrome.on('exit', () => rej(new Error('Chrome did not start: ' + s.slice(-400)))); });
    const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl), waiting = new Map(); await new Promise(r => (sock.onopen = r));
    sock.onclose = () => { if (!done) { console.log('Chrome went away'); process.exit(3); } }; let id = 0;
    sock.onmessage = ({ data }) => { const m = JSON.parse(data); waiting.get(m.id)?.(m); waiting.delete(m.id); if (m.method === 'Runtime.consoleAPICalled') { const t = m.params.args.map(a => a.value ?? a.description).join(' '); if (m.params.type === 'error') errors.push(t.slice(0, 300)); else say(t); } if (m.method === 'Runtime.exceptionThrown') errors.push(m.params.exceptionDetails.exception?.description ?? m.params.exceptionDetails.text); };
    const cmd = (method, params = {}) => new Promise(r => { waiting.set(++id, r); sock.send(JSON.stringify({ id, method, params })); }), run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result.value; };
    for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
    await cmd('Emulation.setDeviceMetricsOverride', { width, height, deviceScaleFactor: 1, mobile: false });
    await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/city/${site ? 'index.html' : ''}?nobrands&places=${places}` });
    for (let i = 0; !(await run('!!window.city?.square?.town?.spots').catch(() => false)); i++) { if (i > 600) throw new Error('the page did not get ready: ' + errors.join('\n')); await sleep(300); }
    await run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
    // pos, look: true heights (the street page leans its camera, so its own numbers differ)
    const go = (pos, look, mm = 24) => run(`(async () => { const t = city.square.town, d = t.drop(${pos[1]}), low = ([x, y, z]) => [x, y, z - d]; city.setCamera({ pos: low(${JSON.stringify(pos)}), look: low(${JSON.stringify(look)}), mm: ${mm} }); for (let i = 0; i < 300 && (i < 20 || t.spots.busy || !t.near(${pos[0]}, ${pos[1]}, 60)); i++) await new Promise(r => setTimeout(r, 100)); await new Promise(r => setTimeout(r, 1200)); })()`);
    const shot = async (file, pos, look, mm) => { rmSync(file, { force: true }); if (pos) await go(pos, look, mm); writeFileSync(file, Buffer.from((await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 90 })).result.data, 'base64')); };
    return { run, go, shot, errors, close };
  } catch (e) { await close(); throw e; }
}
