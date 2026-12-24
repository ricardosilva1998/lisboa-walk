// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The light version in the real walk: SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/panteao/page.mjs      pictures in parts/panteao/cache/page, page errors (CHROME: tools/walkpage.mjs)
import { mkdirSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const out = 'parts/panteao/cache/page', views = { stair: [[1188, -283, 30.8], [1222, -276, 37], 24], foot: [[1189, -273.5, 31], [1198, -280, 28.8], 24], wall: [[1212, -314, 26.4], [1226, -290, 34], 24] }; mkdirSync(out, { recursive: true });
const w = await walkPage('padrao', { width: 1400, height: 933 }); let bad = 0;
try { for (const [n, [pos, look, mm]] of Object.entries(views)) { await w.shot(`${out}/${n}.jpg`, pos, look, mm); const there = await w.run(`!!city.square.town.scene.getObjectByName('panteao far')`); if (!there) bad++; console.log(n, 'light version there:', there); }
  if (w.errors.length) { bad++; console.log('page errors:', w.errors.slice(0, 6).join('\n')); } } finally { await w.close(); }
process.exit(bad ? 1 : 0);
