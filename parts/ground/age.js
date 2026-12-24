// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Old age of a wide floor, on top of lay(): relaid pieces, hollows, puddles, oil, moss, tarred pieces, and the weed line of a quay. How: parts/ground/NOTES.md, "Strips and old age"
//   age(floor, { only: /^santos_floor_sett$/, relaid: .8, sunk: .6, oil: .6, moss: .4 });      each 0 to 1, what is not named costs nothing. In kit.load's dress, or at once after it
//   tide: height of the high water line in metres; below it stone is dark with weed. turn: direction of the pieces in degrees (east = 0). No triangles, no draws, one picture of noise for the whole city
import * as THREE from 'three';
const ALL = { relaid: 0, sunk: 0, puddles: 0, oil: 0, moss: 0, tar: 0 };
let noise; const noiseOf = () => {      // 64 x 64 soft cells, repeats without a seam: read, because calculated noise had cost 1.5 ms a frame
  if (noise) return noise; const n = 64, d = new Uint8Array(n * n * 4); for (let i = 0; i < n * n * 4; i++) { const v = Math.sin(i * 127.1 + 74.7) * 43758.5453; d[i] = 256 * (v - Math.floor(v)); }
  return noise = Object.assign(new THREE.DataTexture(d, n, n, THREE.RGBAFormat), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
};
const HEAD = /* glsl */`
uniform sampler2D ageGrain; varying vec3 vAge; float ageWet = 0.;
float aHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec4 aSoft(vec2 p) { return textureLod(ageGrain, p / 64., 0.); }
vec4 aPiece(vec2 p, vec2 cell, float some, float px) { vec2 i = floor(p / cell), h = mix(vec2(.14), vec2(.46), vec2(aHash(i + 3.), aHash(i + 21.))) * cell, e = h - abs(p - (i + .5) * cell); float d = min(e.x, e.y) + .12 * (aSoft(p / .35).r - .5); return step(aHash(i + 71.), some) * vec4(smoothstep(0., .02 + px, d), 1. - smoothstep(.02, .05 + px, abs(d)), aHash(i + 47.), aHash(i + 83.)); }`;      // inside, its edge, two numbers of its own
const WEAR = /* glsl */`
{ vec2 p = vAge.xy, s = mat2(ageTurn.x, -ageTurn.y, ageTurn.y, ageTurn.x) * p; float px = max(length(dFdx(p)), length(dFdy(p))), fine = 1. - smoothstep(.05, .30, px); vec4 wide = aSoft(s / 6.3 + 9.), mid = aSoft(s / 1.7 + 31.), small = aSoft(s / .27 + 17.); vec3 stone = diffuseColor.rgb; float gap = 0.;
#ifdef USE_MAP
  float bright = dot(sampledDiffuseColor.rgb, vec3(.3, .6, .1)), usual = dot(textureLod(map, vMapUv, 9.).rgb, vec3(.3, .6, .1)); gap = fine * (1. - smoothstep(.35, .85, bright / max(usual, .01)));      // the joints between the stones
#endif
#if ageRelaid
  { vec4 r = aPiece(s, vec2(6.7, 4.3), .55 * ageRelaidV, px);
#ifdef USE_MAP
    stone *= mix(vec3(1.), textureLod(map, vMapUv + r.zw * 7., log2(max(1., px * 340.))).rgb / max(textureLod(map, vMapUv, log2(max(1., px * 340.))).rgb, vec3(.03)), r.x * fine * .8);      // other stones, so the rows stop at its edge
#endif
    stone *= mix(vec3(1.), (.80 + .34 * r.z) * mix(vec3(1.03, 1., .95), vec3(.97, 1., 1.03), r.w), r.x) * (1. - .35 * r.y * min(1., .05 / max(px, .001))); }
#endif
#if ageTar
  { vec4 t = aPiece(s + 40., vec2(19., 7.1), .75 * ageTarV, px); float worn = smoothstep(.25, .6, mid.g * .6 + small.g * .4 + .25); stone = mix(stone, vec3(.075, .076, .080) * (.75 + .5 * small.b) * (.8 + .5 * t.z), t.x * worn); }
#endif
#if ageSunk
  { float low = smoothstep(.55, .85, wide.g * .7 + mid.b * .3); stone *= mix(vec3(1.), vec3(.66, .64, .60), ageSunkV * low); }
#endif
#if ageOil
  { float drop = smoothstep(.60, .88, mid.r * .55 + small.r * .45) * smoothstep(.45, .75, wide.b); stone *= 1. - .55 * ageOilV * drop; }
#endif
#if ageMoss
  { float grown = smoothstep(.45, .75, wide.a * .6 + mid.a * .4); stone = mix(stone, vec3(.060, .078, .026) * (.6 + .8 * small.g), ageMossV * grown * (.12 + .75 * gap)); }
#endif
#if agePuddles
  { float hollow = wide.r * .8 + mid.g * .2, edge = 1. - .28 * agePuddlesV; ageWet = smoothstep(edge, edge + .02, hollow); stone *= mix(1., .55, smoothstep(edge - .10, edge, hollow + .06 * (small.a - .5))); }      // damp all round, water in the middle
#endif
#if ageTide
  { float h = vAge.z - ageTideV + .35 * (mid.r - .5) + .12 * (small.b - .5), weed = 1. - smoothstep(-.25, .05, h), stain = 1. - smoothstep(0., .8, h); stone *= mix(vec3(1.), vec3(.62, .60, .50), stain); stone = mix(stone, vec3(.040, .046, .018) * (.5 + small.g), .88 * weed); }
#endif
  diffuseColor.rgb = stone; }`;
export function age(floor, { only, turn = 0, tide = null, ...much }) {
  for (const k in much) if (!(k in ALL)) throw new Error(`ground/age.js: no "${k}", only ${Object.keys(ALL).join(', ')}, tide, turn`);
  const how = { ...ALL, ...much }, mine = new Set(), t = turn * Math.PI / 180, num = v => (+v).toFixed(4); floor.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && !m.userData.aged) mine.add(m); });
  const defines = [...Object.entries(how).map(([k, v]) => `#define age${k[0].toUpperCase() + k.slice(1)} ${v > 0 ? 1 : 0}\n#define age${k[0].toUpperCase() + k.slice(1)}V ${num(v)}`), `#define ageTide ${tide === null ? 0 : 1}\n#define ageTideV ${num(tide ?? 0)}\n#define ageTurn vec2(${num(Math.cos(t))}, ${num(Math.sin(t))})`].join('\n');
  const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/age.js: three.js changed, no ${at}`); return s.replace(at, code); };
  for (const m of mine) { m.userData.aged = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `age ${defines} ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.ageGrain = { value: noiseOf() };
      s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vAge;'), '#include <project_vertex>', '#include <project_vertex>\n{ vec4 g = modelMatrix * vec4(transformed, 1.); vAge = vec3(g.x, -g.z, g.y); }');
      s.fragmentShader = put(put(s.fragmentShader, '#include <common>', `#include <common>\n${defines}${HEAD}`), '#include <map_fragment>', `#include <map_fragment>${WEAR}`);
      if (how.puddles > 0) s.fragmentShader = put(put(s.fragmentShader, '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .04, ageWet);'), '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(mix(normal, nonPerturbedNormal, ageWet));'); }; }
  return [...mine].map(m => m.name);
}
