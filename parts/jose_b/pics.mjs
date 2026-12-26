// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures in the walk for CHROME:  python3 tools/slot.py --pics timeout 200 node parts/jose_b/pics.mjs [name ...]      -> parts/jose_b/shots/<name>.jpg, places in cams.json; COUNT=1: also draws and triangles every 15 m, both ways
import { readFileSync, mkdirSync, rmSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const H = new URL('.', import.meta.url).pathname, cams = JSON.parse(readFileSync(H + 'cams.json')), names = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(cams); mkdirSync(H + 'shots', { recursive: true });
for (const n of names) rmSync(`${H}shots/${n}.jpg`, { force: true });
const w = await walkPage('jose_b', { width: 1100, height: 760, say: t => /warn|fail/i.test(t) && console.log(t) });
try {
  for (const n of names) { const [pos, look, mm] = cams[n]; await w.shot(`${H}shots/${n}.jpg`, pos, look, mm); console.log(n, await w.run('JSON.stringify({ draws: city.renderer?.info.render.calls, tris: city.renderer?.info.render.triangles })')); }
  console.log(w.errors.length ? w.errors.join('\n') : 'no errors');
} finally { await w.close(); }
