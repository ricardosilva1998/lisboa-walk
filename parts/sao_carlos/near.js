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

// written out one by one: publish/build.py looks for these lines
export const PARTS = [
  (kit) => kit.load('sao_carlos/floor.glb', { join: true }),
  (kit) => kit.load('sao_carlos/big.glb', { join: true }),
  (kit) => kit.load('trees_lamps/trees_sao_carlos.glb'),
  (kit) => kit.load('props/tram_sao_carlos.glb'), // tram wires, posts with lanterns: parts/props/tram_lines.py
  (kit) => kit.load('props/bollards_sao_carlos.glb'),
];
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const FLOOR = /^sc_floor_/, KINDS = { sc_floor_asphalt: 'asphalt', sc_floor_sett: 'sett', sc_floor_grass: 'grass', sc_floor_steps: 'steps' };

// the back court of the tall corner house on Rua Paiva de Andrada (w96322612): chiado draws its street fronts only, one looks in over the low house
const COURT = [[[-358.2, -319.8], [-357.4, -315]], [[-357.4, -315], [-367.4, -312]], [[-367.4, -312], [-369.1, -317.2]]].map(([b, a]) => ({ a, b, z: 27.5, top: 47.9, paint: 'e9e6dc', roof: false }));
COURT.push({ a: [-362.07, -318.91], b: [-358.17, -319.85], z: 27.5, top: [[0, 47.9], [3.9, 49.7]], paint: 'e9e6dc', roof: false, pipe: false }); // chiado's light house is 11 m deep and ends open in the court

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
function under(line) {
  const pos = [];
  line.forEach(([x, y, z], i) => {
    const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), out = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; // Chiado lies on the left
    for (const d of [-.05, .1]) pos.push(x + out[0] * d, z - .012, -(y + out[1] * d));
  });
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(line.slice(1).flatMap((_, i) => [2 * i, 2 * i + 2, 2 * i + 1, 2 * i + 1, 2 * i + 2, 2 * i + 3]));
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'sc_seam', color: '#474745', roughness: .9 }));
  m.name = 'seam_chiado';
  m.receiveShadow = true;
  return m;
}

export async function addSaoCarlos(scene, kit) {
  const [walk, big, houses, gone, plants, spots, floor, blocks] = await Promise.all([json(new URL('./walk.json', import.meta.url)), json(new URL('./walk-big.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/gone.json', import.meta.url)), json(new URL('./data/plants.json', import.meta.url)), json(new URL('./data/order_spots.json', import.meta.url)), kit.load('sao_carlos/floor_light.glb', { join: true }), kit.load('sao_carlos/big_light.glb', { join: true })]);
  // the tram border to Chiado: its road is built up to ours there (24 December), so ours stays as built; bent, it left an opening of 5 cm under theirs
  const bent = walk.open.filter(([ax, ay, bx, by]) => ![[ax, ay], [bx, by]].every(([x, y]) => x > -378 && x < -371 && y > -301 && y < -294));
  meet(floor, bent, kit.ground);
  glaze(blocks, { across: 20, frame: 'white', defines: kit.defines }); // bare squares from far: the kit draws the frame too
  let real = [], iron = null, trees = null, stock = null, wait = 0, known = neighbours(walk.open, kit.ground);
  const guard = unmirrored(() => [floor, blocks, backs, rows.far, rows.group, ...real, ...(trees ? [trees] : []), ...(iron ? [iron.group] : [])], () => kit.far.index.river);
  scene.add(guard);
  const rows = addRows(scene, houses, { near: 14, dense: true }), backs = bodies(gone, kit);
  let coarse = lift(floor, kit.floor(floor, FLOOR, KINDS)), fine = null, thin = null, filled = null, job = 0, over = false;
  [floor.name, blocks.name, backs.name] = ['floor_light', 'big_light', 'backs'];
  const court = sideWalls(COURT);
  court.add(under(SEAM));
  scene.add(floor, blocks, backs, court);
  const free = (g) => kit.drop(g);
  return {
    ground: (x, y, top) => (fine ?? coarse)(x, y, top),
    walls: [...walk.walls, ...big.walls].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: [...[...spots.posts, ...spots.wire_posts].map((p) => [p, .14, 8]), ...spots.bollards.map((p) => [p, .07, .9])].map(([[x, y, z], r, high]) => ({ x, y, r, z0: z - .3, z1: z + high })), // tram posts and bollards
    async full(eye) {
      const my = ++job, got = await Promise.all(PARTS.map((load) => load(kit)));
      await rows.full(eye);
      if (over || my !== job) return got.forEach(free);
      meet(got[0], bent, kit.ground);
      await new Promise(requestAnimationFrame); // the bent ground and the railing in one picture held the page for 0.8 s
      if (over || my !== job) return got.forEach(free);
      hideStandIns(got[0]);
      iron = addStairs(scene, kit, saoCarlos());
      glaze(got[1], { across: 20, defines: kit.defines }); // rooms and curtains behind the panes of the big buildings
      got[1].add(gallery()); // shutters, balcony and gate of the gallery house; goes with big.glb
      real = [got[0], got[1], got[3], got[4]];
      stock = got[2];
      trees = grove(got[2], plants);
      fine = lift(got[0], kit.floor(got[0], FLOOR, KINDS));
      thin = thinner(rows);
      filled = null;
      this.update(eye);
      scene.add(...real, trees);
      floor.visible = blocks.visible = false;
    },
    light() {
      job++;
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
      const changed = rows.update(eye);
      if (!thin || (filled && filled.distanceTo(eye) < 2)) return changed; // the same 2 m as in rows.js: only after it has filled its lists again
      filled = eye.clone();
      return thin(eye) || changed;
    },
    dispose() { over = true; this.light(); rows.dispose(); free(floor); free(blocks); scene.remove(guard, backs, court); backs.geometry.dispose(); backs.material.dispose(); court.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); },
  };
}
