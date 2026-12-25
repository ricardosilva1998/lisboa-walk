// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The two big stadiums in the shared walk (parts/luz/near.js, parts/alvalade/near.js). Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (light, carries the walking).  full(): part.glb, whose seats far away are a painted strip; round the visitor real seats take its place, block by block
import * as THREE from 'three';
import { blocks, parked } from '../sapateiros_south/cars.js';
const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r; };
const CLOSE = 9, REAL = 26, MOST = [900, 11000];

// one seat (from parts/restelo/near.js); x points away from the pitch, y up. The plain one is a pan and a back, the close one has a rounded lip, thickness and a foot
function seat(close) {
  const p = [], quad = (a, b, c, d) => p.push(...a, ...b, ...c, ...a, ...c, ...d), sheet = (line, w) => { for (let i = 0; i + 1 < line.length; i++) { const [x0, y0] = line[i], [x1, y1] = line[i + 1]; quad([x0, y0, w], [x0, y0, -w], [x1, y1, -w], [x1, y1, w]); } };
  if (!close) sheet([[-.2, .42], [.2, .40], [.25, .80]], .21);
  else {
    const top = [[-.23, .37], [-.22, .425], [-.17, .44], [0, .415], [.13, .405], [.2, .43], [.225, .55], [.245, .72], [.262, .80], [.285, .805]], under = [[.285, .805], [.275, .74], [.25, .55], [.225, .40], [.15, .375], [0, .385], [-.17, .405], [-.23, .37]];
    sheet(top, .215); sheet(under, .215);
    for (const g of [1, -1]) for (let i = 0; i < 5; i++) { const a = top[i + 2], b = top[i + 3], k = v => under[Math.max(0, Math.min(7, 6 - v))], q = [[...a, g * .215], [...b, g * .215], [...k(i + 1), g * .215], [...k(i), g * .215]]; quad(...(g > 0 ? q.reverse() : q)); }
    for (const z of [-.12, .12]) quad([.06, .40, z], [.06, 0, z], [.12, 0, z], [.12, .40, z]);
  }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g;
}
function seats({ mid, tints, chunks }, data, strip, kit) {      // strip: the painted mesh; its triangles lie chunk by chunk
  const n = data.length / 5, M = new THREE.Matrix4(), at = new Float32Array(16 * n), tone = new Float32Array(3 * n), group = new THREE.Group(), whole = strip.geometry.index.array.slice(); group.name = 'stadium_seats';
  const look = new THREE.MeshStandardMaterial({ name: 'stadium_seat', roughness: .75, side: THREE.DoubleSide }); Object.assign(look.defines, kit.defines);
  const near = new THREE.InstancedMesh(seat(true), look, MOST[0]), real = new THREE.InstancedMesh(seat(false), look, MOST[1]); near.name = 'stadium_seats_close'; real.name = 'stadium_seats_real';
  for (let i = 0; i < n; i++) { const [x, y, z, turn, k] = data.subarray(5 * i, 5 * i + 5), old = .88 + .24 * ((Math.sin(i * 12.9898) * 43758.5453 % 1 + 1) % 1); M.makeRotationY(turn).setPosition(x + mid[0], z + mid[2], -(y + mid[1])); M.toArray(at, 16 * i); for (let c = 0; c < 3; c++) tone[3 * i + c] = tints[k][c] * old; }
  for (const m of [near, real]) { m.setColorAt(0, new THREE.Color()); m.count = 0; m.frustumCulled = false; m.receiveShadow = true; group.add(m); }
  strip.geometry.index.setUsage(THREE.DynamicDrawUsage); let was = null, key = '';
  const copy = (m, from, to, k) => { m.instanceMatrix.array.set(at.subarray(16 * from, 16 * to), 16 * k); m.instanceColor.array.set(tone.subarray(3 * from, 3 * to), 3 * k); return k + to - from; }, sent = (m, k) => { m.count = k; m.visible = k > 0; for (const a of [m.instanceMatrix, m.instanceColor]) { a.clearUpdateRanges(); a.addUpdateRange(0, k * a.itemSize); a.needsUpdate = true; } };
  return {
    group,
    set(eye) {
      if (was && was.distanceTo(eye) < 1.5) return; was = eye.clone(); const gap = c => Math.hypot(c[0] - eye.x, c[1] + eye.z, c[2] - eye.y) - c[3], here = chunks.map((c, i) => [gap(c), i]).filter(([d]) => d < REAL).sort((a, b) => a[0] - b[0]); let k = 0, room = MOST[1]; const chosen = [];
      for (const [, i] of here) if (chunks[i][5] <= room) { chosen.push(i); room -= chunks[i][5]; }
      const now = chosen.sort((a, b) => a - b).join(); if (now !== key) {      // the painted strip goes where real seats stand
        key = now; for (const i of chosen) k = copy(real, chunks[i][4], chunks[i][4] + chunks[i][5], k); sent(real, k); const I = strip.geometry.index, set = new Set(chosen); let e = 0; chunks.forEach((c, i) => { if (!set.has(i)) { I.array.set(whole.subarray(c[6], c[6] + c[7]), e); e += c[7]; } }); strip.geometry.setDrawRange(0, e); I.needsUpdate = true; }
      k = 0; for (const i of chosen) if (gap(chunks[i]) < CLOSE) for (let j = chunks[i][4]; j < chunks[i][4] + chunks[i][5] && k < MOST[0]; j++) if ((at[16 * j + 12] - eye.x) ** 2 + (at[16 * j + 13] - eye.y) ** 2 + (at[16 * j + 14] - eye.z) ** 2 < CLOSE ** 2) k = copy(near, j, j + 1, k);
      sent(near, k);
    },
    drop() { group.removeFromParent(); for (const m of [near, real]) { m.geometry.dispose(); m.dispose(); } look.dispose(); },
  };
}
export async function addStadium(scene, kit, folder, base, { cars = false } = {}) {      // base: import.meta.url of the place's near.js
  const load = async f => (await get(new URL(f, base))).json(), [walk, list, data, far] = await Promise.all([load('./data/walk.json'), load('./data/seats.json'), get(new URL('./data/seats.bin', base)).then(r => r.arrayBuffer()).then(b => new Float32Array(b)), kit.load(`${folder}/floor.glb`)]);
  const standing = cars ? await load('./data/cars.json') : [];      // parked cars round the stadium
  const walls = walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })).concat(blocks(standing)), posts = walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ground = kit.floor(far, /_floor_/, Object.fromEntries(['luz', 'alv'].flatMap(p => [[`${p}_floor_lawn`, 'grass'], [`${p}_floor_asphalt`, 'asphalt']]))); scene.add(far); let real = null, chairs = null, row = null, job = 0, gone = false;
  return {
    ground, walls, posts,
    async full(eye) {
      const my = ++job, [part, line] = await Promise.all([kit.load(`${folder}/part.glb`), standing.length && !kit.plain ? parked(kit, standing) : null]); if (gone || my !== job) { kit.drop(part); if (line) kit.drop(line.root); return; }
      if (real) this.light(), job = my;
      let strip = null; part.traverse(o => { if (!o.isMesh) return; if (/seat_far$/.test(o.material.name)) strip = o; if (/_(floor_\w+|fine|glass|clear|pane|lamp|dark|net|seat_far)$/.test(o.material.name)) o.castShadow = false; }); if (!strip) throw new Error(`${folder}: part.glb has no seat_far`);
      real = part; chairs = seats(list, data, strip, kit); chairs.set(eye); scene.add(part, chairs.group); row = line; if (row) { scene.add(row.root); row.update(eye); } far.visible = false;
    },
    light() { job++; if (real) { kit.drop(real); chairs.drop(); if (row) kit.drop(row.root); } real = chairs = row = null; far.visible = true; },
    update(eye) { chairs?.set(eye); return !!row?.update(eye); },
    dispose() { gone = true; this.light(); kit.drop(far); },
  };
}
