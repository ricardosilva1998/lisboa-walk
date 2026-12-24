// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The part in the real page, with the light and the eye of the browser: picture and speed per view.
// The test page darkens x -56 to -47 below 4.5 m (rooms of the west row; the real walk leaves this out beyond y -89), so the lift is shown 40 m further west.
// python3 tools/slot.py --web node parts/lift/web.mjs <folder for pictures> name:x,y,z:x,y,z[:mm] ...      other parts: PARTS=road,lift
import { spawn } from 'node:child_process'; import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const [out, ...views] = process.argv.slice(2), port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'lift-')), sleep = ms => new Promise(r => setTimeout(r, ms));
const server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--force-device-scale-factor=1', '--window-size=1920,1080', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const quit = setTimeout(() => { console.error('too slow, stopped'); chrome.kill(); server.kill(); process.exit(1); }, 90000);
try {
  const ws = await new Promise(res => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => sock.onopen = r);
  let id = 0; const wait = new Map(); sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); wait.delete(m.id); if (m.method === 'Runtime.exceptionThrown') console.error('ERROR', m.params.exceptionDetails.exception?.description); if (m.method === 'Runtime.consoleAPICalled' && /error|warn/.test(m.params.type)) console.error(m.params.type, m.params.args.map(a => a.value ?? a.description).join(' ')); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); }), run = async expression => (await cmd('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true })).result.result.value;
  for (const d of ['Runtime', 'Page']) await cmd(d + '.enable');
  await cmd('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/?stats&parts=${process.env.PARTS ?? 'lift'}` }); while (!(await run('!!window.rossio?.ready'))) await sleep(500);
  await run(`document.querySelectorAll('p').forEach(p => p.style.display = 'none')`);
  await run(`rossio.scene.children.filter(c => { let hit = false; c.traverse(o => hit ||= /^lift_/.test(o.name)); return hit; }).forEach(c => { c.position.x -= 40; c.updateMatrixWorld(true); })`);
  // the test page joins single copies and loses their names, so the file is loaded once more, dressed in the page's own materials and dealt out as in the walk (near.js)
  if (!process.env.PARTS) await run(`(async () => { const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'), { deal } = await import('/parts/lift/near.js'), dress = new Map(), old = rossio.scene.children.filter(c => { let hit = false; c.traverse(o => { if (/^lift_/.test(o.material?.name)) { hit = true; dress.set(o.material.name, o.material); } }); return hit; });
    const { scene } = await new GLTFLoader().loadAsync('/parts/lift/part.glb'); scene.position.x = -40; scene.traverse(o => { if (o.isMesh) { o.material = dress.get(o.material.name) ?? o.material; o.castShadow = !o.material.transparent; o.receiveShadow = true; } }); rossio.scene.add(scene); old.forEach(c => c.removeFromParent()); window.liftDeal = deal(scene); })()`);
  for (const v of views) {
    const [name, p, l, mm = 26] = v.split(':'), [pos, look] = [p, l].map(a => { const [x, ...r] = a.split(','); return [x - 40*/lift/.test(process.env.PARTS ?? 'lift'), ...r]; }); await run(`rossio.setCamera({ pos: [${pos}], look: [${look}], mm: ${mm} })`); await run(`{ const [x, y, z] = [${pos}]; window.liftDeal?.({ x, y: z, z: -y }); }`); await sleep(2500);
    const b = await run('rossio.bench(60)'), s = await run('rossio.stats()'); console.log(name.padEnd(10), `${b.msPerFrame.toFixed(1)} ms per frame, ${s.fps.toFixed(0)} fps, ${(s.triangles/1e6).toFixed(2)} M triangles, ${s.calls} calls, eye ${(await run('rossio.eyeStops()')).toFixed(2)} stops`);
    writeFileSync(join(out, `web-${name}.png`), Buffer.from((await cmd('Page.captureScreenshot', { format: 'png' })).result.data, 'base64'));
  }
} finally { clearTimeout(quit); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
