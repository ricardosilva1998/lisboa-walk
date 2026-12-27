// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Largo de São Domingos and Rua das Portas de Santo Antão in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: the floor with small pictures (carries the walking), plain bodies of all houses, the row houses' light version. full(): PARTS and the real row houses
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { meet } from '../comercio/near.js';

// written out one by one: publish/build.py looks for these lines. The first two are joined on arrival, the others come ready from pack.mjs
export const PARTS = [
  (kit) => kit.load('sao_domingos/floor.glb', { join: true }),
  (kit) => kit.load('sao_domingos/green.glb', { join: true }),
  (kit) => kit.load('sao_domingos/church.glb'),
  (kit) => kit.load('sao_domingos/palace.glb'),
  (kit) => kit.load('sao_domingos/houses.glb'),
  (kit) => kit.load('sao_domingos/street.glb'),
  (kit) => kit.load('sao_domingos/largo.glb'),
];
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

// Houses of pack.mjs: from how many metres to the house its next thinner version is shown
export const STEPS = [9, 28, 70, 130]; // the versions differ by 9, 25, 60 and 100 mm: under one pixel at these distances
export function levels(roots) {
  const houses = new Map();
  for (const root of roots) {
    root.updateMatrixWorld(true);
    root.traverse((o) => {
      const at = o.isMesh && o.name.match(/^(.+?)__.*__([0-4x])$/);
      if (!at) return;
      const h = houses.get(at[1]) ?? houses.set(at[1], { box: new THREE.Box3(), versions: new Map() }).get(at[1]);
      h.box.expandByObject(o);
      if (at[2] === 'x') return;
      const name = o.name.slice(0, -1);
      (h.versions.get(name) ?? h.versions.set(name, []).get(name))[+at[2]] = o;
    });
  }
  return (eye) => {
    for (const { box, versions } of houses.values()) {
      const d = box.distanceToPoint(eye), n = STEPS.filter((s) => d >= s).length;
      for (const list of versions.values()) list.forEach((o, i) => { o.visible = i === n; });
    }
  };
}

// The plain row houses: near, light wall, and beyond PLAIN metres the simple far version with none of its loose pieces.
// shortcut: rows.js does this itself only beyond 110 m and has no option for it, so its meshes are sorted out here after each fill; drop this once addRows takes the distance
export const PLAIN = 60, WALL = 28; // at 45 the change shows across the open Largo
export function thinner(rows) {
  const houses = [], p = new THREE.Vector3(), at = new THREE.Matrix4(), made = rows.group.children.filter((o) => !o.isInstancedMesh);
  made.forEach((o, i) => {
    if (o.material !== rows.far.material) return; // per house rows.js adds: full wall, light wall, far version, sign boards
    const f = rows.list[houses.length];
    const q = o.geometry.attributes.position;
    if (Math.hypot(q.getX(0) - f.a[0], -q.getZ(0) - f.a[1]) > f.L + 16) console.error(`thinner: ${f.id} is not the house it stands for, rows.js no longer adds them in list order`);
    houses.push({ a: f.a, u: [(f.b[0] - f.a[0]) / f.L, (f.b[1] - f.a[1]) / f.L], L: f.L, step: -1, sides: made.slice(i - 2, i + 1), boards: [] });
  });
  houses.forEach((h, k) => { h.boards = made.slice(made.indexOf(h.sides[2]) + 1, k + 1 < houses.length ? made.indexOf(houses[k + 1].sides[0]) : undefined); });
  // along the front and before it, in metres
  const local = (h, x, y) => { const dx = x - h.a[0], dy = y - h.a[1]; return [dx * h.u[0] + dy * h.u[1], dx * h.u[1] - dy * h.u[0]]; };
  const owner = (x, y) => { let best = null, gap = 1; for (const h of houses) { const [s, o] = local(h, x, y), g = Math.max(-s, s - h.L, 0) + Math.abs(o); if (g < gap) { gap = g; best = h; } } return best; };
  return (eye) => {
    let changed = false;
    for (const h of houses) {
      const [s, o] = local(h, eye.x, -eye.z), d = Math.hypot(Math.max(-s, s - h.L, 0), o), step = d < WALL ? 0 : d < PLAIN ? 1 : 2;
      changed ||= step !== h.step;
      h.step = step;
      h.sides.forEach((m, i) => { m.visible = i === step; });
      for (const m of h.boards) m.visible = step < 2;
    }
    for (const m of rows.group.children) {
      if (!m.isInstancedMesh || !m.count) continue;
      const look = m.geometry.attributes.alook;
      let n = 0;
      for (let i = 0; i < m.count; i++) {
        m.getMatrixAt(i, at);
        p.setFromMatrixPosition(at);
        if (owner(p.x, -p.z)?.step === 2) continue; // tables in the street belong to no house and stay
        if (n !== i) { m.setMatrixAt(n, at); look.array.copyWithin(4 * n, 4 * i, 4 * i + 4); }
        n++;
      }
      m.count = n;
      m.visible = n > 0;
      if (n) m.computeBoundingSphere();
    }
    return changed;
  };
}

// The simple city's houses that go: walls from the map outline except where a front of ours stands, and a flat roof
export function bodies(gone, kit) {
  const pos = [], col = [], c = new THREE.Color();
  const tri = (a, b, d, rgb) => { for (const v of [a, b, d]) { pos.push(v[0], v[2], -v[1]); col.push(rgb.r, rgb.g, rgb.b); } };
  gone.forEach((g, i) => {
    const p = g.body ?? g.p; // body: shorter than the house that goes, or empty, where a neighbour draws the rest
    if (!p.length) return;
    const wall = c.set(['#d9cfb6', '#d3c6ae', '#dccbb0', '#cfc9bb', '#dbbfa6'][i % 5]).clone(), roof = new THREE.Color('#9c6248'), n = p.length;
    p.forEach((a, k) => {
      const z = g.front.includes(k) ? g.over?.[k] ?? g.top : g.z; // over: a neighbour's front stands here, our wall only above its eaves
      if (z >= g.top) return;
      const b = p[(k + 1) % n], q = [[...a, z], [...b, z], [...b, g.top], [...a, g.top]];
      tri(q[0], q[1], q[2], wall);
      tri(q[0], q[2], q[3], wall);
    });
    for (const [a, b, d] of THREE.ShapeUtils.triangulateShape(p.map((q) => new THREE.Vector2(...q)), [])) tri([...p[a], g.top], [...p[b], g.top], [...p[d], g.top], roof);
  });
  const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9 });
  Object.assign(mat.defines, kit.defines);
  const m = new THREE.Mesh(geo, mat);
  m.castShadow = m.receiveShadow = true;
  return m;
}

// The special fronts from far away: one flat picture each (far.py), holes where the sky shows
const GATE = [57.2, 139.0]; // the palace's gate in far.json
export function pictures(fronts, map, kit) {
  const pos = [], uv = [], nor = [], W = 2048, H = 1024; // W, H: size of far.webp
  for (const [ax, ay, bx, by, z0, z1, u0, v0, u1, v1] of fronts) {
    const L = Math.hypot(bx - ax, by - ay), nx = (by - ay) / L, ny = (ax - bx) / L;
    // from, to: metres along the front
    const quad = (low, high, ua, va, ub, vb, out = 0.3, from = 0, to = L) => { const p = [ax - ny * from, ay + nx * from], e = [ax - ny * to, ay + nx * to], q = [[...p, low, ua, va], [...e, low, ub, va], [...e, high, ub, vb], [...p, high, ua, vb]]; for (const i of [0, 1, 2, 0, 2, 3]) { const [x, y, z, u, v] = q[i]; pos.push(x + nx * out, z, -y - ny * out); nor.push(nx, 0, -ny); uv.push(u, v); } };
    quad(z0, z1, u0, v0, u1, v1);
    const u = u0 + 12.5 / W, v = v0 + 6.5 / H; quad(z0 - 6, z0 + 0.3, u, v, u, v, 0.26); // up behind the picture's edge, which grows transparent from afar. The terrace wall below is only in the full version: one stone of the plinth down into the ground, or the palace floats over a strip of sky
    // where two fronts meet, a strip of the picture's edge behind both: its outermost pixels are transparent, and round a corner the fronts stand 30 cm apart (a slit of sky through roof and wall)
    for (const [ox, oy, px, py] of fronts) {
      const before = px === ax && py === ay, after = ox === bx && oy === by;
      if (!before && !after) continue;
      const M = Math.hypot(px - ox, py - oy), mx = (py - oy) / M, my = (ox - px) / M, cross = (before ? -1 : 1) * (nx * my - ny * mx), more = 0.05 + Math.max(0, (0.24 * cross) / (1 + nx * mx + ny * my));
      const c = before ? u0 + 9.5 / W : u1 - 9.5 / W, span = before ? [-more, 0.5] : [L - 0.5, L + more];
      quad(z0, z1, c, v0, c, v1, 0.24, ...span); quad(z0 - 6, z0 + 0.3, u, v, u, v, 0.24, ...span);
    }
    if (ax === GATE[0] && ay === GATE[1]) { const m = (u0 + u1) / 2, d = v0 + 9.5 / H; quad(z0, z0 + 5.5, m, d, m, d, -0.1); } // dark behind the gate's open arch
  }
  const at = (a, n) => new THREE.Float32BufferAttribute(a, n), mat = new THREE.MeshStandardMaterial({ map, alphaTest: 0.5, roughness: 0.9 });
  Object.assign(mat.defines, kit.defines);
  const m = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', at(pos, 3)).setAttribute('normal', at(nor, 3)).setAttribute('uv', at(uv, 2)), mat);
  m.castShadow = m.receiveShadow = true;
  return m;
}

// Rua Dom Antão de Almada, from our seam to Praça da Figueira: the Largo's slabs in rows along the street, laid on the simple city's ground, which still carries the walking (photo 19)
export function lane(slab, height) {
  const W = [[72.4, 66.4], [72.3, 60.1], [71.9, 41.9], [71.5, 23.2]], E = [[83.6, 64.7], [82.8, 58.4], [80.7, 41.7], [78.7, 25.8]], ROWS = 15, LIFT = 0.02;
  const pos = [], uv = [], col = [], nor = [], tone = slab.geometry.attributes.color, size = tone?.itemSize ?? 3;
  const sum = (i) => tone.getX(i) + tone.getY(i) + tone.getZ(i), all = tone ? Array.from({ length: tone.count }, (_, i) => i).sort((a, b) => sum(a) - sum(b)) : [0], tones = all.slice(Math.floor(all.length * 0.45), Math.ceil(all.length * 0.9)); // without the dark bed and the few white ones
  let seed = 19;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const at = (s, t) => {
    const k = Math.min(2, Math.floor(t * 3)), f = t * 3 - k, on = (l, i) => l[k][i] + (l[k + 1][i] - l[k][i]) * f, x = on(W, 0) + (on(E, 0) - on(W, 0)) * s, y = on(W, 1) + (on(E, 1) - on(W, 1)) * s;
    return [x, (height(x, y, 1.5)?.z ?? -0.12) + LIFT, -y];
  };
  for (let r = 0; r < ROWS; r++)
    for (let y = -rnd(); y < 41; ) {
      const len = 1.1 + 0.65 * rnd(), t0 = Math.max(0, y / 41), t1 = Math.min(1, (y + len - 0.005) / 41), s0 = (r + 0.003) / ROWS, s1 = (r + 0.997) / ROWS, o = [rnd(), rnd()], pick = tones[Math.floor(rnd() * tones.length)];
      y += len;
      if (t1 <= t0) continue;
      const q = [[s0, t0], [s0, t1], [s1, t1], [s1, t0]];
      for (const i of [0, 1, 2, 0, 2, 3]) {
        const [s, t] = q[i];
        pos.push(...at(s, t));
        nor.push(0, 1, 0);
        uv.push(o[0] + ((t - t0) * 41) / 2.4, o[1] + ((s - s0) * 9) / 2.4);
        for (let c = 0; c < size; c++) col.push(tone ? tone.getComponent(pick, c) : 1);
      }
    }
  const a = (v, n) => new THREE.Float32BufferAttribute(v, n), geo = new THREE.BufferGeometry().setAttribute('position', a(pos, 3)).setAttribute('normal', a(nor, 3)).setAttribute('uv', a(uv, 2)).setAttribute('uv1', a(uv, 2)).setAttribute('color', a(col, size));
  const m = new THREE.Mesh(geo, slab.material);
  m.receiveShadow = true;
  m.name = 'lane';
  return m;
}

// The river draws the whole scene a second time, from under the water, for its mirror picture (parts/river/water.js), also while we stand in the Largo.
// Nothing of ours can be in it: we lie 700 m inland and are dropped long before anybody sees us across the water. three asks an LOD before every picture it draws, so this one, added before our things, takes them out of that picture and brings them back for the next
export function unmirrored(ours, level) {
  const guard = new THREE.LOD();
  let off = [];
  guard.name = 'unmirrored';
  guard.update = (camera) => {
    for (const o of off) o.visible = true;
    off = camera.isPerspectiveCamera && camera.matrixWorld.elements[13] < level() ? ours().filter((o) => o.visible) : [];
    for (const o of off) o.visible = false;
  };
  return guard;
}

// Ground beyond our open borders where the page hides the simple city's triangles by their middle although they reach past our line: patch.mjs cuts it for one city, its rings are in place.json's floors
// shortcut: fits only the city it was cut for; with another far/ the heights at patch.at differ and it stays out: run patch.mjs again
export function wedge(root, ground, patch) {
  if (!patch || patch.at.some(([x, y, z]) => !(Math.abs((ground(x, y)?.z ?? Infinity) - z) < 0.01))) return;
  const old = root.getObjectByName('wedge'), pos = patch.tris.flatMap((t) => [0, 3, 6].flatMap((k) => [t[k], t[k + 2], -t[k + 1]])), n = pos.length / 3, near = Array(n).fill(null), p = new THREE.Vector3();
  if (old) old.removeFromParent();
  root.updateMatrixWorld(true);
  root.traverse((o) => {
    if (!o.isMesh || o.material.name !== 'sd_field') return;
    const P = o.geometry.attributes.position, box = new THREE.Box3().setFromBufferAttribute(new THREE.Float32BufferAttribute(pos, 3)).expandByScalar(3);
    for (let i = 0; i < P.count; i++) {
      p.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld);
      if (!box.containsPoint(p)) continue;
      for (let k = 0; k < n; k++) { const d = Math.hypot(p.x - pos[3 * k], p.z - pos[3 * k + 2]); if (d < (near[k]?.d ?? 3)) near[k] = { d, i, o }; }
    }
  });
  const floor = near[0]?.o;
  if (near.some((q) => !q)) return;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(near.flatMap((_, k) => [pos[3 * k] / 7.2, 1 + pos[3 * k + 2] / 7.2]), 2));
  for (const a of ['uv1', 'color']) { const A = floor.geometry.attributes[a]; if (A) g.setAttribute(a, new THREE.Float32BufferAttribute(near.flatMap(({ o, i }) => Array.from({ length: A.itemSize }, (_, c) => (o.geometry.attributes[a] ?? A).getComponent(i, c))), A.itemSize)); }
  g.computeVertexNormals();
  const m = new THREE.Mesh(g, floor.material);
  m.name = 'wedge';
  m.receiveShadow = true;
  root.add(m);
}

export async function addSaoDomingos(scene, kit) {
  const [walk, houses, gone, fronts, light, sheet] = await Promise.all([json(new URL('./walk.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/gone.json', import.meta.url)), json(new URL('./data/far.json', import.meta.url)), kit.load('sao_domingos/floor_light.glb'), new THREE.TextureLoader().loadAsync(new URL('./tex/far.webp', import.meta.url).href)]);
  sheet.colorSpace = THREE.SRGBColorSpace;
  sheet.anisotropy = 4;
  const known = new Map(), city = (x, y, top) => { const k = `${x.toFixed(2)},${y.toFixed(2)},${top?.toFixed(1)}`, g = known.get(k) ?? kit.ground(x, y, top); if (g) known.set(k, g); return g; }; // later the page hides the simple city here and gives no heights: full() needs the answers from loading
  meet(light, walk.meet, city);
  wedge(light, city, walk.patch);
  let real = [], slab = null;
  light.traverse((o) => { if (o.isMesh && o.material.name === 'sd_slab') slab = o; });
  const slabs = lane(slab, kit.ground);
  const guard = unmirrored(() => [light, backs, masks, slabs, rows.far, rows.group, ...real], () => kit.far.index.river);
  scene.add(guard);
  const rows = addRows(scene, houses), backs = bodies(gone, kit), masks = pictures(fronts, sheet, kit), ground = kit.floor(light, /^sd_(field|slab|grate)/);
  for (const [name, x, y, z, turn, tint] of walk.things) rows.spot(name, x, y, z, turn, { tint }); // restaurant tables
  [light.name, backs.name, masks.name] = ['floor_light', 'backs', 'masks'];
  scene.add(light, backs, masks, slabs);
  let level = null, thin = null, seen = null, filled = null, job = 0, over = false;
  const free = (g) => kit.drop(g), show = (on) => { light.visible = masks.visible = !on; };
  return {
    ground, // shortcut: walking stays on the light floor, the full one has the same triangles
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, got = await Promise.all(PARTS.map((load) => load(kit)));
      await rows.full(eye);
      if (over || my !== job) return got.forEach(free);
      meet(got[0], walk.meet, city);
      wedge(got[0], city, walk.patch);
      real = got;
      level = levels(got);
      thin = thinner(rows);
      filled = null;
      seen = null;
      this.update(eye);
      scene.add(...got);
      show(true);
    },
    light() { job++; real.forEach(free); real = []; level = thin = null; rows.light(); show(false); },
    update(eye) {
      if (level && !(seen && seen.distanceTo(eye) < 1)) { seen = eye.clone(); level(eye); }
      const changed = rows.update(eye);
      if (!thin || (filled && filled.distanceTo(eye) < 2)) return changed; // the same 2 m as in rows.js: only after it has filled its lists again
      filled = eye.clone();
      return thin(eye) || changed;
    },
    dispose() { over = true; this.light(); rows.dispose(); free(light); sheet.dispose(); scene.remove(guard); for (const m of [backs, masks]) { scene.remove(m); m.geometry.dispose(); m.material.dispose(); } scene.remove(slabs); slabs.geometry.dispose(); },
  };
}
