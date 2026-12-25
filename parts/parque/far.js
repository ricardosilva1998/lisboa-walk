// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Parque Eduardo VII for views from the avenue and from above: ground, hedges, houses, pillars and flag in one mesh, its trees as plain crowns in a second; 49,000 triangles, 2 draws. far.glb is made by build.py.
//   import { addFarParque } from '/parts/parque/far.js';  const parque = await addFarParque(scene);      // stands in its place; it brings its own ground, so the simple city's ground, trees and houses inside place.json have to go (far/data/hide.json, "stands")
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarParque(scene, { url = '/parts/parque/far.glb' } = {}) {
  const all = new THREE.Group(); all.name = 'parque far'; all.add((await new GLTFLoader().loadAsync(url)).scene);
  all.traverse(o => { if (o.isInstancedMesh) leafy(o.material); });
  all.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = o.isInstancedMesh; } }); scene.add(all); return all;
}
// Crowns of 20 triangles stood behind the Marques like boulders (seen from 200 m, 25 December): leaves in light and dark, ragged edges, and gaps where the crown turns away from the eye. No triangle, no draw, no picture more
function leafy(m) { m.side = THREE.FrontSide; m.onBeforeCompile = s => {
  const put = (t, at, more) => { if (!t.includes(at)) throw new Error(`parque: three.js changed, no ${at}`); return t.replace(at, `${at}\n${more}`); };
  s.vertexShader = put(put(s.vertexShader, '#include <common>', 'varying vec3 vCrown;'), '#include <begin_vertex>', 'vCrown = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz;');
  s.fragmentShader = put(put(put(s.fragmentShader, '#include <common>', `varying vec3 vCrown;
float cHash(vec3 p) { p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float cNoise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(mix(cHash(i), cHash(i + vec3(1, 0, 0)), f.x), mix(cHash(i + vec3(0, 1, 0)), cHash(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(cHash(i + vec3(0, 0, 1)), cHash(i + vec3(1, 0, 1)), f.x), mix(cHash(i + vec3(0, 1, 1)), cHash(i + vec3(1, 1, 1)), f.x), f.y), f.z); }`),
    '#include <color_fragment>', `float cWide = length(fwidth(vCrown)), cBig = cNoise(vCrown * .8), cFine = mix(cNoise(vCrown * 2.6), .5, smoothstep(.25, .8, cWide)), cLeaf = mix(cNoise(vCrown * 6.), .5, smoothstep(.1, .35, cWide)), cAll = .5 * cBig + .3 * cFine + .2 * cLeaf;
    diffuseColor.rgb *= mix(vec3(.38, .42, .40), vec3(1.6, 1.55, 1.25), smoothstep(.28, .72, cAll));`),
    '#include <normal_fragment_begin>', `if (abs(dot(normal, normalize(vViewPosition))) < .62 * smoothstep(.36, .66, cAll)) discard;
    normal = normalize(normal + 1.1 * (vec3(cBig, cFine, cLeaf) - .5));`); }; }
