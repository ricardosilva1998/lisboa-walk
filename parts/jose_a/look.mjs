// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/duque/look.mjs for the cut test site: WALK=<site> ... python3 tools/slot.py --pics node parts/jose_a/look.mjs <out> jose_a parts/jose_a/cams.json [names]      CHROME: goes to the MacBook
import { mkdirSync, readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const [out, places, files, only] = process.argv.slice(2), cams = Object.entries(Object.assign({}, ...files.split(',').map(f => JSON.parse(readFileSync(f))))).filter(c => !only || only.split(',').includes(c[0])); mkdirSync(out, { recursive: true });
const w = await walkPage(places, { width: 1200, height: 800, site: process.env.WALK });
try { for (const [name, [pos, look, mm]] of cams) { await w.shot(`${out}/${name}.jpg`, pos, look, mm); const i = await w.run(`(() => { const r = city.renderer?.info?.render ?? city.square?.renderer?.info?.render; return r ? r.triangles + ' triangles, ' + r.calls + ' draws' : ''; })()`).catch(() => ''); console.log(name, i); }
  console.log(await w.run(`JSON.stringify(city.square.town.spots.all.map(p => [p.folder, p.full, !!p.up]))`)); if (w.errors.length) console.log('errors:', [...new Set(w.errors)].slice(0, 12).join('\n')); } finally { await w.close(); }
