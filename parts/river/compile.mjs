// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/river/compile.mjs: do the shaders of water.js compile? Draws nothing. NEXT=1: water-next.js.
import { spawn } from 'node:child_process';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
const port = 41000 + process.pid % 8000, dir = mkdtempSync(join(tmpdir(), 'river-c-')), server = spawn('python3', ['tools/serve.py', port], { cwd: new URL('../..', import.meta.url).pathname, stdio: 'ignore' }),
  chrome = spawn(process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--use-angle=metal', '--enable-gpu', '--no-first-run', '--remote-debugging-port=0', `--user-data-dir=${dir}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let title = '';
try {
  const ws = await new Promise((res) => { let s = ''; chrome.stderr.on('data', (d) => { s += d; const m = s.match(/ws:\/\/\S+/); if (m) res(m[0]); }); }), host = new URL(ws).host;
  await fetch(`http://${host}/json/new?http://127.0.0.1:${port}/parts/river/compile.html${process.env.NEXT ? "?next" : ""}`, { method: 'PUT' });
  for (let i = 0; i < 100 && !/^(OK|BAD)/.test(title); i++) { await new Promise((r) => setTimeout(r, 200)); title = (await (await fetch(`http://${host}/json`)).json()).find((t) => /compile.html/.test(t.url))?.title ?? ''; }
} finally {
  const gone = new Promise((r) => chrome.once('exit', r));
  chrome.kill(); server.kill(); await gone;
  rmSync(dir, { recursive: true, force: true, maxRetries: 5 });
}
console.log(title.slice(0, 3000));
process.exit(title.startsWith('OK') ? 0 : 1);
