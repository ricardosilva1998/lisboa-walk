// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Opens the page fresh at a chapter's address and says how far the chapter is from where it should stand (px): node menu/landing/hash.check.mjs [url]
import { spawn } from 'node:child_process'; import { mkdtempSync } from 'node:fs';
const dir = mkdtempSync('/tmp/hash-'), port = 9000 + Math.floor(Math.random() * 900);
spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', `--remote-debugging-port=${port}`, `--user-data-dir=${dir}`, 'about:blank'], { stdio: 'ignore' });
let v; for (let i = 0; i < 60 && !v; i++) { await new Promise(r => setTimeout(r, 200)); v = await fetch(`http://127.0.0.1:${port}/json/version`).then(r => r.json()).catch(() => 0); }
const ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r); let n = 0; const w = {}; ws.onmessage = m => { m = JSON.parse(m.data); w[m.id]?.(m.result ?? m.error); };
const cmd = (method, params = {}, sessionId) => new Promise(r => { w[++n] = r; ws.send(JSON.stringify({ id: n, method, params, sessionId })); }), wait = ms => new Promise(r => setTimeout(r, ms));
const url = process.argv[2] ?? 'http://127.0.0.1:5180/menu/landing/a.html'; let bad = 0;
for (const [wd, h] of [[1024, 768], [1900, 900], [390, 844]]) for (const id of ['maps', 'teams', 'versions', 'v8', 'releases', 'paper', 'roadmap', 'follow']) {
  const { targetId } = await cmd('Target.createTarget', { url: 'about:blank' }), { sessionId } = await cmd('Target.attachToTarget', { targetId, flatten: true });
  await cmd('Emulation.setDeviceMetricsOverride', { width: wd, height: h, deviceScaleFactor: 1, mobile: wd < 760 }, sessionId); await cmd('Page.navigate', { url: `${url}?h${id}${wd}#${id}` }, sessionId); await wait(2600);
  const r = await cmd('Runtime.evaluate', { returnByValue: true, expression: `(() => { const e = document.getElementById('${id}'), pad = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop) || 0; return [Math.round(e.getBoundingClientRect().top - pad), Math.round(scrollY), document.documentElement.scrollHeight - innerHeight - Math.round(scrollY)]; })()` }, sessionId);
  const [off, y, left] = r.result.value, ok = Math.abs(off) < 60 || ['releases', 'roadmap', 'follow'].includes(id) && y === 0 || left < 3 && off > 0; bad += !ok; console.log(ok ? 'ok ' : 'BAD', wd, id, 'off by', off, 'scrolled', y, 'left', left); await cmd('Target.closeTarget', { targetId });
}
console.log(bad ? bad + ' wrong' : 'all right'); await cmd('Browser.close'); process.exit();
