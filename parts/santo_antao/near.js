// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Behind the doors of Rua das Portas de Santo Antao: Casa do Alentejo (hall, stair, Moorish courtyard), roofs and dome of the Coliseu, passage to the Patio do Tronco. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: outside.glb (roofs, dome, church: near and far the same) and floor.glb (never seen, carries the walking).  update(): the insides, loaded and drawn by the distance to their own doors
// No full() on purpose: the page shows only the two nearest places in full (MOST in app/places.js), here Restauradores and sao_domingos; the rooms would stay black, the passage always (158 m from our outline)
// Needs from parts/sao_domingos: the door and the passage open, their bodies of these houses gone (NOTES.md, "The line for sao-domingos")

import * as THREE from 'three';
import { clothe } from '../walls/surfaces.js';
import { carve, pictures } from '../carved/relief.js';
import { paint } from './paint.js';
import { strew } from '../ground/strew.js';
import { addRoofs } from '../roofs/roofs.js';
import { skylight, stained } from '../windows/leadlight.js';

// the potted palms come with colours for the open sky: here they get the courtyard's light (light.court at their leaves and pots) and belong to the inside
const indoors = (g) => { const seen = new Set(); g.traverse((o) => { if (!o.isMesh) return; o.name = `inside__${o.name}`; if (!seen.has(o.material)) { seen.add(o.material); o.material.color.multiplyScalar(/leaves/.test(o.material.name) ? 0.71 : 0.6); } }); };

// The light painted into the colours darkens a surface, but not the open sky's reflection on it, which lies over dark floors like milk: only this share of it comes in through the glass roof. The tiles get the same from parts/walls (next/shine.json)
// OPEN: an eye indoors opens; a colour in the model ends at 1, the shade of the street, so the courtyard gets the rest here (light.py takes it off again where the sun comes in, and on the stair)
const OPEN = 2.7, SKY = 0.2, AO = '#include <aomap_fragment>';
const dim = (g, bright = 1) => {
  const seen = new Set();
  g.traverse((o) => {
    const m = o.isMesh && o.material;
    if (!m || seen.has(m) || m.name === 'sa_glass') return;
    seen.add(m);
    m.color.multiplyScalar(bright);
    if (/^sa_(tiles|fields)/.test(m.name)) return;
    const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m);
    m.customProgramCacheKey = () => key() + 'indoors';
    m.onBeforeCompile = function (s, r) { was.call(this, s, r); if (!s.fragmentShader.includes(AO)) throw new Error('santo_antao: the shader has changed'); s.fragmentShader = s.fragmentShader.replace(AO, `${AO}\n reflectedLight.indirectSpecular *= ${SKY};`); };
  });
  return g;
};

// tile patterns of parts/walls: stars with zigzag border round the courtyard (two sides of its walk lie .45 m higher), tile fields in the passage (foot follows its slope, 2.7 to 3.0)
const TILES = [
  { of: 'sa_tiles', look: 'moorish', kind: 'tiles', much: 0.3, foot: 4.4 }, { of: 'sa_tiles_high', look: 'moorish', kind: 'tiles', much: 0.3, foot: 4.85 },
  { of: 'sa_fields', look: 'passage', kind: 'tiles', much: 0.6, foot: [4.3052, -0.025994, -0.007288] },
];

// worn plaster outside: blind sides of the Alentejo and of the house over the passage, church, yard walls
const OUTSIDE = [
  { of: 'sa_side', look: 'cream_retaining', edges: true, much: 0.8 }, { of: 'sa_church', look: 'church_white', foot: 2, much: 0.6 },
  { of: 'sa_yard', look: 'garden_wall', foot: 3, top: 6.2, much: 0.9 },
];

// old setts of parts/ground on passage and yard, cut out of floor.glb: dark, with a paler strip along both walls of the passage (metres along it, metres to its left)
const [PX, PY, DX, DY] = [-50.18, 399.22, -0.9629, -0.26996], P = (s, o) => [PX + DX * s - DY * o, PY + DY * s + DX * o];
const setts = (floor) => [
  { area: [[-90, 380], [-40, 380], [-40, 425], [-90, 425]], of: floor, only: /^sa_walk_sett$/, tone: [1.0, 0.93, 0.84] },
  ...[-1.42, 1.42].map((o) => ({ area: [P(-0.1, o - 0.37), P(10.9, o - 0.37), P(10.9, o + 0.37), P(-0.1, o + 0.37)], of: floor, only: /^sa_walk_sett$/, turn: 0.273, tone: [1.5, 1.4, 1.26], lift: 0.02 })),
];

// carved plaster of parts/carved: middle of the courtyard, and the height where each pattern starts
const PLASTER = { middle: [28, 245], foot: { band: 12.98, stars: 6.65, vine: 9.2, net: 11.6, lozenge: 11.6 } };

// file by file, written out one by one: publish/build.py looks for these lines
const FILES = {
  inside: [
    async (kit) => { const load = await pictures(); return kit.load('santo_antao/inside.glb', { dress: (g) => { carve(clothe(g, TILES), { ...PLASTER, load }); dim(paint(g), OPEN); stained(g); } }); },
    (kit) => kit.load('trees_lamps/palms_santo_antao.glb', { dress: (g) => { indoors(g); dim(g, OPEN); } }),
  ],
  passage: [
    (kit) => kit.load('santo_antao/passage.glb', { dress: (g) => { clothe(g, TILES); dim(paint(g)); } }), // with the Coliseu's foyer
    (kit, floor) => kit.load('ground/worn.glb', { dress: (g) => { strew(null, setts(floor))(g); g.traverse((o) => { if (o.isMesh) o.name = 'passage__setts'; }); } }),
  ],
};
const HOLDS = { inside: ['inside'], passage: ['passage', 'foyer'] };
const COME = 90, GO = 150, AGAIN = 15000;      // metres to the nearest door: from COME on the files are fetched, beyond GO given back; ms until a failed one is asked for again
// name of a mesh before "__" -> its door [x, y] and how far from it the inside is drawn; what lies behind walls is far from every door
export const SHOWN = { inside: [[11.5, 241.1], [28, 245], 34], passage: [[-50.2, 399.3], [-66, 404], 40], foyer: [[-13.5, 319], [-13.5, 319], 45] };
const FLOOR = /^sa_walk_/;

// the simple city's ground that goes missing round passage and yard (plan.py: leftover), laid again with the city's own material: kind, slope x, slope y, corners. The material is the city's and stays when we go
function again(list, material) {
  const g = new THREE.BufferGeometry(), put = (name, size, f) => g.setAttribute(name, new THREE.Float32BufferAttribute(list.flatMap((t) => t[3].flatMap((p) => f(t, p))), size));
  put('position', 3, (t, [x, y, z]) => [x, z, -y]); put('slope', 2, ([, a, b]) => [a, b]); put('kind', 1, ([k]) => k); put('down', 1, () => 0); put('across', 1, () => 4 * 8191 / 65535);
  const m = new THREE.Mesh(g, material); m.receiveShadow = true; m.name = 'ground_again';
  return m;
}

export async function addSantoAntao(scene, kit) {
  const json = (u) => fetch(u).then((r) => { if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); });
  const [walk, apron, list, outside, floor] = await Promise.all([json(new URL('./walk.json', import.meta.url)), json(new URL('./data/apron.json', import.meta.url)), json(new URL('./data/roofs.json', import.meta.url)), kit.load('santo_antao/outside.glb', { dress: (g) => { clothe(g, OUTSIDE); skylight(g); } }), kit.load('santo_antao/floor.glb')]);
  const kinds = {};
  floor.traverse((o) => { if (o.isMesh) kinds[o.material.name] = o.material.name.replace(FLOOR, ''); });
  const ground = kit.floor(floor, FLOOR, kinds);
  floor.visible = false;
  const laid = again(apron, kit.far.material);
  scene.add(outside, floor, laid);
  const roofs = addRoofs(scene, list, { defines: kit.defines });
  await roofs.full();
  const rooms = Object.fromEntries(Object.keys(FILES).map((k) => [k, { job: null, got: null, until: 0 }]));
  let over = false, was = '';
  async function bring(k) { // all files of one door together, or none
    const room = rooms[k], job = room.job = {}, all = await Promise.allSettled(FILES[k].map((load) => load(kit, floor))), lost = all.find((r) => r.reason);
    if (over || room.job !== job || lost) for (const r of all) if (r.value) kit.drop(r.value);
    if (over || room.job !== job) return;
    if (lost) { room.job = null; room.until = performance.now() + AGAIN; console.error(`santo_antao: ${k} did not come, asked for again in ${AGAIN / 1000} s`, lost.reason); return; }
    room.got = all.map((r) => r.value); was = '';
    for (const g of room.got) g.visible = false; // until the next update() has looked at the distance
    scene.add(...room.got);
  }
  const give = (k) => { const room = rooms[k]; for (const g of room.got ?? []) kit.drop(g); room.job = room.got = null; was = ''; };
  return {
    ground,
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    update(eye) { // eye: x east, y up, z south
      const far = Object.fromEntries(Object.entries(SHOWN).map(([k, [a, b]]) => [k, Math.min(Math.hypot(eye.x - a[0], -eye.z - a[1]), Math.hypot(eye.x - b[0], -eye.z - b[1]))]));
      const near = {};
      for (const [k, room] of Object.entries(rooms)) {
        const d = Math.min(...HOLDS[k].map((n) => far[n]));
        if (!room.job && d < COME && performance.now() >= room.until) bring(k);
        else if (room.job && d > GO) give(k);
        for (const n of HOLDS[k]) near[n] = !!room.got && far[n] < SHOWN[n][2];
      }
      const now = JSON.stringify(near);
      if (now === was) return false;
      was = now;
      for (const { got } of Object.values(rooms)) for (const g of got ?? []) { g.visible = true; g.traverse((o) => { if (o.isMesh) o.visible = near[o.name.split('__')[0]]; }); }
      outside.traverse((o) => { const k = o.isMesh && o.name.match(/^shut([a-z]+)__/)?.[1]; if (k) o.visible = !near[k]; }); // black behind a door as long as its inside is not drawn
      return true;
    },
    dispose() { over = true; Object.keys(rooms).forEach(give); roofs.dispose(); kit.drop(outside); kit.drop(floor); laid.removeFromParent(); laid.geometry.dispose(); },
  };
}
