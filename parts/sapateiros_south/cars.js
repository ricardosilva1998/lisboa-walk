// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Parked cars for the Baixa's narrow streets: the finished hatchback of parts/vehicles, many copies, colours from a list, blank number plates. Places: data/cars.json, written by cars.py (also for parts/crucifixo).
import * as THREE from 'three';

const PAINT = { silver: [1, 1, 1], white: [1.25, 1.24, 1.2], black: [0.05, 0.05, 0.055], grey: [0.28, 0.29, 0.3], blue: [0.07, 0.13, 0.3], red: [0.5, 0.045, 0.04] };
const NEAR = 9, MIDDLE = 45, SHOWN = 170, FULL = 2, PLAIN = 5; // metres up to which a car is drawn in full, simpler, simplest; at most two in full (one often stands beside or behind the eye) and three simpler: 24, 7 and 1.5 thousand triangles each
// What a car mirrors: the page's picture of the sky knows no houses, and in a street 11 m wide the cars turned white in it. Only what looks steeply up finds sky, everything else a front in shade.
const narrow = (m) => { const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => key + 'parked'; m.onBeforeCompile = (s, r) => { was.call(m, s, r); const at = '#include <lights_fragment_maps>'; if (!s.fragmentShader.includes(at)) throw new Error('parked cars: three.js changed its shader');
  s.fragmentShader = s.fragmentShader.replace(at, `${at}
  { float up = smoothstep(-.1, 1., inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix).y); vec3 k = vec3(mix(.13, .5, up * up)); const vec3 grey = vec3(.2126, .7152, .0722);
    radiance = mix(vec3(dot(radiance, grey)), radiance, .4) * k;
    #ifdef USE_CLEARCOAT
      clearcoatRadiance = mix(vec3(dot(clearcoatRadiance, grey)), clearcoatRadiance, .4) * k;
    #endif
  }`); }; m.needsUpdate = true; };
const SIZE = (c) => (c[6] === 'van' ? { half: [0.98, 2.48], under: [2.3, 5.3] } : { half: [0.9, 2.05], under: [2.1, 4.5] }); // half width and half length you cannot walk through; dark patch below. The colour 'van' is the white van

/** What stops a visitor: four walls round every car, the free side on the left from a to b. car: [x, y, z, dx, dy, slope, colour], (dx, dy) = direction of travel */
export const blocks = (cars) => cars.flatMap((c) => {
  const [x, y, z, dx, dy] = c, HALF = SIZE(c).half, at = (u, v) => [x + dx * v * HALF[1] + dy * u * HALF[0], y + dy * v * HALF[1] - dx * u * HALF[0]], ring = [at(-1, -1), at(-1, 1), at(1, 1), at(1, -1)]; // clockwise
  return ring.map(([ax, ay], i) => { const [bx, by] = ring[(i + 1) % 4]; return { ax, ay, bx, by, z0: z - 1, z1: z + 1.5 }; });
});

/** Loads the car and deals it out. Returns { root, update(eye) }; the caller adds root and gives it to kit.drop, so pictures and memory stay with the place. */
const LEVEL = /_([012])(?:_\d+)?$/; // the loader calls the pieces of hatch_body_0 hatch_body_0_1, _2 ...: the first number is the level

export async function parked(kit, cars) {
  const home = cars.map(([x, y, z, dx, dy, slope]) => { const ahead = new THREE.Vector3(dx, slope, -dy).normalize(), side = new THREE.Vector3(0, 1, 0).cross(ahead).normalize(); return new THREE.Matrix4().makeBasis(side, ahead.clone().cross(side), ahead).setPosition(x, z, -y); });
  const tint = cars.map((c) => new THREE.Color().setRGB(...(PAINT[c[6]] ?? [1, 1, 1]))), at = home.map((m) => new THREE.Vector3().setFromMatrixPosition(m));
  const levels = [[], [], []];
  // the dark patch under a car: in the shade nothing else ties it to the road
  const n = 32, dark = new Uint8Array(4 * n * n); for (let i = 0; i < n * n; i++) { const u = Math.abs((i % n + 0.5) / n * 2 - 1), v = Math.abs((Math.floor(i / n) + 0.5) / n * 2 - 1), soft = (t) => { const s = Math.min(1, Math.max(0, (1 - t) / 0.35)); return s * s * (3 - 2 * s); }; dark[4 * i + 3] = 190 * soft(u) * soft(v); }
  const map = new THREE.DataTexture(dark, n, n); map.magFilter = map.minFilter = THREE.LinearFilter; map.needsUpdate = true;
  const under = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2).translate(0, 0.02, 0), new THREE.MeshBasicMaterial({ name: 'car_shade', map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), cars.length);
  // Given to kit.load as dress: copies and surfaces are changed before the page makes their shaders, spread over frames. Changed after loading, all were made again in the first picture that showed them: 850 ms, and 383 at every nearer level (23 December)
  const dress = (g) => {
    const found = []; g.updateMatrixWorld(true);
    g.traverse((o) => { if (!o.isMesh) return; let q = o; while (q && !LEVEL.test(q.name)) q = q.parent; if (!q) throw new Error(`parked cars: ${o.name} has no level`); found.push([o, +LEVEL.exec(q.name)[1], o.matrixWorld.clone(), q.name.startsWith('van_')]); });
    for (const m of new Set(found.map(([o]) => o.material))) { narrow(m); if (m.name === 'glass') m.ior = 1.5; if (m.name === 'plate' && m.map) { m.map = null; m.color.set('#dcdcd4'); } if (/glass/.test(m.name)) Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }); } // glass mirrors at full strength: parts/vehicles/NOTES.md
    g.clear();
    for (const [o, level, inside, big] of found) {
      const m = new THREE.InstancedMesh(o.geometry, o.material, cars.length); m.name = o.name; m.count = 1; m.instanceMatrix.array.fill(0); // one copy of size 0 until update(): with none the graphics card would prepare nothing
      if (o.material.name === 'paint') for (let i = 0; i < cars.length; i++) m.setColorAt(i, tint[i]);
      levels[level].push({ m, inside, big }); g.add(m);
    }
  };
  const [root, van] = await Promise.all([kit.load('vehicles/out/hatch.glb', { dress: (g) => { dress(g); g.add(under); } }), cars.some((c) => c[6] === 'van') ? kit.load('vehicles/out/van.glb', { dress }) : null]); if (van) root.add(van);
  under.castShadow = false; levels.forEach((list, level) => { for (const { m } of list) m.castShadow = level > 0 && !m.material.transparent; }); // the page lets everything solid throw a shadow
  const t = new THREE.Matrix4(), patch = new THREE.Vector3(); let last = null, state = '';
  const update = (eye) => {
    if (last && last.distanceTo(eye) < 1) return false; last = eye.clone();
    const far = at.map((p) => p.distanceTo(eye)), rank = new Map([...far.keys()].sort((a, b) => far[a] - far[b]).map((i, k) => [i, k])), deal = far.map((d, i) => d < NEAR && rank.get(i) < FULL ? 0 : d < MIDDLE && rank.get(i) < PLAIN ? 1 : d < SHOWN ? 2 : 3), key = deal.join(''); if (key === state) return false; state = key;
    levels.forEach((list, level) => { for (const { m, inside, big } of list) { m.count = 0; deal.forEach((l, i) => { if (l !== level || big !== (cars[i][6] === 'van')) return; m.setMatrixAt(m.count, t.multiplyMatrices(home[i], inside)); if (m.instanceColor) m.setColorAt(m.count, tint[i]); m.count++; }); m.visible = m.count > 0; m.boundingSphere = m.boundingBox = null; /* measured again for the copies in this level */ m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } });
    under.count = 0; deal.forEach((l, i) => { if (l < 3) under.setMatrixAt(under.count++, t.copy(home[i]).scale(patch.set(SIZE(cars[i]).under[0], 1, SIZE(cars[i]).under[1]))); }); under.boundingSphere = null; under.instanceMatrix.needsUpdate = true; return true;
  };
  return { root, update, free: () => { for (const o of [under, ...levels.flat().map((q) => q.m)]) o.dispose(); map.dispose(); } };
}
