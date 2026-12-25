// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// what a view costs: triangles by mesh, near and in the shadow
import * as THREE from 'three';
import { addCoast as add } from './look.js';
export async function addCoast(scene, kit) {
  const p = await add(scene, kit), full = p.full.bind(p);
  p.full = async e => { await full(e); const say = e => { p.update(e, .016); const n = {}; scene.traverseVisible(o => { if (!o.isMesh || !o.layers.test(new THREE.Layers())) return; const g = o.geometry, all = (g.index ?? g.attributes.position).count, t = Math.min(all, g.drawRange.count) / 3 * (o.isInstancedMesh ? o.count : 1); const k = (o.name || o.parent?.name || '?').slice(0, 26); (n[k] ??= [0, 0])[0] += t; if (o.castShadow) n[k][1] += t; }); const l = Object.entries(n).sort((a, b) => b[1][0] + b[1][1] - a[1][0] - a[1][1]); console.warn('TRIS', Math.round(e.x), Math.round(l.reduce((s, q) => s + q[1][0], 0)), Math.round(l.reduce((s, q) => s + q[1][1], 0)), JSON.stringify(l.slice(0, 34).map(q => [q[0], ...q[1].map(Math.round)]))); };
    say(e); const cams = await (await fetch(new URL('./cache/cams-now.json', import.meta.url))).json(); for (const k of ['basin', 'under_garden']) { const [x, y, z] = cams[k][0]; say(new THREE.Vector3(x, z, -y)); } }; return p;
}
