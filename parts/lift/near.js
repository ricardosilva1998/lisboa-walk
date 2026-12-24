// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Elevador de Santa Justa from close by, as a place of the shared walk (form: parts/sky/NOTES.md, "How a new place plugs in").
//   far.glb stands at once; full() brings part.glb. Railings, hoops, screens and twisted columns are real iron within REAL metres of the eye and a picture of the same iron beyond.
import * as THREE from 'three';
import { showFar } from './far.js';

const REAL = 4.5, // metres: under 1 million triangles on the decks (near.check.mjs)
  STEP = 0.5, // deal again after so many metres
  TURN = (-1.7 * Math.PI) / 180;
// tower frame of build.py (u away from Carmo, v north) to project metres
const at = (u, v) => [-58.4 + u * Math.cos(TURN) - v * Math.sin(TURN), -177.5 + u * Math.sin(TURN) + v * Math.cos(TURN)];
// what you bump into: [u, v, u, v, from height, to height], both sides
const WALLS = [
  ...box(-4.35, 4.35, -2.1, 2.1, -1.2, 3.8), // closed foot of the tower
  ...[[-19.9, -4.45], [-16.9, 4.8]].map(([u, v]) => [u, v, 8, v, 1.5, 7]), [7.95, -4.45, 7.95, -1.72, 1.5, 2.5], [7.95, 1.92, 7.95, 4.8, 1.5, 2.5], // terrace; its long sides start at the corners of the houses: further up the pavement lies beside the steps and nothing stands between
  ...[[-4.9, -1.7], [1.9, 5.1]].map(([a, b]) => [6.82, a, 6.82, b, -1.2, 1]), // glass front of the ticket office: behind it the hill rises until one steps up through the terrace
  [8, -1.72, 13.1, -1.76, -1.2, 2.5], [8, 1.92, 13.1, 1.96, -1.2, 2.5], // railings of the steps
  ...box(-4.3, 4.3, -2.05, 2.05, 31.2, 34.4), // closed middle of the big platform
  [7.44, -4.07, 7.44, 4.07, 31.2, 34.3], ...[-4.07, 4.07].map((v) => [-7.44, v, 7.44, v, 31.2, 34.3]), ...[[-4.07, -1.63], [1.63, 4.07]].map(([a, b]) => [-7.44, a, -7.44, b, 31.2, 34.3]),
  ...[-1.63, 1.63].map((v) => [-27.9, v, -7.44, v, 31.2, 34.3]), // walkway
  ...box(-5.8, 5.8, -3.39, 3.39, 35.8, 37.1), ...box(-5.78, 5.67, -3.38, 3.38, 40.2, 41.7), ...box(-3.55, 5.3, -2, 2, 35.8, 39.6), // upper decks and the room
];
// The walkway and the big platform as flat floor: the way from Carmo must hold while only the light version stands (at most two places are full at once, app/places.js)
function deck(x, y, top) {
  const dx = x + 58.4, dy = y + 177.5, u = dx * Math.cos(TURN) + dy * Math.sin(TURN), v = dy * Math.cos(TURN) - dx * Math.sin(TURN);
  const on = (u >= -28.1 && u <= -7.44 && Math.abs(v) <= 1.63) || (Math.abs(u) <= 7.44 && Math.abs(v) <= 4.07);
  return on && 31.3 <= top ? { z: 31.3, sx: 0, sy: 0, kind: 'calcada' } : null;
}

function box(u0, u1, v0, v1, z0, z1) { return [[u0, v0, u1, v0], [u1, v0, u1, v1], [u1, v1, u0, v1], [u0, v1, u0, v0]].map((w) => [...w, z0, z1]); }

// Takes the castings out of a loaded part.glb; the returned function gives each one its real or its pictured form for an eye at `eye`
export function deal(group, real = REAL) {
  group.updateMatrixWorld(true);
  const kinds = new Map(), back = group.matrixWorld.clone().invert(), old = [], last = new THREE.Vector3(Infinity, 0, 0), m = new THREE.Matrix4();
  group.traverse((o) => {
    const [, form, name] = (o.isMesh && /^lift_(iron|card)_([a-z]+)/.exec(o.name)) || [];
    if (!name) return;
    if (!kinds.has(name)) kinds.set(name, { places: [], reach: name === 'star' || name === 'palm' ? Math.max(real, 7) : real }); // star, palm: the top deck's railings, a dark tangle as pictures seen at a slant
    const k = kinds.get(name);
    k[form] ??= o;
    if (form === 'iron') for (let i = 0; i < (o.count ?? 1); i++) { const p = new THREE.Matrix4().multiplyMatrices(back, o.matrixWorld); if (o.isInstancedMesh) { o.getMatrixAt(i, m); p.multiply(m); } k.places.push(p); }
    old.push(o);
  });
  for (const o of old) o.removeFromParent();
  for (const k of kinds.values()) {
    const c = (k.iron.geometry.boundingBox ?? (k.iron.geometry.computeBoundingBox(), k.iron.geometry.boundingBox)).getCenter(new THREE.Vector3());
    k.mid = k.places.map((p) => c.clone().applyMatrix4(p).applyMatrix4(group.matrixWorld));
    for (const form of ['iron', 'card']) {
      const mesh = (k[form] = new THREE.InstancedMesh(k[form].geometry, k[form].material, k.places.length));
      k.places.forEach((p, i) => mesh.setMatrixAt(i, p)); mesh.computeBoundingBox(); // the page asks for the box before the first update; without places it lay in Rossio, 190 m away, and the railing picture stayed small
      mesh.frustumCulled = false; // its copies stand all round the tower
      mesh.castShadow = true; // the picture throws its pattern as a shadow too (alphaTest in weather), so nothing jumps when the iron comes
      mesh.receiveShadow = true;
      mesh.name = `lift ${form}`;
      group.add(mesh);
    }
  }
  return (eye) => {
    if (last.distanceTo(eye) < STEP) return false;
    last.copy(eye);
    let changed = false;
    for (const k of kinds.values()) {
      let a = 0, b = 0;
      k.places.forEach((p, i) => (k.mid[i].distanceTo(eye) < (Math.abs(k.mid[i].y - eye.y) < 2.5 ? k.reach : real) ? k.iron.setMatrixAt(a++, p) : k.card.setMatrixAt(b++, p)));
      changed ||= k.iron.count !== a;
      k.iron.count = a;
      k.card.count = b;
      for (const f of [k.iron, k.card]) { f.visible = f.count > 0; f.instanceMatrix.needsUpdate = true; }
    }
    return changed;
  };
}

// old paint, on top of the pictures: large uneven patches (they also hide the repeat of the pictures) and a darker, dirtier foot
// the concrete pier in Rua do Carmo: street at 5.97, an opening every 2.82 m from 6.59 up. Water runs from every sill, the foot is splashed and grey
const PIER = `#include <color_fragment>
  float big = oldPatch(vOld), small = oldPatch(vOld * 4.1 + 7.0), across = vOld.z + vOld.x * 0.8;
  float side = abs(vOld.z - 177.0), below = mod(6.59 + clamp(side - 0.70, 0.0, 0.45) - vOld.y, 2.82); // the sill climbs at its cut corners
  float run = (1.0 - smoothstep(1.0, 1.2, side)) * smoothstep(0.45, 0.9, oldRow(across * 9.0) * 0.6 + oldRow(across * 31.0) * 0.4) * (1.0 - smoothstep(0.1, 1.9, below * (0.7 + oldRow(across * 4.0))));
  float foot = 1.0 - smoothstep(0.15, 1.5, vOld.y - 5.97 + 0.35 * big + 0.12 * small);
  diffuseColor.rgb *= (1.0 + 0.05 * big + 0.03 * small) * mix(vec3(1.0), vec3(0.62, 0.59, 0.54), run * 0.7) * mix(vec3(1.0), vec3(0.58, 0.56, 0.52), foot);`;
// the stone steps of far.glb, which has no pictures: the page may keep the light version while somebody already stands on them. Blocks, joints, worn edges and dirt at the back of each tread, at the places of build.py terrace()
const STEPS = `#include <color_fragment>
  float sv = 4.8 - vOld.z + 172.08 + 0.0298 * (vOld.x + 79.25), su = vOld.x + 58.25 + 0.0292 * (4.8 - sv); // tower frame of NOTES.md
  bool front = su > 7.9;
  float pitch = front ? 0.319 : 0.775, k = front ? (13.1 - su) / pitch : min((0.7 - su) / pitch, sv > 0.0 ? 25.6 : 27.6), tread = floor(k), deep = (k - tread) * pitch, wide = max(fwidth(su), 0.004), over = max(fwidth(sv), 0.004);
  vec3 face = normalize(cross(dFdx(vOld), dFdy(vOld)));
  float big = oldPatch(vOld * vec3(1.0, 0.3, 1.0)), small = oldPatch(vOld * 5.3 + 3.0), grain = oldRow(vOld.x * 61.0 + 7.0 * oldRow(vOld.z * 53.0)) - 0.5;
  float along = sv / 1.15 + oldRow(tread * 7.31), block = floor(along), joint = abs(fract(along + 0.5) - 0.5) * 1.15;
  float tone = 0.16 * (fract(sin(block * 12.99 + tread * 78.23) * 437.58) - 0.5) + 0.05 * big + 0.05 * small + 0.10 * grain / (1.0 + 60.0 * max(wide, over));
  if (abs(face.y) > 0.7 && (front || su < 0.7) && (front ? k < 16.0 : k > 0.0)) {
    tone -= 0.38 * smoothstep(pitch - 0.10, pitch, deep + 0.03 * small); // dirt where the tread meets the next riser
    tone += 0.10 * (1.0 - smoothstep(0.02, 0.09 + wide, deep)); // the edge polished by feet
  } else if (abs(face.y) < 0.3) tone -= 0.22;
  tone -= 0.40 * (1.0 - smoothstep(0.004, 0.006 + over, joint)) * min(1.0, 0.012 / over);
  diffuseColor.rgb *= max(0.3, 1.0 + tone) * vec3(1.40, 1.30, 1.18); // beside the pale paving of Rua do Carmo the plain colour looked dark and blue`;
function weather(group) {
  const seen = new Set();
  group.traverse((o) => {
    const m = o.material;
    if (o.isMesh && m.name === 'lift_eave') m.side = THREE.DoubleSide; // the walkway's ceiling faces up only in both files and was not there from below
    if (!o.isMesh || seen.has(m) || !/^lift_(iron|cast|post|plate|flange|deck|orn|lace|concrete)/.test(m.name) && !(m.name === 'lift_stone' && !m.map)) return;
    seen.add(m);
    if (m.name.startsWith('lift_lace')) Object.assign(m, { transparent: false, depthWrite: true, alphaTest: 0.15, alphaToCoverage: true }), m.map && Object.assign(m.map, { anisotropy: 16, needsUpdate: true }); // cut out; anisotropy: a slanted railing must not read a blurred small copy, not blended: a blended picture is only half there once the page smooths it over time
    const before = m.onBeforeCompile.bind(m), key = m.customProgramCacheKey.bind(m);
    m.onBeforeCompile = (s, r) => {
      before(s, r);
      // pictures of railings fade to a haze with distance: thicken the bars by the picture's own shrinking and keep their edges hard
      if (m.name.startsWith('lift_lace')) s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', `
  vec2 px = vMapUv * vec2(textureSize(map, 0)), dx = dFdx(px), dy = dFdy(px);
  float far = clamp(0.5 * log2(min(dot(dx, dx), dot(dy, dy))), 0.0, 4.0); // min: seen at a slant is not far away
  diffuseColor.a = smoothstep(0.08, 0.92, diffuseColor.a * (1.0 + 1.1 * min(1.0, far) - 0.25 * max(0.0, far - 1.0)));
  diffuseColor.rgb *= mix(mix(0.85, 0.65, min(1.0, far)), 1.0, smoothstep(14.0, 40.0, length(vViewPosition))); // a flat picture in the sun has none of the shaded flanks of real bars and melts into the pale town behind it
#include <alphatest_fragment>`);
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vOld;').replace('#include <project_vertex>', `#include <project_vertex>
  vec4 old = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
  old = instanceMatrix * old;
  #endif
  vOld = (modelMatrix * old).xyz;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vOld;
float oldPatch(vec3 p) { return (sin(p.x * 2.3 + sin(p.y * 1.7)) + sin(p.y * 2.9 + sin(p.z * 2.1)) + sin(p.z * 2.6 + sin(p.x * 1.3))) / 3.0; }
#define under1(h) (vOld.y < (h) ? (h) - vOld.y : 99.0)
float oldRow(float x) { float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(fract(sin(i * 12.99) * 437.58), fract(sin((i + 1.0) * 12.99) * 437.58), f); }`)
        .replace('#include <color_fragment>', m.name === 'lift_stone' ? STEPS : m.name.startsWith('lift_concrete') ? PIER : `#include <color_fragment>
  float big = oldPatch(vOld), small = oldPatch(vOld * 4.1 + 7.0), dirt = smoothstep(0.10, 0.65, big * 0.6 + small * 0.6), along = vOld.x + vOld.z * 1.13;
  float under = min(min(under1(3.79), under1(8.42)), min(min(under1(13.11), under1(17.71)), min(under1(22.27), under1(26.82))));
  float run = smoothstep(0.52, 0.95, oldRow(along * 13.0) * 0.65 + oldRow(along * 47.0) * 0.35) * (1.0 - smoothstep(0.15, 1.5, under * (0.7 + oldRow(along * 5.0)))) * 0.75;
  diffuseColor.rgb *= (1.0 + 0.10 * big) * mix(vec3(1.0), vec3(0.84, 0.78, 0.70), dirt) * mix(vec3(0.50, 0.47, 0.43), vec3(1.0), smoothstep(0.8, 7.0, vOld.y + 1.2 * big));
  diffuseColor.rgb = mix(diffuseColor.rgb, vec3(0.115, 0.060, 0.030), run * 0.7); // rust and dirt that run down below every ledge`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  roughnessFactor = ${!m.map && /stone|concrete/.test(m.name) ? '1.0; // no picture of its own: with any shine the steps mirrored the sky and were blue' : m.name.startsWith('lift_lace') ? '1.0; // a flat picture must not mirror the sun as one sheet' : 'clamp(roughnessFactor + 0.26 * oldPatch(vOld * 1.6 + 3.0), 0.15, 1.0);'}`);
    };
    m.customProgramCacheKey = () => key() + 'old' + m.name.slice(0, 9); // railings, the pier and the iron each have their own text
    m.needsUpdate = true;
  });
}

export async function addLift(scene, kit) {
  const low = await kit.load('lift/far.glb', { dress: weather }); // dress: before the graphics card gets it. Changed afterwards, everything is prepared a second time in the middle of the walk
  scene.add(low);
  showFar(false); // the city's own far lift, also when it arrives later
  let near = null, floor = null, turn = null, job = 0;
  const light = () => { job++; low.visible = true; if (near) { near.traverse((o) => o.isInstancedMesh && o.dispose()); kit.drop(near); } near = floor = turn = null; };
  return {
    ground: (x, y, top = Infinity) => floor?.(x, y, top) ?? deck(x, y, top), // only our own floors; kit.ground holds every place, ours too, so calling it from here never ends
    walls: WALLS.flatMap(([u0, v0, u1, v1, z0, z1]) => { const [ax, ay] = at(u0, v0), [bx, by] = at(u1, v1); return [{ ax, ay, bx, by, z0, z1 }, { ax: bx, ay: by, bx: ax, by: ay, z0, z1 }]; }),
    posts: [],
    async full() {
      if (near) return;
      const my = ++job;
      let solid, dealt;
      const got = await kit.load('lift/part.glb', { dress: (g) => { solid = kit.floor(g, /^lift_(floor|cheq|stone)/); dealt = deal(g); weather(g); } });
      if (my !== job) return kit.drop(got);
      floor = solid; turn = dealt;
      scene.add((near = got));
      low.visible = false;
    },
    light,
    update: (eye) => turn?.(eye) ?? false,
    dispose() { showFar(true); light(); kit.drop(low); },
  };
}
