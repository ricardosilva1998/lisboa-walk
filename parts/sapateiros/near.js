// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua dos Sapateiros behind the Arco do Bandeira in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking), the eight houses in the light form of parts/chiado/rows.js (front.json, by front.py) and their roofs and backs (walk.json, by build.py). full(): part.glb
import * as THREE from 'three';
import { meet } from '../comercio/near.js';
import { addRows } from '../chiado/rows.js';

const OPEN = [[-8, -182.7, 8, -182.7], [-8, -173.4, -8, -182.7], [8, -182.7, 8, -173.5]]; // borders where the city's streets go on
const KINDS = { polished: 'sett' };

// Backs of the houses, seen from above and over the roofs; they stay. front: their roofs and shop doors, for the time before full()
function bodies(houses, plates, defines) {
  const pos = [], col = [], c = new THREE.Color();
  const quad = (q, rgb) => { c.set(rgb); for (const i of [0, 1, 2, 0, 2, 3]) { const [x, y, z] = q[i]; pos.push(x, z, -y); col.push(c.r, c.g, c.b); } };
  if (!plates) { // the slot beside Rua Aurea's corner house, x -17.5 to -15 (found by parts/holes): a narrow front and a roof, or one looks into the block
    const [u, v, south, north, z] = [-17.5, -14.6, -173.4, -158.6, 13.03];
    quad([[u, south, -2], [v, south, -2], [v, south, z], [u, south, z]], '#d8c9a6');
    quad([[u, south, z], [v, south, z], [v, north, z], [u, north, z]], '#6b3d2d');
    quad([[v, south, -2], [v, south + .3, -2], [v, south + .3, z], [v, south, z]], '#d8c9a6'); // its edge stands 10 cm before the modelled corner house
    for (const [z0, z1] of [[-1.1, 1.5], [3.8, 5.9], [7.4, 9.3], [10.9, 12.6]]) for (const [w, out, rgb] of [[1.4, .03, '#b9b0a0'], [1.05, .05, '#3d4348'], [.07, .06, '#d6d2c8']]) quad([[-16.3 - w / 2, south - out, z0], [-16.3 + w / 2, south - out, z0], [-16.3 + w / 2, south - out, z1], [-16.3 - w / 2, south - out, z1]], rgb);
  }
  for (const { x0, x1, deep, y0, y1, foot, eave, ridge, tone } of houses) { // y0 north, y1 south, x0 and x1: the wall there; deep: x of the back
    const w = deep < x0, a = [x0, y0], b = [x1, y1], far = [deep, y1], back = [deep, y0], ring = w ? [b, a, back, far] : [a, b, far, back]; // free side outwards
    if (!plates) { quad([[...ring[2], foot], [...ring[3], foot], [...ring[3], eave], [...ring[2], eave]], tone); continue; }
    const m = (x0 + deep) / 2, r0 = [m, y0, ridge], r1 = [m, y1, ridge], up = (p) => [...p, eave], tile = '#6b3d2d';
    for (const q of [[up(ring[0]), up(ring[1]), w ? r0 : r1, w ? r1 : r0], [up(ring[2]), up(ring[3]), w ? r1 : r0, w ? r0 : r1]]) quad(q, tile);
    const s = w ? [ring[3], ring[0]] : [ring[1], ring[2]]; quad([up(s[0]), up(s[1]), r1, r1], tone); // the gable to the south
  }
  for (const [ax, ay, bx, by, s, w, z0, z1, door] of plates ?? []) { // rows.js leaves dark holes: doors, shutters, or a window with frame and sill
    const l = Math.hypot(bx - ax, by - ay), d = [(bx - ax) / l, (by - ay) / l], plate = (s0, s1, a, b, out, rgb) => { const at = (t) => [ax + d[0] * t + d[1] * out, ay + d[1] * t - d[0] * out]; quad([[...at(s0), a], [...at(s1), a], [...at(s1), b], [...at(s0), b]], rgb); }, l0 = s - w / 2, l1 = s + w / 2;
    plate(l0, l1, z0, z1, .05, door ? `#${door}` : '#4a4238'); if (door) continue;
    plate(l0, l1, z0, z0 + .45, .06, '#5a4a3a'); plate(l0, l1, z1 - .5, z1 - .42, .06, '#2b2622'); plate(s - .03, s + .03, z0, z1, .06, '#2b2622');
  }
  const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
  Object.assign(mat.defines, defines);
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = mesh.receiveShadow = true;
  return mesh;
}

export async function addSapateiros(scene, kit) {
  const json = async (f) => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); };
  const [walk, plain, floor] = await Promise.all([json('./walk.json'), json('./front.json'), kit.load('sapateiros/floor.glb')]);
  meet(floor, OPEN, kit.ground);
  const ground = kit.floor(floor, /sett|calcada|kerb|polished/, KINDS), roofs = bodies(walk.houses, plain.plates, kit.defines), backs = bodies(walk.houses, null, kit.defines), rows = addRows(scene, plain.fronts, { windows: 8 }); // only its light form: full() of rows is never called
  const free = (m) => { scene.remove(m); m.geometry.dispose(); m.material.dispose(); };
  const show = (on) => { floor.visible = roofs.visible = rows.far.visible = on; };
  scene.add(floor, roofs, backs);
  let real = null, job = 0, gone = false;
  return {
    ground, walls: walk.walls, posts: walk.posts,
    async full() {
      const my = ++job, part = await kit.load('sapateiros/part.glb');
      part.add(await kit.load('props/sapateiros_details.glb')); // scooters, crates, boxes...: parts/props/sapateiros_details.py
      if (gone || my !== job) return kit.drop(part);
      const own = []; part.traverse((o) => { if (o.isMesh && /sett|calcada|kerb|polished/.test(o.material.name)) own.push(o); });
      for (const o of own) meet(o, OPEN, kit.ground);
      real = part;
      scene.add(real);
      show(false);
    },
    light() { job++; if (real) kit.drop(real); real = null; show(true); },
    dispose() { gone = true; this.light(); kit.drop(floor); rows.dispose(); free(roofs); free(backs); },
  };
}
