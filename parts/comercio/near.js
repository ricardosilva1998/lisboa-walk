// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Comércio as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). The arch and the king come from their own folders.
// cafe.json: copy of parts/props/cafe_comercio.json (the terrace's walls and posts); the package only takes data from our own folder.
// Light version: far.js. The real thing: every shape once in part.glb (`bay_door__near`, `bay_door__mid`), put in its places by places.json; ground.glb is the floor with all its pictures.
import * as THREE from 'three';
import { addFarComercio, matt } from './far.js';
import { Arch } from '../arch/near.js';
import { KingJose } from '../king_jose/near.js';
import { wear } from './wear.js';
import { sideWalls } from '../holes/side.js';
import { addRows } from '../chiado/rows.js';
const WEAR = new URL('./wear.webp', import.meta.url).href; // named here: publish/build.py copies what near.js names

// A narrow wall in strips under 80 cm: sideWalls puts a patch of cement on every wider one, and beside a pilaster it stood in the air
function plain({ a, b, ...rest }) {
  const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.79), at = (i) => a.map((v, k) => v + ((b[k] - v) * i) / n);
  return Array.from({ length: n }, (_, i) => ({ a: at(i), b: at(i + 1), windows: 0, ...rest }));
}

const NEAR = 40, // metres round the eye with the finest shapes
  FLIP = new THREE.Matrix4().makeScale(1, 1, -1),
  KINDS = { comercio_floor_sett: 'sett' }, // the roads round the square, for the car's grip and sound; all else is paving
  // Plain walls where our blocks stood open: left and right end seen from outside, just behind the line where the neighbour's front will stand one day, up to the roof behind them. No passage: walkers were stopped there before
  SIDES = [
    { a: [-92.72, -629.4], b: [-93.4, -637], z: -7, top: [[0, 13.9], [7.6, 10.3]] }, // to Praça do Município
    ...plain({ a: [-92.9, -592.7], b: [-93.1, -594.4], z: -6.4, top: 10.5, paint: 'd8b56f' }), // the ends of NORTH, or one looks behind it from the two streets
    ...plain({ a: [-53.75, -594.3], b: [-53.6, -592.7], z: -6.4, top: 10.5, paint: 'd9d2c3' }),
    ...plain({ a: [91.8, -610.2], b: [91.8, -608.9], z: -6.4, top: 10.4, paint: 'd6c39c' }), // Rua da Prata, both corners: beside the last pilaster
    ...plain({ a: [106.7, -618.3], b: [106.7, -619.8], z: -6.4, top: 10.4, paint: 'd9d2c3' }),
    { a: [127.35, -639.6], b: [127.25, -632.3], z: -7, top: [[0, 10.3], [7.3, 15.4]] }, // east of the north wing
    ...plain({ a: [127.2, -639.7], b: [130, -640.15], z: -7, top: 11.7, paint: 'd6c39c' }),
  ],
  // To Rua do Comércio one house front from the shared kit; its cornice meets our eaves, the gable of the wing behind stands above it. bare: our own roofs lie behind
  NORTH = { id: 'comercio_north', a: [-53.6, -592.72], b: [-92.9, -592.72], z: [-5.66, -5.64, -5.62, -5.6, -5.59, -5.59, -5.58, -5.62, -5.7], base: -5.6, eave: 16.1, bare: true, deep: 1, roof: 'tile', plaster: 'e3bd72', joinery: 'green', head: 'straight', wear: 0.3, age: 'streaks', ground: 'smooth', pipe: 1,
    floors: [[4.55, 'fr', 'e', 'bars'], [9.1, 're'], [12.9, 'lo']], shops: Array.from({ length: 13 }, (_, i) => [(i + 0.5) * 39.3 / 13, i % 4 === 2 ? 1.3 : 1.9, 3.2, i % 4 === 2 ? 'house' : i % 4 === 1 ? 'shutter' : 'display']) },
  // The ministry's next house in Rua da Alfândega, where the map's house is taken away. Campo das Cebolas builds the same front to our corner; while it stands there ours is hidden
  EAST = { id: 'comercio_east', a: [170, -656.82], b: [159.72, -653.77], z: [-6.2, -6.16], base: -6.58, top: 10.23, deep: 9, plaster: 'd9a02c', stone: 'd8d2c4', ground: 'plaster', roof: 'tile', wear: 0.8, joinery: 'green', head: 'straight', pipe: 1,
    bays: [1.8, 5.36, 8.92], floors: [[1.35, 'lo', null, 'bars'], [6.3, 'fr', 'e', 'bars'], [11.6, 'lo', null, 'bars']], shops: [[1.8, 1.25, 2.75, 'house'], [5.36, 1.3, 2.75, 'shutter'], [8.92, 1.25, 2.75, 'house']] },
  GABLE = { a: [-54.7, -592.8], b: [-71.2, -592.8], z: 10.2, top: [[0, 10.5], [8.3, 14.4], [16.5, 10.5]], paint: 'd8b56f', windows: 0, pipe: false, roof: false },
  BACKS = [[122.1, -619.25, 127.3, -619.35, -7, 5], [127.3, -619.35, 127.2, -632.5, -7, 5]], // backs one sees, which walk.json does not know
  // Rua da Alfândega between our floor and the neighbours' (x 130 to 161) is the simple city's, without rails: the running line and the closed one beside it, middle of the track, from the map
  TRACKS = [
    [[129.7, -646], [162, -646.1]],
    [[97.8, -656], [105.7, -653.4], [108.4, -652.5], [110.9, -651.8], [116.2, -650.5], [121.6, -649.6], [123.1, -649.3], [128, -649.2], [159, -649.8], [161.2, -650]],
  ],
  IRON = [0.17, 0.16, 0.15], // head of the rails, as dark as the neighbours'
  BLEND = 3, // metres from the border over which our floor meets the city's
  // Cais do Sodré is built to our heights: while it stands there nothing is bent at these borders. at: a spot of its floor (x, y, z); the simple city lies over 10 cm off there
  CAIS = { at: [-78.7, -819.3, -7.51], open: [[-66, -835, -66, -824.4], [-66, -822, -66, -818.8], [-66, -818.8, -91.5, -818.8], [-91.5, -818.8, -91.5, -782.5]] };

// The height beyond a border at (x, y) running along (dx, dy); exactly on the line the neighbour often has a gap.
function beyond(height, x, y, dx, dy, top) {
  const l = 0.3 / Math.hypot(dx, dy);
  return height(x, y, top) ?? height(x - dy * l, y + dx * l, top) ?? height(x + dy * l, y - dx * l, top);
}

// How many open borders have ground beyond them by now: the streets around load on their own.
export const neighbours = (open, height) => open.filter(([ax, ay, bx, by]) => beyond(height, (ax + bx) / 2, (ay + by) / 2, bx - ax, by - ay)).length;

// Moves the floor's corners near an open border to the height of the ground beyond it. open: [ax, ay, bx, by]...
export function meet(floor, open, height) {
  // each border with the box round everything nearer than BLEND to it: most corners lie outside all of them, and 49 ms of a walker's picture went into measuring them (São Roque, 24 December)
  const near = open.map(([ax, ay, bx, by]) => ({ ax, ay, dx: bx - ax, dy: by - ay, x0: Math.min(ax, bx) - BLEND, x1: Math.max(ax, bx) + BLEND, y0: Math.min(ay, by) - BLEND, y1: Math.max(ay, by) + BLEND }));
  let moved = 0;
  floor.updateMatrixWorld(true);
  floor.traverse((o) => {
    if (!o.isMesh) return;
    const p = o.geometry.attributes.position,
      v = o.position.clone();
    p.array.set((o.geometry.userData.built ??= p.array.slice())); // from the built heights again, so it can run twice
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld);
      const x = v.x,
        y = -v.z;
      let best = BLEND,
        at = null;
      for (const { ax, ay, dx, dy, x0, x1, y0, y1 } of near) {
        if (x < x0 || x > x1 || y < y0 || y > y1) continue;
        const t = Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))),
          d = Math.hypot(ax + t * dx - x, ay + t * dy - y);
        if (d < best) ((best = d), (at = [ax + t * dx, ay + t * dy, dx, dy]));
      }
      const g = at && beyond(height, ...at, v.y + 1.5),
        tuck = x > 16.9 && x < 36.5 && Math.abs(y + 626.5) < 0.15; // our edge under the arch: the street stops up to 17 cm short of it
      if (g && Math.abs(g.z - v.y) <= 1) v.y += (g.z - v.y) * (1 - best / BLEND); // more than a metre is another level: a quay, a bridge
      else if (!tuck) continue;
      if (tuck) v.z = 626.3;
      o.worldToLocal(v);
      p.setXYZ(i, v.x, v.y, v.z);
      moved++;
    }
    p.needsUpdate = true;
    o.geometry.computeBoundingSphere();
  });
  return moved;
}

// The places of one shape at one level of detail: fill([places]) says which are drawn. A mirrored copy needs its own mesh, or its faces turn inside out.
function copies(node, count, mirrored) {
  const list = [],
    at = new THREE.Matrix4();
  node.updateWorldMatrix(true, true);
  node.traverse((o) => {
    if (!o.isMesh) return;
    const m = new THREE.InstancedMesh(o.geometry, o.material, count);
    if (mirrored) m.applyMatrix4(FLIP);
    m.receiveShadow = true;
    m.castShadow = !(/__mid/.test(node.name) && /_(white|iron)/.test(o.material.name)); // far frames and railings; glass and doors must cast, or the sun shines through the tower
    m.name = o.name;
    m.userData.own = o.matrixWorld.clone(); // the packed files online keep size and place of a shape here, not in its corners
    list.push(m);
  });
  return {
    list,
    fill(places) {
      for (const m of list) {
        places.forEach((p, i) => m.setMatrixAt(i, at.multiplyMatrices(p.matrix, m.userData.own)));
        m.count = places.length;
        m.visible = places.length > 0;
        m.instanceMatrix.needsUpdate = true;
        if (m.visible) m.computeBoundingSphere();
      }
    },
  };
}

// Alpha of the corner colours: the share of the open sky a spot sees (build.py). Without it the arcades are as bright as the fronts. Keeps whatever the page has done to the material.
const inside = { value: 0 };
function dimSky(material) {
  const before = material.onBeforeCompile,
    key = material.customProgramCacheKey;
  material.onBeforeCompile = function (s, renderer) {
    before.call(this, s, renderer);
    s.uniforms.comercioInside = inside;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float comercioInside;').replace(
      '#include <aomap_fragment>',
      `#include <aomap_fragment>
      #ifdef USE_COLOR_ALPHA
        { vec3 open = pow(vec3(smoothstep(mix(.04, .0, comercioInside), mix(.46, .42, comercioInside), vColor.a)), mix(vec3(1.), vec3(1., .7, .45), comercioInside)); reflectedLight.indirectDiffuse *= mix(mix(${/yellow/.test(material.name) ? 'vec3(.36, .34, .30)' : 'vec3(.19, .172, .148)'}, vec3(.72, .60, .47), comercioInside), vec3(1.), open); reflectedLight.indirectSpecular *= ${/glass/.test(material.name) ? '3.2 * ' : /pane/.test(material.name) ? '.8 * ' : ''}mix(.2, 1., open.r); } // under the arches: less sky, but warm light from the sunny square, bluer towards the openings (photo 268). Panes mirror more than the 4 % of the file
      #endif`,
    );
  };
  material.customProgramCacheKey = function () {
    return key.call(this) + ' comercio sky' + /glass/.test(material.name) + /pane/.test(material.name) + /yellow/.test(material.name);
  };
}

// Shaded yellow is ochre with some blue in it, not mustard: 132,85,35 in photo 480 where the plain light gives 96,61,1.
function shadeYellow(material) {
  shader(material, 'shade yellow', '#include <lights_fragment_end>', `#include <lights_fragment_end>
    reflectedLight.indirectDiffuse *= 1.45; reflectedLight.indirectDiffuse.b += .07 * reflectedLight.indirectDiffuse.r;`);
}
function shader(material, name, from, to) {
  const before = material.onBeforeCompile,
    key = material.customProgramCacheKey;
  material.onBeforeCompile = function (s, renderer) {
    before.call(this, s, renderer);
    s.fragmentShader = s.fragmentShader.replace(from, to);
  };
  material.customProgramCacheKey = function () {
    return key.call(this) + ' comercio ' + name;
  };
}

async function detailed(kit, open, height) {
  const [part, ground, cafe, places] = await Promise.all([
      kit.load('comercio/part.glb'),
      kit.load('comercio/ground.glb'),
      kit.load('props/cafe_comercio.glb'),
      fetch(new URL('./places.json', import.meta.url)).then((r) => r.json()),
    ]),
    group = new THREE.Group(),
    sets = [],
    arcade = [];
  group.name = 'comercio near';
  dense(ground, open);
  meet(ground, open, height);
  await wear(ground, WEAR);
  for (const o of [part, ground]) o.traverse((q) => q.isMesh && (q.material.shadowSide = THREE.BackSide)); // two-sided walls would throw their shadow on their own sunny front
  ground.traverse((o) => {
    if (!o.isMesh) return;
    o.receiveShadow = true;
    o.castShadow = /block|mast|post|quay/.test(o.material.name);
    if (/rail|groove/.test(o.material.name)) Object.assign(o.material, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); // they lie 5 mm above the setts
    if (/rail/.test(o.material.name)) (o.material.color.setRGB(...IRON), (o.material.roughness = 0.8)); // smoother, the sky's shine made them white lines
    for (const k of ['map', 'normalMap', 'roughnessMap']) if (o.material[k]) o.material[k].anisotropy = 16;
  });
  new Set(part.children.flatMap((o) => (o.isMesh ? [o.material] : o.children.map((q) => q.material)))).forEach((m) => m && (/tile/.test(m.name) ? m.color.setRGB(1.12, 1.3, 1.35) : matt(m), /yellow/.test(m.name) && shadeYellow(m), dimSky(m))); // roofs orange (photo 142)
  const roofs = part.getObjectByName('roofs');
  roofs.traverse((o) => o.isMesh && (o.castShadow = o.receiveShadow = true));
  cafe.traverse((o) => o.isMesh && (o.castShadow = o.receiveShadow = true));
  group.add(ground, roofs, cafe);
  const kinds = new Map();
  for (const [shape, x, y, z, turn, k, mirrored, sinks = 0, more = 0] of places) {
    const key = shape + (mirrored ? ' mirrored' : ''),
      matrix = new THREE.Matrix4().makeTranslation(x, z, -y).multiply(new THREE.Matrix4().makeRotationY((turn * Math.PI) / 180));
    matrix.scale(new THREE.Vector3(1, 1, mirrored ? -k : k));
    if (sinks || more) matrix.premultiply(new THREE.Matrix4().set(1, 0, 0, 0, 0, 1, more, sinks + more * y, 0, 0, 1, 0, 0, 0, 0, 1)); // the west wing sinks towards the river
    if (mirrored) matrix.premultiply(FLIP);
    if (/^bay/.test(shape)) arcade.push([x, y, Math.cos((turn * Math.PI) / 180), Math.sin((turn * Math.PI) / 180)]);
    if (!kinds.has(key)) kinds.set(key, { shape, mirrored, places: [] });
    kinds.get(key).places.push({ x, y, r: shape.startsWith('tower') ? 13 : 0, matrix });
  }
  for (const { shape, mirrored, places } of kinds.values()) {
    const [near, mid] = ['near', 'mid'].map((level) => copies(part.getObjectByName(`${shape}__${level}`), places.length, mirrored));
    group.add(...near.list, ...mid.list);
    sets.push({ places, near, mid });
  }
  let last = null;
  return {
    group,
    ground,
    update(eye) {
      // the eye gets used to the shade: dark arches from the square, a glowing vault from within (photos 480 and 268)
      let best = 0;
      if (eye.y < 0)
        for (const [x, y, c, s] of arcade) {
          const dx = eye.x - x,
            dy = -eye.z - y,
            out = dx * c + dy * s,
            along = Math.abs(dy * c - dx * s);
          if (out > -5.5) best = Math.max(best, (1 - THREE.MathUtils.smoothstep(out, -1.5, 3)) * (1 - THREE.MathUtils.smoothstep(along, 2.3, 8)));
        }
      inside.value = best;
      if (last && last.distanceTo(eye) < 3) return;
      last = eye.clone();
      for (const { places, near, mid } of sets) {
        const close = (p) => Math.hypot(p.x - eye.x, p.y + eye.z) - p.r < NEAR;
        near.fill(places.filter(close));
        mid.fill(places.filter((p) => !close(p)));
      }
    },
    dispose() {
      group.removeFromParent();
      const seen = new Set();
      part.traverse((o) => o.isMesh && seen.add(o.geometry).add(o.material));
      ground.traverse((o) => o.isMesh && seen.add(o.geometry).add(o.material));
      for (const m of [...seen].filter((q) => q.isMaterial)) for (const k of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap']) m[k]?.dispose();
      seen.forEach((q) => q.dispose());
      sets.forEach(({ near, mid }) => [...near.list, ...mid.list].forEach((m) => m.dispose()));
    },
  };
}

// The map page (far/main.js, since 23 Dec 03:19) brings a light square and a light arch of its own; drawn over ours they fill the arcades with a flat brown vault. Returns how many it hid.
export function hideOthers(scene, ours) {
  let hidden = 0;
  for (const o of scene.children)
    if (/^(comercio|arch) far$/.test(o.name) && !ours.includes(o) && o.visible) {
      o.visible = false;
      hidden++;
    }
  return hidden;
}

// meet() moves only corners, and our edge has one every 3 to 12 m: up to 17 cm off in between. Splits every triangle with a side on a border into a fan, a corner every 1.4 m.
function dense(floor, open) {
  floor.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  floor.traverse((o) => {
    if (!o.isMesh) return;
    const g = o.geometry,
      count = g.attributes.position.count,
      old = g.index ? Array.from(g.index.array) : Array.from({ length: count }, (_, i) => i),
      at = Array.from({ length: count }, (_, i) => (v.fromBufferAttribute(g.attributes.position, i).applyMatrix4(o.matrixWorld), [v.x, -v.z])),
      on = at.map(([x, y]) => open.map(([ax, ay, bx, by]) => {
        const l = Math.hypot(bx - ax, by - ay), t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l;
        return t > -0.03 && t < l + 0.03 && Math.abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / l < 0.03;
      })),
      index = [],
      made = []; // [corner, corner, share of the second]
    for (let i = 0; i < old.length; i += 3) {
      const t = [old[i], old[i + 1], old[i + 2]],
        k = [0, 1, 2].findIndex((q) => { const [a, b] = [t[q], t[(q + 1) % 3]]; return on[a].some((yes, j) => yes && on[b][j]) && Math.hypot(at[a][0] - at[b][0], at[a][1] - at[b][1]) > 1.4; });
      if (k < 0) { index.push(...t); continue; }
      const [a, b, c] = [t[k], t[(k + 1) % 3], t[(k + 2) % 3]],
        n = Math.ceil(Math.hypot(at[a][0] - at[b][0], at[a][1] - at[b][1]) / 1.4),
        row = [a, ...Array.from({ length: n - 1 }, (_, j) => (made.push([a, b, (j + 1) / n]), count + made.length - 1)), b];
      for (let j = 0; j < n; j++) index.push(row[j], row[j + 1], c);
    }
    if (!made.length) return;
    const fresh = new THREE.BufferGeometry();
    for (const [name, p] of Object.entries(g.attributes)) {
      const q = new Float32Array((count + made.length) * p.itemSize);
      for (let i = 0; i < count; i++) for (let j = 0; j < p.itemSize; j++) q[i * p.itemSize + j] = p.getComponent(i, j);
      made.forEach(([a, b, w], i) => { for (let j = 0; j < p.itemSize; j++) q[(count + i) * p.itemSize + j] = p.getComponent(a, j) * (1 - w) + p.getComponent(b, j) * w; });
      fresh.setAttribute(name, new THREE.BufferAttribute(q, p.itemSize));
    }
    fresh.setIndex(index);
    Object.assign(fresh.userData, g.userData);
    o.geometry = fresh;
    g.dispose();
  });
}

export async function addComercio(scene, kit) {
  const [walk, cafe] = await Promise.all([new URL('./walk.json', import.meta.url), new URL('./cafe.json', import.meta.url)].map(async (u) => (await fetch(u)).json())),
    [square, terrace] = await Promise.all([addFarComercio(scene, { load: (f) => kit.load('comercio/' + f) }), kit.load('props/cafe_comercio_far.glb')]),
    floor = square.getObjectByName('floor');
  await wear(floor, WEAR);
  const [arch, king] = await Promise.all([new Arch(scene, { renderer: kit.renderer }).start(), new KingJose(scene).start()]),
    ready = async (o) => (kit.renderer && (await arch.warm(o)), o), // pictures and shaders to the graphics card before the first look, or the picture stands still for a second
    load = king.load.bind(king);
  king.load = () => load().then(ready);
  const [cx, cy, cz] = CAIS.at,
    edges = [...walk.open, [-92.74, -592.6, -65.41, -592.6]], // nobody walks out there, but one sees the 20 cm before our plain wall: they follow Rua do Comércio too
    // the height beyond our border. Our own floor lies on the line too and must not answer, or whatever loads later is never met
    outside = (...at) => {
      quiet = true;
      const [x, y, top] = at; // beside the line first, diagonally, so that no border runs along the step: exactly on it the simple city's edge face answers, up to 12 cm too low
      const g = [[0.05, 0.05], [-0.05, -0.05], [0.05, -0.05], [-0.05, 0.05], [0, 0]].reduce((g, [u, v]) => g ?? kit.ground(x + u, y + v, top), null);
      quiet = false;
      return g;
    },
    caisThere = () => Math.abs((outside(cx, cy)?.z ?? 99) - cz) < 0.05,
    heights = () => caisThere() + edges.map(([ax, ay, bx, by]) => beyond(outside, (ax + bx) / 2, (ay + by) / 2, bx - ax, by - ay)?.z.toFixed(2)).join(),
    without = [...edges.filter((q) => !CAIS.open.some((c) => c.every((v, i) => Math.abs(v - q[i]) < 0.01))), [-91.5, -803.6, -91.5, -782.5]]; // their ground begins at y -803.6, north of it lies the simple city
  square.add(terrace);
  const sides = sideWalls([...SIDES, GABLE], kit.defines),
    north = addRows(scene, [NORTH], { street: 13, windows: 13 }),
    corner = new THREE.Group(); // holds EAST, so that it can be hidden as one
  corner.userData = scene.userData;
  const east = addRows(corner, [EAST], { street: 13, windows: 13 });
  scene.add(sides, corner);
  let quiet = false,
    known = heights(),
    cais = caisThere(),
    looked = 0,
    late = false; // the rails wait for the next picture
  // what the light floor was told, corner by corner: the detailed floor takes the same, or the feet leave the ground one sees (the page hides the city below before full() asks)
  const told = new Map(),
    spot = (x, y) => x.toFixed(2) + ',' + y.toFixed(2),
    asked = new Map(), // this round's answers: more than half of the corners share a spot, and all is asked within one picture
    first = (x, y, top) => {
      const k = spot(x, y);
      if (!asked.has(k)) asked.set(k, outside(x, y, top));
      const g = asked.get(k) ?? told.get(k);
      if (g) told.set(k, g);
      return g;
    },
    again = (x, y, top) => told.get(spot(x, y)) ?? outside(x, y, top);
  const lay = (o) => (asked.clear(), meet(o, cais ? without : edges, o === floor ? first : again));
  dense(floor, edges);
  lay(floor);
  let ground = kit.floor(floor, /floor_/, KINDS), // both floors have the same corners
    near = null,
    wanted = false,
    changed = false;
  // While Cais do Sodré is missing or still loading, the simple city stops short of our south-west corner and the river shows through: our road runs on there 2.5 m, 4 cm lower
  const strip = new THREE.Mesh(new THREE.BufferGeometry());
  floor.traverse((o) => o.isMesh && /sett/.test(o.material.name) && (strip.material = o.material));
  strip.name = 'comercio strip';
  strip.receiveShadow = true;
  const fill = () => {
    const p = [];
    for (const [k, [ax, ay, bx, by]] of CAIS.open.entries()) {
      const l = Math.hypot(bx - ax, by - ay), dx = (bx - ax) / l, dy = (by - ay) / l, at = [],
        from = k === 1 ? -2.4 : 0, to = k === 2 ? l + 2.5 : l, n = Math.ceil(to - from); // on past the end of the wall, and round the corner
      for (let i = 0; i <= n; i++) {
        const t = from + ((to - from) * i) / n, u = Math.min(l, Math.max(0, t)), z = ground(ax + dx * u + dy * 0.2, ay + dy * u - dx * 0.2)?.z ?? at.at(-1)?.[1];
        if (z !== undefined) at.push([ax + dx * t, z, -ay - dy * t]);
      }
      for (let i = 1; i < at.length; i++) {
        const [a, b] = [at[i - 1], at[i]].map(([x, z, q]) => [x, z - 0.04, q]), [c, d] = [b, a].map(([x, z, q]) => [x - dy * 2.5, z, q - dx * 2.5]);
        p.push(...a, ...b, ...c, ...a, ...c, ...d);
      }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(p.flatMap((v, i) => (i % 3 ? [] : [v * 0.3125, p[i + 2] * 0.3125])), 2)); // as the road's own
    g.setAttribute('color', new THREE.Float32BufferAttribute(p.map(() => 1), 3));
    g.computeVertexNormals();
    strip.geometry.dispose();
    strip.geometry = g;
  };
  fill();
  strip.visible = !cais;
  const rails = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ name: 'comercio_rails', vertexColors: true, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }));
  rails.name = 'comercio rails';
  rails.receiveShadow = true;
  const track = () => {
    const p = [], c = [], known = new Map(), // groove and head share an edge
      z = (x, y) => { const k = spot(x, y); if (!known.has(k)) known.set(k, (ground(x, y) ?? outside(x, y))?.z); return known.get(k); };
    for (const line of TRACKS) {
      const at = line.flatMap(([ax, ay], i) => {
          if (!i) return [[ax, ay]];
          const [bx, by] = line[i - 1], n = Math.ceil(Math.hypot(ax - bx, ay - by) / 0.75);
          return Array.from({ length: n }, (_, k) => [bx + ((ax - bx) * (k + 1)) / n, by + ((ay - by) * (k + 1)) / n]);
        }),
        way = at.map((_, i) => { const [a, b] = [at[Math.max(0, i - 1)], at[Math.min(at.length - 1, i + 1)]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(a[1] - b[1]) / l, (b[0] - a[0]) / l]; }); // to the left of the line
      for (const side of [1, -1])
        for (const [e0, e1, up, tone] of [[0.408, 0.45, 0.005, [0.03, 0.028, 0.026]], [0.45, 0.505, 0.006, IRON]]) { // groove and head, as things.py
          const rim = at.map(([x, y], i) => [e0, e1].map((e) => { const q = [x + way[i][0] * e * side, y + way[i][1] * e * side], h = z(...q); return h === undefined ? null : [q[0], h + up, -q[1]]; }));
          for (let i = 1; i < rim.length; i++) {
            const [[a, b], [d, e]] = [rim[i - 1], rim[i]];
            if (!a || !b || !d || !e || Math.abs(a[1] - d[1]) > 0.15) continue;
            p.push(...(side > 0 ? [a, d, e, a, e, b] : [a, e, d, a, b, e]).flat());
            for (let k = 0; k < 6; k++) c.push(...tone);
          }
        }
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
    g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
    g.computeVertexNormals();
    rails.geometry.dispose();
    rails.geometry = g;
  };
  track();
  scene.add(strip, rails);
  return {
    ground: (x, y, top) => (quiet ? null : ground(x, y, top)),
    walls: [...walk.walls, ...cafe.walls, ...BACKS, ...SIDES.map(({ a, b, z }) => [...a, ...b, z, 5])].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })).concat(north.walls, east.walls),
    posts: [...walk.posts, ...cafe.posts].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      if (wanted) return;
      wanted = true;
      const was = known,
        n = await detailed(kit, cais ? without : edges, again);
      n.group.visible = false;
      scene.add(n.group); // before the wait: pictures that hang nowhere are thrown away by the page (black roofs)
      await ready(n.group);
      await Promise.all([north.full(eye), corner.visible && east.full(eye)]);
      if (!wanted) return n.dispose(); // sent away while it was loading
      if (known !== was) lay(n.ground); // a neighbour came or went while this was loading
      n.group.visible = true;
      near = n;
      square.visible = false;
      changed = true;
    },
    light() {
      wanted = false;
      north.light();
      east.light();
      if (!near) return;
      near.dispose();
      near = null;
      square.visible = changed = true;
    },
    update(eye) {
      const now = performance.now();
      if (late) ((late = false), track(), (changed = true)); // one picture after the floors, or both together are felt
      if (now - looked > 1000) {
        looked = now;
        const news = heights();
        if (news !== known) {
          // a street has come or gone: without this a step stays (28 cm at Rua do Ouro)
          known = news;
          cais = caisThere();
          lay(floor);
          if (near) lay(near.ground);
          ground = kit.floor(floor, /floor_/, KINDS);
          fill();
          late = changed = true;
        }
        strip.visible = !cais;
        const alone = !scene.getObjectByName('cebolas_coping');
        if (corner.visible !== alone) {
          corner.visible = alone;
          changed = true;
          if (!alone) east.light();
          else if (near) east.full(eye);
        }
      }
      const was = [arch.shown, king.shown];
      arch.update(eye);
      king.update(eye);
      near?.update(eye);
      if (north.update(eye)) changed = true;
      if (east.update(eye)) changed = true;
      if (hideOthers(scene, [square, arch.light])) changed = true; // every picture: they load on their own, at any time
      const news = changed || was[0] !== arch.shown || was[1] !== king.shown;
      changed = false;
      return news;
    },
    dispose() {
      // shortcut: the arch and the king have no dispose of their own yet; their light versions stay
      this.light();
      north.dispose();
      east.dispose();
      scene.remove(square, strip, rails, sides, corner);
      sides.traverse((o) => o.geometry?.dispose());
      strip.geometry.dispose();
      rails.geometry.dispose();
      rails.material.dispose();
      for (const o of scene.children) if (o.name === 'comercio far') o.visible = true; // the map page's own may show again
      square.traverse((o) => o.isMesh && (o.geometry.dispose(), o.material.map?.dispose(), o.material.dispose()));
    },
  };
}
