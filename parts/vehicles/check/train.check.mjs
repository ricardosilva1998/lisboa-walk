// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/train.check.mjs : train.js without a browser, with the real part tree of out/train.glb: wheels on the rails, cars keep their distance, doors open to the platform and apart, the right lamps are lit
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
THREE.ShaderChunk.lights_fragment_begin += '\n// sunShadow( directionalShadowMap[ 0 ]'; // as the page's own shader has it
const ROOT = new URL('../../../', import.meta.url), read = (p) => readFileSync(new URL(p.replace(/^\//, ''), ROOT));
globalThis.fetch = async (p) => ({ ok: true, json: async () => JSON.parse(read(p)) });
const near = await import('../near.js'), { addTrain } = await import('../train.js'), { rail } = await import('../rail.js');
const f = read('parts/vehicles/out/train.glb'), size = f.readUInt32LE(12), g = JSON.parse(f.subarray(20, 20 + size));
function tree() {
  const mats = g.materials.map((m) => Object.assign(new THREE.MeshStandardMaterial({ transparent: m.alphaMode === 'BLEND', map: new THREE.Texture() }), { name: m.name }));
  const nodes = g.nodes.map((n) => { const o = new THREE.Group(); for (const p of g.meshes[n.mesh]?.primitives ?? []) o.add(new THREE.Mesh(new THREE.BufferGeometry(), mats[p.material])); o.name = n.name ?? ''; Object.assign(o.userData, n.extras); if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation); return o; });
  g.nodes.forEach((n, i) => n.children?.forEach((c) => nodes[i].add(nodes[c]))); const root = new THREE.Group(); g.scenes[0].nodes.forEach((i) => root.add(nodes[i])); return root;
}
const scene = new THREE.Scene(), over = new THREE.Scene(), kit = { toSun: new THREE.Vector3(-.766, .643, .025), ground: () => null, load: async (p, { dress }) => { const r = tree(); dress(r); return r; } };
const up = await addTrain(scene, kit, near), w = new THREE.Vector3(), a = new THREE.Vector3(), show = (o) => { const e = new THREE.Vector3(...((p) => [p[0], rail(o.q, 0) + 2, -p[1] + 4])(o.q.leg.T.at(o.q.s))); up.update(e, (m) => over.add(m)); return e; };
let off = 0, high = 0, gap = [9, 0], bend = 0; const o = up.trains[0]; show(o); await new Promise((r) => setTimeout(r));
for (const leg of up.plan.legs) for (let s = leg.first; s <= leg.last; s += 9) {
  Object.assign(o, { q: { leg, s, v: 5, doors: 0 } }); up.trains.slice(1).forEach((q) => (q.q = up.plan.legs[leg.way === 'out' ? 1 : 0] === leg ? q.q : { leg: up.plan.legs[1], s: 60, v: 0, doors: 0 })); show(o); assert(o.show, 'not shown');
  o.show.group.updateMatrixWorld(true);
  for (const [i, c] of o.show.cars.entries()) {
    const n = [0, 1].find((k) => c.levels[k].visible);
    if (n !== undefined) for (const q of c.wheels.filter((q) => q.name.endsWith('_' + n))) {
      q.getWorldPosition(w); let d = 9, z = 0; const mid = (leg.way === 'out' ? -1 : 1) * ((w.x - o.cars[0].p[0]) * o.cars[0].u[0] + (-w.z - o.cars[0].p[1]) * o.cars[0].u[1] + 29.4) + s; for (let k = mid - 2; k < mid + 2; k += .04) { const p = leg.T.at(k), m = Math.hypot(p[0] - w.x, p[1] + w.z); if (m < d) { d = m; z = rail({ leg, s: k }, 0); } }
      off = Math.max(off, d); high = Math.max(high, Math.abs(w.y - q.userData.wheel_radius - z));
    }
    for (const [b] of c.bogies) bend = Math.max(bend, Math.abs(b.rotation.y) * 180 / Math.PI);
    if (i) { const l = Math.hypot(...[0, 1].map((k) => o.cars[i].p[k] - o.cars[i - 1].p[k])) - [0, 19.125, 19, 19.125][i]; gap = [Math.min(gap[0], l), Math.max(gap[1], l)]; }
  }
}
console.log(`wheels at most ${(off * 100).toFixed(1)} cm from the middle of the track, ${(high * 100).toFixed(1)} cm off its height; bogies turn ${bend.toFixed(1)} degrees; between cars ${gap.map((v) => v.toFixed(2)).join(' to ')} m`);
assert(off < .06 && high < .03 && bend < 8 && gap[0] > .4 && gap[1] < .65);
// doors: which leaves stand beyond the platform edge, and do the two leaves of a door go apart (mesh positions out of the file)
const bin = f.subarray(20 + size + 8), points = (node) => { const m = new THREE.Matrix4(), out = []; (function walk(n, par) { const q = g.nodes[n], l = new THREE.Matrix4().compose(new THREE.Vector3(...(n === node ? [0, 0, 0] : q.translation ?? [0, 0, 0])), new THREE.Quaternion(...(q.rotation ?? [0, 0, 0, 1])), new THREE.Vector3(1, 1, 1)).premultiply(par); for (const p of g.meshes[q.mesh]?.primitives ?? []) { const A = g.accessors[p.attributes.POSITION], B = g.bufferViews[A.bufferView]; if (A.componentType !== 5126 || B?.extensions) return; for (let i = 0; i < A.count; i++) { const k = (B.byteOffset ?? 0) + (A.byteOffset ?? 0) + i * (B.byteStride ?? 12); out.push(new THREE.Vector3(bin.readFloatLE(k), bin.readFloatLE(k + 4), bin.readFloatLE(k + 8)).applyMatrix4(l)); } } q.children?.forEach((c) => walk(c, l)); })(node, m); return out; };
let leaves = 0;
for (const side of ['right', 'left']) for (const car of [1, 2, 4]) { const [A, B] = ['a', 'b'].map((k) => { const i = g.nodes.findIndex((n) => n.name === `door_${side}_${k}_${car}_0`); return { p: points(i), open: -g.nodes[i].extras.open_metres }; }); if (!A.p.length) continue;
  assert(A.p.every((q) => (side === 'right' ? q.x > 0 : q.x < 0)), `door_${side} of car ${car} stands on the other side`);
  const mid = (P) => P.map((q) => q.z).sort((x, y) => x - y), za = mid(A.p), zb = mid(B.p), first = Math.sign(za[0] - zb[0]); leaves++; assert(first === Math.sign(A.open) && first === -Math.sign(B.open), `the leaves of door_${side} in car ${car} go into each other`); }
console.log(leaves ? `${leaves} pairs of door leaves go apart` : 'door leaves: positions are packed, not tested');
for (const [t, side, name] of [[60, 'north', 'Cais do Sodré'], ...up.plan.legs.flatMap((l, i) => l.calls.map((c) => [240 + (i ? up.plan.legs[0].takes + 90 : 0) + c.from + 10, i ? 'north' : 'south', c.name]))]) {
  o.q = up.plan.at(t); assert.equal(o.q.at, name); assert.equal(o.q.doors, 1); show(o); const [, u] = [0, o.cars[0].u], north = [-u[1], u[0]];
  o.show.cars.forEach((c, i) => { for (const k of ['right', 'left']) for (const d of c.doors[k]) { if (Math.abs(d.position.z) < .4) { assert.equal(d.position.z + 0, 0); continue; } a.set(k === 'right' ? 1 : -1, 0, 0).applyQuaternion(c.levels[0].quaternion); const n = a.x * north[0] - a.z * north[1]; assert(n * (side === 'north' ? 1 : -1) > .9, `${name}: car ${i + 1} opens to the wrong side`); } });
  const [e1, e4] = o.show.ends, west = o.q.leg.way === 'out'; assert((e4.lamp_head.emissiveIntensity > 0) === west && (e1.lamp_head.emissiveIntensity > 0) !== west && (e1.lamp_tail.emissiveIntensity > 0) === west);
}
const [p, u] = [o.cars[1].p, o.cars[1].u], at = (f_, l) => up.solid(p[0] + u[0] * f_ - u[1] * l, p[1] + u[1] * f_ + u[0] * l, .3).length; assert(at(3, 1.7) > 0 && at(3, 3) === 0 && at(3, .5) === 0, `walls ${at(3, 1.7)} ${at(3, 3)} ${at(3, .5)}`);
// sun: the walk's formula must leave the round roof and the bowed nose in the sun, and shade what lies behind the train (near.js sunFor, the same box test)
const src = (await import('node:fs')).readFileSync(new URL('../train.js', import.meta.url), 'utf8'), roof = +src.match(/roof: ([\d.]+)/)[1], nose = +src.match(/: ([\d.]+) - c\.half\]?/)[1], half = 9.625;
const lit = (p, d) => { const q = p.map((v, i) => v + d[i] * .08); if (q[1] > roof) return true; const lo = [-1.52, .5, nose - half], hi = [1.52, 3.75, half], a = [], b = []; for (let i = 0; i < 3; i++) { const e = Math.sign(d[i] || 1) * Math.max(Math.abs(d[i]), 1e-4), u = (lo[i] - q[i]) / e, w = (hi[i] - q[i]) / e; a.push(Math.min(u, w)); b.push(Math.max(u, w)); } return Math.min(...b) < 0 || Math.max(...a) > Math.min(...b); };
assert(lit([1.2, 3.5, 0], [.1, .64, .76]), 'roof shoulder dark'); assert(lit([.8, 2.2, -9.5], [.1, .64, -.76]), 'nose dark'); assert(!lit([0, 1, 11], [.1, .3, -.95]), 'no shade behind the train');
// somebody stands still on the platform of Santos, the page rests and only asks `moving`: every train that comes near must wake it
{ const [sx, sy] = up.plan.legs[0].T.at(up.plan.legs[0].calls.find((c) => c.name === 'Santos').s ?? 900), eye = new THREE.Vector3(sx, -5, -sy + 4); up.tick(0); up.update(eye, (m) => over.add(m)); let came = 0, woke = 0, near_ = false, awake = false;
  for (let t = 0; t < 1500; t += .5) { up.tick(.5); const m = up.moving(() => true), d = Math.min(...up.trains.filter((o) => o.q.v > 0).map((o) => { const p = o.q.leg.T.at(o.q.s); return Math.hypot(p[0] - sx, p[1] - sy); })); if (d < 60) { if (!near_) came++, awake = false; near_ = true; if (m && !awake) woke++, awake = true; } else if (d > 90) near_ = false; }
  console.log(`standing still at Santos for 25 minutes: ${came} trains came, ${woke} woke the page`); assert(came > 3 && woke === came); }
scene.traverse((m) => { if (m.material?.isMeshStandardMaterial) { const s = { uniforms: {}, vertexShader: '', fragmentShader: THREE.ShaderLib.physical.fragmentShader }; m.material.onBeforeCompile(s); assert(s.fragmentShader.includes('tramSun('), m.material.name); } });
up.dispose(); assert.equal(scene.children.length + over.children.length, 0, 'something is left after dispose'); console.log('doors, lamps, walls: ok');
