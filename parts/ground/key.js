// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Áurea's key pattern on pavements built with plain small stones, so that it does not stop at a crossing: drawn over the pavement's own picture by place, no triangle, no draw.   After lay():   key(floor, await keyStones())      How it lies: parts/aurea_south/NOTES.md, "The key pattern, for the neighbours"
import * as THREE from 'three';
let stones; export const keyStones = () => stones ??= new THREE.TextureLoader().loadAsync('/parts/ground/tex/key_c.webp').then(t => Object.assign(t, { colorSpace: THREE.SRGBColorSpace, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8 }), e => { stones = null; console.warn('key pattern', e); return null; });      // one for all, kept; without it the pavement stays plain, the place still stands
export const strip = (x, y) => { const w = -40.79 + .019394 * (y + 200), e = w + 6.5, s = x < (w + e) / 2 ? w - x : x - e; return s >= 0 && s < 2.95 ? [s / 3, y / 2.4] : null; };      // west and east kerb as in parts/aurea_south/build.py; below in the shader's words
const BODY = /* glsl */`
{ float w = -40.79 + .019394 * (vGround.y + 200.), e = w + 6.5, s = vGround.x < (w + e) / 2. ? w - vGround.x : vGround.x - e; vec3 k = texture2D(groundKey, vec2(s / 3., vGround.y / 2.4)).rgb; keyed = step(0., s) * step(s, 2.95); diffuseColor.rgb = mix(diffuseColor.rgb, k, keyed); }`;
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/key.js: no ${at}`); return s.replace(at, code); };
export function key(floor, picture, { only = /_floor_calcada$/, flat = false } = {}) {      // the names it changed. flat: a simple floor with neither pictures nor lay(), its colour in the corners
  if (!picture) return [];
  const mine = new Set(); floor.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && (m.map || flat) && !m.userData.key) mine.add(m); });
  for (const m of mine) { m.userData.key = true; const make = m.onBeforeCompile, was = m.customProgramCacheKey(); m.customProgramCacheKey = () => `ground key ${flat} ${was}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.groundKey = { value: picture }; 
      if (flat) { s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nvarying vec2 vGround;'), '#include <project_vertex>', '#include <project_vertex>\n{ vec4 g = modelMatrix * vec4(transformed, 1.); vGround = vec2(g.x, -g.z); }'); s.fragmentShader = put(s.fragmentShader, '#include <common>', '#include <common>\nvarying vec2 vGround;'); }
      const at = flat ? '#include <color_fragment>' : '#include <map_fragment>'; s.fragmentShader = put(put(put(s.fragmentShader, 'varying vec2 vGround;', 'varying vec2 vGround; uniform sampler2D groundKey; float keyed = 0.;'), at, at + BODY), '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(mix(normal, nonPerturbedNormal, .8 * keyed));'); }; }      // the plain stones' bumps have other joints
  return [...mine].map(m => m.name);
}
