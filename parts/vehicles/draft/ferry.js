// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The two orange ferries to Cacilhas in the shared walk: sail.js says where they are, this file shows them (FERRY.md). near.js calls it and passes its helpers, like train.js. Walking on board comes later: the whole boat is solid
import * as THREE from 'three';
import { sway, timetable } from './sail.js';
const LEVELS = [45, 160, 3000], LOAD = 700; // metres: near, middle, far shape; the file. Once loaded a boat stays in sight all the way over the river
const BOX = [-15, 14.6, 3.75]; // the hull as a wall: back, front, half width
const KIND = {
  name: 'ferry', roof: 9, // boxes in the boat's own frame (node trim_<level>): the house gets narrower towards the bow, one big box threw shade on its own sunny walls (reviewer: 22 to 31 % of them, now 0 to 3)
  bodies: [[3.38, 1.05, 4.68, -2, 11.2], [3.38, 1.05, 2.76, 11.2, 13.2], [3.05, 1.05, 3.72, -6, -2], [2.5, 1.05, 3.72, -9.7, -6], [2.1, 3.85, 5.9, -8.7, -5.3]].map(([x, y, Y, z, Z]) => [[-x, y, z], [x, Y, Z]]),
  pane: 'if (h.y > 1.75 && h.y < 2.55 || h.y > 3.7 && h.y < 4.5) return .45; return 0.;', // the two rows of windows
};
const LAMPS = { lamp_starboard: 2, lamp_port: 2, lamp_mast: 2, lamp_inside: .8 };
const PICTURES = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap'];

export async function addFerry(scene, kit, { dress, cure, toLine, walls }) {
  const plan = timetable(), { toSun } = kit, where = new THREE.Box3(new THREE.Vector3().setScalar(9e3), new THREE.Vector3().setScalar(9e3));
  const boats = Array.from({ length: plan.boats }, (_, i) => ({ i, q: plan.at(i * plan.apart), show: null, d: Infinity })); let file = null, root = null, clock = 0, eyeWas = null;
  const get = () => { file ??= kit.load('vehicles/out/ferry.glb', { dress: (o) => o.traverse((m) => { if (m.isMesh) { m.userData.where = where; cure(m.material); dress(m.material, { value: KIND.bodies.map(() => new THREE.Matrix4()) }, toSun, KIND); } }) }).then((o) => (root = o), (e) => { console.error('the ferry did not load, next try in 15 s', e); setTimeout(() => (file = null), 15000); }); };

  function make() {
    const group = root.clone(), frame = { value: KIND.bodies.map(() => new THREE.Matrix4()) }, mine = new Map(), show = { group, frame, mine, gates: [], radars: [] };
    show.levels = [0, 1, 2].map((i) => { const o = group.getObjectByName(`ferry_LOD${i}`); if (!o) throw new Error(`ferry: level ${i} is missing`); return o; });
    group.rotation.order = 'YXZ'; scene.add(group);
    group.traverse((o) => {
      if (/^door_right_front/.test(o.name)) show.gates.push([o, Math.sign(o.userData.open_degrees) * 82 * Math.PI / 180]); // only this gate meets the opening of the pontoon, and hangs 5 to 10 cm over its flat deck at 82 degrees, so that it never dips into it when the boat sways
      if (/^radar_/.test(o.name)) show.radars.push(o);
      if (!o.isMesh) return;
      o.castShadow = false; o.receiveShadow = true; o.userData.where = where;
      const was = o.material;
      if (!mine.has(was)) { const m = was.clone(); m.defines = { ...was.defines }; dress(m, frame, toSun, KIND); if (LAMPS[m.name]) m.emissiveIntensity = LAMPS[m.name]; mine.set(was, m); }
      o.material = mine.get(was);
    });
    return show;
  }
  function pose(o) {
    const { q, show } = o, w = sway(clock, o.i, q.v), { group } = show;
    group.position.set(q.x, w.z, -q.y); group.rotation.set(w.pitch, Math.atan2(-q.u[0], q.u[1]), w.roll); group.updateMatrixWorld(true); show.frame.value.forEach((m) => m.copy(show.levels[0].children[0].matrixWorld).invert());
    for (const [gate, open] of show.gates) gate.rotation.z = open * q.doors;
    for (const r of show.radars) r.rotation.y = -clock * 2.5;
  }
  return {
    plan, boats, // for tests, and for the river: boats[i].q holds place, course and speed
    tick(dt) { clock += dt; for (const o of boats) o.q = plan.at(clock + o.i * plan.apart); }, // the walk begins with one boat at our dock
    solid: (x, y, r) => boats.flatMap(({ q }) => { const p = [q.x, q.y], f = (x - q.x) * q.u[0] + (y - q.y) * q.u[1], l = (y - q.y) * q.u[0] - (x - q.x) * q.u[1]; const inside = f > BOX[0] && f < BOX[1] && Math.abs(l) < BOX[2]; return Math.abs(f) > 20 + r || Math.abs(l) > 8 + r || (inside && r > .1) ? [] : walls(p, q.u, BOX, -11, -4).filter((w) => inside || toLine(x, y, w) <= r); }),
    // asked in every picture, also while the page rests: a boat at the dock rocks, so it wakes the page only for somebody near it
    moving: (seen) => !!eyeWas && boats.some(({ q }) => { const d = Math.hypot(q.x - eyeWas.x, q.y + eyeWas.z); if (d < LOAD) get(); return !!root && d < (q.v > 0 ? 900 : 90) && seen(q.x, q.y, -8); }),
    get mover() { let best = null; for (const o of boats) if (o.show?.group.visible && o.q.v > 0 && o.d < (best?.d ?? 200)) best = o; return best && { d: best.d, frame: best.show.frame, matrix: best.show.group.matrixWorld }; },
    update(eye) {
      eyeWas = eyeWas ? eyeWas.copy(eye) : eye.clone(); let near = Infinity;
      for (const o of boats) {
        const { q } = o; o.d = Math.max(0, Math.hypot(q.x - eye.x, q.y + eye.z, eye.y + 8) - 8); if (o.d < LOAD) get();
        if (!root) continue;
        o.show ??= make(); const { show } = o; show.group.visible = o.d < LEVELS[2]; if (!show.group.visible) continue;
        const level = LEVELS.findIndex((m) => o.d < m); show.levels.forEach((l, i) => (l.visible = i === level)); pose(o);
        for (const [was, m] of show.mine) for (const k of PICTURES) if (was[k] && was[k].source !== m[k]?.source) m[k] = was[k]; // the page swaps the file's pictures for sharper or smaller ones
        if (o.d < near) { near = o.d; where.setFromCenterAndSize(new THREE.Vector3(q.x, -7, -q.y), new THREE.Vector3(12, 6, 12)); }
      }
    },
    dispose() { for (const { show } of boats) if (show) { show.group.removeFromParent(); for (const m of show.mine.values()) m.dispose(); } },
  };
}
