// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Tram rails that look like steel, for every place: import { rails } from '../ground/rails.js'; rails(root);   root: a loaded floor or part
//   Worn metal with dull and brown stretches instead of an even grey line; long and soft, for short bright ones looked like dashed road paint. No triangles, no draws, no files.
//   only: names of the rail materials. tint: [r, g, b] where the rails are painted by vertex colour in a material that other things wear too: only what has this colour and lies flat is steel (either way up: Alecrim's rails were modelled face down)
import { shade } from './lay-next.js';
const ONLY = /(steel|_rail)$/, GROOVE = /groove$/;
const HEAD = /* glsl */`
varying vec3 vRail; varying float vRailUp;
float rHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float rNoise(vec2 p) { vec2 i = floor(p), f = p - i; f *= f * (3. - 2. * f); return mix(mix(rHash(i), rHash(i + vec2(1., 0.)), f.x), mix(rHash(i + vec2(0., 1.)), rHash(i + 1.), f.x), f.y); }`;
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/rails.js: three.js changed, no ${at}`); return s.replace(at, `${at}\n${code}`); };
export function rails(root, { only = ONLY, tint } = {}) {
  const done = []; root.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) {
    if (!only.test(m.name) || m.userData.steel) continue; m.userData.steel = true; done.push(m.name); const make = m.onBeforeCompile, key = m.customProgramCacheKey(), mask = tint ? `(1. - smoothstep(.04, .052, distance(vColor.rgb, vec3(${tint.map(v => v.toFixed(4))})))) * step(.8, vRailUp)` : '1.';
    m.customProgramCacheKey = () => `rails ${mask} ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r);
      s.vertexShader = put(put(s.vertexShader, '#include <common>', 'varying vec3 vRail; varying float vRailUp;'), '#include <project_vertex>', 'vRail = (modelMatrix * vec4(transformed, 1.)).xyz; vRailUp = abs(normalize(mat3(modelMatrix) * normal).y);');
      s.fragmentShader = put(put(s.fragmentShader, '#include <common>', HEAD), '#include <metalnessmap_fragment>', /* glsl */`{ float steel = ${mask}, bright = smoothstep(.2, .8, rNoise(vRail.xz / 9.) * .7 + rNoise(vRail.xz / .31 + 9.) * .3), rust = smoothstep(.55, .8, rNoise(vRail.xz / 6. + 40.));
  diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.13, .121, .11), vec3(.21, .198, .182), bright) * mix(vec3(1.), vec3(.72, .58, .46), rust * .6), steel); metalnessFactor = mix(metalnessFactor, .9 - .35 * rust, steel); roughnessFactor = mix(roughnessFactor, mix(.55, .46, bright) + .1 * rust, steel); }`);
      s.fragmentShader = put(s.fragmentShader, '#include <lights_fragment_end>', `reflectedLight.indirectSpecular *= mix(vec3(1.), vec3(.80, .71, .58), ${mask});      // between houses it mirrors walls more than sky, which made blue lines`); }; } });
  shade(root, { only: GROOVE, skip: /^$/ });
  return done;
}
