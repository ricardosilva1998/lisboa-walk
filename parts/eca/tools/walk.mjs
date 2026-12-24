// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Both monuments in the real walk, as their streets load them (CHROME: tools/walkpage.mjs): python3 tools/slot.py --pics node parts/eca/tools/walk.mjs <eca|bandeira> [one view] -> parts/<part>/cache/look/walk/. Views in the monument's own metres (front to -y). Ends with 1 at a page error.
import { mkdirSync } from 'node:fs'; import { walkPage } from '../../../tools/walkpage.mjs';
const part = process.argv[2], M = { eca: { at: [-466, -331, 22.64], turn: 66, places: 'alecrim,cais_do_sodre,chiado,bica', views: { front: [[1.2, -9, 1.65], [0, 0, 1.9], 35], near: [[-.6, -4, 1.65], [-.2, 0, 2.7], 35], left: [[-6, -5, 1.65], [0, 0, 1.9], 35], right: [[6, -4, 1.65], [0, 0, 1.9], 35], back: [[-3.5, 6, 1.65], [0, 0, 1.9], 35], street: [[64.5, -19.5, 5.8], [0, 0, 2], 35], street_near: [[64.5, -19.5, 5.8], [0, 0, 2], 200] } },
  bandeira: { at: [-839.2, -509.6, -6.15], turn: -18.8, places: 'santos,cais_do_sodre', views: { front: [[0, -16, 1.65], [0, 0, 4.2], 35], left: [[-7, -10, 1.65], [0, 0, 3.8], 28], near: [[-1.4, -5.6, 1.65], [0, -1.4, 2.5], 28], lion: [[-6, -2, 1.65], [-.2, -1.6, 2.2], 40], back: [[5, 10, 1.65], [0, 0, 4.2], 28], far: [[-8, -70, 2], [0, 0, 4], 85] } },
  coelho: { at: [-365, 244, 58.75], turn: 0, places: 'sao_roque', add: "(await import('/parts/coelho/near.js')).addCoelho", views: { front: [[.6, -9, 1.65], [0, 0, 2.4], 28], boy: [[-1.6, -5.2, 1.65], [0, -1.9, 1.35], 40], left: [[-7, -6, 1.65], [0, 0, 2.3], 28], right: [[7, -4, 1.65], [0, 0, 2.3], 28], back: [[-3, 8, 1.65], [0, 0, 2.3], 28] } } }[part];
const t = M.turn * Math.PI / 180, at = ([x, y, z]) => [M.at[0] + x * Math.cos(t) - y * Math.sin(t), M.at[1] + x * Math.sin(t) + y * Math.cos(t), M.at[2] + z], out = `parts/${part}/cache/look/walk`; mkdirSync(out, { recursive: true });
const w = await walkPage(M.places, { width: 1280, height: 853 }); let bad = 0;
try {
  for (const [n, [pos, look, mm]] of Object.entries(M.views).filter(([n]) => !process.argv[3] || n === process.argv[3])) { await w.shot(`${out}/${n}.jpg`, at(pos), at(look), mm); console.log(n, JSON.stringify(at(pos).map(v => +v.toFixed(1))), await w.run(`city.square.town.spots.all.filter(p => p.up).map(p => p.folder + (p.full ? '*' : '')).join(' ')`)); }
  if (w.errors.length) { console.log('page errors:', [...new Set(w.errors)].slice(0, 6).join('\n')); bad = 1; }
} finally { await w.close(); }
process.exit(bad);
