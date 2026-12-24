// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Doca de Santo Amaro from close by. Loads when you come within 250 m of the docks; within 40 m it takes the place of the far version (row, terraces, quay, pontoons, canopy). Boats and chairs change one by one: rich ones near you, light ones beyond.
//   import { addFarDocas } from '/parts/docas/far.js'; import { addNearDocas } from '/parts/docas/near.js';
//   const near = addNearDocas(scene, await addFarDocas(scene));   and once per frame:  near.follow(camera.position)
//   In the walk (/city/?places=docas) addDocas does all this, with place.json (form: parts/sky/NOTES.md).
//   There the shared boats (parts/boats) lie at the berths of berths.json, a copy of parts/boats/data/santo_amaro.json; from the old ones only the two tour boats stay.
//   near.join(far);   far = what openFar() returned: its under() and indoors() then know our deck, pontoons, gangways, walls and railings too
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { addFarDocas, faded } from './far.js';
import { addBoats, choose } from '../boats/addBoats.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const O = [-3778.63, -436.114], // row frame of build.py: along the row (u), out to the water (o)
  TURN = (5.7248 * Math.PI) / 180,
  BOX = { o: [-16, 150], u: [-45, 255] }, // the docks
  [LOAD, IN, OUT] = [250, 40, 55], // metres from that box
  RICH = 55, // boats nearer than this are the rich ones
  LIGHT = 13, // chairs and tables: the light copy (kind_lo) from here
  THIN = { chair: 55, table: 70, rest: 120, umbrella: 400, closed: 200 }; // and beyond this they are left out
const PAINT = { sail: 1, motor: 1, cruiser: 1, closed: 1, umbrella: 1 };
export async function addDocas(scene, kit) {
  const far = await addFarDocas(scene, { kit }),
    near = addNearDocas(scene, far, { kit }),
    [{ walls }, berths] = await Promise.all([near.learn(), fetch('/parts/docas/berths.json').then((r) => r.json())]),
    old = far.children.filter((o) => o.isInstancedMesh && o.name !== 'cruiser'), // the light boats, seen from afar only
    lies = new Set(choose(berths).map((b) => b.berth)),
    empty = berths.filter((_, i) => !lies.has(i)),
    free = ([ax, ay, bx, by, z0, z1]) => z0 === -10 && z1 === -7.8 && empty.some(([x, y, , t, l, w]) => { const dx = (ax + bx) / 2 - x, dy = (ay + by) / 2 - y; return Math.abs(dy * Math.cos(t) - dx * Math.sin(t)) < l / 2 + 0.15 && Math.abs(dx * Math.cos(t) + dy * Math.sin(t)) < w / 2 + 0.15; }), // a hull's wall where no boat lies now
    edge = new THREE.Mesh(near.apron, kit.far.material); // the simple city's own ground, cut at our edge (place.py)
  edge.receiveShadow = true;
  scene.add(edge);
  // the page can let the near version rest without telling us (places.js): the boats it stood in for come back by themselves
  for (const o of far.children) if (o.isInstancedMesh) o.onBeforeRender = () => void (near.group?.visible || near.home());
  near.shared = true;
  let wanted = false, ships;
  const light = () => {
    wanted = false;
    near.drop();
    if (ships) (ships.dispose(), (ships = null));
    for (const o of [far.children[0], ...old]) o.visible = true;
  };
  return {
    ground: (x, y, top) => near.under(x, y, top),
    walls: walls.filter((w) => !free(w)).map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), // walls, railings, tables, boats
    posts: [],
    async full(eye) {
      wanted = true;
      const [, boats] = await Promise.all([(near.ready ??= near.load()), addBoats(kit, berths)]);
      if (!wanted || ships) return boats.dispose(), wanted || near.drop(); // walked away while it was loading, or called twice
      ships = boats;
      scene.add(ships.group);
      near.group.visible = true;
      for (const o of [far.children[0], ...old]) o.visible = false;
      near.deal(eye);
      ships.update({ x: eye.x, y: -eye.z });
    },
    light,
    update: (eye) => void (near.group?.visible && (near.deal(eye), ships?.update({ x: eye.x, y: -eye.z }))),
    dispose() {
      light();
      far.removeFromParent();
      edge.removeFromParent();
      near.apron.dispose(); // its material belongs to the city
      for (const o of far.children) (o.geometry.dispose(), o.material.dispose(), o.dispose?.());
    },
  };
}
export function addNearDocas(scene, far, { base = '/parts/docas/', file = 'part.glb', kit = null } = {}) {
  const near = { group: null, ready: null, follow, join, under, inside, learn, load, deal, drop, home },
    kinds = new Map(), // kind -> { meshes, at: [Matrix4], rich }
    floors = new Map(),
    walls = new Map(),
    dealt = new THREE.Vector3(Infinity, 0, 0),
    cell = (x, y, s) => Math.floor(x / s) * 65536 + Math.floor(y / s),
    away = (p) => {
      const dx = p.x - O[0], dy = -p.z - O[1], u = dx * Math.cos(TURN) + dy * Math.sin(TURN), o = dx * Math.sin(TURN) - dy * Math.cos(TURN);
      return Math.hypot(Math.max(BOX.o[0] - o, 0, o - BOX.o[1]), Math.max(BOX.u[0] - u, 0, u - BOX.u[1]));
    };
  function material(m) {
    const kind = m.name.replace(/^docas_/, ''),
      shine = { glass: 1, gel: 0.5, globe: 0.4 }[kind] ?? 0;
    if (kind === 'stain') Object.assign(m, { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    if (kind === 'glass') m.depthWrite = false;
    if (kit) return m; // the walk has its own shadows and its own sky in the glass
    for (const t of [m.map, m.normalMap, m.roughnessMap]) if (t) t.anisotropy = 8;
    m.customProgramCacheKey = () => `docas ${shine} ${!!scene.environment}`;
    m.onBeforeCompile = (s) => {
      // the pages push their shadows a metre deeper; railings and boards would lie in their own shade
      s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.'));
      if (!shine) return;
      // glass and varnish show the sky and the dark hills across the river; where the page has no picture of the sky, a drawn one
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace('#include <begin_vertex>', `#include <begin_vertex>
        vec4 at4 = vec4(position, 1.);
        #ifdef USE_INSTANCING
        at4 = instanceMatrix * at4;
        #endif
        vAt = (modelMatrix * at4).xyz;`);
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace('#include <opaque_fragment>', `
        vec3 eye = normalize(vAt - cameraPosition), nw = normalize((vec4(normal, 0.) * viewMatrix).xyz), r = reflect(eye, nw);
        float f = ${shine.toFixed(2)} * (.07 + .93 * pow(1. - abs(dot(eye, nw)), 5.));
        ${scene.environment ? '' : `float hill = .035 + .03 * sin(atan(r.z, r.x) * 9.) + .012 * sin(atan(r.z, r.x) * 31.);
        vec3 back = r.y > hill ? mix(vec3(.52, .62, .76), vec3(.10, .24, .52), pow(clamp(r.y, 0., 1.), .55)) : mix(vec3(.05, .075, .075), vec3(.12, .15, .15), smoothstep(-.4, hill, r.y));
        outgoingLight += back * f * 1.9;`}
        ${kind === 'glass' ? 'diffuseColor.a = clamp(diffuseColor.a + f, 0., 1.);' : ''}
        #include <opaque_fragment>`);
    };
    return m;
  }
  async function learn() {
    // where one can walk, and what stands in the way
    const r = await fetch(base + 'walk.json');
    if (!r.ok) throw new Error(`docas/walk.json ${r.status}`);
    const walk = await r.json();
    if (kit) {
      const rim = await fetch(base + 'apron.json').then((q) => q.json()), n = 3 * rim.length, give = (name, size, make) => near.apron.setAttribute(name, new THREE.BufferAttribute(Float32Array.from({ length: n * size }, (_, i) => make(rim[Math.floor(i / size / 3)], Math.floor(i / size) % 3, i % size)), size));
      near.apron = new THREE.BufferGeometry();
      give('position', 3, (t, c, k) => (k === 0 ? t[3 * c] : k === 1 ? t[3 * c + 2] : -t[3 * c + 1]));
      give('normal', 3, (t, c, k) => +(k === 1));
      give('slope', 2, (t, c, k) => { const [x, y, z, a, b, h, d, e, i] = t, u = (b - y) * (i - z) - (h - z) * (e - y), v = (h - z) * (d - x) - (a - x) * (i - z), w = (a - x) * (e - y) - (b - y) * (d - x); return (k ? v : u) / Math.hypot(u, v, w); });
      give('kind', 1, (t) => t[9]);
      give('down', 1, () => 0);
      give('across', 1, (t, c) => t[10 + c]);
      for (const t of rim) walk.floors.push([...t.slice(0, 9), ...t.slice(6, 9)]);
    }
    for (const f of walk.floors) {
      const xs = f.filter((_, i) => i % 3 === 0), ys = f.filter((_, i) => i % 3 === 1);
      for (let x = Math.floor(Math.min(...xs) / 4); x <= Math.max(...xs) / 4; x++) for (let y = Math.floor(Math.min(...ys) / 4); y <= Math.max(...ys) / 4; y++) { const c = x * 65536 + y; floors.has(c) ? floors.get(c).push(f) : floors.set(c, [f]); }
    }
    if (!kit)
      for (const [x0, y0, x1, y1, z0, z1] of walk.walls) {
        const n = Math.ceil(Math.hypot(x1 - x0, y1 - y0) / 0.1) || 1;
        for (let i = 0; i <= n; i++) { const c = cell(x0 + ((x1 - x0) * i) / n, y0 + ((y1 - y0) * i) / n, 0.2); walls.has(c) ? walls.get(c).push([z0, z1]) : walls.set(c, [[z0, z1]]); }
      }
    return walk;
  }
  async function load() {
    const [root] = await Promise.all([kit ? kit.load('docas/' + file) : new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(base + file).then((f) => f.scene), kit || learn()]);
    root.updateMatrixWorld(true);
    const group = new THREE.Group(), done = new Map(), look = (m) => done.get(m) ?? done.set(m, material(m)).get(m), flags = (o) => {
      const n = o.material.name;
      o.castShadow = !/glass|stain|glow|room/.test(n) || /sheetglass/.test(n);
      o.receiveShadow = true;
      o.renderOrder = /stain/.test(n) ? 1 : /_glass/.test(n) ? 2 : 0;
    };
    group.name = 'docas near';
    for (const node of [...root.children]) {
      const [, kind, no] = node.name.match(/^docas_i_(.+)_(\d{3})$/) ?? [];
      if (!kind) {
        node.traverse((o) => o.isMesh && ((o.material = look(o.material)), flags(o)));
        group.add(node);
        continue;
      }
      if (!kinds.has(kind)) kinds.set(kind, { at: [] });
      const k = kinds.get(kind);
      if (+no) k.at.push(node.matrixWorld.clone());
      else Object.assign(k, { node, scale: node.matrixWorld.clone() }); // 000, the mould at the origin: its matrix is what packing did to the mesh
    }
    for (const [kind, k] of kinds) {
      k.meshes = [];
      k.node.traverse((o) => {
        if (!o.isMesh) return;
        const inst = new THREE.InstancedMesh(o.geometry, look(o.material), k.at.length); // a kind of several materials comes as several meshes
        inst.name = kind;
        inst.count = 0;
        if (PAINT[kind.split('_')[0]] && /gel|cloth|canvas/.test(o.material.name)) inst.userData.paint = /gel/.test(o.material.name) ? 0.35 : kind[0] === 'u' ? 0.5 : 1;
        if (kind !== 'cruiser') inst.onBeforeRender = (r, sc, c) => { if (c.matrixWorld.elements[13] < -10) { inst.userData.n = inst.count; inst.count = 0; } }; // chairs and lamps are left out of the river mirror
        inst.onAfterRender = () => { if (inst.userData.n) (inst.count = inst.userData.n, inst.userData.n = 0); };
        flags(inst);
        k.meshes.push(inst);
        group.add(inst);
      });
      if (kind.endsWith('_lo')) continue;
      const undo = k.scale.clone().invert();
      for (const at of k.at) at.multiply(undo);
      k.far = far.children.find((o) => o.isInstancedMesh && o.name === kind) ?? null;
      if (k.far) k.at = Array.from({ length: k.far.count }, (_, i) => { const m = new THREE.Matrix4(); k.far.getMatrixAt(i, m); return m; });
    }
    for (const [kind, k] of kinds) { k.lo = kinds.get(kind + '_lo') ?? null; k.rich = k.at.map((at) => at.clone().multiply(k.scale)); k.plain = k.lo && k.at.map((at) => at.clone().multiply(k.lo.scale)); }
    for (const k of kinds.values()) if (k.lo) for (const o of k.lo.meshes) { o.dispose(); o.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(16 * k.at.length), 16); o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); }
    group.visible = false;
    near.group = group;
    near.root = kit ? root.clear().add(group) : group; // kit.drop() gives back what hangs on the root
    scene.add(near.root);
    return near;
  }
  function drop() {
    if (!near.group) return;
    home();
    kit.drop(near.root);
    kinds.clear();
    near.group = near.ready = null;
  }
  const show = (o, n) => { o.count = n; o.instanceMatrix.needsUpdate = true; if (n) o.computeBoundingSphere(); }; // the page draws the scene three times: without its sphere every copy counts three times
  function deal(eye) {
    // which of the many stand near enough for their rich shape; again after every 3 m
    if (dealt.distanceToSquared(eye) < 9) return;
    dealt.copy(eye);
    for (const [kind, k] of kinds) {
      if (kind.endsWith('_lo') || (near.shared && k.far && kind !== 'cruiser')) continue; // shared: parts/boats lie there
      const last = k.far ? Infinity : (THIN[kind.split('_')[0]] ?? THIN.rest), reach = k.far ? RICH : k.lo ? LIGHT : last;
      let n = 0, m = 0;
      for (const [i, at] of k.at.entries()) {
        const e = at.elements, d = Math.hypot(e[12] - eye.x, e[14] - eye.z);
        if (d < reach) { for (const o of k.meshes) { o.setMatrixAt(n, k.rich[i]); if (o.userData.paint) o.setColorAt(n, faded(at, o.userData.paint)); } n++; }
        else if (k.far) { k.far.setColorAt(m, faded(at, 0.35)); k.far.setMatrixAt(m++, at); }
        else if (k.lo && d < last) { for (const o of k.lo.meshes) o.setMatrixAt(m, k.plain[i]); m++; }
      }
      if (k.lo) for (const o of k.lo.meshes) show(o, m);
      for (const o of k.meshes) { show(o, n); if (o.instanceColor) o.instanceColor.needsUpdate = true; }
      if (k.far) { k.far.count = m; k.far.instanceMatrix.needsUpdate = k.far.instanceColor.needsUpdate = true; }
    }
  }
  function home() {
    // all boats back to the light ones
    if (dealt.x === Infinity) return;
    dealt.x = Infinity;
    for (const k of kinds.values()) if (k.far) { k.at.forEach((at, i) => (k.far.setMatrixAt(i, at), k.far.setColorAt(i, faded(at, 0.35)))); k.far.count = k.at.length; k.far.instanceMatrix.needsUpdate = k.far.instanceColor.needsUpdate = true; }
  }
  function under(x, y, top = Infinity) {
    let z = -Infinity;
    if (kit || near.group?.visible)
      for (const f of floors.get(cell(x, y, 4)) ?? [])
        for (const [a, b, c] of [[0, 3, 6], [0, 6, 9]]) {
          const d = (f[b] - f[a]) * (f[c + 1] - f[a + 1]) - (f[b + 1] - f[a + 1]) * (f[c] - f[a]), v = ((x - f[a]) * (f[c + 1] - f[a + 1]) - (y - f[a + 1]) * (f[c] - f[a])) / d, w = ((f[b] - f[a]) * (y - f[a + 1]) - (f[b + 1] - f[a + 1]) * (x - f[a])) / d, h = f[a + 2] + v * (f[b + 2] - f[a + 2]) + w * (f[c + 2] - f[a + 2]);
          if (v > -1e-4 && w > -1e-4 && v + w < 1.0001 && h <= top && h > z) z = h;
        }
    return z > -Infinity ? { z, way: null, name: 'Doca de Santo Amaro', kind: 'pier' } : null;
  }
  function inside(x, y, feet) {
    // against a wall, a railing, a boat or a table; or over the open water
    if (!near.group?.visible) return false;
    return (walls.get(cell(x, y, 0.2)) ?? []).some(([a, b]) => a < feet + 1.6 && b > feet + 0.35);
  }
  function join(city) {
    const { under: ground, indoors } = city;
    city.under = (x, y, top) => {
      const a = ground(x, y, top), b = under(x, y, top);
      return b && (!a || b.z > a.z) ? b : a;
    };
    city.indoors = (x, y, feet) => indoors(x, y, feet) || inside(x, y, feet);
  }
  function follow(eye) {
    const d = away(eye);
    if (d < LOAD) near.ready ??= load().catch((e) => (console.error('docas near:', e), null));
    if (!near.group) return;
    near.group.visible = d < (near.group.visible ? OUT : IN);
    far.children[0].visible = !near.group.visible; // the first child is everything but the boats
    near.group.visible ? deal(eye) : home();
  }
  return near;
}
