// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Largo Trindade Coelho (São Roque) and the garden of São Pedro de Alcântara as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
// Everything is made in the page from data/: floor.json (ground.py), houses.json and bodies.json (houses.py). Own model: statues.glb (statues.py); the monument to Eduardo Coelho is parts/coelho/part.glb; the hackberries are those of Restauradores.
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { bodies } from '../sao_domingos/near.js';
import { meet } from '../comercio/near.js';
import { addThings, rest } from './things.js';

const KIND = { calcada: 'calcada', garden: 'calcada', path: 'calcada', kerb: 'calcada', sett: 'sett', grass: 'grass', ramp: 'steps' };
// colour, picture, size of the picture in metres
const LOOK = { calcada: [[.80, .745, .65], 'stones', 3.05], garden: [[.80, .745, .65], 'stones', 3.05], path: [[.72, .66, .56], 'stones', 3.05], kerb: [[.42, .39, .34]], sett: [[.62, .6, .57], 'sett', 3.75, 1.41], grass: [[.62, .66, .5], 'lawn', 3, 6], stair: [[.52, .46, .39]], wall: [[.80, .78, .72], 'wall', 2.4], rail: [[.10, .095, .09]] };
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

// a house's front and, where it does not turn a corner, its side walls: they are drawn `deep` metres to the left of a-b, up to 40 cm outside the outline in bodies.json
const sides = ({ a, b, z, top, deep, corner }) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]), back = ([x, y]) => [x - (b[1] - a[1]) / L * deep, y + (b[0] - a[0]) / L * deep]; return [[a, b], ...[a, b].filter((_, i) => !corner[i]).map((p) => [p, back(p)])].map((w) => [...w, Math.min(...z), top]); };

// one mesh of floor.json: centimetres from `at`; pictures lie flat on floors and upright on walls
export function mesh(name, { v, f }, at, material, size = [1, 1]) {
  const p = new Float32Array(v.length), g0 = new THREE.BufferGeometry();
  for (let i = 0; i < v.length; i += 3) p.set([at[0] + v[i] / 100, v[i + 2] / 100, -at[1] - v[i + 1] / 100], i);
  g0.setAttribute('position', new THREE.BufferAttribute(p, 3)); g0.setIndex(f);
  const smooth = !/^(kerb|wall|stair)$/.test(name); if (smooth) g0.computeVertexNormals();
  const g = g0.toNonIndexed(); if (!smooth) g.computeVertexNormals();
  const q = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(2 * q.count);
  for (let i = 0; i < q.count; i++) { const flat = n.getY(i) > .5, l = Math.hypot(n.getX(i), n.getZ(i)) || 1; uv.set(flat ? [q.getX(i) / size[0], -q.getZ(i) / size[1]] : [(q.getX(i) * n.getZ(i) - q.getZ(i) * n.getX(i)) / l / size[0], q.getY(i) / size[1]], 2 * i); }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  return Object.assign(new THREE.Mesh(g, material), { name: 'sr_' + name, receiveShadow: true, castShadow: name === 'wall' });
}

// the same trees from afar: one uneven clump and a trunk each, one mesh
function clumps(trees) {
  const pos = [], col = [], add = (g, rgb, m) => { g = g.index ? g.toNonIndexed() : g; g.applyMatrix4(m); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { pos.push(p.getX(i), p.getY(i), p.getZ(i)); col.push(...rgb); } };
  trees.forEach(([x, y, z], i) => { const m = () => new THREE.Matrix4().makeRotationY(i * 2.4).setPosition(x, z, -y), s = .86 + .05 * (i % 5);
    add(new THREE.CylinderGeometry(.14, .22, 6 * s, 3, 1, true).translate(0, 3 * s, 0), [.13, .12, .10], m());
    for (const [dx, h, dz, r] of [[1.3, 8.4, -.7, 2.9], [-1.1, 7, .8, 2.7]].slice(0, 1)) { const g = new THREE.IcosahedronGeometry(r * s, dx < 0 ? 0 : 1), v = g.attributes.position; for (let k = 0; k < v.count; k++) { const q = 1 + .2 * Math.sin(v.getX(k) * 3.1 + i) * Math.sin(v.getZ(k) * 2.7 + dx); v.setXYZ(k, v.getX(k) * q + dx, v.getY(k) * q * .8 + h * s, v.getZ(k) * q + dz); } add(g, [.085, .13, .035], m()); } });
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}

export async function addSaoRoque(scene, kit) {
  const load = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./data/' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const S = THREE.SRGBColorSpace, N = THREE.NoColorSpace;
  const [data, houses, behind, stones, stonesN, sett, settN, wall, render, clean, lioz, clay, lawn] = await Promise.all([json(new URL('./data/floor.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/bodies.json', import.meta.url)), load('stones_c.webp', S), load('stones_n.webp', N), load('sett_c.webp', S), load('sett_n.webp', N), load('wall_c.webp', S), load('render_c.webp', S), load('clean_c.webp', S), load('lioz_c.webp', S), load('clay_c.webp', S), load('lawn_c.webp', S)]);
  const maps = { stones: [stones, stonesN], sett: [sett, settN], wall: [wall, null], render: [render], clean: [clean], lioz: [lioz], clay: [clay], lawn: [lawn] }, own = [], floor = new THREE.Group();
  const material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  for (const [name, part] of Object.entries(data.mesh)) { const [rgb, pic, w, h = w] = LOOK[name], m = material({ name: 'sr_' + name, map: maps[pic]?.[0] ?? null, normalMap: maps[pic]?.[1] ?? null, color: new THREE.Color(...rgb), ...(name === 'rail' ? { roughness: .75 } : {}) }); floor.add(mesh(name, part, data.at, m, [w ?? 1, h ?? 1])); }
  const rails = floor.children.find((o) => o.name === 'sr_rail'); rails.visible = false;      // too thin to see from afar
  await rest(); meet(floor, data.open, kit.ground); await rest();
  // for the feet: the same floor, stairs as slopes
  const feet = new THREE.Group(); for (const o of floor.children) if (KIND[o.name.slice(3)]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshStandardMaterial({ name: o.name.slice(3) })));
  feet.add(new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(data.ramps.flat().flatMap(([x, y, z]) => [x, z, -y]), 3)), new THREE.MeshStandardMaterial({ name: 'ramp' })));
  const ground = kit.floor(feet, /./, KIND);
  const rows = addRows(scene, houses), backs = bodies(behind.filter((b) => !b.own), kit), far = new THREE.Mesh(clumps(data.trees), material({ name: 'sr_far_trees', vertexColors: true, roughness: .95 })); far.castShadow = far.receiveShadow = true;
  [floor.name, backs.name, far.name] = ['sr floor', 'sr backs', 'sr far trees'];
  await rest(); const things = await addThings({ data, material, pictures: { render, clean, lioz, clay, lawn, stones }, ground }); scene.add(floor, backs, far, things.light);
  let near = null, job = 0;
  function plant(wood) { // hackberries of the garden: Restauradores' shapes, simple ones; the fuller ones within 30 m
    const m = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), list = []; wood.updateMatrixWorld(true); wood.traverse((o) => o.isMesh && list.push(o));
    for (const o of list) { const [, shape, level] = o.name.match(/^tree_(\d)_(near|mid)/), many = new THREE.InstancedMesh(o.geometry, o.material, data.trees.length); many.userData = { shape: +shape, level, at: o.matrixWorld.clone() }; many.castShadow = many.receiveShadow = true; many.frustumCulled = false; many.name = o.name; o.removeFromParent(); wood.add(many); }
    let was = '';
    return (eye) => { const level = data.trees.map(([x, y]) => Math.hypot(x - eye.x, y + eye.z) < 30 ? 'near' : 'mid'), key = level.join(); if (key === was) return false; was = key;
      for (const o of wood.children) { if (!o.isInstancedMesh) continue; let n = 0; data.trees.forEach(([x, y, z], i) => { if (i % 3 === o.userData.shape && level[i] === o.userData.level) o.setMatrixAt(n++, m.makeRotationAxis(up, i * 2.4).scale(new THREE.Vector3(1, 1, 1).multiplyScalar(.86 + .05 * (i % 5))).setPosition(x, z, -y).multiply(o.userData.at)); }); o.count = n; o.instanceMatrix.needsUpdate = true; }
      return true; };
  }
  return {
    ground,
    walls: [...data.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...things.walls,
      // house fronts and outlines: without them the eye came within 10 cm of a front and saw through it (Ground, 24 December)
      ...houses.flatMap(sides).concat(behind.filter((b) => !b.own).flatMap((b) => b.p.map((p, i) => [p, b.p[(i + 1) % b.p.length], b.z, b.top]))).map(([[ax, ay], [bx, by], z0, z1]) => ({ ax, ay, bx, by, z0: z0 - .5, z1 }))],
    posts: [...data.trees.map(([x, y, z]) => ({ x, y, r: .3, z0: z - 1, z1: z + 3 })), ...things.posts],
    async full(eye) {
      if (near) return; const my = ++job, [wood, statues, coelho] = await Promise.all([kit.load('restauradores/trees.glb'), kit.load('sao_roque/statues.glb', { dress: things.statues }), kit.load('coelho/part.glb'), rows.full(eye)]);      // Eduardo Coelho with the newsboy: parts/coelho, front south as it is
      if (my !== job) return void (kit.drop(wood), kit.drop(statues), kit.drop(coelho));
      coelho.position.set(-365, ground(-365, 244, 99).z, -244); coelho.traverse((o) => { o.castShadow = o.receiveShadow = true; }); near = { wood, statues, coelho, plant: plant(wood) }; near.plant(eye ?? new THREE.Vector3(-365, 60, -250)); scene.add(wood, statues, coelho, things.near); far.visible = things.light.visible = false; rails.visible = true;
    },
    light() { job++; if (near) { kit.drop(near.wood); kit.drop(near.statues); kit.drop(near.coelho); scene.remove(things.near); near = null; } rows.light(); far.visible = things.light.visible = true; rails.visible = false; },
    update(eye) { const a = rows.update(eye); return (near?.plant(eye) ?? false) || a; },
    dispose() { this.light(); rows.dispose(); scene.remove(floor, backs, far, things.light); things.dispose(); for (const o of floor.children) o.geometry.dispose(); backs.geometry.dispose(); backs.material.dispose(); far.geometry.dispose(); for (const m of own) m.dispose(); for (const [a, b] of Object.values(maps)) { a.dispose(); b?.dispose(); } },
  };
}
