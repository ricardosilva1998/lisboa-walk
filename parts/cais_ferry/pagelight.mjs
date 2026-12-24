// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The light form as one sees it from the station while two other places stand in full (places.js shows two). SLOT_LIMIT=300 python3 tools/slot.py --pics node parts/cais_ferry/pagelight.mjs      -> shots/page/light-<view>.jpg      (CHROME: slot.py looks for this word)
import { readFileSync } from 'node:fs';
import { walkPage } from '../../tools/walkpage.mjs';
const C = JSON.parse(readFileSync('parts/cais_ferry/cams.json')), w = await walkPage('cais_ferry,cais_do_sodre', { say: t => console.log(t) });
try {
  for (const n of ['front', 'door', 'farfront', 'promenade', 'back', 'river']) {
    const [pos, look, mm] = C[n]; await w.go(pos, look, mm ?? 24);
    console.log(n, await w.run(`(async () => { const p = city.square.town.spots.all.find(p => p.folder === 'cais_ferry'); p.up.full = undefined; await p.up.light(); city.square.town.redraw(); await new Promise(r => setTimeout(r, 1500)); let k = 0; city.square.town.scene.traverse(o => { if (o.isMesh && o.visible && /cf_board/.test(o.material?.name ?? '')) k++; }); return 'concrete meshes ' + k; })()`));
    await w.shot(`parts/cais_ferry/shots/page/light-${n}.jpg`);
  }
} finally { console.log('page errors:', JSON.stringify(w.errors)); await w.close(); }
if (process.argv[1].endsWith('pagelight.mjs')) process.exit(0);
