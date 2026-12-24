// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ground that looks used, for every place: import { lay } from '../ground/lay.js'; lay(floor, { outline, walls, posts });   How and why: parts/ground/NOTES.md
//   Shade grey instead of slate blue, broad patches and stains that never repeat, dirt and a dark joint where walls and posts meet the floor, dirt in the gutter. No triangles, no files, no draw calls: one small picture of distances, made here from the place's own lists and kerbs.
import * as THREE from 'three';

const REACH = 2, MOST = 1024, FLOOR = /sett|asphalt|calcada|kerb|lime|slab|polished|paving|pavement|floor_|^(field|ribbon|maze|ship)$|^carmo_(light|dark)$/i, SKIP = /paint|wline|white|glass|iron|metal|grass|lawn|soil|beach|water|shell|pit|rail|groove|lamp|mast|post|wood/i;      // REACH: metres the picture of distances knows; MOST: its longest side in points

export function distances(outline, walls, posts, kerbs = [], most = MOST) {      // for every point of the place, 0 to REACH in 0 to 255: metres to the nearest foot of a wall or post (red) and to the nearest kerb's side (green), and that kerb's direction in 64 steps (blue)
  const xs = outline.map(p => p[0]), ys = outline.map(p => p[1]), x0 = Math.min(...xs) - 1, y0 = Math.min(...ys) - 1, wide = Math.max(...xs) + 1 - x0, deep = Math.max(...ys) + 1 - y0, m = Math.max(.2, wide / most, deep / most), w = Math.ceil(wide / m), h = Math.ceil(deep / m), d = new Uint8Array(4 * w * h).fill(255);
  const near = (c, ax, ay, bx, by, r, reach) => { const u = bx - ax, v = by - ay, l = u * u + v * v || 1, g = reach + r, way = Math.round((Math.atan2(v, u) / Math.PI + 1) * 64) % 64; for (let j = Math.max(0, Math.floor((Math.min(ay, by) - g - y0) / m)); j <= Math.min(h - 1, (Math.max(ay, by) + g - y0) / m); j++) for (let i = Math.max(0, Math.floor((Math.min(ax, bx) - g - x0) / m)); i <= Math.min(w - 1, (Math.max(ax, bx) + g - x0) / m); i++) { const x = x0 + (i + .5) * m, y = y0 + (j + .5) * m, t = Math.max(0, Math.min(1, ((x - ax) * u + (y - ay) * v) / l)), q = Math.max(0, Math.hypot(x - ax - t * u, y - ay - t * v) - r) / REACH * 255, k = 4 * (j * w + i); if (q < d[k + c]) { d[k + c] = q; if (c) d[k + 2] = way; } } };
  for (const q of walls) near(0, q.ax, q.ay, q.bx, q.by, 0, REACH); for (const q of posts) if (q.r < 1.5) near(0, q.x, q.y, q.x, q.y, q.r, REACH); for (const [ax, ay, bx, by] of kerbs) near(1, ax, ay, bx, by, 0, 1);
  return { d, w, h, box: [x0, y0, w * m, h * m] };
}

export function kerbsOf(floor) {      // the upright sides of kerbs in the floor's own triangles, 3 to 25 cm high, as lines from above
  const out = [], seen = new Set(), p = [0, 1, 2].map(() => new THREE.Vector3()); floor.updateMatrixWorld(true);
  floor.traverse(o => { if (!o.isMesh || o.isInstancedMesh || !/kerb|stone|slab|mortar|sett|asphalt|calcada|lime|face|block|light|dark/i.test([o.material].flat()[0].name)) return; const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count;
    for (let i = 0; i < n; i += 3) { p.forEach((v, k) => v.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(o.matrixWorld)); const ys = p.map(v => v.y), high = Math.max(...ys) - Math.min(...ys); if (high < .03 || high > .25) continue; const [a, b, c] = p, flat = Math.abs((b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x)); let far = [a, b, 0]; for (const [q, r] of [[a, b], [b, c], [c, a]]) { const l = Math.hypot(q.x - r.x, q.z - r.z); if (l > far[2]) far = [q, r, l]; } if (far[2] < .05 || flat / far[2] > .3 * high) continue;      // seen from above it is a line
      const line = [far[0].x, -far[0].z, far[1].x, -far[1].z], key = line.map(v => Math.round(v * 10)).join(); if (!seen.has(key)) { seen.add(key); out.push(line); } } });
  return out;
}

const HEAD = /* glsl */`
uniform sampler2D groundFeet; uniform vec4 groundBox; varying vec2 vGround;
float gHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float gNoise(vec2 p) { vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return mix(mix(gHash(i), gHash(i + vec2(1., 0.)), f.x), mix(gHash(i + vec2(0., 1.)), gHash(i + 1.), f.x), f.y); }
float gStain(vec2 p, float cell) { vec2 i = floor(p / cell), c = (i + .25 + .5 * vec2(gHash(i + 7.), gHash(i + 19.))) * cell; float r = cell * mix(.03, .22, pow(gHash(i + 31.), 4.)); return step(.45, gHash(i + 43.)) * (1. - smoothstep(r * .5, r, length(p - c) * (.75 + .5 * gNoise(p / (r + .02) * 1.3)))); }`;
const WEAR = /* glsl */`
{ vec2 p = vGround; float px = max(length(dFdx(p)), length(dFdy(p))), fine = 1. - smoothstep(.08, .4, px), broad = gNoise(p / 7.3) * .5 + gNoise(p.yx / 2.7 + 40.) * .5, small = mix(.5, gNoise(p / .43 + 90.), fine);
  float tone = 1. + groundUse * (.34 * (broad - .5) + .16 * (small - .5));
  float spots = max(gStain(p, 1.7), gStain(p.yx + 11., 4.3)) * (.35 + .65 * gHash(floor(p / 1.7))); tone *= 1. - .30 * groundUse * spots;
  vec2 feet = texture2D(groundFeet, (p - groundBox.xy) / groundBox.zw).rg * ${REACH.toFixed(1)}; float d = feet.x, ragged = d + .30 * (mix(.5, gNoise(p / .21), fine) - .5) + .35 * (gNoise(p / 1.9 + 5.) - .5);
  float dirt = (1. - smoothstep(.02, .55, ragged)) * (.45 + .55 * gNoise(p / 3.1 + 60.)), joint = 1. - smoothstep(.02, .05 + px, d);
  dirt = max(dirt, .75 * (1. - smoothstep(.03, .30, feet.y + .16 * (mix(.5, gNoise(p / .17 + 3.), fine) - .5) + .12 * (gNoise(p / 1.3 + 9.) - .5))) * (.4 + .6 * gNoise(p / 2.3 + 70.)));      // the gutter and the kerb's worn edge
  if (groundKerb && feet.y < .6) { float turn = floor(texelFetch(groundFeet, ivec2((p - groundBox.xy) / groundBox.zw * vec2(textureSize(groundFeet, 0))), 0).b * 255. + .5) / 64. * PI, q = dot(mod(p, 64.), vec2(cos(turn), sin(turn))) / 1.05, line = .5 - abs(fract(q) - .5);      // stones of about a metre: a joint of 8 mm, each stone its own tone
    tone *= (.92 + .16 * gHash(vec2(floor(q), turn))) * (1. - .5 * (1. - smoothstep(.004, .004 + px, line)) * min(1., .008 / max(px, 1e-4))); }
  diffuseColor.rgb *= tone * mix(vec3(1.), vec3(.58, .54, .47), dirt) * (1. - .55 * joint); }`;
const SHADE = /* glsl */`#include <lights_fragment_end>
{ float up = smoothstep(.3, .95, (vec4(normal, 0.) * viewMatrix).y); reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.13, .92, .63), up); }`;      // the shared light comes mostly from the side; numbers proven at Praça do Comércio against photos 268 and 1240

// use: how worn, 0 to 1.5. shade: false where the place already corrects it. only, skip: which materials are floor stone, by name
export function lay(floor, { outline, walls = [], posts = [], use = 1, shade = true, only = FLOOR, skip = SKIP }) {
  const { d, w, h, box } = distances(outline, walls, posts, kerbsOf(floor)), feet = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); Object.assign(feet, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, unpackAlignment: 1, needsUpdate: true });
  const mine = new Set(); floor.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && !skip.test(m.name) && !m.userData.laid) mine.add(m); });
  const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/lay.js: three.js changed, no ${at}`); return s.replace(at, code); };
  for (const m of mine) { m.userData.laid = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `ground ${use} ${shade} ${/kerb/i.test(m.name)} ${key}`; m.needsUpdate = true;      // kit.load has made the shader already
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.groundFeet = { value: feet }; s.uniforms.groundBox = { value: new THREE.Vector4(...box) };
      s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nvarying vec2 vGround;'), '#include <project_vertex>', '#include <project_vertex>\n{ vec4 g = modelMatrix * vec4(transformed, 1.); vGround = vec2(g.x, -g.z); }');
      s.fragmentShader = put(put(s.fragmentShader, '#include <common>', `#include <common>\n#define groundUse ${use.toFixed(2)}\n#define groundKerb ${/kerb/i.test(m.name)}${HEAD}`), '#include <map_fragment>', `#include <map_fragment>${WEAR}`); if (shade) s.fragmentShader = put(s.fragmentShader, '#include <lights_fragment_end>', SHADE); }; }
  const [first] = mine; first?.addEventListener('dispose', () => feet.dispose()); return [...mine].map(m => m.name);
}
