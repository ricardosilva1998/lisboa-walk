// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Crowns in the sun at five places of a package, to compare before and after.   python3 tools/slot.py --pics node parts/trees_lamps/treeshot.mjs <site folder> <out> [name,...]      (CHROME: tools/walkpage.mjs)
import { spawn } from 'node:child_process'; import { mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { walkPage } from '../../tools/walkpage.mjs';
const [site, out, only] = process.argv.slice(2), V = JSON.parse(readFileSync('parts/trees_lamps/treeshot.json')), PORT = 50000 + process.pid % 8000, server = spawn('python3', ['tools/serve.py', PORT, resolve(site)], { stdio: 'ignore' }); process.on('exit', () => server.kill()); mkdirSync(out, { recursive: true });
const w = await walkPage('vehicles', { width: 1280, height: 853 }), sleep = ms => new Promise(r => setTimeout(r, ms)); let bad = 0;
try {
  w.errors.length = 0; await w.run(`location.href = 'http://127.0.0.1:${PORT}/city/?nobrands&places=${JSON.parse(readFileSync(site + '/app/places.json')).join()}'`);
  for (let i = 0; !(await w.run(`location.port === '${PORT}' && !!window.city?.square?.town?.spots`).catch(() => false)); i++) { if (i > 300) throw new Error('the package did not get ready: ' + w.errors.join('\n')); await sleep(300); }
  await w.run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  for (const [n, [pos, look, mm]] of Object.entries(V)) { if (only && !only.split(',').includes(n)) continue;
    await w.go(pos, look, mm);
    for (let i = 0; i < 100; i++) { if (await w.run(`(() => { const s = city.square.town.spots, l = [...s.all].sort((a, b) => a.d - b.d).slice(0, 2); return !s.busy && l.every(p => p.full || p.d > 150); })()`)) break; await sleep(300); }
    await sleep(2500); await w.shot(`${out}/${n}.jpg`); const i = await w.run(`(() => { const i = city.renderer.info.render; return [(i.triangles / 1e6).toFixed(2) + ' M', i.calls + ' draws', 'exposure ' + city.renderer.toneMappingExposure]; })()`); console.log(n, i.join(', ')); }
  console.log('page errors:', w.errors.length, [...new Set(w.errors)].slice(0, 6).join('\n')); bad += w.errors.length;
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
