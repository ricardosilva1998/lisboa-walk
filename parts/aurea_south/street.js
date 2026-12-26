// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Áurea from Santa Justa to the lions' bank in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking, backs) and the painted rows; full(): part.glb and the houses of parts/chiado/rows.js, with the shared walls, windows and roofs
import { addRows } from '../chiado/rows.js';
import { glaze } from '../windows/glass.js';
import { lay, shade } from '../ground/lay-next.js';
import { key, keyStones } from '../ground/key.js';
import { spread } from '../ground/strew.js';
import crossings from '../ground/aurea.js';
import { wearModel } from '../walls/wear.js';

const WIDE = 12.9, FLOOR = /^aurea_south_floor_(asphalt|sett|calcada|steps)/; // metres from wall to wall
const HAND = '689733366_ÁE'; // the lions' bank: hand.glb stands there, houses.json keeps the front for its roof
const stone = (g) => wearModel(g, (o) => /_stone/.test(o.material.name) && { kind: 'stone', much: .25, ground: [.73, 0, .0117] }); // the street falls 1.2 cm a metre to the south
const LIGHTS = [-196.6, -249.4, -302.9, -359.6].flatMap((y) => [-41.14, -33.94].map((x) => ({ x: x + (y + 200) * .019394, y, r: .12 }))); // parts/trees_lamps/lights_aurea.glb: beside the kerb, before each crossing
const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };

// the hill rises behind the west fronts, the shops' rooms (7 m deep) are level: without this the street's paving comes up through their floor, 1.4 m at the back. No triangle crosses these fronts
function indoors(floor, houses) {
  floor.updateMatrixWorld(true); const v = floor.position.clone();
  floor.traverse((o) => {
    if (!o.isMesh || !/_floor_calcada$/.test(o.material.name)) return; const p = o.geometry.attributes.position, old = o.geometry.index.array, keep = [];
    for (let i = 0; i < old.length; i += 3) {
      const t = [0, 1, 2].map((k) => { v.fromBufferAttribute(p, old[i + k]).applyMatrix4(o.matrixWorld); return [v.x, -v.z]; });
      if (!houses.some(({ a, b }) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / L, uy = (b[1] - a[1]) / L, along = t.map(([x, y]) => (x - a[0]) * ux + (y - a[1]) * uy), deep = t.map(([x, y]) => (y - a[1]) * ux - (x - a[0]) * uy); return Math.min(...along) > -.1 && Math.max(...along) < L + .1 && Math.min(...deep) > -.05 && Math.min(...deep) < 7.5; })) keep.push(old[i], old[i + 1], old[i + 2]);
    }
    o.geometry.setIndex(keep);
  });
}

export async function addAureaSouth(scene, kit) {
  const [{ outline }, all, sides, roofs, far, away] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/walls.json'), json('./data/roofs.json'), keyStones().then((stones) => kit.load('aurea_south/floor.glb', { dress: (g) => { shade(g); key(g, stones, { only: /_calcada_key$/, flat: true }); } })), kit.load('aurea_south/hand_far.glb', { dress: stone })]), kinds = {};
  const houses = all.filter((f) => f.id !== HAND), lions = all.find((f) => f.id === HAND);
  far.name = 'aurea_south_floor_near_or_far'; // parts/carmo_streets looks for this name: while it stands, their plain body of Grandella ends at x -57.5
  const west = houses.filter((f) => f.id.endsWith('_ÁW')); indoors(far, west);
  far.traverse((o) => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const ground = kit.floor(far, FLOOR, kinds), rows = addRows(scene, houses, { near: 14, shows: 1, street: WIDE, windows: WIDE, wear: 1, roofs });
  const worn = (g) => { indoors(g, west); shade(g, { only: /_asphalt_(white|yellow)$/, skip: /^$/ }); lay(g, { outline, walls: [...rows.walls, ...sides.map((w) => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3] }))], use: 1, only: /_floor_(asphalt|calcada(_\w+)?)$/ }); }; // worn asphalt and dirt at the walls: parts/ground
  scene.add(far, away); let real = [], job = 0, gone = false;
  for (const f of houses) { // bracket lanterns on the walls of the long street, every 20 m, the two sides taking turns (photos 248, 260)
    const dx = f.b[0] - f.a[0], dy = f.b[1] - f.a[1], l = Math.hypot(dx, dy); if (Math.abs(dx) > 2 || f.a[0] > -25) continue;
    const between = [...f.bays.slice(1).map((b, i) => (b + f.bays[i]) / 2), .3, l - .3].filter((t) => f.bays.every((b) => Math.abs(b - t) > .95)); if (!between.length) continue; // never in front of a window
    for (let y = Math.ceil(Math.min(f.a[1], f.b[1]) / 20) * 20 + (dy > 0 ? 0 : 10); y < Math.max(f.a[1], f.b[1]) - .5; y += 20) if (y > Math.min(f.a[1], f.b[1]) + .5) { const want = (y - f.a[1]) / dy * l, t = between.reduce((p, q) => Math.abs(q - want) < Math.abs(p - want) ? q : p) / l; rows.spot('lamp', f.a[0] + dx * t, f.a[1] + dy * t, f.base + 6.4, Math.atan2(-dx, dy)); }
  }
  return {
    ground, walls: [...rows.walls, ...sides.map((w) => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] })), /* the bank's pedestals stand 1.3 m out on the pavement */ { ax: lions.b[0] - 1.35, ay: lions.b[1], bx: lions.a[0] - 1.35, by: lions.a[1], z0: -7, z1: 18 }, /* and their two ends, or one walks through all of them */ ...[lions.a, lions.b].map(([x, y], i) => i ? { ax: x, ay: y, bx: x - 1.35, by: y, z0: -7, z1: 18 } : { ax: x - 1.35, ay: y, bx: x, by: y, z0: -7, z1: 18 }), /* Grandella's side in Rua da Assunção */ { ax: -44.55, ay: -253.75, bx: -57.6, by: -253.75, z0: -4, z1: 20 }, { ax: -44.15, ay: -232.4, bx: -44.55, by: -253.7, z0: -4, z1: 20 }], posts: LIGHTS,
    async full(eye) { const my = ++job, parts = await Promise.all([kit.load('aurea_south/hand.glb', { dress: stone }), kit.load('aurea_south/part.glb', { dress: worn }), ...spread(kit, ground, crossings), kit.load('trees_lamps/lights_aurea.glb')]); glaze(parts[0], { across: WIDE, defines: kit.defines }); await rows.full(eye); if (gone || my !== job) return parts.forEach(kit.drop); real = parts; scene.add(...parts); far.visible = away.visible = false; },
    light() { job++; real.forEach(kit.drop); real = []; rows.light(); far.visible = away.visible = true; },
    update: (eye) => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); kit.drop(away); },
  };
}
