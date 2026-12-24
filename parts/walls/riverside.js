// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Belém river front (order parts/belem_river/ORDERS.md): naval halls as pale rough concrete with cast joints and rain runs, white paint of river station and tower slightly worn. For the `dress` of near.glb:
//   kit.load('belem_river/near.glb', { join: false, dress: g => { belemWalls(g); return lay(g, …); } })
import * as THREE from 'three';
import { wearModel } from './wear.js';
const HALLS = [-5908, -5764, 242, 370], GROUND = -6.65, MEAN = [.629, .606, .566];      // x and z of the page, metres; pavement; mean colour of the concrete picture, linear

// The triangles of mesh o for which take(centre, normal) is true become a mesh of their own, so that they can have another material. No new triangles
export function part(o, take) {
  const { attributes: A, index } = o.geometry, p = [0, 1, 2].map(() => new THREE.Vector3()), n = new THREE.Vector3(), c = new THREE.Vector3(), mine = [], rest = []; o.updateWorldMatrix(true, false);
  for (let i = 0; i < index.count; i += 3) { const t = [0, 1, 2].map(k => index.getX(i + k)); t.forEach((v, k) => p[k].fromBufferAttribute(A.position, v).applyMatrix4(o.matrixWorld)); n.subVectors(p[1], p[0]).cross(c.subVectors(p[2], p[0])).normalize(); c.copy(p[0]).add(p[1]).add(p[2]).divideScalar(3); (take(c, n) ? mine : rest).push(...t); }
  if (!mine.length) return null; const at = new Map(), idx = mine.map(v => at.get(v) ?? (at.set(v, at.size), at.size - 1)), g = new THREE.BufferGeometry();
  for (const [k, a] of Object.entries(A)) { const b = new THREE.BufferAttribute(new a.array.constructor(at.size * a.itemSize), a.itemSize, a.normalized); for (const [from, to] of at) for (let j = 0; j < a.itemSize; j++) b.setComponent(to, j, a.getComponent(from, j)); g.setAttribute(k, b); }
  g.setIndex(idx); o.geometry.setIndex(rest); const m = new THREE.Mesh(g, o.material); m.name = o.name; m.castShadow = o.castShadow; m.receiveShadow = o.receiveShadow; m.layers.mask = o.layers.mask; m.position.copy(o.position); m.quaternion.copy(o.quaternion); m.scale.copy(o.scale); o.parent.add(m); return m;
}

function joints(m) {      // a joint every 3 m and one 2.6 m up, each cast field its own tone, faint marks of the boards
  if (!m.userData.wearMuch) return; const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m); m.customProgramCacheKey = () => key() + 'cast'; m.needsUpdate = true;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); const a = '#include <metalnessmap_fragment>'; if (!s.fragmentShader.includes(a)) throw new Error('parts/walls/riverside.js: the shader has changed'); s.fragmentShader = s.fragmentShader.replace(a, /* glsl */`{ vec3 f = inverseTransformDirection(normalize(vNormal), viewMatrix); if (abs(f.y) < .5) {
    vec2 q = vec2(abs(f.x) > abs(f.z) ? vWear.z : vWear.x, vWear.y - (${GROUND.toFixed(2)})) / vec2(3., 2.6), w = fwidth(q) + 1e-5, d = abs(fract(q + .5) - .5), line = smoothstep(vec2(.004, .005) + w, vec2(0.), d) * min(vec2(1.), vec2(.004, .005) / w); vec2 id = floor(q); float tone = fract(sin(dot(id, vec2(12.99, 78.23))) * 43758.5), y = q.y * 13., board = fract(sin(floor(y) * 41.3 + id.x * 7.) * 951.7) - .5;
    diffuseColor.rgb *= (.95 + .10 * tone) * (1. + .05 * board * (1. - smoothstep(.2, .6, fwidth(y)))) * (1. - .45 * max(line.x, line.y)); } }\n` + a); };
}

export function belemWalls(root) {
  const all = []; root.traverse(o => { if (o.isMesh && !o.isInstancedMesh) all.push(o); }); const of = name => all.filter(o => o.material.name === 'belemr_' + name);
  const [x0, x1, z0, z1] = HALLS, halls = of('concrete').map(o => part(o, (c, n) => c.x > x0 && c.x < x1 && c.z > z0 && c.z < z1 && (Math.abs(n.y) < .5 && c.y > GROUND - .3 || c.y > GROUND + 1.5))).filter(Boolean), pale = new Map();
  for (const m of halls) { if (!pale.has(m.material)) { const c = m.material.clone(); c.name = 'belemr_halls'; c.map = null; c.color.multiply(new THREE.Color(...MEAN)); pale.set(m.material, c); } m.material = pale.get(m.material); }      // the concrete picture is made for the ground: on a wall its clouds are metres wide
  const group = new Set(halls), white = new Set(of('white_wall'));
  wearModel(root, o => group.has(o) ? { much: 1, kind: 'plaster', ground: GROUND } : white.has(o) ? { much: .5, kind: 'plaster', ground: GROUND } : null);
  new Set(halls.map(m => m.material)).forEach(joints);
  return { halls, white: [...white] };
}
