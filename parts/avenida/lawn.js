// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Grass beds (material av_grass, grass at Restauradores) as short uneven lawn instead of a woven mat: the picture is laid twice, turned and at another size, mixed in patches; dry and lush spots, a few bare ones. No picture, no triangle, no draw. The way of parts/ground/earth.js
const HEAD = /* glsl */`
float lFar = 0.;
float lHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float lNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(lHash(i), lHash(i + vec2(1., 0.)), f.x), mix(lHash(i + vec2(0., 1.)), lHash(i + 1.), f.x), f.y); }`;
const BODY = /* glsl */`
{ vec2 q = vMapUv, t = mat2(.819, .574, -.574, .819) * q * 1.37; vec4 other = texture2D(map, t + .31); float px = max(length(dFdx(q)), length(dFdy(q))); lFar = smoothstep(.005, .02, px);
  diffuseColor.rgb = mix(diffuseColor.rgb, diffuse * other.rgb, smoothstep(.3, .7, lNoise(q * 3.1)));
  vec3 mean = diffuse * textureLod(map, q, 9.).rgb; diffuseColor.rgb = mix(diffuseColor.rgb, mean, mix(.65, 0., smoothstep(.003, .012, px)));      // the picture is a weave: most of it goes, the blades below take its place; from about 5 m on nobody sees the weave and its grain and bumps stay
  float blade = mix(.55 + .9 * mix(lNoise(mat2(.6, .8, -.8, .6) * q * vec2(150., 42.)), lNoise(mat2(.8, -.6, .6, .8) * q * vec2(170., 50.)), .5), 1., smoothstep(.004, .02, px)) * (.80 + .40 * mix(.5, lNoise(q * 11. + 3.), 1. - smoothstep(.05, .2, px))), broad = lNoise(q * .33 + 5.), small = lNoise(q * 1.7);
  diffuseColor.rgb *= blade * (.84 + .32 * small) * mix(vec3(.93, 1.04, .72), vec3(1.24, 1.09, .76), smoothstep(.45, .75, broad));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .078, .048) * (.7 + .6 * small), .55 * smoothstep(.70, .86, .6 * lNoise(q * .8 + 40.) + .4 * lNoise(q * 4.3))); }`;
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`avenida/lawn.js: three.js changed, no ${at}`); return s.replace(at, at + code); };
export function mow(root, which = /^(av_)?grass$/) {
  root.traverse((o) => { const m = o.material; if (!o.isMesh || !which.test(m.name) || !m.map || m.userData.lawn) return; m.userData.lawn = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `avenida lawn ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = put(put(put(s.fragmentShader, '#include <common>', HEAD), '#include <map_fragment>', BODY), '#include <normal_fragment_maps>', '\nnormal = normalize(mix(nonPerturbedNormal, normal, mix(.35, 1., lFar)));'); }; });
}
