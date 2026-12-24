// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/ferry.check.mjs : ferry.js without a browser, with the real part tree of out/ferry.glb: which way it points, the gate meets the pontoon, walls, dispose
import assert from 'node:assert/strict'; import { readFileSync } from 'node:fs'; import * as THREE from 'three';
const near = await import('../near.js'), { addFerry } = await import('../ferry.js'), f = readFileSync(new URL('../out/ferry.glb', import.meta.url)), g = JSON.parse(f.subarray(20, 20 + f.readUInt32LE(12)));
THREE.ShaderChunk.lights_fragment_begin += '\n// sunShadow( directionalShadowMap[ 0 ]'; // as the page's own shader has it
function tree() {
  const mats = g.materials.map((m) => Object.assign(new THREE.MeshStandardMaterial(), { name: m.name })), nodes = g.nodes.map((n) => { const o = new THREE.Group(); for (const p of g.meshes[n.mesh]?.primitives ?? []) o.add(new THREE.Mesh(new THREE.BufferGeometry(), mats[p.material])); o.name = n.name ?? ''; Object.assign(o.userData, n.extras); if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation); return o; });
  g.nodes.forEach((n, i) => n.children?.forEach((c) => nodes[i].add(nodes[c]))); const root = new THREE.Group(); g.scenes[0].nodes.forEach((i) => root.add(nodes[i])); return root;
}
const scene = new THREE.Scene(), kit = { toSun: new THREE.Vector3(-.766, .643, .025), load: async (p, { dress }) => { const r = tree(); dress(r); return r; } }, up = await addFerry(scene, kit, near);
const eye = new THREE.Vector3(-859, -7, 815); up.tick(100); up.update(eye); await new Promise((r) => setTimeout(r)); up.update(eye);
const o = up.boats[0], { group } = o.show, bow = new THREE.Vector3(0, 0, -1).transformDirection(group.matrixWorld); assert(bow.x * o.q.u[0] - bow.z * o.q.u[1] > .999, 'the bow points the wrong way');
const gate = group.getObjectByName('door_right_front_0'), foot = gate.getWorldPosition(new THREE.Vector3()), tip = gate.localToWorld(new THREE.Vector3(0, 1.09, 0)), S = [-859.43, -819.57], out = [o.q.u[1], -o.q.u[0]]; // S: middle of the opening in dock 3, on its river face; out: from the boat to the dock
const from = (p) => [(p.x - S[0]) * o.q.u[0] + (-p.z - S[1]) * o.q.u[1], (p.x - S[0]) * out[0] + (-p.z - S[1]) * out[1], p.y].map((v) => +v.toFixed(2));
console.log('gate, along the pontoon, onto it, height: foot', from(foot), 'tip', from(tip), 'deck of the pontoon -8.8'); const [a, b, c] = from(tip); assert(Math.abs(a) < .3 && b > .05 && b < .8 && c > -8.85 && c < -8.6, 'the gate does not reach the pontoon');
assert(up.solid(S[0], S[1], .5).length === 1 && up.solid(S[0], S[1] + 3, .5).length === 0, 'walls'); assert(up.moving(() => true)); for (let t = 0; t < 1600; t += .5) { up.tick(.5); up.update(eye); } scene.traverse((m) => { if (m.material?.isMeshStandardMaterial) { const s = { uniforms: {}, vertexShader: '', fragmentShader: THREE.ShaderLib.physical.fragmentShader }; m.material.onBeforeCompile(s); assert(s.fragmentShader.includes('tramSun('), m.material.name); } });
up.dispose(); assert.equal(scene.children.length, 0); console.log('ok');
