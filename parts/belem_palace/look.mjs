// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of this place in the real walk (CHROME: tools/walkpage.mjs, so the MacBook takes it).   SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/belem_palace/look.mjs [name or start of a name,...]     -> cache/look/
import { mkdirSync, readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const views = JSON.parse(readFileSync(new URL('views.json', import.meta.url), 'utf8')), only = process.argv[2]?.split(','), out = 'parts/belem_palace/cache/look'; mkdirSync(out, { recursive: true });
const w = await walkPage('belem_palace,belem_river', { width: 1280, height: 853 });
try {
  for (const [n, v] of Object.entries(views)) if (!only || only.some(k => n.startsWith(k))) { await w.shot(`${out}/${n}.jpg`, v.pos, v.look, v.mm); console.log(n, JSON.stringify(await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : ''))`))); }
} finally { if (w.errors?.length) console.log('ERRORS', w.errors.slice(0, 8)); await w.close(); }
