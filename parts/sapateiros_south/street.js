// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua dos Sapateiros from Santa Justa to Conceição in the shared walk: parts/baixa_cross/cross.js with bracket lanterns on the walls. Form: parts/sky/NOTES.md, "How a new place plugs in".
import { addRows } from '../chiado/rows.js';
import { stony } from '../walls/stony.js';
import { blocks, parked } from './cars.js';
import { shade } from '../ground/lay-next.js';

const grey = { dress: (g) => shade(g) }; // no blue paving in the shade (parts/ground)
const NAME = 'sapateiros_south', FLOOR = /^sapateiros_south_floor_(asphalt|sett|calcada|steps)/, STEP = 24; // metres between two lanterns of one side (photos 450, 463)
const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };

export function lanterns(houses) { // [x, y, z, angle]: between two windows of the long street's fronts, the two sides taking turns
  const out = [];
  for (const f of houses) {
    const dx = f.b[0] - f.a[0], dy = f.b[1] - f.a[1], low = Math.min(f.a[1], f.b[1]), high = Math.max(f.a[1], f.b[1]); if (Math.abs(dx) > Math.abs(dy)) continue;
    for (let y = Math.ceil(low / STEP) * STEP + (dy > 0 ? 0 : STEP / 2 - STEP); y < high - .5; y += STEP) if (y > low + .5) {
      const L = Math.hypot(dx, dy), want = (y - f.a[1]) / dy * L, free = [...f.bays.slice(1).map((b, i) => (b + f.bays[i]) / 2), .3, L - .3].filter((t) => f.bays.every((b) => Math.abs(b - t) > .95)); if (!free.length) continue; // no wall without a window
      const t = free.reduce((p, q) => Math.abs(q - want) < Math.abs(p - want) ? q : p); out.push([f.a[0] + dx * t / L, f.a[1] + dy * t / L, f.base + 6.2, Math.atan2(-dx, dy)]);
    }
  }
  return out;
}

export async function addSapateirosSouth(scene, kit) {
  const [houses, walls, roofs, cars, far] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), json('./data/roofs.json'), json('./data/cars.json'), kit.load('sapateiros_south/floor.glb', grey)]), kinds = {};
  far.traverse((o) => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, stony(houses), { street: 8, windows: 8, wear: 1, roofs }), ground = kit.floor(far, FLOOR, kinds); scene.add(far); for (const l of lanterns(houses)) rows.spot('lamp', ...l);
  let real = null, row = null, job = 0, gone = false;
  return {
    ground, walls: [...rows.walls, ...walls.map((w) => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] })), ...blocks(cars)], posts: [],
    async full(eye) {
      const my = ++job, [part, standing] = await Promise.all([kit.load('sapateiros_south/part.glb', grey), parked(kit, cars)]); await rows.full(eye);
      if (gone || my !== job) { standing.free(); kit.drop(standing.root); return kit.drop(part); }
      real = part; row = standing; if (eye) row.update(eye); scene.add(part, row.root); far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); if (row) { row.free(); kit.drop(row.root); } real = row = null; rows.light(); far.visible = true; },
    update: (eye) => { const a = rows.update(eye), b = row?.update(eye); return a || b; },
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
}
