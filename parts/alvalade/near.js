// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import * as THREE from 'three';
import { lawn, rim } from '../props/skin.js';
import { addStadium } from '../stadium_kit/near.js';

// Paving and lawn before the white steps, on city's ground (data/lawn.json, made by lawn.py), with the pictures of the stadium's own paving and pitch: only while those are loaded
function green(scene, kit, shape, mid) {
  const pic = {}, root = new THREE.Group(); scene.traverse(o => { const m = /^alv_floor_(plaza|lawn)$/.exec(o.isMesh ? o.material.name : ''); if (m && o.material.map) pic[m[1]] ??= o.material; });
  for (const [part, use, size] of [['pave', 'plaza', 3], ['lawn', 'lawn', 4]]) {
    if (!pic[use]) throw new Error('alvalade: no picture for ' + part); const P = shape[part], at = [], uv = [], up = []; for (let i = 0; i < P.length; i += 3) { const x = P[i] + mid[0], y = P[i + 1] + mid[1]; at.push(P[i], P[i + 2], -P[i + 1]); uv.push(x / size, y / size); up.push(0, 1, 0); }
    const m = new THREE.MeshStandardMaterial({ name: 'before_' + part, map: pic[use].map, normalMap: pic[use].normalMap, roughness: .95, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), g = new THREE.BufferGeometry(); Object.assign(m.defines, kit.defines);
    for (const [n, a, k] of [['position', at, 3], ['normal', up, 3], ['uv', uv, 2]]) g.setAttribute(n, new THREE.Float32BufferAttribute(a, k)); const o = new THREE.Mesh(g, m); o.position.set(mid[0], mid[2], -mid[1]); o.receiveShadow = true; root.add(o); }
  lawn(root); root.add(rim(root, { lawn: /_lawn$/ })); scene.add(root); return root;
}
export async function addAlvalade(scene, kit) {
  const json = async f => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`alvalade: ${f} ${r.status}`); return r.json(); };
  const [place, shape, { mid }] = await Promise.all([addStadium(scene, kit, 'alvalade', import.meta.url, { cars: true }), json('./data/lawn.json'), json('./data/seats.json')]); let ground = null, job = 0;
  const clear = () => { job++; ground?.removeFromParent(); ground?.traverse(o => { o.geometry?.dispose(); o.material?.dispose(); }); ground = null; };
  return { ...place,
    async full(eye) { clear(); const my = job; await place.full(eye); if (my === job && !kit.plain) ground = green(scene, kit, shape, mid); },
    light() { clear(); place.light(); },
    dispose() { clear(); place.dispose(); } };
}
