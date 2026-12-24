// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/check/near.check.mjs [near.next.js] : near.js without a browser, with the real part trees of both files and plain materials: the wheels stay on the rails in every bend, doors and walls follow, nothing throws
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
const pen = { measureText: (s) => ({ width: s.length * 7 }), getImageData: (x, y, w, h) => ({ data: new Uint8Array(w * h * 4) }), clearRect() {}, fillRect() {}, fillText() {}, beginPath() {}, arc() {}, fill() {} }, page = { addEventListener() {}, createElement: () => ({ getContext: () => pen }) }; // the display in the bus is drawn (sign.js)
THREE.ShaderChunk.lights_fragment_begin += '\n// sunShadow( directionalShadowMap[ 0 ]'; // as the page's own shader has it
const ROOT = new URL('../../../', import.meta.url), read = (p) => readFileSync(new URL(p.replace(/^\//, ''), ROOT));
globalThis.fetch = async (p) => ({ ok: true, json: async () => JSON.parse(read(p)) });
const { addTrams } = await import(process.argv[2] ? `../${process.argv[2]}` : '../near.js');
function tree(path) { // the nodes of a glb, each mesh a point with materials of the right names
  const f = read('parts/' + path), g = JSON.parse(f.subarray(20, 20 + f.readUInt32LE(12))), mats = g.materials.map((m) => Object.assign(new THREE.MeshStandardMaterial({ transparent: m.alphaMode === 'BLEND', map: new THREE.Texture() }), { name: m.name }));
  const used = new Set(g.nodes.map((n) => n.name)), once = (n) => { let k = 0, q = n; while (used.has(q)) q = `${n}_${++k}`; used.add(q); return q; }; // shapes get names as in three's GLTFLoader: near.js looks parts up by name and took one for another (24 December)
  const nodes = g.nodes.map((n) => { const o = n.mesh === undefined ? new THREE.Object3D() : new THREE.Group(); for (const p of g.meshes[n.mesh]?.primitives ?? []) { const q = new THREE.Mesh(new THREE.BufferGeometry(), mats[p.material]); q.name = once(g.meshes[n.mesh].name); o.add(q); } o.name = n.name; Object.assign(o.userData, n.extras); if (n.translation) o.position.fromArray(n.translation); if (n.rotation) o.quaternion.fromArray(n.rotation); return o; });
  g.nodes.forEach((n, i) => n.children?.forEach((c) => nodes[i].add(nodes[c]))); const root = new THREE.Group(); g.scenes[0].nodes.forEach((i) => root.add(nodes[i])); root.userData.all = new Set(); root.traverse((o) => o.isMesh && root.userData.all.add(o)); return root;
}
const FALL = JSON.parse(read('city/data/rua-augusta.json')).slope, slope = (x, y) => ({ z: FALL * (y + 101.4) + .02 * Math.sin(x / 40) }), scene = new THREE.Scene();
globalThis.city = { town: {} }; let clock = 0; performance.now = () => clock;
let asked = 0; const files = {};
const open = (into) => addTrams(into, { toSun: new THREE.Vector3(-.766, .643, .025), ground: (x, y) => (asked++, slope(x, y)), load: async (p, { dress } = {}) => { const r = (files[p] = tree(p)); dress?.(r); return r; } }), up = await open(scene);
// the shader changes must fit three's real shader, on the file's own materials and on every vehicle's copies (a material shared by many parts was changed twice, 23 December)
const compile = (root) => { const seen = new Set(); root.traverse((o) => { for (const m of [o.material].flat()) if (m?.isMeshStandardMaterial && !seen.has(m)) { seen.add(m); const s = { uniforms: {}, vertexShader: THREE.ShaderLib.physical.vertexShader, fragmentShader: THREE.ShaderLib.physical.fragmentShader }; m.onBeforeCompile(s); assert(s.fragmentShader.includes('tramSun('), `${m.name}: no shade`); } }); return seen.size; };
const w = new THREE.Vector3();
for (const [names, joint] of [[['28_west', '28_east', '12', '25'], 0], [['15_west', '15_east'], 24]]) {
  let worst = 0, bend = 0, high = 0;
  for (const line of names) {
    const o = up.trams.find((q) => q.t.line === line), { n } = o, T = o.T();
    for (let s = 15; s < T.length - 15; s += 7) {
      const [x, y] = T.at(s); for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s, v: 1, stands: 0, hold: 0, stop: -1 });
      up.update(new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y), 1e-4); if (!o.car) { await new Promise((r) => setTimeout(r)); up.update(new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y), 1e-4); }
      assert(o.car?.group.visible, `${line} not shown at ${s}`);
      for (const q of o.car.wheels.filter((q) => o.car.levels[0].getObjectById(q.id))) {
        q.getWorldPosition(w); let d = 9, z = slope(w.x, -w.z).z; for (let k = s - 14; k < s + 14; k += .1) { const [a, b] = T.at(k); d = Math.min(d, Math.hypot(a - w.x, b + w.z)); }
        if (d > worst) worst = d; high = Math.max(high, Math.abs(w.y - z - o.kind.wheel));
      }
      if (joint) for (const k of ['front', 'rear']) bend = Math.max(bend, Math.abs(o.car.parts[0][k].rotation.y) * 180 / Math.PI);
    }
  }
  console.log(`${names}: wheels at most ${(worst * 100).toFixed(1)} cm from the middle of the track, ${(high * 100).toFixed(1)} cm off its height, joint ${bend.toFixed(1)} degrees`);
  assert(worst < .06 && high < .05 && bend <= joint);
}
{ // the walls of the long tram: a visitor beside it is held, 2 m away not
  const o = up.trams.find((q) => q.n === '15' && q.car), [p, u] = o.parts[1]; const at = (f, l) => up.solid(p[0] + u[0] * f - u[1] * l, p[1] + u[1] * f + u[0] * l, .3).length;
  assert(up.solid(p[0] + u[0] * 5 - u[1] * .8, p[1] + u[1] * 5 + u[0] * .8, .05).length > 0, 'a point inside counts as free: the squares let you walk into the tram');
  { // the page's own step() of the squares: how near does somebody come who walks straight at its side?
    const src = readFileSync(new URL('app/around.js', ROOT), 'utf8'), from = src.indexOf('  const touching ='), to = src.indexOf('  const open ='); assert(from > 0 && to > from, 'app/around.js has changed');
    const step = new Function('shut', 'under', `${src.slice(from, to)}; return step;`)((x, y) => up.solid(x, y, .05).length > 0, () => ({ z: 0 })), place = (l) => [p[0] + u[0] * 5 - u[1] * l, p[1] + u[1] * 5 + u[0] * l]; let q = [...place(3.2), 0];
    for (let i = 0; i < 200; i++) q = step(q[0], q[1], u[1] * .04, -u[0] * .04, 0, () => false) ?? q; const off = Math.abs((q[1] - p[1]) * u[0] - (q[0] - p[0]) * u[1]); assert(off > 1.4 && off < 2, `in a square somebody stops ${off.toFixed(2)} m from the middle of the tram`); console.log(`in a square somebody stops ${off.toFixed(2)} m from the middle of the tram`);
  }
  assert(at(5, 1.4) > 0 && at(5, 3.5) === 0 && at(5, .8) === 0, `walls: ${at(5, 1.4)} ${at(5, 3.5)}, inside ${at(5, .8)}`);
}
{ // the page swaps a picture: every tram follows, its sign keeps its line. No picture asks for too many heights. The traffic goes on while the page rests and only asks `moving`
  const o = up.trams.find((q) => q.t.line === '28_east'), T = o.T(), [x, y] = T.at(2000), eye = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y); Object.assign(o.t, { s: 2000, v: 0, stands: 1, doors: 1, stop: -1 }); up.update(eye);
  files['vehicles/tram_walk.glb'].traverse((m) => { if (m.isMesh && m.material.map) m.material.map = new THREE.Texture(); });
  let most = 0; for (let i = 0; i < 180; i++) { clock += 100; asked = 0; up.update(eye); most = Math.max(most, asked); }
  o.car.mine.forEach((m, was) => assert(!was.map || m.map.source === was.map.source, `${m.name} keeps the old picture`)); assert.equal(o.car.signs.sign_front.map.offset.y, 1 / 8);
  assert(most < 500, `${most} heights in one picture`);
  const next = {}; for (const { n, t } of up.trams) { const k = t.line, s = (next[k] = (next[k] ?? 0) + 520); Object.assign(t, { s, v: 0, stands: 0, hold: 0, stop: -1 }); } // spread out again
  const went = up.trams.map((q) => q.t.went); for (let i = 0; i < 600; i++) { clock += 100; up.moving; } assert(up.trams.filter((q, i) => q.t.went > went[i] + 50).length > 30, 'the traffic stands while the page rests');
  console.log(`at most ${most} heights in one picture`);
}
if (up.others) for (const line of ['736', '728']) { // buses (near.next.js): axles on their line, both bodies meet at the joint, the front wheels turn into the bend, the sign fits the direction
  const o = up.trams.find((q) => q.t.line === line), T = o.T(), v = new THREE.Vector3(); let worst = 0, high = 0, bend = 0, steer = 0;
  for (let s = 15; s < T.length - 15; s += 7) {
    const [x, y] = T.at(s), eye = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y); for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s, v: 1, stands: 0, hold: 0, stop: -1 });
    up.update(eye); if (!o.car) { await new Promise((r) => setTimeout(r)); up.update(eye); } assert(o.car?.group.visible, `${line} not shown at ${s}`); const seen = o.car.wheels.filter((q) => o.car.levels[0].getObjectById(q.id)); assert(seen.length >= (line === '728' ? 4 : 3), `${seen.length} wheels`);
    for (const f of o.kind.axles) { const group = f < (o.kind.joint ?? -99) ? o.car.parts[0].body2 : o.car.group; v.set(0, 0, -(group === o.car.group ? f : f - o.kind.joint)).applyMatrix4(group.matrixWorld); let d = 9; for (let k = s - 10; k < s + 10; k += .05) { const [a, b] = T.at(k); d = Math.min(d, Math.hypot(a - v.x, b + v.z)); } worst = Math.max(worst, d); high = Math.max(high, Math.abs(v.y - slope(v.x, -v.z).z)); }
    if (o.kind.joint) bend = Math.max(bend, Math.abs(o.car.parts[0].body2.rotation.y) * 57.3); assert.equal(o.car.steer.length % 2, 0); steer = Math.max(steer, ...o.car.steer.map((q) => Math.abs(q.rotation.y) * 57.3));
    assert.equal(o.car.signs.sign_front.map.offset.y * 8, o.kind.row(line, s));
  }
  console.log(`bus ${line}: axles at most ${(worst * 100).toFixed(1)} cm from its line, ${(high * 100).toFixed(1)} cm off the road, joint ${bend.toFixed(0)}, front wheels ${steer.toFixed(0)} degrees`); assert(worst < .12 && high < .1 && bend < 56 && steer > 5 && steer < 41);
}
if (up.others) for (const line of ['736', '728']) { // nobody walks into a standing bus: the page's own step() of the squares, straight at its side, from both sides
  const o = up.trams.find((q) => q.t.line === line), T = o.T(), at = 600, [x, y] = T.at(at), eye = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y); for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s: at, v: 0, stands: 1, hold: 0, stop: -1 }); up.update(eye, 1e-4); await new Promise((r) => setTimeout(r)); up.update(eye, 1e-4);
  const src = readFileSync(new URL('app/around.js', ROOT), 'utf8'), step = new Function('shut', 'under', `${src.slice(src.indexOf('  const touching ='), src.indexOf('  const open ='))}; return step;`)((X, Y) => up.solid(X, Y, .05).length > 0, () => ({ z: 0 })), [p, u] = o.parts[0], got = [];
  for (const e of [1, -1]) { let q = [p[0] - u[1] * 3.2 * e, p[1] + u[0] * 3.2 * e, 0]; for (let i = 0; i < 200; i++) { up.update(eye.set(q[0], slope(...q).z + 1.6, -q[1]), 1e-4); q = step(q[0], q[1], u[1] * .04 * e, -u[0] * .04 * e, 0, () => false) ?? q; } got.push(Math.abs((q[1] - p[1]) * u[0] - (q[0] - p[0]) * u[1])); }
  assert(got.every((g) => g > 1.4 && g < 2), `bus ${line}: somebody stops ${got.map((g) => g.toFixed(2))} m from its middle`); console.log(`bus ${line}: somebody walking at it stops ${got.map((g) => g.toFixed(2)).join(' and ')} m from its middle`);
}
if (up.others) for (const line of ['736', '728', '25']) { // somebody finds themselves inside a standing one: both ways the page walks (step() in app/around.js, place() in city/main.js) let them out, whichever way they go
  const o = up.trams.find((q) => q.t.line === line), T = o.T(), at = 600, [x, y] = T.at(at), eye = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y); for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s: at, v: 0, stands: 1, hold: 0, stop: -1 }); up.update(eye, 1e-4); await new Promise((r) => setTimeout(r)); up.update(eye, 1e-4);
  const src = readFileSync(new URL('app/around.js', ROOT), 'utf8'), step = new Function('shut', 'under', `${src.slice(src.indexOf('  const touching ='), src.indexOf('  const open ='))}; return step;`)((X, Y) => up.solid(X, Y, .05).length > 0, () => ({ z: 0 })), hits = (X, Y) => up.solid(X, Y, .35).length;
  const ways = { squares: (X, Y, dx, dy) => step(X, Y, dx, dy, 0, () => false) ?? [X, Y], streets: (X, Y, dx, dy) => { const now = hits(X, Y); return [[X + dx, Y + dy], [X, Y + dy], [X + dx, Y]].find((q) => hits(...q) <= now) ?? [X, Y]; } }, held = {}; let tries = 0, back1 = 0;
  for (const [name, go] of Object.entries(ways)) { held[name] = 0; for (const [p, u, [back, front, side]] of o.parts) for (const f of [back + .4, 0, front - .4]) for (const l of [-side + .1, 0, side - .1]) for (let a = 0; a < 360; a += 45) { let q = [p[0] + u[0] * f - u[1] * l, p[1] + u[1] * f + u[0] * l]; const c = Math.cos(a / 57.3) * .045, d = Math.sin(a / 57.3) * .045; const see = () => up.update(eye.set(q[0], slope(...q).z + 1.6, -q[1]), 1e-4); see(); let out = 0; for (let i = 0; i < 700 && !out; i++) { q = go(q[0], q[1], c, d); see(); if (!o.out) out = i; } tries++; if (!out) held[name]++; else { for (let i = 0; i < 100; i++) { q = go(q[0], q[1], -c, -d); see(); } if (o.out) back1++; } } }
  console.log(`inside ${line}: ${tries} tries, held: ${JSON.stringify(held)}, walked back in afterwards: ${back1}`); assert(!held.squares && !held.streets && !back1);
}
if (up.others) for (const line of ['736', '728', '25']) { // who drives with the camera behind the car: it reaches a standing vehicle first, and the car must still find walls there (24 December: straight through a bus at 44 km/h)
  const o = up.trams.find((q) => q.t.line === line), at = 600, [x, y] = o.T().at(at), eye = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y), was = globalThis.walk; for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s: at, v: 0, stands: 1, hold: 0, stop: -1 }); up.update(eye, 1e-4); await new Promise((r) => setTimeout(r)); up.update(eye, 1e-4);
  const [p, u, [, front, side]] = o.parts[0], car = [p[0] + u[0] * (front + 1.5), p[1] + u[1] * (front + 1.5)], got = {}; // the car's middle 1.5 m before its nose, the camera in its middle
  for (const inside of [false, true]) { globalThis.walk = { ...was, car: { inside } }; up.update(eye.set(p[0], o.z + 1.9, -p[1]), 1e-4); got[inside] = up.solid(...car, 2).length; }
  globalThis.walk = was; up.update(eye.set(x + 30, o.z + 1.6, -y), 1e-4); assert(!got.false, 'on foot somebody inside is let out'); assert(got.true > 0, `${line}: the car drives through it while the camera is inside`); console.log(`${line}: camera inside, car in front of it: ${got.true} walls`);
}
if (up.others) { // the page's blend over time follows one vehicle: only that one may be marked, a standing one beside it never
  const a = up.trams.find((q) => q.t.line === '25'), [x, y] = a.T().at(900), [e, f] = [new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y), (s, v) => Object.assign(a.t, { s, v, stands: v ? 0 : 9, hold: 0, stop: -1 })];
  const marked = () => up.trams.filter((o) => o.car?.frame.marks.value); f(900, 5); up.update(e); if (!a.car) { await new Promise((r) => setTimeout(r)); up.update(e); }
  assert.equal(marked().length, 0); const m = up.mover; assert(m && marked().length <= 1); if (marked()[0]) assert.equal(marked()[0].car.group.matrixWorld, m); assert.equal(marked()[0], a);
  for (const o of up.trams) o.t.v = 0; f(900, 0); up.update(e); assert(up.trams.filter((o) => o.car?.group.visible).length > 0); assert.equal(marked().length, 0, 'marked after update, while somebody drives'); console.log('one vehicle marked for the blend, none after update');
}
if (up.others) { // the good inside: loaded once, only by a vehicle standing near; only where one can get on (walk.enter), moves into the one somebody rides, door parts onto their leaves; the vehicle before gets its own inside back
  const { KINDS } = await import(new URL('parts/vehicles/near.js', ROOT));
  globalThis.document ??= page; globalThis.walk = { enter: { add() {} } };
  const one = await open(new THREE.Scene()); // a page of its own: the inside is loaded only once
  for (const [line, s] of [['28_east', 900], ['736', 5385]]) { // the real files: who rides sees all of the new inside and nothing of the old one
    const o = one.trams.find((q) => q.t.line === line), k = KINDS[o.n], [x, y] = o.T().at(s), e = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y), go = () => { for (const q of one.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s, v: 0, stands: 5, hold: 0, stop: -1 }); one.update(e); };
    for (let i = 0; i < 3; i++) { go(); await new Promise((r) => setTimeout(r)); } one.ride.get(o); go(); const file = files[Object.keys(files).find((f) => f.includes(`/inside/${o.n === '28' ? 'tram28' : 'bus12'}/`))], shown = new Set(); o.car.group.traverseVisible((q) => shown.add(q)); let n = 0;
    o.car.group.traverse((q) => { if (q.isMesh && file.userData.all.has(q)) { n++; assert(shown.has(q), `${line}: ${q.name} is there but not seen`); } }); assert.equal(n, file.userData.all.size, `${line}: parts of the inside are missing`);
    for (const h of k.hide) { const q = o.car.levels[0].getObjectByName(h); assert(q, `${line}: nothing called ${h}`); assert(!shown.has(q), `${line}: ${h} of the old inside still shows`); } assert(compile(o.car.group) > 9); { const q = [...file.userData.all].find((q) => !q.material.transparent), mark = (s = { uniforms: {}, vertexShader: '', fragmentShader: THREE.ShaderLib.physical.fragmentShader }) => (q.material.onBeforeCompile(s), s.uniforms.tramMarks.value); o.t.v = 5; o.t.stands = 0; assert(one.mover); assert.equal(mark(), 1, `${line}: the inside is not marked as moving, it smears`); one.update(e); assert.equal(mark(), 0); for (const g of file.userData.all) if (g.material.transparent) assert.deepEqual([g.material.blendSrcAlpha, g.material.blendDstAlpha], [g.material.name === 'note' ? THREE.OneFactor : THREE.ZeroFactor, THREE.OneFactor]); } one.ride.leave(); console.log(`${line}: ${n} pieces of the new inside seen, ${k.hide.length} of the old one hidden`);
  }
  one.dispose(); delete globalThis.walk;
  const kind = KINDS[28], leaf = 'door_fr_wide_0', [a, b] = up.trams.filter((o) => o.n === '28'), at = 900, [x, y] = a.T().at(at), e = new THREE.Vector3(x + 3, slope(x, y).z + 1.6, -y); let asked = 0;
  Object.assign(kind, { hide: ['sign_front_0'], inside: async (_, how) => { asked++; const r = new THREE.Group(), door = new THREE.Group(); door.name = leaf; door.position.set(5, 5, 5); for (const [q, n] of [[r, 'in_room'], [door, 'in_leaf']]) { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial()); m.name = n; q.add(m); } r.add(door); how.dress(r); return r; } });
  globalThis.document ??= page; globalThis.walk = { enter: { add() {} } };
  const put = (o, s, stands) => { for (const q of up.trams) if (q !== o) q.t.s = 15; Object.assign(o.t, { s, v: 0, stands, hold: 0, stop: -1 }); const [i, j] = o.T().at(s); up.update(e.set(i + 3, slope(i, j).z + 1.6, -j)); };
  const inside = (o) => { let n = 0; o.car?.levels[0].traverse((q) => { if (/^in_(room|leaf)$/.test(q.name)) n++; }); return n; }, wait = () => new Promise((r) => setTimeout(r));
  put(a, at, 0); await wait(); assert.equal(asked, 0, 'loaded for one that only drives by'); put(a, at, 5); await wait(); put(a, at, 5); assert.equal(asked, 1); assert.equal(inside(a), 2, 'the old inside shows through the open door'); { Object.assign(b.t, { s: at + 12, v: 0, stands: 5, hold: 0, stop: -1 }); Object.assign(a.t, { s: at, v: 0, stands: 5 }); const near = (s) => { const [i, j] = T0.at(s); up.update(e.set(i + 3, slope(i, j).z + 1.6, -j)); }, T0 = a.T(); if (b.t.line === a.t.line) { near(at + 5); near(at + 7); assert.equal(inside(b), 0, 'jumps between two'); near(at + 12); assert.equal(inside(b), 2, 'the one beside the visitor keeps the old inside'); near(at); assert.equal(inside(a), 2); } }
  up.ride.get(a); put(a, at, 5); assert.equal(inside(a), 2); assert.equal(a.car.levels[0].getObjectByName('in_leaf').parent.parent.name, leaf); assert.equal(a.car.levels[0].getObjectByName('sign_front_0')?.visible, false); const first = a.car; up.ride.leave();
  put(b, at, 5); await wait(); put(b, at, 5); up.ride.get(b); put(b, at, 5); assert.equal(inside(b), 2); if (b.car !== first) { let n = 0; first.group.traverse((q) => { if (q.name === 'in_room') n++; }); assert.equal(n, 0); assert.equal(first.levels[0].getObjectByName('sign_front_0').visible, true); } assert.equal(asked, 1); up.ride.leave(); delete kind.inside; delete kind.hide; delete globalThis.walk; console.log('the inside comes once, at a stop, and moves with the rider');
}
for (const f in files) if (!f.includes('/inside/')) assert(compile(files[f]) > 2, f); console.log(compile(scene), 'materials take the shader changes');
up.dispose(); assert.equal(scene.children.filter((o) => o.isGroup).length, 0, 'everything is gone after dispose');
{ // the Mégane: a bus and a tram stop behind it, also when the camera hangs elsewhere; parked beside the lane they pass; the camera behind a driven car does not count
  const go = (line, s, off, inside, eye) => { const o = up.trams.find((q) => q.t.line === line), T = o.T(), at = T.at(s), b = T.at(s + 1), u = [b[0] - at[0], b[1] - at[1]], p = [at[0] - u[1] * off, at[1] + u[0] * off, 0]; for (const q of up.trams) if (q !== o && Math.hypot(...[0, 1].map((k) => q.T().at(q.t.s)[k] - at[k])) < 90) q.t.s = (q.t.s + 200) % (q.T().length - 40); Object.assign(o.t, { s: s - 40, v: 4, stands: 0, hold: 0, stop: -1 });
    globalThis.walk = { car: { inside, car: { p, heading: () => Math.atan2(u[1], u[0]) } } }; const e = T.at(s + eye); for (let i = 0; i < 400; i++) { clock += 50; up.update(new THREE.Vector3(e[0], 1.6, -e[1])); } const d = s - o.t.s - T.size.front; delete globalThis.walk; return d; };
  for (const [line, s] of [['736', 5385], ['28_east', 3600]]) { const mid = go(line, s, 0, true, 60), side = go(line, s, 1.9, false, 60), past = go(line, s, 2.6, false, 60), cam = go(line, s, 6, true, 0); console.log(`${line}: ${(mid - 2.6).toFixed(1)} m behind the Mégane, ${(side - 2.6).toFixed(1)} m when it stands half in the lane; parked 2.6 m off it goes on (${past.toFixed(0)})`); assert(mid > 4 && mid < 11 && side > 4 && side < 11, 'runs into the car'); assert(past < 0 && cam < 0, `waits for nothing: ${past} ${cam}`); }
}
console.log('ok');
