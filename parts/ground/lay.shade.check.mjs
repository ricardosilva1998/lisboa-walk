// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ground/lay.shade.check.mjs     shade(): the grey goes into every floor stone once, nowhere else, and keeps what the place did before
import assert from 'node:assert'; import * as THREE from 'three'; import { shade } from './lay-next.js';
const make = n => { const m = new THREE.MeshStandardMaterial({ name: n }); m.onBeforeCompile = s => { s.before = true; }; return new THREE.Mesh(new THREE.BufferGeometry(), m); }, run = o => { const s = { vertexShader: THREE.ShaderLib.standard.vertexShader, fragmentShader: THREE.ShaderLib.standard.fragmentShader, uniforms: {} }; o.material.onBeforeCompile(s); return s; };
const [road, walk, paint] = ['x_floor_asphalt', 'x_floor_calcada', 'x_floor_paint'].map(make), g = new THREE.Group().add(road, walk, paint); shade(g); shade(g);
const grey = s => s.fragmentShader.split('indirectDiffuse *= mix(vec3(1.), vec3(1.13').length - 1;
assert.deepEqual([road, walk, paint].map(o => grey(run(o))), [1, 1, 0]); assert(run(road).before && /groundAsphalt true/.test(run(road).fragmentShader) && /groundAsphalt false/.test(run(walk).fragmentShader)); assert.notEqual(road.material.customProgramCacheKey(), walk.material.customProgramCacheKey()); console.log('SHADE OK');
