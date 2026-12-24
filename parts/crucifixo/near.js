// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua do Crucifixo in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addCrucifixo(scene, kit)   at once: floor.glb (carries the walking, backs and roofs), house rows from far.  full(): part.glb, the rows
import { addRows } from '../chiado/rows.js';
import { stony } from '../walls/stony.js';
import { glaze } from '../windows/glass.js';
import { blocks, parked } from '../sapateiros_south/cars.js';
import { lanterns } from '../sapateiros_south/street.js';
import { shade } from '../ground/lay-next.js';
const grey = { dress: g => shade(g) };      // no blue paving in the shade (parts/ground)
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^crucifixo_floor_(asphalt|sett|calcada|steps)/;

const BANK = /^w97035329/, corner = [-85.6, -494.4, -469.7]; // the former bank: parts/carved/bank.py in two levels (bankhouse.py here) instead of two plain rows; x of its long front, y from and to

export async function addCrucifixo(scene, kit) {
  const [houses, walls, roofs, cars, far] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), json('./data/roofs.json'), json('./data/cars.json'), kit.load('crucifixo/floor.glb', grey)]);
  const kinds = {}; far.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, stony(houses.filter(h => !BANK.test(h.id))), { street: 8, windows: 8, wear: 1, roofs }), ground = kit.floor(far, FLOOR, kinds); scene.add(far); for (const l of lanterns(houses.filter(h => !h.open && !BANK.test(h.id)))) rows.spot('lamp', ...l); let carved = null, level = -1, real = null, row = null, job = 0, gone = false;
  const look = eye => { if (!carved) return false; const d = Math.hypot(Math.max(0, eye.x - corner[0], corner[0] - 14.4 - eye.x), Math.max(0, corner[1] + eye.z, -eye.z - corner[2])), l = d < 60 ? 1 : 2; if (l === level) return false; level = l; carved.traverse(o => { const m = /_bank_(\d)_/.exec(o.name); if (m) o.visible = +m[1] === l; }); return true; };
  return {
    ground, walls: [...rows.walls, ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] })), ...blocks(cars)], posts: [],
    async full(eye) {
      const my = ++job, [part, bank, standing] = await Promise.all([kit.load('crucifixo/part.glb', grey), kit.load('crucifixo/bank.glb', { dress: g => glaze(g, { across: 8, match: /_bank_glass$/, defines: kit.defines }) }), parked(kit, cars)]); await rows.full(eye);
      if (gone || my !== job) { standing.free(); kit.drop(standing.root); kit.drop(bank); return kit.drop(part); }
      carved = bank; level = -1; if (eye) look(eye); scene.add(bank);
      real = part; row = standing; if (eye) row.update(eye); scene.add(part, row.root); far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); if (row) { row.free(); kit.drop(row.root); } if (carved) kit.drop(carved); real = row = carved = null; rows.light(); far.visible = true; },
    update: eye => { const a = rows.update(eye), b = row?.update(eye), c = look(eye); return a || b || c; },
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
}
