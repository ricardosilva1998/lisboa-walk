// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures first, then every way out walked in the page, both ways, with the zone check's own steps (tools/zonecheck.js, ways(), without its long look at what is reached), plus the door of Bica's station and the paved corner to Cais do Sodré. (CHROME: tools/walkpage.mjs)
// SLOT_LIMIT=480 python3 tools/slot.py --pics node parts/alecrim/pagewalk.mjs [view,view] [--out folder]
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { parseArgs } from 'node:util'; import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals: [only = ''] } = parseArgs({ allowPositionals: true, options: { out: { type: 'string', default: 'parts/alecrim/cache/page' }, dry: { type: 'boolean' } } });
const cut = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('tools/zonecheck.js changed: ' + a); return s.replace(a, b); };
let js = readFileSync('tools/zonecheck.js', 'utf8');
js = cut(js, "P.outline);\n  const go", `P.outline).concat([{ name: "door of Bica's station", kind: 'extra', at: [-794.6, -351.4], path: [[-796.1, -353.36], [-793.97, -350.79], [-791.39, -345.79]] }, { name: 'paved corner to Cais do Sodré', kind: 'extra', at: [-535.2, -534.2], path: [[-535.6, -531.6], [-535.2, -534.2], [-535, -536.8]] }]);\n  const go`);
js = cut(js, "      if (way) continue;", "      say(`${way ? 'ok     ' : 'BLOCKED'} ${dir.padEnd(3)} ${c.name || c.kind} (${c.at.map(v => v.toFixed(1))})${way || !first ? '' : ` ${first.why} at ${first.at.map(v => v.toFixed(1))}`}`); if (way) continue;");
js = cut(js, "  // reach: half-metre steps", "  return { of, blocked, house };\n  // reach: half-metre steps");
writeFileSync('parts/alecrim/cache/ways.page.js', js); if (o.dry) process.exit(0);
const views = JSON.parse(readFileSync('parts/alecrim/views.json', 'utf8')), t0 = Date.now(), say = t => console.log(((Date.now() - t0) / 1000).toFixed(0).padStart(4), t), w = await walkPage('alecrim,cais_do_sodre,chiado,bica', { width: 1280, height: 853, say });
mkdirSync(o.out, { recursive: true });
try {
  for (const n of only.split(',').filter(n => views[n])) { await w.shot(`${o.out}/${n}.jpg`, ...views[n]); say('picture ' + n); }
  const r = await w.run(`import('/parts/alecrim/cache/ways.page.js').then(m => m.ways('alecrim', t => console.log(t)))`);
  say(`${r.of - r.blocked.length} of ${r.of} ways out ok both ways; into a house, not counted: ${r.house.map(h => h.name || h.kind).join(', ') || 'none'}`); console.log(JSON.stringify(r.blocked));
  console.log('page errors:', w.errors.length, w.errors.slice(0, 5).join('\n'));
} finally { await w.close(); }
process.exit(0);
