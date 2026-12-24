// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Padrão dos Descobrimentos with its square as a place of the walk (form: parts/sky/NOTES.md). Light version: far.js; the real thing: part.glb (stone, metal, paving) and figures.glb (the 33 figures).
// walk.json (walk.py) holds the heights, steps, walls and the places of lamps, bollards and chains.
import * as THREE from 'three';
import { addFarPadrao, PADRAO } from './far.js';

const CENTRE = [-6172.5, -340.5], TURN = (-4.2 * Math.PI) / 180, C = Math.cos(TURN), S = Math.sin(TURN);
const within = (line, x, y) => line.reduce((odd, [ax, ay], i) => { const [bx, by] = line[(i + 1) % line.length]; return ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax ? !odd : odd; }, false);

// highest floor of the place at x, y that is not above top
export function floorOf(walk) {
  const { x0, y0, step, nx, ny, cm } = walk.grid, first = walk.steps[0][0], landing = walk.steps[9][1];
  function level(x, y) {
    const a = Math.min(Math.max((x - x0) / step, 0), nx - 1.001), b = Math.min(Math.max((y - y0) / step, 0), ny - 1.001), i = a | 0, j = b | 0, s = a - i, t = b - j, k = j * nx + i, p = cm[k], q = cm[k + 1], r = cm[k + nx], w = cm[k + nx + 1];
    return { z: ((p * (1 - s) + q * s) * (1 - t) + (r * (1 - s) + w * s) * t) / 100, sx: ((q - p) * (1 - t) + (w - r) * t) / 100 / step, sy: ((r - p) * (1 - s) + (w - q) * s) / 100 / step };
  }
  function ground(x, y, top = Infinity) {
    if (!within(PADRAO.outline, x, y) || within(walk.hole, x, y)) return null;
    const dx = x - CENTRE[0], dy = y - CENTRE[1], u = dx * C + dy * S, v = -dx * S + dy * C;
    let z = null;
    if (Math.abs(u) < walk.half && v > 8.2 && v < first) z = walk.steps.reduce((h, [edge, tread]) => (v <= edge ? Math.max(h, tread) : h), -99); // stairs up to the door
    else if (v > 7 && v < 17.8 && Math.abs(u) < 8.42 && (v > 13.3 || Math.abs(u) > 5.9)) z = walk.terrace;
    if (z !== null && z <= top) return { z, sx: 0, sy: 0, kind: 'steps' };
    const g = level(x, y);
    return g.z <= top ? { ...g, kind: u < -35.6 || (u > 39.8 && v < 9) ? 'asphalt' : 'calcada' } : null;
  }
  return ground;
}

export async function addPadrao(scene, kit) {
  const [walk, far] = await Promise.all([fetch(new URL('walk.json', import.meta.url)).then((r) => { if (!r.ok) throw new Error(`padrao walk.json: ${r.status}`); return r.json(); }), addFarPadrao(scene, { defines: kit.defines })]);
  const ground = floorOf(walk);
  let near = null, loading = null, wanted = false, gone = false;

  // one object of the file, many places
  function spread(group) {
    group.updateMatrixWorld(true);
    const m = new THREE.Matrix4(), axis = new THREE.Vector3(0, 1, 0), q = new THREE.Quaternion();
    for (const [name, places] of Object.entries(walk.copies)) {
      const found = [];
      group.traverse((o) => { if (o.isMesh && [o.name, o.parent?.name].some((n) => n?.startsWith(`padrao_${name}_`))) found.push(o); });
      for (const o of found) {
        const many = new THREE.InstancedMesh(o.geometry, o.material, places.length);
        places.forEach(([x, y, z, turn, long = 1], i) => many.setMatrixAt(i, m.compose(new THREE.Vector3(x, z, -y), q.setFromAxisAngle(axis, turn), new THREE.Vector3(name === 'chain' ? long : 1, 1, 1))));
        many.name = o.name; many.castShadow = many.receiveShadow = true; many.computeBoundingSphere();
        o.removeFromParent(); group.add(many);
      }
    }
    return group;
  }
  async function full() {
    wanted = true;
    loading ??= Promise.all(['padrao/part.glb', 'padrao/figures.glb'].map((f) => kit.load(f).then((g) => g.scene ?? g))).then((parts) => {
      const group = new THREE.Group(); group.name = 'padrao near'; parts.forEach((p) => group.add(p)); spread(parts[0]);
      group.traverse((o) => { if (o.isMesh) { o.receiveShadow = true; o.castShadow = !/floor/.test(o.name + o.parent?.name); } }); // both files: stone and figures
      let stone; parts[0].traverse((o) => { if (o.material?.name === 'padrao_rough') stone = o.material; });
      if (stone) parts[1].traverse((o) => { if (o.isMesh) o.material = stone; }); // the figures are of the same stone: its pictures go to the graphics card once
      if (gone) return kit.drop?.(group);
      near = group; scene.add(near); near.visible = wanted; far.visible = !wanted;
    }).catch((e) => { loading = null; throw e; }); // a failed download may be tried again
    await loading;
    if (near && wanted) { near.visible = true; far.visible = false; }
  }
  function light() { wanted = false; far.visible = true; if (near) { kit.drop ? kit.drop(near) : near.removeFromParent(); near = null; loading = null; } }
  function dispose() { gone = true; light(); far.removeFromParent(); far.geometry.dispose(); far.material.forEach((m) => { m.map?.dispose(); m.dispose(); }); }
  return { ground, walls: walk.walls, posts: walk.posts, full, light, dispose };
}
