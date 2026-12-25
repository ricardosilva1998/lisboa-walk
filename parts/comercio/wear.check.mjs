// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/comercio/wear.check.mjs [wear.js]     the stains' code reaches the pale floor only and fits three.js's shader. Not checked: the graphics card, the look
import assert from 'node:assert'; import * as THREE from 'three'; import { pathToFileURL } from 'node:url';
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture(); const { wear } = await import(pathToFileURL(process.argv[2] ?? 'parts/comercio/wear.js'));
const g = new THREE.Group(); for (const n of ['comercio_floor_pale', 'comercio_floor_band', 'comercio_floor_steps']) g.add(new THREE.Mesh(new THREE.PlaneGeometry(), new THREE.MeshStandardMaterial({ name: n, map: new THREE.Texture() }))); assert.equal(await wear(g, 'x'), 3);
const [pale, band, steps] = g.children.map((o) => { const s = { uniforms: {}, vertexShader: THREE.ShaderLib.physical.vertexShader, fragmentShader: THREE.ShaderLib.physical.fragmentShader }; o.material.onBeforeCompile(s); return s.fragmentShader; });
assert(pale.indexOf('float cNoise(') > 0 && pale.indexOf('float cNoise(') < pale.indexOf('cNoise(at_')); assert(!/cNoise/.test(band + steps)); assert(/gap_/.test(pale) && !/gap_/.test(band)); console.log('WEAR OK');
