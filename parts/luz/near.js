// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Estádio da Luz, and what stands on city's car park east of it (data/forecourt.json, made by forecourt.py): cars in the painted bays, lamps, young trees in kerbed pits
import * as THREE from 'three';
import { kerb } from '../kerb/kerb.js';
import { addStadium } from '../stadium_kit/near.js';

const ROWS = [2, 3, 4, 5], FULL = .4;      // the bays next to the stadium; 1.0 million triangles in one view leave room for about 20 cars
const level = rows => (x, y) => {      // ground in the bays, measured in city's tiles: obstacles are fixed before those are loaded
  for (const { line: [[ax, ay], [bx, by]], z } of rows) { const l = Math.hypot(bx - ax, by - ay), u = [(bx - ax) / l, (by - ay) / l], s = (x - ax) * u[0] + (y - ay) * u[1], d = (y - ay) * u[0] - (x - ax) * u[1]; if (s < 0 || s > l || d < 0 || d > 5.2) continue;
    const n = z[0].length - 1, i = Math.min(n - 1, Math.floor(s / l * n)), f = s / l * n - i, k = Math.min(1, Math.floor(d / 2.45)), g = Math.min(1, d / 2.45 - k), at = r => r[i] + (r[i + 1] - r[i]) * f; return { z: at(z[k]) + (at(z[k + 1]) - at(z[k])) * g }; }
  return null; };
const many = (list, at, shadow = true) => at.length && list.map(([geometry, material]) => { const m = new THREE.InstancedMesh(geometry, material, at.length); at.forEach((q, i) => m.setMatrixAt(i, q)); m.castShadow = shadow; m.receiveShadow = true; m.computeBoundingSphere(); return m; });
const found = (root, name) => { const l = []; root.traverse(o => { if (o.isMesh && (o.name === name || o.parent.name === name)) l.push([o.geometry, o.material]); }); if (!l.length) throw new Error('luz: no ' + name); return l; };

export async function addLuz(scene, kit) {
  const [place, yard] = await Promise.all([addStadium(scene, kit, 'luz', import.meta.url, { cars: true }), fetch(new URL('./data/forecourt.json', import.meta.url)).then(r => { if (!r.ok) throw new Error('luz: forecourt.json ' + r.status); return r.json(); })]);
  const posts = [...yard.lamps.map(([x, y, z]) => ({ x, y, r: .16, z0: z - 1, z1: z + 9 })), ...yard.trees.map(([x, y, z]) => ({ x, y, r: .22, z0: z - 1, z1: z + 3 }))], row = kerb(level(yard.rows), ROWS.map(i => ({ line: yard.rows[i].line, cars: 'across', ends: 0, full: FULL, vans: 0, signs: [] })), { posts, open: 1 });
  const lamps = yard.lamps.map(([x, y, z, a]) => new THREE.Matrix4().makeRotationY(a).setPosition(x, z, -y)), trees = yard.trees.map(([x, y, z, h], i) => { const s = h / 9; return new THREE.Matrix4().makeRotationY(i * 2.4).scale(new THREE.Vector3(s, s, s)).setPosition(x, z + .1, -y); }), turn = yard.lamps[3][3], beds = (w, h) => yard.trees.map(([x, y, z]) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(w, h, w)).setPosition(x, z + h / 2 - .1, -y));
  const box = new THREE.BoxGeometry(1, 1, 1), [stone, earth] = [0x8d8a84, 0x4a3d2e].map(color => { const m = new THREE.MeshStandardMaterial({ name: 'luz_bed', color, roughness: .95 }); Object.assign(m.defines, kit.defines); return m; });
  let own = [], got = [], job = 0, gone = false;
  const clear = () => { job++; row.drop(kit); for (const m of own) { m.removeFromParent(); m.dispose(); } own = []; for (const g of got) kit.drop(g); got = []; };
  return { ...place, walls: [...place.walls, ...row.walls], posts: [...place.posts, ...posts, ...row.posts],
    async full(eye) {
      clear(); if (kit.plain) return place.full(eye);      // check.mjs: the stadium alone
      const my = job, [, road, wood] = await Promise.all([place.full(eye), kit.load('props/road_kit.glb'), kit.load('trees_lamps/trees_sao_carlos.glb'), row.load(kit)]); if (my !== job) { kit.drop(road); kit.drop(wood); if (gone) row.drop(kit); return; }
      got = [road, wood];
      own = [...many(found(road, 'lamp_double'), lamps), ...many(found(wood, 'lime'), trees), ...many([[box, stone]], beds(1.5, .2), false), ...many([[box, earth]], beds(1.24, .22), false)]; row.update(eye); scene.add(row.root, ...own);
    },
    light() { clear(); place.light(); },
    update(eye) { const a = place.update(eye), b = row.update(eye); return a || b; },
    dispose() { gone = true; clear(); place.dispose(); for (const o of [box, stone, earth]) o.dispose(); },
  };
}
