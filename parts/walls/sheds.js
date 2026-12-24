// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The painted brick port sheds of Rocha (order parts/rocha/ORDERS.md, photo riverside-200). Material only: brick, ribbed doors, spray paint in fields that nobody can read; all from a formula, no picture, no letters. next/shed.py paints the same without a browser
//   portSheds(g)   in the dress of parts/rocha/floor.glb, before the dirt of the other houses
import * as THREE from 'three';
import { part } from './riverside.js';
import { wearModel } from './wear.js';
const RINGS = [[[-1704.49, -475.41], [-1707.39, -508.31], [-1587.5, -519.09], [-1584.57, -486.19]], [[-2019.6, -483.55], [-2015.04, -504.59], [-1877.13, -475.06], [-1881.69, -454.03]], [[-1704.49, -475.41], [-1584.57, -486.19], [-1581.24, -448.81], [-1701.17, -438.03]]];      // 155614393, 155614400, 1299150370 of parts/rocha/data/footprints.json
const ours = c => RINGS.some(r => r.some((a, i) => { const b = r[(i + 1) % 4], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), x = c.x - a[0], y = -c.z - a[1], t = (x * dx + y * dy) / L; return t > -.5 && t < L + .5 && Math.abs(x * dy - y * dx) / L < .6; }));
const GLSL = /* glsl */`
varying vec3 vShed;
const vec3 SPRAY[8] = vec3[8](vec3(.55, .56, .55), vec3(.05, .16, .38), vec3(.62, .40, .05), vec3(.42, .10, .20), vec3(.10, .34, .36), vec3(.03, .03, .035), vec3(.50, .30, .42), vec3(.18, .34, .10));
float h1(float x, float k) { return fract(sin(x * 12.9898 + k * 78.233) * 43758.5453); }
vec3 shedWall(float u, float y, float door, float e) {
  float row = floor(y / .075), bu = u / .24 + .5 * mod(row, 2.), tone = h1(mod(floor(bu) + 57. * row, 4096.), 1.), near = 1. - smoothstep(.02, .06, e), joint = max(smoothstep(.47 - 4. * e, .49, abs(fract(bu) - .5)), smoothstep(.42 - 12. * e, .46, abs(fract(y / .075) - .5))) * near;
  vec3 c = door > .5 ? vec3(.42, .37, .24) * (.925 + .125 * sin(u * 40.) * near) : mix(vec3(.33, .075, .033) * mix(1., .8 + .4 * tone, near), vec3(.30, .20, .15), mix(.10, .55 * joint, near));
  float show = 1. - .35 * joint;      // the joints stay visible through the paint
  for (int m = 0; m < 3; m++) {      // big fields first, smaller ones over them
    float k = float(m), wide = m == 0 ? 9.1 : m == 1 ? 5.3 : 2.9, hi = m == 0 ? 4.3 : m == 1 ? 3.1 : 1.9, w = u + 13.7 * k, i = floor(w / wide); if (y > hi + .6 || h1(i, 11. + k) > (m == 0 ? .8 : m == 1 ? .85 : .75)) continue;
    float x = fract(w / wide) * wide, a = .5 * h1(i, 2. + k), b = wide - .5 * h1(i, 5. + k), top = hi * (.6 + .4 * h1(i, 8. + k)) + (h1(i, 12. + k) - .5) * .12 * (x - wide * .5) + .03 * sin(u * 9. + i), low = .35 * h1(i, 21. + k) * h1(i, 22. + k), box = min(min(x - a, b - x), min(top - y, y - low)), inside = smoothstep(-e, e, box); if (inside <= 0.) continue;
    int p = int(h1(i, 14. + k) * 8.) & 7, q = (p + 1 + int(h1(i, 17. + k) * 6.)) & 7, t = (q + 1 + int(h1(i, 19. + k) * 5.)) & 7; c = mix(c, SPRAY[p] * show, .94 * inside);
    float kind = h1(i, 24. + k), size = (.55 + .5 * h1(i, 25. + k)) * (1. - .2 * k), lean = 1.6 * (h1(i, 27. + k) - .5), tri = abs(fract(y / (size * 2.2) + .3 * h1(i, 28. + k)) - .5);      // open bands only: straight, zigzag or waves. Closed shapes look like eyes
    float v = (x + lean * y + (kind < .35 ? 0. : kind < .75 ? 2.4 * tri * size : .45 * size * sin(y / size * 2.6 + 6. * h1(i, 28. + k)))) / size, band = floor(v), pick = h1(band + 17. * i, 6. + k), on = inside * smoothstep(.10, .10 + 2. * e, box) * step(h1(i, 23. + k), .85), E = e / size * 1.6;
    if (pick < .62) c = mix(c, SPRAY[pick < .4 ? q : t] * show, on); c = mix(c, vec3(.025, .025, .03), on * smoothstep(.44 - E, .44 + E, abs(fract(v) - .5)) * step(h1(i, 29. + k), .7));
  }
  return c;
}`;
const swap = (s, a, b) => { if (!s.includes(a)) throw new Error('parts/walls/sheds.js: the shader has changed, not found: ' + a); return s.replace(a, b); };
function painted(m, door) {
  const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m); m.customProgramCacheKey = () => key() + 'shed' + door; m.needsUpdate = true;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.vertexShader = swap(swap(s.vertexShader, '#include <common>', '#include <common>\nvarying vec3 vShed;'), '#include <project_vertex>', '#include <project_vertex>\n vShed = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = swap(swap(s.fragmentShader, '#include <common>', '#include <common>' + GLSL), '#include <alphamap_fragment>', /* glsl */`{ vec3 d = abs(cross(dFdx(vShed), dFdy(vShed))); float u = d.x > d.z ? vShed.z : vShed.x, foot = vShed.x < -1800. ? -6.16 : vShed.z < 475.41 + (vShed.x + 1704.49) * .0899 ? -5.23 : -5.87;      // height of the yard at each shed
  diffuseColor.rgb = shedWall(u + 2100., vShed.y - foot, ${door.toFixed(1)}, clamp(.7 * max(fwidth(u), fwidth(vShed.y)), .0005, .5)); }\n#include <alphamap_fragment>`); };
  return m;
}
export function portSheds(root) {
  const all = []; root.traverse(o => { if (o.isMesh && !o.isInstancedMesh && /^riv_(plaster|door)$/.test(o.material.name)) all.push(o); }); const made = [];
  for (const o of all) { const door = o.material.name === 'riv_door', m = part(o, (c, n) => Math.abs(n.y) < .5 && ours(c)); if (!m) continue; m.material = painted(Object.assign(m.material.clone(), { name: door ? 'riv_shed_door' : 'riv_brick', map: null, normalMap: null, vertexColors: false }), door ? 1 : 0); m.material.color.set(0xffffff); made.push(m); }
  const mine = new Set(made); wearModel(root, o => mine.has(o) && { much: .7, kind: 'plaster', ground: -5.9 }); return made;
}
