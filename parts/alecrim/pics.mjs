// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures in the real walk (CHROME: tools/walkpage.mjs), views.json from views.py.   SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/alecrim/pics.mjs [name,name] [--out folder]
import { mkdirSync, readFileSync } from 'node:fs'; import { parseArgs } from 'node:util'; import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals: [only] } = parseArgs({ allowPositionals: true, options: { out: { type: 'string', default: 'parts/alecrim/cache/page' } } });
const views = JSON.parse(readFileSync(new URL('views.json', import.meta.url), 'utf8')), names = Object.keys(views).filter(n => !only || only.split(',').includes(n)), w = await walkPage('alecrim,cais_do_sodre,chiado,bica', { width: 1280, height: 853 });
mkdirSync(o.out, { recursive: true });
try {
  for (const n of names) { await w.shot(`${o.out}/${n}.jpg`, ...views[n]); console.log(n, JSON.stringify(await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : ''))`))); }
  if (w.errors.length) console.log('page errors:', w.errors.slice(0, 8).join('\n'));
} finally { await w.close(); }
process.exit(0);
