// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ground/earth.test.mjs     the code fits three.js's own shader, alone and with shade(), once only. Not checked here: whether the graphics card takes it
import assert from 'node:assert'; import * as THREE from 'three'; import { earth } from './earth.js'; import { shade } from './lay-next.js';
for (const first of [false, true]) {
  const g = new THREE.Group(); for (const name of ['av_soil', 'av_sett']) g.add(new THREE.Mesh(new THREE.PlaneGeometry(), new THREE.MeshStandardMaterial({ name, map: new THREE.Texture() }))); if (first) shade(g, { only: /av_/, skip: /paint/ });
  assert.deepEqual(earth(g), ['av_soil']); assert.deepEqual(earth(g), []); const m = g.children[0].material, s = { uniforms: {}, vertexShader: THREE.ShaderLib.physical.vertexShader, fragmentShader: THREE.ShaderLib.physical.fragmentShader }; m.onBeforeCompile(s); const f = s.fragmentShader;
  assert(f.indexOf('float eHash') < f.indexOf('void main') && f.indexOf('vec2 q = vMapUv') > f.indexOf('#include <map_fragment>')); assert.equal(first, f.includes('reflectedLight.indirectDiffuse *= mix')); assert.equal(first, m.customProgramCacheKey().includes('ground shade'));
}
console.log('EARTH OK');
