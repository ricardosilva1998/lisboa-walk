// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Two surfaces of this place by formula, no picture: marble of the courtyard's columns (photos 382, 443) and the tiled vault of the passage (photo 292), whose print and band are our own ornament: no face, no word.
//   paint(model): materials sa_marble and sa_vault; their vertex colours carry only the painted light
import * as THREE from 'three';
const c = (h) => `vec3(${new THREE.Color(`#${h}`).toArray().map((v) => v.toFixed(4)).join(', ')})`;
const HELP = /* glsl */ `
float saHash(vec3 p) { p = fract(p * .3183 + .1) * 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float saNoise(vec3 x) { vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); vec2 o = vec2(0., 1.);
  return mix(mix(mix(saHash(i), saHash(i + o.yxx), f.x), mix(saHash(i + o.xyx), saHash(i + o.yyx), f.x), f.y), mix(mix(saHash(i + o.xxy), saHash(i + o.yxy), f.x), mix(saHash(i + o.xyy), saHash(i + o.yyy), f.x), f.y), f.z); }
float saLine(float d, float w, float e) { return 1. - smoothstep(w - e, w + e, abs(d)); }`;
const KINDS = {
  sa_marble: /* glsl */ `vec3 saPaint(vec3 p) { float far = clamp(length(fwidth(p)) * 45., 0., 1.);
    vec3 k = mix(${c('cdc596')}, ${c('a5a67c')}, smoothstep(.30, .70, saNoise(p * 34. + 3. * saNoise(p * 11.))));
    k = mix(k, ${c('c4a566')}, .5 * smoothstep(.50, .80, saNoise(p * 52. + 7.)));
    k = mix(k, ${c('7f8660')}, .55 * smoothstep(.62, .82, saNoise(p * 90. + 3.)));
    return mix(k, ${c('b9b489')}, far); }`,
  // s: metres into the passage from the street, l: metres along the arch from its top (frame and heights of outside.tronco)
  sa_vault: /* glsl */ `vec3 saPaint(vec3 p) { vec2 q = vec2(p.x + 50.18, -p.z - 399.22); float s = dot(q, vec2(-.9629, -.26996)), o = dot(q, vec2(.26996, -.9629));
    float l = (atan((p.y - 5.15 - .027 * s) / .92, o) - 1.5708) * 1.78, a = abs(l), e = 1.2 * max(fwidth(s), fwidth(o) + fwidth(p.y)) + 1e-4, soft = 1. - smoothstep(.02, .07, e);
    vec2 t = vec2(s, l) / .15, d = abs(fract(t) - .5); vec3 k = ${c('dcdbd2')} * (.92 + .1 * saHash(vec3(floor(t), 1.)));
    if (a < 1.2 && s > .6 && s < 10.5) {      // print: two rows of rosettes, pale on red
      vec2 m = vec2(mod(s - .6, 1.1) - .55, a - .6); float r = length(m), w = atan(m.y, m.x);
      float pale = .16 + .30 * soft * saLine(sin((m.x + m.y) * 150.), .25, .2);
      pale = max(pale, saLine(r - .47, .022, e)); pale = max(pale, .85 * step(.27, r) * step(r, .42) * smoothstep(-.2, .2, sin(w * 18.)));
      pale = max(pale, .8 * (1. - smoothstep(-e, e, r - .23 * abs(cos(w * 4.))))); pale = max(pale, saLine(r - .25, .012, e)); pale = max(pale, saLine(a, .012, e)); pale = max(pale, saLine(a - 1.17, .015, e));
      k = mix(${c('8a2b33')}, ${c('ddcfc0')}, pale); }
    else if (a > 1.95 && a < 2.19) {      // dark band with a white key pattern
      vec2 g = vec2(mod(floor(s / .04), 6.), floor((a - 1.95) / .04)); float row = g.y < 1. || g.y > 4. ? 0. : g.y < 2. ? 47. : g.y < 3. ? 41. : g.y < 4. ? 57. : 63.; k = mix(${c('1c2523')}, ${c('dcdbd2')}, mix(.4, mod(floor(row / exp2(g.x)), 2.), soft)); }
    return k * (1. - .45 * soft * max(saLine(.5 - d.x, .02, e / .15), saLine(.5 - d.y, .02, e / .15))); }`,
};
export function paint(root) {
  const seen = new Set();
  root.traverse((o) => {
    const m = o.isMesh && o.material;
    if (m && m.name === 'sa_stained' && !seen.has(m)) { // leaded glass of the porch: every pane glows in its own colour
      seen.add(m);
      m.customProgramCacheKey = () => 'sa_stained';
      m.onBeforeCompile = (s) => { const a = '#include <emissivemap_fragment>'; if (!s.fragmentShader.includes(a)) throw new Error('santo_antao/paint.js: the shader has changed, ' + a); s.fragmentShader = s.fragmentShader.replace(a, `${a}\n totalEmissiveRadiance *= vColor.rgb;`); };
      return;
    }
    const text = m && KINDS[m.name];
    if (!text || seen.has(m)) return;
    seen.add(m);
    const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m);
    m.customProgramCacheKey = () => key() + m.name;
    m.onBeforeCompile = function (s, r) {
      was.call(this, s, r);
      const put = (which, a, b) => { if (!s[which].includes(a)) throw new Error('santo_antao/paint.js: the shader has changed, ' + a); s[which] = s[which].replace(a, () => b); };
      put('vertexShader', '#include <common>', '#include <common>\nvarying vec3 vSaAt;'); put('vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\n vSaAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
      put('fragmentShader', '#include <common>', `#include <common>\nvarying vec3 vSaAt;${HELP}\n${text}`); put('fragmentShader', '#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb *= saPaint(vSaAt);');
    };
  });
  return root;
}
