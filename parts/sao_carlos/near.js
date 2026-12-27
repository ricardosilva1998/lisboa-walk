// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Teatro São Carlos, its square and the streets round it in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: light ground (carries the walking until the real one is there), light big buildings, plain bodies, the row houses' light version. full(): PARTS, trees and the real row houses
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { meet, neighbours } from '../comercio/near.js';
import { bodies, thinner, unmirrored } from '../sao_domingos/near.js';
import { glaze } from '../windows/glass.js';
import { gallery } from '../windows/gallery.js';
import { sideWalls } from '../holes/side.js';
import { addStairs } from '../stairs/stairs.js';
import { saoCarlos } from '../stairs/orders.js';
import { kerb } from '../kerb/kerb.js';
import { lay, shade } from '../ground/lay-next.js';
import { rails } from '../ground/rails.js';
import { seam } from '../ground/seam.js';
import { spread, marks, castIron } from '../ground/strew.js';
import { wearModel } from '../walls/wear.js';

// rain runs, damp and patches on the garden walls, the museum and the school, which stood there in one blotchy beige (parts/walls). ground: the foot of the plain walls follows no plane, so no damp there
const weathered = (g) => wearModel(g, (o) => ({ sc_wall: { kind: 'plaster', much: 1, calm: .35, ground: -99 }, sc_plaster: { kind: 'plaster', much: 1.3, ground: -99 }, sc_oldwall: { kind: 'plaster', much: 1.2, calm: .4, ground: -99 }, sc_stone: { kind: 'stone', much: .25, calm: .5, ground: [9.5288, -.1061, .0578] } })[o.material.name]);

// big.py gave the museum's low wing in Rua Serpa Pinto a cornice, and the wall of its terrace goes on over it: a ledge that ended in the middle of the wall (27 December; big.py no longer builds it)
const noLedge = (g) => g.traverse((o) => {
  if (!o.isMesh || o.material.name !== 'sc_cut') return;
  o.updateWorldMatrix(true, false);
  const p = o.geometry.attributes.position, I = o.geometry.index, v = new THREE.Vector3(), out = (i) => { v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const y = -v.z + 487.62, x = v.x + 336.54, along = x * -.202 + y * -.979, off = x * -.979 + y * .202; return v.y > 18.2 && v.y < 18.85 && Math.abs(along) < 18.7 && off > -.6 && off < .9; };
  I.array.set(I.array.map((q, i) => { const t = i - i % 3; return out(I.array[t]) && out(I.array[t + 1]) && out(I.array[t + 2]) ? I.array[t] : q; }));
});

// written out one by one: publish/build.py looks for these lines
export const PARTS = [
  (kit) => kit.load('sao_carlos/floor.glb', { join: true, dress: weathered }),
  (kit) => kit.load('sao_carlos/big.glb', { join: true, dress: (g) => { noLedge(g); weathered(g); } }),
  (kit) => kit.load('trees_lamps/trees_sao_carlos.glb'),
  (kit) => kit.load('props/tram_sao_carlos.glb'), // tram wires, posts with lanterns: parts/props/tram_lines.py
  (kit) => kit.load('props/bollards_sao_carlos.glb'),
  (kit) => kit.load('sao_carlos/oldwall.glb', { join: true, dress: weathered }), // foot, piers and coping of the garden walls: oldwall.py
];
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const FLOOR = /^sc_floor_/, KINDS = { sc_floor_asphalt: 'asphalt', sc_floor_sett: 'sett', sc_floor_grass: 'grass', sc_floor_steps: 'steps' };

// the back court of the tall corner house on Rua Paiva de Andrada (w96322612): chiado draws its street fronts only, one looks in over the low house
const COURT = [[[-358.2, -319.8], [-357.4, -315]], [[-357.4, -315], [-367.4, -312]], [[-367.4, -312], [-369.1, -317.2]]].map(([b, a]) => ({ a, b, z: 27.5, top: 47.9, paint: 'e9e6dc', roof: false }));
COURT.push({ a: [-362.07, -318.91], b: [-358.17, -319.85], z: 27.5, top: [[0, 47.9], [3.9, 49.7]], paint: 'e9e6dc', roof: false, pipe: false }); // chiado's light house is 11 m deep and ends open in the court

// walls of the plain bodies (gone.json: house, side) that a street sees and that no front covers: a rain pipe, small windows, dirt. Windows and pipe are estimated
const BARE = [['w96322628', 1], ['w96322628', 0], ['w96319775', 3], ['w96322598', 1], ['w96322598', 3], ['w96322619', 1], ['w96322619', 2], ['w96322619', 6], ['w97032410', 1], ['w97030536', 1], ['w96319734', 5], ['w96322631', 6], ['w96319799', 2], ['w96319799', 3], ['w96319799', 6], ['w1395248157', 2], ['w1395248159', 0], ['w96322603', 0], ['w1067675146', 7], ['w96321726', 0]];
const bare = (gone, houses) => BARE.map(([id, i]) => {
  const g = gone.find((q) => q.id === id), a = g.p[i], b = g.p[(i + 1) % g.p.length], L = Math.hypot(b[0] - a[0], b[1] - a[1]), out = ([x, y]) => [x + .03 * (b[1] - a[1]) / L, y - .03 * (b[0] - a[0]) / L];
  return { a: out(a), b: out(b), z: g.z, top: g.top, paint: houses.find((h) => h.id.startsWith(id.slice(1) + '_'))?.plaster, windows: Math.min(14, Math.round(L * (g.top - g.z) / 32)) };
});

// the smooth ramps under the stairs carry the walking and are never seen; the plain bars gave the cast-iron railing its line (parts/stairs)
const hideStandIns = (g) => g.traverse((o) => { if (o.isMesh && /^sc_(floor_steps|rail)$/.test(o.material.name)) o.visible = false; });

// the file's two kinds, set at our own places (its own stand on the raw laser points, some in the road): one draw per kind
function grove(file, places) {
  const all = new THREE.Group(), m = new THREE.Matrix4(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0);
  all.name = 'trees';
  file.updateMatrixWorld(true);
  file.traverse((o) => {
    if (!o.isMesh) return;
    const own = places.filter((p) => p[5] === o.name);
    if (!own.length) return; // celtis_far, lime_far
    const copies = new THREE.InstancedMesh(o.geometry, o.material, own.length);
    own.forEach(([x, y, z, size, angle, , width], i) => copies.setMatrixAt(i, m.compose(new THREE.Vector3(x, z, -y), turn.setFromAxisAngle(up, angle), new THREE.Vector3(width, size, width)).multiply(o.matrixWorld)));
    copies.castShadow = copies.receiveShadow = true;
    copies.computeBoundingSphere();
    all.add(copies);
  });
  return all;
}

// meet() bends the asphalt at our borders, but its corners and those of the rails lie apart, so the rails sank up to 7 cm into it: every rail corner it touched goes back onto the bent road
const RAILS = { sc_steel: .012, sc_groove: .009 };
function lift(floor, road) {
  floor.traverse((o) => {
    const up = RAILS[o.material?.name], built = o.geometry?.userData.built;
    if (!up || !built) return;
    const p = o.geometry.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      if ([0, 1, 2].every((k) => p.array[3 * i + k] === built[3 * i + k])) continue;
      v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld);
      const g = road(v.x, -v.z, v.y + 1);
      if (!g) continue;
      v.y = g.z + up;
      o.worldToLocal(v);
      p.setXYZ(i, v.x, v.y, v.z);
    }
    p.needsUpdate = true;
    o.geometry.computeBoundingSphere();
  });
  return road;
}

// Chiado's road begins 2 to 5 cm beyond the shared line, and the sky showed through: a strip of road close under both, from 5 cm inside our floor to 10 cm beyond it
const SEAM = [[-376.9, -294.96, 31.13], [-376.4, -295.015, 31.12], [-375.98, -295.06, 31.113], [-374.49, -295.74, 31.096], [-373.72, -296.99, 31.096], [-372.96, -298.24, 31.111], [-372.19, -299.48, 31.137], [-371.42, -300.73, 31.17], [-371.1, -301.25, 31.175]]; // x, y, height of our real floor (floor.glb) at the line; Chiado builds its road to the same
const SERPA = [[-308.79, -318.71, 25.11], [-307.11, -316.32, 25.262], [-305.43, -313.94, 25.418], [-303.75, -311.55, 25.558], [-302.07, -309.16, 25.697], [-300.39, -306.775, 25.83]]; // the same in Rua Serpa Pinto: 2 to 4 cm open, a bright line across the road
export async function addSaoCarlos(scene, kit) {
  const [{ outline }, line, walk, big, houses, gone, plants, spots, floor, blocks] = await Promise.all([json(new URL('./place.json', import.meta.url)), json(new URL('./data/kerb.json', import.meta.url)), json(new URL('./walk.json', import.meta.url)), json(new URL('./walk-big.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/gone.json', import.meta.url)), json(new URL('./data/plants.json', import.meta.url)), json(new URL('./data/order_spots.json', import.meta.url)), kit.load('sao_carlos/floor_light.glb', { join: true }), kit.load('sao_carlos/big_light.glb', { join: true, dress: noLedge })]);
  // the tram border to Chiado: its road is built up to ours there (24 December), so ours stays as built; bent, it left an opening of 5 cm under theirs
  const bent = walk.open.filter(([ax, ay, bx, by]) => ![[ax, ay], [bx, by]].every(([x, y]) => x > -378 && x < -371 && y > -301 && y < -294));
  meet(floor, bent, kit.ground);
  glaze(blocks, { across: 20, frame: 'white', defines: kit.defines }); // bare squares from far: the kit draws the frame too
  let real = [], iron = null, trees = null, stock = null, wait = 0, known = neighbours(walk.open, kit.ground);
  const guard = unmirrored(() => [floor, blocks, backs, rows.far, rows.group, ...real, ...(trees ? [trees] : []), ...(iron ? [iron.group] : [])], () => kit.far.index.river);
  scene.add(guard);
  const rows = addRows(scene, houses, { near: 14, dense: true, street: 9, wear: 1, windows: 9 }), backs = bodies(gone, kit);
  let coarse = lift(floor, kit.floor(floor, FLOOR, KINDS)), fine = null, thin = null, filled = null, job = 0, over = false;
  [floor.name, blocks.name, backs.name] = ['floor_light', 'big_light', 'backs'];
  const court = sideWalls([...COURT, ...bare(gone, houses)], { PLAIN: '' }, [9.5288, -.1061, .0578]);
  shade(floor);
  const solid = [...walk.walls, ...big.walls].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }));
  const poles = [...[...spots.posts, ...spots.wire_posts].map((p) => [p, .14, 8]), ...spots.bollards.map((p) => [p, .07, .9])].map(([[x, y, z], r, high]) => ({ x, y, r, z0: z - .3, z1: z + high })); // tram posts and bollards
  const row = kerb(coarse, line.lines, { posts: poles, walls: [...solid, ...rows.walls], open: line.open }); // parked cars, signs, bins: parts/kerb/alecrim.py
  court.add(seam([SEAM]), seam([SERPA]));
  court.children.at(-2).name = 'seam_chiado'; // seam.check.mjs looks for it
  shade(court, { only: /seam/ });
  scene.add(floor, blocks, backs, court);
  const free = (g) => kit.drop(g);
  return {
    ground: (x, y, top) => (fine ?? coarse)(x, y, top),
    walls: [...solid, ...row.walls],
    posts: [...poles, ...row.posts],
    async full(eye) {
      const my = ++job, got = await Promise.all(PARTS.map((load) => load(kit)));
      await Promise.all([rows.full(eye), row.load(kit)]);
      if (over || my !== job) { row.drop(kit); return got.forEach(free); }
      lay(got[0], { outline, walls: [...solid, ...rows.walls], posts: poles, use: 1.3, only: /^sc_(floor_(asphalt|calcada|kerb|sett|slab|band)|yard)$/ });
      rails(got[0]);
      got[0].traverse((o) => o.isMesh && o.material.name === 'sc_floor_kerb' && o.material.color.setRGB(.50, .53, .55)); // grey limestone: the picture itself is cream
      meet(got[0], bent, kit.ground);
      await new Promise(requestAnimationFrame); // the bent ground and the railing in one picture held the page for 0.8 s
      if (over || my !== job) { row.drop(kit); return got.forEach(free); }
      fine = lift(got[0], kit.floor(got[0], FLOOR, KINDS));
      const lines = await Promise.all(spread(kit, fine, marks(line, got[0], /^sc_floor_(asphalt|sett)$/), castIron)); // covers and crossing
      if (over || my !== job) { row.drop(kit); return [...got, ...lines].forEach(free); }
      hideStandIns(got[0]);
      iron = addStairs(scene, kit, saoCarlos());
      glaze(got[1], { across: 20, defines: kit.defines }); // rooms and curtains behind the panes of the big buildings
      got[1].add(gallery()); // shutters, balcony and gate of the gallery house; goes with big.glb
      real = [got[0], got[1], got[3], got[4], got[5], ...lines];
      stock = got[2];
      trees = grove(got[2], plants);
      thin = thinner(rows);
      filled = null;
      this.update(eye);
      scene.add(...real, trees, row.root);
      floor.visible = blocks.visible = false;
    },
    light() {
      job++;
      row.drop(kit);
      real.forEach(free);
      if (stock) free(stock);
      if (trees) { scene.remove(trees); trees.children.forEach((o) => o.dispose()); }
      iron?.dispose();
      real = [];
      iron = trees = stock = fine = thin = null;
      rows.light();
      floor.visible = blocks.visible = true;
    },
    update(eye, dt = 0) {
      if ((wait -= dt) < 0) { // the streets round us arrive on their own: then our border is bent to them again
        wait = 1;
        const n = neighbours(walk.open, kit.ground);
        if (n !== known) {
          known = n;
          meet(floor, bent, kit.ground);
          coarse = lift(floor, kit.floor(floor, FLOOR, KINDS));
          if (real.length) { meet(real[0], bent, kit.ground); fine = lift(real[0], kit.floor(real[0], FLOOR, KINDS)); }
        }
      }
      const parked = row.update(eye), changed = rows.update(eye) || parked;
      if (!thin || (filled && filled.distanceTo(eye) < 2)) return changed; // the same 2 m as in rows.js: only after it has filled its lists again
      filled = eye.clone();
      return thin(eye) || changed;
    },
    dispose() { over = true; this.light(); rows.dispose(); free(floor); free(blocks); scene.remove(guard, backs, court); backs.geometry.dispose(); backs.material.dispose(); court.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); },
  };
}
