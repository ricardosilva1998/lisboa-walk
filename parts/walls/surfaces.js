// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lays the walls of formulas.js on finished models, by material name (places.js), with rain, soot and damp foot of wear.js on top. No picture, no new triangle, one more draw per row of places.js:
//   import { clothe } from '../walls/surfaces.js';   kit.load('lavra/things.glb', { join: true, dress: (g) => clothe(g, 'lavra') })
import * as THREE from 'three';
import { wearModel } from './wear.js';
import { part } from './riverside.js';
import { HELP, WALLS, TILES } from './formulas.js';
import { LOOKS, PLACES } from './places.js';
const off = new URLSearchParams(globalThis.location?.search).has('cleanwalls'), f = v => Number(v).toFixed(4), vec = (a, n) => `vec${n}(${Array.from({ length: n }, (_, i) => f(a[i] ?? 0)).join(', ')})`, colour = (h, usual) => vec(new THREE.Color('#' + (h ?? usual)).toArray(), 3);

// wallAt: metres along the wall, above its foot, below its top edge. Counted here and not in the shader: 6 km from the middle of the map its numbers are too coarse
function measure(meshes, { foot = 0, edges, round, sunk = 0, top }) {
  const box = new THREE.Box3(), all = meshes.map(o => { o.updateWorldMatrix(true, false); const { position: P } = o.geometry.attributes, at = new Float64Array(3 * P.count), v = new THREE.Vector3(); for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); at[3 * i] = v.x; at[3 * i + 1] = v.y; at[3 * i + 2] = v.z; box.expandByPoint(v); } return at; });
  const mid = box.getCenter(new THREE.Vector3()).round(), ends = new Map(), key = (x, z) => Math.round((x - mid.x) * 20) * 1e6 + Math.round((z - mid.z) * 20), [g0, gx, gy] = [foot].flat().concat(0, 0), low = typeof foot === 'function' ? foot : (x, y) => g0 + gx * x + gy * y;
  if (edges) for (const at of all) for (let i = 0; i < at.length; i += 3) { const k = key(at[i], at[i + 2]), e = ends.get(k), y = at[i + 1]; if (!e) ends.set(k, [y, y]); else if (y < e[0]) e[0] = y; else if (y > e[1]) e[1] = y; }
  meshes.forEach((o, m) => { const at = all[m], I = o.geometry.index.array, out = new Float32Array(at.length), best = new Float64Array(at.length / 3);
    for (let i = 0; i < I.length; i += 3) { const a = 3 * I[i], b = 3 * I[i + 1], c = 3 * I[i + 2], ux = at[b] - at[a], uy = at[b + 1] - at[a + 1], uz = at[b + 2] - at[a + 2], wx = at[c] - at[a], wy = at[c + 1] - at[a + 1], wz = at[c + 2] - at[a + 2], X = uy * wz - uz * wy, Z = ux * wy - uy * wx, flat = Math.hypot(X, Z), size = Math.hypot(flat, uz * wx - ux * wz); if (flat < 1e-9) continue;
      const nx = Math.round(X / flat * 200) / 200, nz = Math.round(Z / flat * 200) / 200; for (let j = i; j < i + 3; j++) { const v = I[j]; if (size <= best[v]) continue; best[v] = size; const x = at[3 * v], z = at[3 * v + 2]; out[3 * v] = round ? Math.atan2(z + round[1], x - round[0]) * round[2] : (z - mid.z) * nx - (x - mid.x) * nz; } }      // shortcut: a corner shared by two walls goes with the larger triangle, and a round wall has its seam in the west; split corners when a model needs it
    for (let i = 0; i < at.length; i += 3) { const x = at[i], y = at[i + 1], z = at[i + 2], e = edges && ends.get(key(x, z)); out[i + 1] = y - (e ? e[0] : low(x, -z)) - sunk; out[i + 2] = e ? e[1] - y : top ? top - y : 99; }
    o.geometry.setAttribute('wallAt', new THREE.BufferAttribute(out, 3)); });
}

function lay(m, L, level) {
  const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m), tile = typeof L.as === 'number', name = tile ? 't' + L.as : 's' + L.as[0].toUpperCase() + L.as.slice(1);
  const text = /* glsl */`{ vec3 face = inverseTransformDirection(normalize(vNormal), viewMatrix); vec2 p = vec2(vWall.x, ${level ? 'vWall.y' : 'vWear.y'}), w = fwidth(p); float e = .6 * max(w.x, w.y) + 1e-5, up = vWall.y, down = max(0., vWall.z); vec3 own = diffuseColor.rgb, c = ${L.colour ? colour(L.colour) : 'diffuseColor.rgb'};
    if (abs(face.y) < .6) { ${tile ? `c = mix(c, ${name}(${colour(L.colour, 'ffffff')}, ${colour(L.ink, '000000')}, p, e), step(up, ${f(L.to ?? 999)}));${L.to ? ` c = mix(c, ${colour(L.ink)}, step(${f(L.to - .07)}, up) * step(up, ${f(L.to)}));` : ''}` : `c = ${name}(c, p, up, down, e, ${vec(L.o ?? [], 4)}, ${colour(L.A, 'ffffff')}, ${colour(L.B, '000000')});`}
      ${L.runs ? `c = sRuns(c, p, up, down, e, ${vec(L.runs, 4)}, texture2D(wearUnder, vWearAt).r);` : ''} } diffuseColor.rgb = c${L.times ? ' * own' : ''}; }\n`;
  m.customProgramCacheKey = () => key() + 'wall' + text; m.needsUpdate = true;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); m.addEventListener('dispose', () => s.uniforms.wearUnder.value.dispose()); const put = (which, a, b) => { if (!s[which].includes(a)) throw new Error('parts/walls/surfaces.js: the shader has changed, not found: ' + a); s[which] = s[which].replace(a, b); };
    put('vertexShader', '#include <common>', '#include <common>\nattribute vec3 wallAt; varying vec3 vWall;'); put('vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\n vWall = wallAt;');
    if (L.times) put('fragmentShader', '#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectSpecular *= .4 * luminance(vColor.rgb);');      // a room with painted light: glaze mirrors the walls across (.4 of the light there), not the open sky
    put('fragmentShader', '#include <dithering_pars_fragment>', `#include <dithering_pars_fragment>\nvarying vec3 vWall; vec4 pic(vec2 p) { return texture2D(wearPic, p); }\n${HELP}${tile ? TILES : WALLS}`); put('fragmentShader', '#include <alphamap_fragment>', text + '#include <alphamap_fragment>'); };
}

// place: a name of PLACES, or rows written like them
export function clothe(root, place) {
  const rows = typeof place === 'string' ? PLACES[place] : place; if (!rows) throw new Error(`parts/walls/places.js knows no "${place}"`); if (off) return root;
  root.updateMatrixWorld(true); const how = new Map(), looks = [];
  for (const { of, look, much = 1, kind = 'plaster', foot, box, tone, mine, calm, ...more } of rows) {
    const L = look && LOOKS[look]; if (look && !L) throw new Error(`parts/walls/places.js knows no look "${look}"`); let meshes = [];
    root.traverse(o => { if (o.isMesh && !o.isInstancedMesh && !how.has(o) && (typeof of === 'string' ? o.material.name === of : of.test(o.material.name))) meshes.push(o); });
    const { round } = more, inside = c => !box || c.x > box[0] && c.x < box[1] && -c.z > box[2] && -c.z < box[3] && c.y > (box[4] ?? -1e4) && c.y < (box[5] ?? 1e4);
    if (box || tone || round) meshes = meshes.map(o => { const { index, attributes: { color } } = o.geometry, was = index.clone(); let i = -3; return part(o, c => { i += 3; return inside(c) && (!round || Math.abs(Math.hypot(c.x - round[0], -c.z - round[1]) - round[2]) < 5) && (!tone || !!color && tone.some(t => t.every((v, j) => Math.abs(color.getComponent(was.getX(i), j) - v) < .02))); }); }).filter(Boolean);
    if (!meshes.length) continue; const own = new Map(); let ground = foot ?? 0;
    for (const o of meshes) { if (L?.colour && !mine && own.size && !own.has(o.material)) own.set(o.material, [...own.values()][0]); if (!own.has(o.material)) { const m = mine ? o.material : o.material.clone(); if (L?.colour) m.map = m.normalMap = null; if (L?.rough) { m.roughness = L.rough; m.roughnessMap = null; } own.set(o.material, m); } o.material = own.get(o.material); }
    if (L) measure(meshes, { foot, ...more }); const slope = more.edges || typeof foot === 'function'; if (slope) { ground = 1e9; for (const o of meshes) { const { index: I, attributes: { position: P } } = o.geometry, v = new THREE.Vector3(); for (const i of I.array) ground = Math.min(ground, v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld).y); } }      // shortcut: wear.js knows one height of the ground; the foot that follows a slope is in `runs`
    for (const o of meshes) how.set(o, calm ? { much, kind, ground, calm } : { much, kind, ground }); if (L) looks.push([[...new Set(own.values())], L, !slope && !Array.isArray(foot)]);
  }
  wearModel(root, o => how.get(o)); for (const [ms, L, level] of looks) for (const m of ms) if (m.userData.wearMuch) lay(m, L, level);
  return root;
}

// for joined() of parts/restauradores/near.js, which melts materials without a picture into one and would lose these walls: joined(g, apart)
export const apart = o => o.material.userData.wearMuch ? o.material.uuid : '';
