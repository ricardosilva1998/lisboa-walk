// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Small things of the street that looked like bare models, repaired in their materials: no picture, no triangle, no draw. Beds and lawns: lawn.js, far houses: afar.js
//   clipped: hedges and yews get leaves (were nearly black boxes with pale ticks)   slabs: low walls of av_stone get joints and rain streaks   posters: every panel its own poster (all wore the same two)
import * as THREE from 'three';

const NOISE = /* glsl */`
float sHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float sNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(sHash(i), sHash(i + vec2(1., 0.)), f.x), mix(sHash(i + vec2(0., 1.)), sHash(i + 1.), f.x), f.y); }`;
const LETTER = /* glsl */`
float sType(vec2 p, float row) { float who = floor(p.x); vec2 q = vec2(fract(p.x) * 1.35, p.y), g = floor(q * vec2(3., 5.)); if (q.x > 1. || sHash(vec2(who, row * 97.)) < .12) return 0.; return max(step(g.x, .5) * step(.2, sHash(vec2(who, row + 5.))), step(.46, sHash(vec2(who * 7. + g.x, g.y + row * 31.)))); }`;      // strokes in a grid of 3 x 5: letters of no alphabet
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`avenida/street.js: three.js changed, no ${at}`); return s.replace(at, () => at + code); };
// name: goes into the shader's key; head: varyings for both; vert: after the vertex is placed; frag: after its colour; bump: after its normal
function paint(m, name, { own = '', head = '', vert, frag, bump = '' }) {
  const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `avenida ${name} ${key}`; m.needsUpdate = true;
  m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.vertexShader = put(put(s.vertexShader, '#include <common>', head), '#include <project_vertex>', vert);
    s.fragmentShader = put(put(s.fragmentShader, '#include <common>', NOISE + own + head), '#include <color_fragment>', frag); if (bump) s.fragmentShader = put(s.fragmentShader, '#include <normal_fragment_maps>', bump); };
  return m;
}
export const twin = (was) => { const m = was.clone(); m.defines = { ...was.defines }; m.onBeforeCompile = was.onBeforeCompile; m.customProgramCacheKey = was.customProgramCacheKey; return m; };      // clone() leaves the page's own shader lines behind
const WORLD = `
{ vec4 q = vec4(transformed, 1.);
#ifdef USE_INSTANCING
  q = instanceMatrix * q;
#endif
  vStreet = (modelMatrix * q).xyz; }`;

export const clipped = (m, tone = 1) => paint(m, `clipped ${tone}`, { head: '\nvarying vec3 vStreet;', vert: WORLD, frag: /* glsl */`
float sFine; vec2 sTilt; { vec3 p = vStreet, n = abs(normalize(cross(dFdx(p), dFdy(p)))); float px = max(length(dFdx(p)), length(dFdy(p))); sFine = 1. - smoothstep(.008, .035, px);
  vec2 a = (n.y > .6 ? p.xz : vec2(n.x > n.z ? p.z : p.x, p.y)) * 30., I = floor(a); float best = 9., gap = 9.; vec2 who = I, to = vec2(0.);      // leaves of 3 cm: every cell one, turned its own way
  for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 c = I + vec2(x, y), d = c + .15 + .7 * vec2(sHash(c + 3.), sHash(c + 11.)) - a; float w = 6.2832 * sHash(c + 23.); d = vec2(d.x * cos(w) + d.y * sin(w), (d.y * cos(w) - d.x * sin(w)) * 1.7); float l = dot(d, d) * (.6 + .8 * sHash(c + 31.)); if (l < best) { gap = best; best = l; who = c; to = d; } else gap = min(gap, l); }
  float leaf = sHash(who + 41.), deep = smoothstep(.0, .35, sqrt(gap) - sqrt(best)), tuft = mix(.5, sNoise(a * .22 + 7.), 1. - smoothstep(.05, .2, px)), broad = sNoise(p.xz * .9 + 3.); sTilt = vec2(sHash(who + 53.), sHash(who + 67.)) - .5;
  vec3 green = mix(vec3(.050, .098, .020), vec3(.098, .135, .032), broad); diffuseColor.rgb = green * mix(.86, (.30 + .70 * deep) * (.55 + .95 * leaf * leaf + .15 * leaf), sFine) * (.62 + .76 * tuft) * ${tone.toFixed(2)}; }`,
  bump: '\nnormal = normalize(normal + sFine * 1.1 * vec3(sTilt, 0.));' });

export const slabs = (m) => paint(m, 'slabs', { head: '\nvarying vec3 vStreet, vStreetUp;', vert: WORLD + '\nvStreetUp = mat3(modelMatrix) * objectNormal;', frag: /* glsl */`
{ vec3 n = normalize(vStreetUp), p = vStreet; float px = max(length(dFdx(p)), length(dFdy(p)));
  if (abs(n.y) < .5) { float u = dot(p.xz, normalize(vec2(-n.z, n.x))), at = u / 1.15, line = abs(fract(at) - .5) * 1.15, joint = smoothstep(.567 - px, .571, line);      // slabs of 1.15 m
    float streak = smoothstep(.45, .85, sNoise(vec2(u * 7., p.y * .55))) * smoothstep(.3, .7, sNoise(vec2(u * .9 + 31., 2.))), damp = sNoise(vec2(u * 1.3, p.y * 2.1 + 4.));
    diffuseColor.rgb *= (.88 + .12 * sHash(vec2(floor(at), 3.))) * vec3(.86, .83, .77) * mix(vec3(1.), vec3(.55, .52, .46), .55 * streak) * (.84 + .28 * damp) * (1. - .7 * joint * min(1., .016 / max(px, 1e-4))); } }` });

// 319: with it neighbours along the avenue differ. The sheets lie 1 mm before the frame, so one material may hold both (the version for far)
export const posters = (m) => paint(m, 'posters', { own: LETTER, head: '\nvarying vec3 vSheet; flat varying vec2 vPanel;', vert: `
vSheet = position; vPanel = vec2(1.);
#ifdef USE_INSTANCING
vPanel = floor(instanceMatrix[3].xz * 3.);
#endif`, frag: /* glsl */`
{ float px = max(length(dFdx(vSheet)), 1e-4); if (abs(vSheet.z) > .1004 && abs(vSheet.x) < .592 && vSheet.y > .618 && vSheet.y < 2.422) { float side = sign(vSheet.z), e = px * 1.2; vec2 p = vec2(vSheet.x * side / 1.18 + .5, clamp((vSheet.y - .62) / 1.8, 0., 1.)), q = vec2((p.x - .5) * 1.18, p.y * 1.8);      // q in metres, from the sheet's lower middle
  float kind = mod(floor(sHash(vPanel + 319.) * 6.) + (side > 0. ? 0. : 3.), 6.); vec3 c, ink = vec3(.62, .60, .55);
  #define TYPE(x0, x1, y0, y1, n) (step(x0, p.x) * step(p.x, x1) * step(y0, p.y) * step(p.y, y1) * mix(.62, sType(vec2(p.x * n, (p.y - y0) / (y1 - y0)), y0), 1. - smoothstep(.2, .7, px * n)))
  if (kind < .5) { float hill = .34 + .07 * sNoise(vec2(p.x * 3., 1.)) + .03 * sNoise(vec2(p.x * 9., 4.)), low = .24 + .06 * sNoise(vec2(p.x * 4., 8.)); c = mix(vec3(.72, .30, .08), vec3(.10, .17, .34), smoothstep(.34, .95, p.y)); c += vec3(.5, .3, .1) * exp(-26. * dot(q - vec2(.18, .82), q - vec2(.18, .82)));      // evening over hills
    c = mix(c, vec3(.12, .07, .09), 1. - smoothstep(hill, hill + e, p.y)); c = mix(c, vec3(.03, .025, .035), 1. - smoothstep(low, low + e, p.y)); c = mix(c, ink, TYPE(.10, .78, .84, .90, 13.) + TYPE(.10, .52, .79, .815, 26.) + TYPE(.10, .60, .06, .085, 30.)); }
  else if (kind < 1.5) { c = mix(vec3(.60, .57, .52), vec3(.42, .36, .31), p.y * p.y); vec2 b = abs(q - vec2(0., .72)) - vec2(.17, .24); float d = length(max(b, 0.)) - .05, neck = max(abs(q.x) - .055, abs(q.y - 1.08) - .09); float sh = .5 + .5 * cos(q.x * 13. + .6);      // a bottle
    c *= 1. - .45 * exp(-60. * (q.y - .40) * (q.y - .40)) * smoothstep(.42, .1, abs(q.x + .05)); c = mix(c, mix(vec3(.30, .12, .03), vec3(.70, .40, .12), sh), 1. - smoothstep(0., e, d)); c = mix(c, vec3(.05, .045, .04) * (1. + 2. * sh), 1. - smoothstep(0., e, neck)); c = mix(c, vec3(.04), TYPE(.26, .74, .83, .89, 11.) + TYPE(.32, .68, .10, .12, 28.)); }
  else if (kind < 2.5) { float beam = smoothstep(.30, .0, abs(q.x + .1 - .28 * (1.8 - q.y)) / (.25 + 1.8 - q.y)) + .8 * smoothstep(.25, .0, abs(q.x - .1 + .30 * (1.8 - q.y)) / (.25 + 1.8 - q.y)), heads = .20 + .05 * abs(sin(p.x * 23. + 2. * sNoise(vec2(p.x * 6., 2.)))) + .05 * sNoise(vec2(p.x * 11., 5.));      // a concert
    c = mix(vec3(.10, .02, .07), vec3(.03, .03, .10), p.y) + beam * mix(vec3(.70, .10, .26), vec3(.20, .24, .75), p.x) * smoothstep(.0, .8, p.y); c = mix(c, vec3(.008), 1. - smoothstep(heads, heads + e, p.y)); c = mix(c, vec3(.66, .58, .20), TYPE(.10, .90, .60, .70, 8.)); c = mix(c, ink, TYPE(.10, .66, .54, .57, 24.) + TYPE(.10, .90, .05, .07, 34.)); }
  else if (kind < 3.5) { c = vec3(.62, .55, .42) * (.86 + .14 * p.y); float r = length((q - vec2(.0, .74)) * vec2(1., 1.12)), r2 = length(q - vec2(.0, .74)); c = mix(c, vec3(.70, .69, .66) * (.8 + .5 * smoothstep(.5, .3, r)), 1. - smoothstep(.46, .46 + e, r));      // a plate with a custard tart
    c *= 1. - .35 * smoothstep(.36, .27, r) * step(.27, r); float rim = .27 + .008 * sin(24. * atan(q.y - .74, q.x)); c = mix(c, vec3(.50, .26, .07), 1. - smoothstep(rim, rim + e, r)); c = mix(c, mix(vec3(.72, .44, .06), vec3(.16, .055, .012), smoothstep(.50, .82, .65 * sNoise(q * 27. + 3.) + .35 * sNoise(q * 70.))), 1. - smoothstep(.215, .215 + e, r)); c = mix(c, vec3(.12, .05, .03), TYPE(.12, .88, .84, .91, 9.) + TYPE(.25, .75, .79, .81, 26.)); }
  else if (kind < 4.5) { c = mix(vec3(.03, .16, .26), vec3(.32, .50, .62), smoothstep(.30, .95, p.y)); float wave = .30 + .012 * sin(p.x * 21.) + .01 * sNoise(vec2(p.x * 14., 3.)); c = mix(c, mix(vec3(.01, .06, .11), vec3(.05, .20, .26), sNoise(vec2(p.x * 6., p.y * 46.))), 1. - smoothstep(wave, wave + e, p.y));      // a sail
    float s1 = max(max(q.x - .02, .60 - q.y), (q.y - .60) * .30 - q.x - .30), s2 = max(max(.05 - q.x, .62 - q.y), (q.y - .62) * .36 + q.x - .31); c = mix(c, vec3(.72, .70, .64) * (.86 + .3 * p.x), 1. - smoothstep(0., e, max(s1, q.y - 1.46))); c = mix(c, vec3(.60, .10, .05), 1. - smoothstep(0., e, s2)); c = mix(c, vec3(.07, .04, .03), 1. - smoothstep(0., e, max(abs(q.x) - .30 + (.58 - q.y) * .7, abs(q.y - .54) - .045))); c = mix(c, ink, TYPE(.10, .62, .86, .92, 12.) + TYPE(.10, .80, .07, .095, 30.)); }
  else { c = mix(vec3(.05, .13, .07), vec3(.20, .36, .13), p.y); for (int i = 0; i < 6; i++) { float a = -1.15 + .46 * float(i), l = 1.05 - .13 * abs(float(i) - 2.5); vec2 d = mat2(cos(a), sin(a), -sin(a), cos(a)) * (q - vec2(0., .22)); float w = .085 * sin(3.1416 * clamp(d.y / l, 0., 1.)), g = abs(d.x);      // leaves
      c = mix(c, mix(vec3(.03, .10, .04), vec3(.22, .42, .10), .5 + .5 * sin(float(i) * 2.4)) * (g < .004 ? 1.5 : .85 + .3 * step(0., d.x)), (1. - smoothstep(w, w + e, g)) * step(0., d.y) * step(d.y, l)); } c = mix(c, ink, TYPE(.12, .88, .86, .92, 10.) + TYPE(.12, .55, .82, .84, 27.)); }
  diffuseColor.rgb = c * (.82 + .18 * smoothstep(0., .06, min(min(p.x, 1. - p.x), min(p.y, 1. - p.y)))); } }` });
