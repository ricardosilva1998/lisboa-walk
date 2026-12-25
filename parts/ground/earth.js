// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Planting beds as earth instead of a grey plate: warmer brown, dead leaves, low green cover in patches. One material, no picture, no triangle, no draw.   kit.load('x/floor.glb', { dress: g => earth(g, { only: /soil/ }) })      metres: how many one uv unit is long
const HEAD = /* glsl */`
float eHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float eNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(eHash(i), eHash(i + vec2(1., 0.)), f.x), mix(eHash(i + vec2(0., 1.)), eHash(i + 1.), f.x), f.y); }`;
const BODY = metres => /* glsl */`
{ vec2 q = vMapUv * ${metres.toFixed(2)}; float px = max(length(dFdx(q)), length(dFdy(q)));
  diffuseColor.rgb *= vec3(1.22, .98, .72) * (.8 + .4 * eNoise(q * 2.3));
  float low = smoothstep(.47, .66, .65 * eNoise(q * .45 + 7.) + .35 * eNoise(q * 1.9)), blade = mix(.55 + .9 * eHash(floor(q * 70.)), 1., smoothstep(.006, .03, px));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.050, .088, .020) * blade * (.75 + .5 * eNoise(q * 5.)), low * (.62 + .38 * eNoise(q * 11.)));
  for (int k = 0; k < 2; k++) { vec2 c = q / .19 + float(k) * vec2(.43, .57), i = floor(c) + float(k) * 91.; float h = eHash(i), a = 6.2832 * eHash(i + 3.7); if (h > .30) continue;
    vec2 d = (fract(c) - .5 - .42 * (vec2(eHash(i + 11.), eHash(i + 17.)) - .5)) * .19; d = mat2(cos(a), sin(a), -sin(a), cos(a)) * d; float turn = atan(d.y, d.x), r = length(d) / (.030 + .036 * h + .009 * cos(5. * turn)), edge = max(px / .05, .06);
    diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.13, .062, .022), vec3(.34, .19, .055), eHash(i + 23.)) * (.8 + .3 * smoothstep(.0, .1, abs(d.y) / .05)), (1. - smoothstep(1. - edge, 1. + edge, r)) * (1. - .5 * smoothstep(.03, .12, px))); } }`;
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/earth.js: three.js changed, no ${at}`); return s.replace(at, at + code); };
export function earth(root, { only = /soil/i, metres = 2 } = {}) { // the names of the materials it changed; never one twice
  const mine = new Set(); root.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && m.map && !m.userData.earth) mine.add(m); });
  for (const m of mine) { m.userData.earth = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `ground earth ${metres} ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = put(put(s.fragmentShader, '#include <common>', HEAD), '#include <map_fragment>', BODY(metres)); }; }
  return [...mine].map(m => m.name);
}
