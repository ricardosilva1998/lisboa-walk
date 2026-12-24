// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Cascais trains in the shared walk: rail.js says where they are, this file shows them (TRAIN.md, "For near.js"). near.js calls it and passes its helpers. Not switched on yet: see NOTES.md, State.
import * as THREE from 'three';
import { LENGTH, place, rail, timetable } from './rail.js';
const FILE = 'vehicles/out/train.glb'; // not named inside load(): publish/build.py would pack it and every visitor fetch it early, while the train is off (TRAIN in near.js). Switched on: into "files" of place.json
const LEVELS = [32, 110, 600], LOAD = 700, RAIL = .2, HALF = 1.55; // metres to the nearest car: near, middle, far shape; the file; rail over the ballast's ground (track.py)
const CARS = [9.625, 29.27, 48.79, 68.435].map((z, i) => ({ d: LENGTH / 2 - z, way: i === 3 ? -1 : 1, half: i % 3 ? 9.5 : 9.625, pivots: i % 3 ? [6.15, -6.15] : i ? [5.775, -6.525] : [6.525, -5.775] })); // d: from the middle of the train towards its nose; pivots likewise from the car. Car 4 is turned round
const KIND = {
  name: 'train', roof: 3.1, bodies: CARS.map((c, i) => [[-1.52, .5, i % 3 ? -c.half : .4 - c.half], [1.52, 3.75, c.half]]), // roof: above it all is in the sun, else the round roof would lie in its own box; .4: the bowed nose likewise
  pane: 'if (h.y < 2.07 || h.y > 2.91 || abs(h.z) > 8.9) return 0.; return .5;', // dark glass
};
const LAMPS = { lamp_head: [[1, .86, .62], 6], lamp_tail: [[1, .02, .012], 1.5], lamp_inside: [[1, .93, .8], .9] };
const PICTURES = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap'];
const heading = (a, b) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]); return [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; }, yaw = (u) => Math.atan2(-u[0], u[1]), turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));

export async function addTrain(scene, kit, { dress, cure, toLine, walls }) {
  const r = await fetch('/parts/vehicles/rail.json'); if (!r.ok) throw new Error(`rail.json: ${r.status}`);
  const plan = timetable(await r.json()), { toSun } = kit, where = new THREE.Box3(new THREE.Vector3().setScalar(9e3), new THREE.Vector3().setScalar(9e3)), beds = plan.legs.map(() => new Map());
  const all = Array.from({ length: Math.round(plan.cycle / plan.apart) }, (_, i) => ({ i, q: plan.at(i * plan.apart), show: null, d: Infinity, cars: [] })), spare = []; let file = null, root = null, clock = 0, eyeWas = null;
  const get = () => { file ??= kit.load(FILE, { dress: (o) => o.traverse((m) => { if (m.isMesh) { m.userData.where = where; cure(m.material); dress(m.material, { value: CARS.map(() => new THREE.Matrix4()) }, toSun, KIND); } }) }).then((o) => (root = o), (e) => { console.error('the train did not load, next try in 15 s', e); setTimeout(() => (file = null), 15000); }); };

  function make() {
    const group = root.clone(), frame = { value: CARS.map(() => new THREE.Matrix4()) }, mine = new Map(), ends = [{}, {}], show = { group, frame, mine, ends, cars: [] }; scene.add(group);
    CARS.forEach((c, i) => {
      const levels = [0, 1, 2].map((n) => { const o = group.getObjectByName(`car${i + 1}_${n}`); if (!o) throw new Error(`train: car ${i + 1} level ${n} is missing`); o.rotation.order = 'YXZ'; o.parent.visible = true; return o; }), wheels = [], bogies = [], doors = { right: [], left: [] };
      levels.forEach((l) => l.traverse((o) => {
        if (/^wheel_/.test(o.name)) wheels.push(o); else if (/^bogie_/.test(o.name)) bogies.push([o, /^bogie_\d1/.test(o.name) ? 0 : 1]);
        const side = o.name.match(/^door_(right|left)_/)?.[1]; if (side && o.userData.open_metres) doors[side].push(o);
        if (!o.isMesh) return;
        o.castShadow = false; o.receiveShadow = true; o.userData.where = where;
        const was = o.material, lamp = LAMPS[was.name], end = i === 3 ? 1 : 0, key = lamp && end ? was.uuid : was;
        if (!mine.has(key)) { const m = was.clone(); m.defines = { ...was.defines }; dress(m, frame, toSun, KIND); if (lamp) { m.emissive.setRGB(...lamp[0]); m.emissiveIntensity = lamp[1]; ends[end][was.name] = m; } mine.set(key, m); m.userData.was = was; }
        o.material = mine.get(key);
      }));
      const dark = new THREE.Mesh(new THREE.PlaneGeometry(4.4, 2 * c.half + 1).rotateX(-Math.PI / 2), under); dark.name = 'train shade'; dark.rotation.order = 'YXZ'; dark.visible = false;
      show.cars.push({ levels, wheels, bogies, doors, dark });
    });
    return show;
  }
  // the dark under a car. The sun stands along the line, so nearly all of the train's shade lies there. shortcut: no shade on the platforms beside it; the sheet of near.js when another time of day comes
  const under = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
    vertexShader: 'varying vec2 k; void main() { k = abs(uv - .5) * 2.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 k; void main() { gl_FragColor = vec4(0., 0., 0., .72 * (1. - smoothstep(.55, 1., k.x)) * (1. - smoothstep(.93, 1., k.y))); }' });

  // height of the rail: the shared line, moved to the ground a place really has under its own tracks there
  function height(q, d) {
    const s = (q.leg.way === 'out' ? q.s - d : q.s + d) / 10, bed = beds[plan.legs.indexOf(q.leg)], i = Math.floor(s); let z = 0, whole = 0;
    for (let j = i - 1; j <= i + 2; j++) {
      let h = bed.get(j);
      if (!h || clock - h.at > 5) { const [x, y] = q.leg.T.at(Math.max(0, j * 10)), own = rail({ leg: q.leg, s: j * 10 }, 0), g = kit.ground(x, y, own + .5); bed.set(j, h = { off: g && Math.abs(g.z + RAIL - own) < .6 ? g.z + RAIL - own : 0, at: clock }); }
      const w = Math.max(0, 2 - Math.abs(s - j)); z += w * h.off; whole += w;
    }
    return rail(q, d) + z / whole;
  }
  function pose(o) {
    const { q, show } = o, way = q.leg.way === 'out' ? -q.s : q.s, leads = q.leg.way === 'out' ? 1 : 0, side = q.leg.way === 'out' && q.s > 100 ? 'right' : 'left'; // the platform is on the south side only for trains to the west, except where they start
    CARS.forEach((c, i) => {
      const car = show.cars[i], [a, b] = c.pivots.map((e) => place(q, c.d + e)), [za, zb] = c.pivots.map((e) => height(q, c.d + e)), u = heading(a, b), e = c.pivots[0], tilt = Math.atan2(za - zb, c.pivots[0] - c.pivots[1]), own = yaw(u), at = o.cars[i];
      at.p = [a[0] - u[0] * e, a[1] - u[1] * e]; at.u = u; at.z = za - e * Math.tan(tilt);
      for (const l of [...car.levels, car.dark]) { l.position.set(at.p[0], at.z, -at.p[1]); l.rotation.set(tilt * c.way, own + (c.way < 0 ? Math.PI : 0), 0); }
      car.dark.position.y -= .1; car.levels[0].updateWorldMatrix(true, false); show.frame.value[i].copy(car.levels[0].matrixWorld).invert();
      if (at.level > 1) return;
      for (const [b_, k] of car.bogies) { const f = c.d + c.pivots[c.way < 0 ? 1 - k : k]; b_.rotation.y = turn(yaw(heading(place(q, f + 1.25), place(q, f - 1.25))) - own); }
      for (const w of car.wheels) w.rotation.x = (-c.way * way / w.userData.wheel_radius) % (2 * Math.PI);
      for (const k of ['right', 'left']) for (const door of car.doors[k]) door.position.z = -(((k === side) === (c.way > 0)) ? q.doors : 0) * door.userData.open_metres;
    });
    show.ends.forEach((m, i) => { if (m.lamp_head) m.lamp_head.emissiveIntensity = i === leads ? LAMPS.lamp_head[1] : 0; if (m.lamp_tail) m.lamp_tail.emissiveIntensity = i === leads ? 0 : LAMPS.lamp_tail[1]; });
  }
  const hide = (o) => { if (!o.show) return; o.show.group.visible = false; for (const c of o.show.cars) c.dark.visible = false; spare.push(o.show); o.show = null; };
  const boxOf = (c, i) => [-CARS[i].half - .4, CARS[i].half + .4, HALF];
  return {
    plan, trains: all, // for tests
    tick: (dt) => { clock += dt; for (const o of all) o.q = plan.at(150 + clock + o.i * plan.apart); }, // the first train leaves 90 s after the walk begins
    solid: (x, y, r) => all.flatMap((o) => (o.show && o.d < 60 ? o.cars.flatMap(({ p, u, z }, i) => { const f = (x - p[0]) * u[0] + (y - p[1]) * u[1], l = (y - p[1]) * u[0] - (x - p[0]) * u[1], box = boxOf(null, i); const inside = f > box[0] && f < box[1] && Math.abs(l) < box[2]; return Math.abs(f) > 12 + r || (inside && r > .1) ? [] : walls(p, u, box, z - 1, z + 4).filter((w) => inside || toLine(x, y, w) <= r); }) : [])),
    // asked in every picture, also while the page rests and does not call update(): from the timetable, or nobody who stands still would see a train come
    moving: (seen) => !!eyeWas && all.some(({ q }) => {
      if (!(q.v > 0 || (q.doors > 0 && q.doors < 1))) return false;
      const at = CARS.map((c) => place(q, c.d)), d = Math.min(...at.map(([x, y]) => Math.hypot(x - eyeWas.x, y + eyeWas.z))); if (d < LOAD) get();
      return !!root && d < LEVELS[2] && at.some(([x, y], i) => seen(x, y, rail(q, CARS[i].d)));
    }),
    get mover() { let best = null; for (const o of all) if (o.show && o.q.v > 0 && o.d < (best?.d ?? 120)) best = o; return best && { d: best.d, frame: best.show.frame, matrix: best.show.cars[1].levels[0].matrixWorld }; },
    update(eye, over) {
      eyeWas = eyeWas ? eyeWas.copy(eye) : eye.clone();
      let near = Infinity;
      for (const o of all) {
        const dist = CARS.map((c) => { const [x, y] = place(o.q, c.d); return Math.max(0, Math.hypot(x - eye.x, y + eye.z, rail(o.q, c.d) + 1.6 - eye.y) - 6); }); o.d = Math.min(...dist);
        if (o.d < LOAD) get();
        if (o.d > LEVELS[2] || !root) { hide(o); continue; }
        o.show ??= spare.pop() ?? make(); const { show } = o; show.group.visible = true;
        CARS.forEach((c, i) => { const l = Math.min(2, dist[i] < LEVELS[0] ? 0 : dist[i] < LEVELS[1] ? 1 : 2); o.cars[i] ??= {}; o.cars[i].level = l; show.cars[i].levels.forEach((m, n) => (m.visible = n === l)); const { dark } = show.cars[i]; over(dark); dark.visible = dist[i] < 150; });
        pose(o);
        for (const m of show.mine.values()) for (const k of PICTURES) if (m.userData.was[k] && m.userData.was[k].source !== m[k]?.source) m[k] = m.userData.was[k]; // the page swaps the file's pictures for sharper or smaller ones
        if (o.d < near) { near = o.d; const c = o.cars[dist.indexOf(o.d)]; where.setFromCenterAndSize(new THREE.Vector3(c.p[0], c.z + 2, -c.p[1]), new THREE.Vector3(12, 4, 12)); }
      }
    },
    dispose() { all.forEach(hide); for (const s of spare) { s.group.removeFromParent(); for (const m of s.mine.values()) m.dispose(); for (const c of s.cars) { c.dark.removeFromParent(); c.dark.geometry.dispose(); } } under.dispose(); },
  };
}
