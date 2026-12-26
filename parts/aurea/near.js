// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Áurea from Rossio to the lift in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking), far.glb (plain houses under a picture of themselves, far.py) and walk.json. full(): part.glb (houses only, the floor stays)
import * as THREE from 'three';
import { meet } from '../comercio/near.js';
import { glaze } from '../windows/glass.js';
import { lay, shade } from '../ground/lay-next.js';

const OPEN = [[-43.35, -179.4, -30.55, -179.4], [-43.3, -172.6, -43.35, -179.4], [-30.5, -173, -30.55, -179.4]]; // the street south, both mouths of Santa Justa. Not Rossio: our floor is built at its heights, and bent to the city's it left a white wedge at the kerb
const OUTLINE = [[-41.9, -101.3], [-42.3, -123.6], [-43.35, -179.4], [-30.55, -179.4], [-29.5, -123.6], [-28.65, -101.3]];      // as place.json
const KINDS = { asphalt: 'asphalt', lime: 'calcada', mortar: 'calcada', white: 'asphalt', wline: 'asphalt' };

// What a pane mirrors: the eye's ray is thrown back at the pane and followed to the row opposite, whose picture far.glb wears (far.py: W in the lower half, E in the upper, 27 px a metre, foot -1.3). Idea: parts/carmo_streets/panes.js
const REFLECT = (seat, lit = 1.7) => `
  vec3 inEye = normalize(vAt - cameraPosition), n0 = normalize(vOut); n0 *= -sign(dot(n0, inEye));
  vec3 pn = normalize(n0 + .0015 * vec3(sin(vAt.y * 9.), sin(vAt.z * 7. + vAt.x * 5.), sin(vAt.y * 6.))), r = reflect(inEye, pn);
  float west = step(0., n0.x), wall = mix(-42.3, -29.5, west) + .0187 * (123.6 - vAt.z), away = r.x + .0187 * r.z, way = (wall - vAt.x) / (abs(away) < .03 ? .03 * (west * 2. - 1.) : away);
  vec3 hit = vAt + r * way; float s = hit.z - 123.6, len = 48.9; s = abs(mod(s + len, 2. * len) - len); s = clamp(s, .3, len - .3); float px = west > .5 ? s * 27. : (len - s) * 27., py = (clamp(hit.y, -1.2, 21.4) + 1.3) * 27. + 640. * west;
  vec3 house = texture2D(opposite, vec2(px / 2048., 1. - py / 1280.)).rgb; float sun = toSun.x * (west * 2. - 1.) < 0. ? smoothstep(-1., 1., hit.y - 19.5 + 12.8 * toSun.y / max(abs(toSun.x), .05)) : 0.; house *= mix(.42, ${lit.toFixed(2)}, sun);
  vec3 sky = mix(vec3(.74, .84, .98), vec3(.36, .55, .86), clamp(r.y, 0., 1.)); house = mix(house, sky, smoothstep(17.6, 20.2, hit.y));
  house = mix(vec3(.055, .052, .048), house, smoothstep(-1.2, -.6, hit.y)); if (abs(n0.x) < .5) house = r.y > .75 ? sky : vec3(.09, .083, .07); house = mix(house, vec3(.30, .29, .27), smoothstep(45., 110., way) * step(r.y, .15));
  float edge = pow(1. - min(abs(dot(pn, inEye)), 1.), 5.), film = .5 + .5 * sin(vAt.y * 3.1 + 2. * sin(vAt.z * 2.3)), mirror = clamp(${seat} + .85 * edge, 0., .92);`;          // old glass: a little wavy
function panes(root, picture, toSun) {
  const uniforms = { opposite: { get value() { return picture.map; } }, toSun: { value: toSun } }, seen = new Map();
  const add = (s) => {
    Object.assign(s.uniforms, uniforms);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vOut;').replace('#include <project_vertex>', '#include <project_vertex>\nvOut = mat3(modelMatrix) * normal; vAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vOut; uniform sampler2D opposite; uniform vec3 toSun;');
  };
  const clear = (seat, lit) => { const m = new THREE.MeshBasicMaterial({ name: 'aurea_pane', transparent: true, depthWrite: false }); m.onBeforeCompile = (s) => { add(s); s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', `${REFLECT(seat, lit)} diffuseColor = vec4(mix(house, vec3(.20, .19, .17), .10 * film), clamp(mirror + .03 * film, 0., .94));`); }; m.customProgramCacheKey = () => `aurea-pane-${seat}`; return m; };
  const shop = clear('.10', 1), upper = clear('.30');
  root.traverse((o) => {
    const m = o.material; if (!m) return;
    if (m.name === 'shoppane_e') o.material = shop; else if (m.name === 'clay_glass') o.material = upper;
    else if (m.name === 'ewindow' && !seen.has(m)) {          // the east row's upper windows are pictures of rooms: the mirror picture lies over them
      seen.set(m, 1); const before = m.onBeforeCompile, key = m.customProgramCacheKey?.bind(m);
      m.onBeforeCompile = function (s, g) { before?.call(this, s, g); add(s); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `{ ${REFLECT('.30')} outgoingLight = mix(outgoingLight, house, mirror); }\n#include <opaque_fragment>`); };
      m.customProgramCacheKey = () => `aurea-ewindow-${key ? key() : ''}`; m.needsUpdate = true;
    }
  });
}

export async function addAurea(scene, kit) {
  const get = fetch(new URL('./walk.json', import.meta.url)).then((r) => { if (!r.ok) throw new Error(`walk.json: ${r.status}`); return r.json(); });
  const walk = await get, worn = (g) => { lay(g, { ...walk, outline: OUTLINE, only: /^(calcada|lime|asphalt)$/ }); shade(g, { only: /^(wline|clay_mortar)$/, skip: /^$/ }); g.traverse((o) => o.material?.name === 'wline' && o.material.color.setRGB(1.16, 1.16, 1.28)); };      // white paint: olive in the shade without it      // one road with the stretch south of Santa Justa, which has it too
  const [floor, far] = await Promise.all([kit.load('aurea/floor.glb', { dress: worn }), kit.load('aurea/far.glb')]);
  meet(floor, OPEN, kit.ground);
  const ground = kit.floor(floor, /./, KINDS);
  scene.add(floor, far);
  let picture = null; far.traverse((o) => { if (o.material?.name === 'far') picture = o.material; });
  let real = null, job = 0, gone = false;
  return {
    ground, walls: walk.walls, posts: walk.posts,
    async full() {
      const my = ++job, part = await kit.load('aurea/part.glb', { join: true }); glaze(part, { across: 11, match: /^(ewindow|clay_glass)$/, defines: kit.defines }); // 1,235 separate pieces: one draw call per material instead
      if (gone || my !== job) return kit.drop(part);
      part.traverse((o) => { if (/^(elace|wstock)$/.test(o.material?.name)) Object.assign(o.material, { transparent: false, alphaTest: 0.15, alphaToCoverage: true }); }); // cut-out railings and shop goods: they would fade at a distance
      if (picture) panes(part, picture, kit.toSun);
      real = part;
      scene.add(real);
      far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; far.visible = true; },
    dispose() { gone = true; this.light(); kit.drop(floor); kit.drop(far); },
  };
}
