// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/carved/relief.check.mjs: patterns stand upright, are not mirrored, start at the foot and lie the same on both sides of the middle, on walls that look in any direction
import assert from 'node:assert'; import { existsSync } from 'node:fs'; import * as THREE from 'three'; import { carve, pictures, SIZE } from './relief.js';
for (const kind of Object.keys(SIZE)) for (const a of [0, 1.25, 2.8, -1.7]) {
  const g = new THREE.PlaneGeometry(2 * 1.55, 2), m = new THREE.Mesh(g, Object.assign(new THREE.MeshStandardMaterial(), { name: 'sa_carved_' + kind })), n = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)); m.rotation.y = a; m.position.set(28, 6, -245).addScaledVector(n, -4.1); let url;
  carve(m, { middle: [28, 245], foot: { [kind]: 5 }, load: (u) => (url = u, new THREE.Texture()) }); const uv = m.geometry.attributes.uv, [w, h] = SIZE[kind], near = (x, y) => assert(Math.abs(x - y) < 1e-4, `${kind} ${a}: ${x} ${y}`);
  assert(existsSync(url), url.href); near(uv.getX(1) - uv.getX(0), 3.1 / w); near(uv.getY(0) - uv.getY(2), 2 / h); near(uv.getY(2), 0); near(uv.getX(0) + uv.getX(1), kind === 'vine' ? 0 : 1); if (kind === 'vine') near(Math.abs(uv.getX(1) % 1), .5005);
  assert(m.material.map.wrapS === THREE.RepeatWrapping && m.material.name.endsWith(kind));
}
// pictures() hands over finished pictures, only the wanted ones; carve() without them says so at once
const old = THREE.TextureLoader.prototype.loadAsync; THREE.TextureLoader.prototype.loadAsync = async (url) => Object.assign(new THREE.Texture({ width: 8, height: 8 }), { name: url });
const load = await pictures(['net']), wall = (kind) => new THREE.Mesh(new THREE.PlaneGeometry(1, 1), Object.assign(new THREE.MeshStandardMaterial(), { name: 'x_carved_' + kind })), net = wall('net'); carve(net, { load });
assert(net.material.map.image.width === 8 && net.material.map.name.endsWith('/net.webp')); assert.throws(() => carve(wall('vine'), { load }), /not loaded/); assert.throws(() => carve(wall('net')), /pictures/); THREE.TextureLoader.prototype.loadAsync = old;
console.log('relief: ok');
