// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// addFarCordoaria in Chrome with plain light: pictures web-<view>.jpg; faces that show their back glow magenta and are counted (must be near 0).
// python3 tools/slot.py --pics node parts/cordoaria/web.mjs parts/cordoaria/shots
import { spawn } from 'node:child_process'; import { mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const out = process.argv[2], port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'cord-'));
const server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' });
const chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const quit = setTimeout(() => { console.error('too slow'); chrome.kill(); server.kill(); process.exit(1); }, 90000);
try {
  const ws = await new Promise(res => { let s = ''; chrome.stderr.on('data', d => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); });
  const page = (await (await fetch(`http://${new URL(ws).host}/json`)).json()).find(t => t.type === 'page'), sock = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => sock.onopen = r);
  let id = 0; const wait = new Map(); sock.onmessage = ({ data }) => { const m = JSON.parse(data); wait.get(m.id)?.(m); };
  const cmd = (method, params = {}) => new Promise(r => { wait.set(++id, r); sock.send(JSON.stringify({ id, method, params })); });
  const run = async e => { const r = (await cmd('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) console.error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text); return r.result?.value; };
  await cmd('Page.enable'); await cmd('Page.navigate', { url: `http://127.0.0.1:${port}/package.json` }); await new Promise(r => setTimeout(r, 1500));
  console.log(await run(`(async () => {
    const im = document.createElement('script'); im.type = 'importmap'; im.textContent = JSON.stringify({ imports: { three: '/node_modules/three/build/three.module.js', 'three/addons/': '/node_modules/three/examples/jsm/' } }); document.head.append(im);
    const THREE = await import('three'), { addFarCordoaria } = await import('/parts/cordoaria/far.js');
    const scene = new THREE.Scene(); scene.background = new THREE.Color(.45, .6, .8); const c = await addFarCordoaria(scene);
    scene.add(new THREE.HemisphereLight(0xcfe0ff, 0x887766, 1.6)); const sun = new THREE.DirectionalLight(0xfff2e0, 3); sun.position.set(-4760 - 60, 300, 330 + 260); sun.target.position.set(-4760, 0, 330); scene.add(sun, sun.target);
    const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(1280, 720);
    // back faces glow magenta: any seen from outside is a face turned the wrong way
    const back = new THREE.Mesh(c.geometry, new THREE.MeshBasicMaterial({ color: 0xff00ff, vertexColors: false, side: THREE.BackSide })); scene.add(back);
    window.shot = (p, l, mm, flip) => { back.visible = flip; const cam = new THREE.PerspectiveCamera(2*Math.atan(12*.84375/mm)*180/Math.PI, 16/9, .5, 3000), W = ([x, y, z]) => { const a = -6.45*Math.PI/180; return [-4759.98 + x*Math.cos(a) - y*Math.sin(a), z, 359.66 - x*Math.sin(a) - y*Math.cos(a)]; }; cam.position.set(...W(p)); cam.lookAt(...W(l)); R.render(scene, cam); const g = R.getContext(), b = new Uint8Array(1280*720*4); g.readPixels(0, 0, 1280, 720, g.RGBA, g.UNSIGNED_BYTE, b); let n = 0; for (let i = 0; i < b.length; i += 4) if (b[i] > 250 && b[i+1] < 5 && b[i+2] > 250) n++; return [n, R.domElement.toDataURL('image/jpeg', .9), R.info.render.calls]; };
    const q = c.geometry, bb = new THREE.Box3().setFromObject(c); return JSON.stringify({ tris: q.index.count/3, verts: q.attributes.position.count, min: bb.min, max: bb.max });
  })()`));
  const V = { river: [[-60, -110, 18], [-10, 20, -3], 24], west: [[-260, -60, 40], [-120, 30, -3], 28], north: [[60, 150, 40], [40, 30, -3], 24], northwest: [[-230, 130, 35], [-120, 40, -3], 28], top: [[0, 20, 330], [0, 21, 0], 26], court: [[0, 62, -5], [0, 37, -1], 24], courtE: [[-8, 48, -4.5], [40, 55, 0], 24], yard: [[-120, 100, 30], [-100, 50, -5], 28] };
  for (const [n, a] of Object.entries(V)) { const [bad, url, calls] = await run(`shot(${JSON.stringify(a).slice(1, -1)}, true)`); console.log(n, 'wrong-way pixels', bad, 'calls', calls); writeFileSync(join(out, `web-${n}.jpg`), Buffer.from(url.split(',')[1], 'base64')); }
} finally { clearTimeout(quit); const gone = new Promise(r => chrome.once('exit', r)); chrome.kill(); server.kill(); await gone; rmSync(dir, { recursive: true, force: true, maxRetries: 5 }); }
