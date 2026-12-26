// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Stains, paving strips and joints over the whole floor, green growth on the river steps and the beach (wear.webp, made by wear.py): multiplies the colour of every floor material by the place it lies at.
import * as THREE from 'three';
const picture = { value: null };
const GROWTH = ' diffuseColor.rgb *= mix(vec3(1.), vec3(.44, .56, .27), comercioWorn.r);',
  // joints 24 mm wide between the poured plates, 3.4 by 8 m, too thin for the picture (same numbers in wear.py); far away they fade out instead of flickering
  JOINTS = ` {
    vec2 at_ = vWear * 230. - vec2(90., 870.), q_ = vec2(dot(at_, vec2(.86777, .49697)), dot(at_, vec2(.49697, -.86777))), px_ = max(fwidth(q_), vec2(.001));
    q_.y += fract(floor(q_.x / 3.4) * .618) * 8.;
    vec2 gap_ = (.5 - abs(fract(q_ / vec2(3.4, 8.)) - .5)) * vec2(3.4, 8.), line_ = clamp((.012 - gap_) / px_ + .5, 0., 1.) * min(vec2(1.), .024 / px_ + .25);
    diffuseColor.rgb *= 1. - .24 * line_.x; // no cross joints: photo 618 shows long soft strips, with them it looked like big bricks
    float cloud_ = .6 * cNoise(at_ / 11.) + .4 * cNoise(at_ / 3.7 + 31.), worn_ = cNoise(at_ / 23. + 70.);
    diffuseColor.rgb *= mix(vec3(.80, .83, .87), vec3(1.05, 1.04, 1.02), smoothstep(.28, .72, cloud_)) * (.93 + .12 * worn_); // greyer than the bands, in cloudy patches (photos 142, 618)
    diffuseColor.rgb *= vec3(.84, .90, 1.); // neutral grey between the whiter bands (photos 142, 618: red 5 to 7 above blue, it was 19)
  }`,
  NOISE = `
  float cHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float cNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(cHash(i), cHash(i + vec2(1., 0.)), f.x), mix(cHash(i + vec2(0., 1.)), cHash(i + 1.), f.x), f.y); }`;
// The shared light comes mostly from the side: whatever looks up is blue in the shade (parts/carmo_streets/near.js found it). Photos 268 and 1240: shaded paving here is grey to warm grey.
const SHADE = `#include <lights_fragment_end>
  { float up = smoothstep(.3, .95, (vec4(normal, 0.) * viewMatrix).y); reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.13, .92, .63), up); }`;
function warm(m) {
  const before = m.onBeforeCompile,
    key = m.customProgramCacheKey;
  m.onBeforeCompile = function (s, renderer) {
    before.call(this, s, renderer);
    s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', SHADE);
  };
  m.customProgramCacheKey = function () {
    return key.call(this) + ' comercio warm';
  };
  m.needsUpdate = true; // the page has made its shader already, while loading: without this none of the changes here is ever seen
}
export async function wear(floor, url) {
  picture.value ??= await new THREE.TextureLoader().loadAsync(url);
  picture.value.anisotropy = 8;
  const seen = new Set();
  const all = new Set();
  floor.traverse((o) => o.isMesh && all.add(o.material));
  all.forEach(warm);
  floor.traverse((o) => {
    if (!o.isMesh || seen.has(o.material) || !/pale|slab|band|quay|sett|road|beach|steps/.test(o.material.name)) return;
    const m = o.material,
      before = m.onBeforeCompile,
      key = m.customProgramCacheKey,
      channel = /pale/.test(m.name) ? 'r' : 'g',
      soft = /band/.test(m.name) ? 0.35 : 0.55, // the bands stay whole lines: stains touch them less than the floor beside them
      extra = /pale/.test(m.name) ? JOINTS : /beach|steps/.test(m.name) ? GROWTH : '';
    seen.add(m);
    m.onBeforeCompile = function (s, renderer) {
      before.call(this, s, renderer);
      s.uniforms.comercioWear = picture;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vWear;').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 wearAt = modelMatrix * vec4(transformed, 1.); vWear = vec2((wearAt.x + 90.) / 230., 1. - (wearAt.z - 640.) / 230.);');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D comercioWear; varying vec2 vWear;' + (channel === 'r' ? NOISE : '')).replace('#include <map_fragment>', `#include <map_fragment>\nvec3 comercioWorn = texture2D(comercioWear, vWear).rgb; diffuseColor.rgb *= mix(.87, comercioWorn.${channel} / .74, ${soft.toFixed(2)});${extra}`);
    };
    m.customProgramCacheKey = function () {
      return key.call(this) + ' comercio wear ' + channel + extra.length + soft;
    };
  });
  return seen.size;
}
