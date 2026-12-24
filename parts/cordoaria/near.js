// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Cordoaria Nacional as a place of the walk (form: parts/sky/NOTES.md, "How a new place plugs in"). Closed building: you walk round it, the yards inside are only seen through the gates.
// far.glb is the light version. part.glb has one group per section (sections.json: u0, u1, v0, v1 in the building's own frame): a section shows within NEAR metres of the eye and takes the place of the same piece of the light version.
// walls.json and place.json: place.py. ground.json, street heights from the laser scan: ground.py.
import * as THREE from 'three';
const NEAR = 40, // metres
  OVER = 0.75, // the roofs of the pavilions stand out over the wings so far
  AT = [-4759.98, -359.66],
  TURN = (-6.45 * Math.PI) / 180,
  C = Math.cos(TURN),
  S = Math.sin(TURN);
const inside = (x, y) => [(x - AT[0]) * C + (y - AT[1]) * S, (y - AT[1]) * C - (x - AT[0]) * S], // project metres to the building's frame
  outside = (u, v) => [AT[0] + u * C - v * S, AT[1] + u * S + v * C],
  away = ([u0, u1, v0, v1], u, v) => Math.hypot(Math.max(u0 - u, 0, u - u1), Math.max(v0 - v, 0, v - v1));
const get = async (f) => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`cordoaria/${f} ${r.status}`); return r.json(); };

// Sorts the light version's triangles section after section; the returned function leaves out the sections whose flag is set
function cuttable(mesh, sections) {
  const { geometry: g, material } = mesh, p = g.attributes.position, old = g.index.array, v = new THREE.Vector3(), bin = [[], ...sections.map(() => [])];
  mesh.updateWorldMatrix(true, false);
  for (let i = 0; i < old.length; i += 3) {
    let x = 0, y = 0, z = 0;
    for (let k = 0; k < 3; k++) { v.fromBufferAttribute(p, old[i + k]).applyMatrix4(mesh.matrixWorld); x += v.x / 3; y -= v.z / 3; z += v.y / 3; }
    const [a, b] = inside(x, y);
    bin[1 + sections.findIndex(([name, [u0, u1, v0, v1]]) => { const o = z > 1 && /^(west|east|middle)$/.test(name) ? OVER : 0; return a > u0 - o && a < u1 + o && b > v0 && b < v1; })].push(old[i], old[i + 1], old[i + 2]);
  }
  g.setIndex(bin.flat());
  let at = 0;
  const ranges = bin.map((b) => { const r = [at, b.length]; at += b.length; return r; });
  return (gone) => {
    const keep = ranges.filter((r, i) => !i || !gone[i - 1]);
    g.clearGroups();
    mesh.material = material;
    if (keep.length === ranges.length) return;
    mesh.material = [material];
    let [from, n] = keep[0];
    for (const [a, b] of keep.slice(1)) if (a === from + n) n += b; else { g.addGroup(from, n, 0); [from, n] = [a, b]; } // neighbours in one draw call
    g.addGroup(from, n, 0);
  };
}
// The sections out of part.glb; windows, grilles, gates and other repeated shapes become one draw call each
function sectioned(root, sections) {
  root.updateMatrixWorld(true);
  const parts = sections.map(([name]) => {
    const from = root.getObjectByName(name), part = new THREE.Group(), same = new Map();
    if (!from) throw new Error(`cordoaria: no section ${name} in part.glb`);
    from.traverse((o) => { if (o.isMesh) { const k = o.geometry.uuid + o.material.uuid; same.set(k, [...(same.get(k) ?? []), o]); } });
    for (const list of same.values()) {
      const [{ geometry, material, matrixWorld }] = list, m = list.length > 1 ? new THREE.InstancedMesh(geometry, material, list.length) : new THREE.Mesh(geometry, material);
      if (list.length > 1) { list.forEach((o, i) => m.setMatrixAt(i, o.matrixWorld)); m.computeBoundingSphere(); } else m.applyMatrix4(matrixWorld);
      if (/clay/.test(material.name)) material.side = THREE.DoubleSide; // tiles are thin open shells: the eaves are seen from below
      m.castShadow = !/glass|rooms/.test(material.name);
      m.receiveShadow = true;
      part.add(m);
    }
    part.name = name;
    part.visible = false;
    return part;
  });
  root.clear();
  root.add(...parts);
  return parts;
}

export async function addCordoaria(scene, kit) {
  const [low, boxes, { walls, posts }, { u: us, v: vs, z: zs }, { outline }] = await Promise.all([kit.load('cordoaria/far.glb'), get('sections.json'), get('walls.json'), get('ground.json'), get('place.json')]);
  const sections = Object.entries(boxes), height = (u, v) => { // street heights between the measured points
    const i = Math.min(us.length - 2, Math.max(0, Math.floor((u - us[0]) / 4))), j = Math.min(vs.length - 2, Math.max(0, Math.floor((v - vs[0]) / 4))), a = (u - us[i]) / 4, b = (v - vs[j]) / 4;
    return (zs[j][i] * (1 - a) + zs[j][i + 1] * a) * (1 - b) + (zs[j + 1][i] * (1 - a) + zs[j + 1][i + 1] * a) * b;
  };
  let body;
  low.traverse((o) => { if (o.isMesh) body = o; });
  const without = cuttable(body, sections);
  scene.add(low);
  // the ground of the whole block, yards too: the simple city hides its own inside our outline
  const pos = [], index = [], cell = 4, [u0, u1] = [us[0], us.at(-1)], [v0, v1] = [vs[0], vs.at(-1)];
  const within = (x, y) => outline.reduce((in_, [ax, ay], k) => { const [bx, by] = outline[(k + 1) % outline.length]; return ay > y !== by > y && x < ax + ((y - ay) / (by - ay)) * (bx - ax) ? !in_ : in_; }, false);
  for (let v = v0; v < v1; v += cell) for (let u = u0; u < u1; u += cell) {
    const corners = [[u, v], [u + cell, v], [u + cell, v + cell], [u, v + cell]];
    if (![...corners, [u + cell / 2, v + cell / 2]].some((c) => within(...outside(...c)))) continue;
    const a = pos.length / 3;
    for (const c of corners) { const [x, y] = outside(...c); pos.push(x, height(...c) - 0.03, -y); }
    index.push(a, a + 1, a + 2, a, a + 2, a + 3);
  }
  const yard = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ color: 0x9a9080, roughness: 0.95 }));
  yard.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setIndex(index).computeVertexNormals();
  Object.assign((yard.material.defines ??= {}), kit.defines);
  yard.receiveShadow = true;
  scene.add(yard);

  // the garden towards Rua da Junqueira (photos 33 to 35): cobbled drive to the gate between two lawns with stone kerbs, dark asphalt along the house
  const garden = new THREE.Group();
  const speckle = (base, spread, stones) => {
    const c = document.createElement('canvas'), g = c.getContext('2d');
    c.width = c.height = 512;
    let seed = 7;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const paint = (k) => `rgb(${base.map((b) => Math.round(b * k))})`;
    g.fillStyle = paint(stones ? 0.6 : 1);
    g.fillRect(0, 0, 512, 512);
    if (stones) for (let y = 0; y < 512; y += 32) for (let x = 0; x < 512; x += 32) { g.fillStyle = paint(1 + (rnd() - 0.5) * spread); g.fillRect(x + (y % 64 ? 16 : 0) + 2 + rnd() * 3, y + 2 + rnd() * 3, 26, 26); }
    for (let i = 0; i < 14000; i++) { g.fillStyle = paint(1 + (rnd() - 0.5) * spread); g.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 3, 2 + rnd() * 3); }
    const map = new THREE.CanvasTexture(c);
    map.wrapS = map.wrapT = THREE.RepeatWrapping;
    map.colorSpace = THREE.SRGBColorSpace;
    map.anisotropy = 8;
    const m = new THREE.MeshStandardMaterial({ map, roughness: 0.95 });
    Object.assign((m.defines ??= {}), kit.defines);
    return m;
  };
  const sheet = (material, lift, [a0, a1, b0, b1]) => {
    const p = [], t = [], ix = [], nu = Math.ceil((a1 - a0) / 1), nv = Math.ceil((b1 - b0) / 1);
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) {
      const u = a0 + ((a1 - a0) * i) / nu, v = b0 + ((b1 - b0) * j) / nv, [x, y] = outside(u, v);
      p.push(x, height(u, v) + lift, -y);
      t.push(u / 3, v / 3);
    }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; ix.push(a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1); }
    const g = new THREE.BufferGeometry();
    g.setIndex(ix).setAttribute('position', new THREE.Float32BufferAttribute(p, 3)).setAttribute('uv', new THREE.Float32BufferAttribute(t, 2)).computeVertexNormals();
    const m = new THREE.Mesh(g, material);
    m.receiveShadow = true;
    garden.add(m);
  };
  const lawn = speckle([92, 116, 48], 0.55), asphalt = speckle([66, 66, 70], 0.45), cobble = speckle([140, 134, 122], 0.35, true), kerb = speckle([184, 178, 164], 0.2);
  sheet(asphalt, 0, [-14.5, 14, 36.9, 64.9]);
  sheet(cobble, 0.012, [-2.8, 2.8, 41, 64.9]);
  for (const [a0, a1] of [[-12.6, -3], [3, 12.2]]) {
    sheet(lawn, 0.07, [a0, a1, 46, 61.5]);
    for (const box of [[a0 - 0.2, a0, 45.8, 61.7], [a1, a1 + 0.2, 45.8, 61.7], [a0, a1, 45.8, 46], [a0, a1, 61.5, 61.7]]) sheet(kerb, 0.09, box);
  }
  scene.add(garden);

  let near = null, parts = null, wanted = false, loading = null, shown = '';
  const others = (visible) => { for (const o of scene.children) if (o.name === 'cordoaria far') o.visible = visible; }; // the simple city draws a light version of its own
  const light = () => { wanted = false; shown = ''; without([]); if (near) kit.drop(near); near = parts = null; };
  others(false);
  return {
    ground(x, y, top = Infinity) { const z = height(...inside(x, y)); return z <= top ? { z, kind: 'calcada' } : null; },
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() {
      wanted = true;
      if (near) return;
      const got = await (loading ??= kit.load('cordoaria/part.glb').finally(() => { loading = null; }));
      if (near) return;
      if (!wanted) return kit.drop(got); // walked away while it was loading
      parts = sectioned(got, sections);
      scene.add((near = got));
    },
    light,
    update({ x, z }) {
      others(false);
      if (!parts) return false;
      const [u, v] = inside(x, -z);
      parts.forEach((p, i) => { p.visible = away(sections[i][1], u, v) < NEAR * (p.visible ? 1.1 : 1); }); // a little later back than there, or it flickers at the line
      const now = parts.map((p) => +p.visible).join('');
      if (now === shown) return false;
      shown = now;
      without(parts.map((p) => p.visible));
      return true;
    },
    dispose() { light(); others(true); kit.drop(low); yard.removeFromParent(); yard.geometry.dispose(); yard.material.dispose(); garden.removeFromParent(); for (const o of garden.children) o.geometry.dispose(); for (const m of [lawn, asphalt, cobble, kerb]) { m.map.dispose(); m.dispose(); } },
  };
}
