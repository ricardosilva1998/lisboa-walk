// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Mosteiro dos Jerónimos as a place of the walk (form: parts/sky/NOTES.md, "How a new place plugs in"): church, long wing, forecourt with road and lawns.
// far.glb + floor.glb always; church.glb + wing.glb as the real thing; portal.glb: south portal within NEAR metres of it (fetched from LOAD on), west portal with the lobby's vault within 40 m of the gate.
// Only church.glb and floor.glb hold pictures; wing and portal hold shapes and borrow the church's materials by name.
// walls.json: walls, posts and the portals' steps, written by ground.py (dry.py --ground).
import * as THREE from 'three';
const FLOOR = /jeronimos_(paving|asphalt|grass|kerb)$/, PORTAL = [-6016, 79], GATE = [-6053, 93], NEAR = 40, LOAD = 105, FINE = [90, 42];
const inside = (x, y, q) => { let k = false; for (let i = 0, j = q.length - 1; i < q.length; j = i++) if (q[i][1] > y !== q[j][1] > y && x < ((q[j][0] - q[i][0]) * (y - q[i][1])) / (q[j][1] - q[i][1]) + q[i][0]) k = !k; return k; };
export async function addJeronimos(scene, kit) {
  const [low, floor, { walls, posts, steps }] = await Promise.all([kit.load('jeronimos/far.glb'), kit.load('jeronimos/floor.glb'), fetch(new URL('walls.json', import.meta.url)).then((r) => { if (!r.ok) throw new Error(`jeronimos/walls.json ${r.status}`); return r.json(); })]);
  scene.add(low, floor);
  const flat = kit.floor(floor, FLOOR);
  let fine = [], real = null, carved = null, looks = {}, plain = [], wanted = false, close = false, loading = null, carving = null;
  const meshes = (g, f) => g.traverse((o) => { if (o.isMesh) f(o); });
  const lend = (g) => { meshes(g, (o) => { const m = looks[o.material.name]; if (!m) throw new Error(`jeronimos: no material ${o.material.name} in church.glb`); if (m !== o.material) { o.material.dispose(); o.material = m; } }); return g; };
  // The wing's 22 bays, 22 buttresses and 4 turrets share their shapes: one instanced mesh per shape instead of a draw call for each copy. Mirrored copies stay single: an instance cannot turn its faces round.
  // East and west half apart, so that the half behind you is not drawn; leaves and beads of a half only within FINE metres of it, the second number while the south portal is drawn.
  const xs = (list) => list.map((o) => o.matrixWorld.elements[12]), group = (g) => {
    const same = new Map(); g.updateMatrixWorld(true); meshes(g, (o) => { if (o.matrixWorld.determinant() < 0) return; const k = `${o.geometry.uuid}${o.material.uuid}${o.matrixWorld.elements[12] < -6156}`; if (!same.has(k)) same.set(k, []); same.get(k).push(o); });
    for (const list of same.values()) {
      if (list.length < 2) continue;
      const o = list[0], many = new THREE.InstancedMesh(o.geometry, o.material, list.length); many.name = o.name; many.castShadow = o.castShadow; many.receiveShadow = o.receiveShadow;
      list.forEach((q, i) => { many.setMatrixAt(i, q.matrixWorld); q.removeFromParent(); }); many.computeBoundingSphere(); g.add(many);
      if (/_carving/.test(o.name) && !/things/.test(o.name)) fine.push([many, Math.min(...xs(list)), Math.max(...xs(list))]);
    }
    return g;
  };
  let gate = false;
  const show = () => { if (carved) meshes(carved, (o) => { o.visible = /lobby/.test(o.name) || /lobby/.test(o.parent.name) ? gate : close; }); for (const o of plain) o.visible = !(carved && close); };
  const light = () => {
    wanted = close = false; low.visible = true;
    if (real) for (const g of real) kit.drop(g);
    if (carved) kit.drop(carved);
    real = carved = null; plain = []; fine = []; looks = {};
  };
  return {
    ground(x, y, top = Infinity) {
      let best = flat(x, y, top);
      for (const [q, z] of steps) if (z <= top && z > (best?.z ?? -Infinity) && inside(x, y, q)) best = { z, sx: 0, sy: 0, kind: 'steps' };
      return best;
    },
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r]) => ({ x, y, r, z0: -7, z1: -5 })),
    async full() {
      wanted = true;
      if (real) return;
      const got = await (loading ??= Promise.all(['jeronimos/church.glb', 'jeronimos/wing.glb'].map((f) => kit.load(f))).finally(() => { loading = null; }));
      if (real) return;
      if (!wanted) { for (const g of got) kit.drop(g); return; }      // walked away while it was loading
      meshes(got[0], (o) => { looks[o.material.name] ??= o.material; }); group(lend(got[1])); meshes(got[1], (o) => { if (/_carving/.test(o.name)) o.castShadow = false; });      // leaves and beads throw no shadow worth a second draw
      meshes(got[1], (o) => { if (/_carving/.test(o.name) && !/things/.test(o.name) && !o.isInstancedMesh) { const b = new THREE.Box3().setFromObject(o); fine.push([o, b.min.x, b.max.x]); } });
      real = got; scene.add(...real); low.visible = false;
      for (const g of real) g.traverse((o) => { if (/^jeronimos_portal_plain/.test(o.name)) plain.push(o); });
      show();
    },
    light,
    update(eye) {
      const d = Math.hypot(eye.x - PORTAL[0], -eye.z - PORTAL[1]), was = `${close}${gate}${!!carved}`;
      if (real && d < LOAD && !carved && !carving) carving = kit.load('jeronimos/portal.glb').then((g) => { if (real) { carved = lend(g); scene.add(g); show(); } else kit.drop(g); }).finally(() => { carving = null; });
      close = d < NEAR * (close ? 1.1 : 1) && !(eye.x < -6048 && -eye.z > 86.7);      // a little later back than there, or it flickers at the line; inside the gate lobby the south portal is out of sight
      gate = Math.hypot(eye.x - GATE[0], -eye.z - GATE[1]) < (gate ? 44 : 40);
      show();
      for (const [o, a, b] of fine) { const e = eye.x - Math.min(Math.max(eye.x, a), b); o.visible = Math.hypot(e, -eye.z - 87) < FINE[+close]; }
      return `${close}${gate}${!!carved}` !== was || !!carving;
    },
    dispose() { light(); kit.drop(low); kit.drop(floor); },
  };
}
