// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua da Conceição in the shared walk: parts/baixa_cross/cross.js plus wall lanterns. At once: floor.glb (carries the walking, backs, roofs, tram wires) and the house rows from far; full(): part.glb and the rows
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay-next.js';
import { rest } from '../ground/rest.js';
import { haberdasher } from '../windows/haberdasher.js';
const OLD_SHOPS = { '97035249_CS': [[10.43, 'green']], '97035303_CS': [[14.7, 'brown']] };      // photos 599, 602; openings in data/hand.json
const rusty = g => { g.traverse(o => { if (/_steel$/.test(o.material?.name)) { o.material.color.setRGB(.26, .24, .22); o.material.roughness = .95; } }); return g; };      // rails: times the .33 on the vertices, dark steel as in city/road.js, no white lines in the sun (photos 583, 607, 691)
export const street = place => async (scene, kit) => {
  const json = async p => { const r = await fetch(new URL(`../${place}/${p}`, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = new RegExp(`^${place}_floor_(asphalt|sett|calcada|steps)`);
  const [{ outline }, houses, walls, roofs, far] = await Promise.all([json('place.json'), json('data/houses.json'), json('data/walls.json'), json('data/roofs.json'), kit.load(`${place}/floor.glb`)]);
  const kinds = {}; far.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  await rest(); const rows = addRows(scene, houses, { street: 9, windows: 9, roofs, dress: haberdasher(OLD_SHOPS) });
  await rest(); for (const f of houses) { const dx = f.b[0] - f.a[0], dy = f.b[1] - f.a[1], l = Math.hypot(dx, dy); if (Math.abs(dy) > 2 || l < 8) continue;      // lanterns on the street with the trams, at the left end of a house and every 16 m on (photos 607, 633, 730)
    for (let d = .6; d < l - 4; d += 16) rows.spot('lamp', f.a[0] + dx * d / l, f.a[1] + dy * d / l, f.base + 6.4, Math.atan2(-dx, dy)); }
  await rest(); const ground = kit.floor(far, FLOOR, kinds); await rest(); scene.add(far); let real = null, job = 0, gone = false;
  const feet = [...rows.walls, ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))], worn = g => lay(rusty(g), { outline, walls: feet, use: 1, only: /_floor_(asphalt|sett(_gutter)?|calcada(_\w+)?)$/ });      // worn asphalt and paving: parts/ground; not the steel of the rails
  return {
    ground, walls: feet, posts: [],
    async full(eye) { const my = ++job, part = await kit.load(`${place}/part.glb`, { dress: worn }); await rows.full(eye); if (gone || my !== job) return kit.drop(part); real = part; scene.add(part); far.visible = false; },
    light() { job++; if (real) kit.drop(real); real = null; rows.light(); far.visible = true; },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
};
