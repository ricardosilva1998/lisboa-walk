// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Convento do Carmo as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
//   far.glb stands at once and carries the walking; full() brings part.glb. Floor, walls and posts: data/walk.json, made by place.py from the finished part.glb
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { showFar } from './far.js';
import { joined as merged } from '../restauradores/near.js';
import { streetFront } from './street_front.js';

function patch(tris, rgb = [1, 1, 1]) {
  const g = new THREE.BufferGeometry(), p = tris.flat();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p.flatMap(([x, y, z]) => [x, z, -y]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(p.flatMap(([x, y]) => [(x * .868 - y * .497) / 6.1, (x * .497 + y * .868) / 6.1]), 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(p.flatMap(() => rgb), 3));
  g.computeVertexNormals();
  return g;
}

// The churchyard's south wall (face.py) in the church's own ashlar, 6.1 m to a picture as on the church. It runs along u, 7.85 degrees off the east. The sun only grazes it (4.6 degrees) and the shadow map drew
// upright stripes on it: its normals are turned just out of the sun, so it stands in sky light alone, and its relief is weaker than the church's
function yardWall(tris) {
  const g = patch(tris, [.78, .73, .65]), p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, sun = new THREE.Vector3(-.766, .643, .025), v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(n, i); const u = p.getX(i) * .9906 - p.getZ(i) * .1366, across = p.getX(i) * -.1366 - p.getZ(i) * .9906, flat = Math.abs(v.y) > .7, end = Math.abs(v.x) > .7;
    uv.setXY(i, (end ? across : u) * .164, (flat ? across : p.getY(i)) * .164);
    const lit = v.dot(sun); if (!flat && lit > 0 && lit < .2) { v.addScaledVector(sun, -(lit + .1)).normalize(); n.setXYZ(i, v.x, v.y, v.z); }
  }
  return g;
}

// The Largo's paving: small pale limestone with a net of dark bands, a white disc at each crossing and a dark ring round the fountain's steps. Read off photos 28, 12, 17 and 34, laid flat with
// their solved cameras (cache/pave_ortho.py): band 0.56 m, first long bands 3.4 m beside the fountain, disc 8 m along. Beyond some 10 m of the fountain the net simply repeats: an estimate. No bands along the church (photo 210).
function pattern(m) {
  const make = m.onBeforeCompile.bind(m), key = m.customProgramCacheKey.bind(m);
  m.customProgramCacheKey = () => 'carmo paving ' + key();
  m.onBeforeCompile = (s, r) => { make(s, r); const at = '#include <color_fragment>'; if (!s.fragmentShader.includes(at)) throw new Error('carmo: three.js changed, no color_fragment'); s.fragmentShader = s.fragmentShader.replace(at, `${at}
{ vec3 w = (vec4(-vViewPosition, 1.) - viewMatrix[3]).xyz * mat3(viewMatrix); vec2 p = vec2(w.x + 185.63, 158.12 - w.z), q = vec2(-.99063 * p.x - .13658 * p.y, .13658 * p.x - .99063 * p.y);
  vec2 e = vec2(abs(mod(q.x, 6.8) - 3.4), abs(mod(q.y + 4., 8.) - 4.)), b = e - .28; float r = length(q), c = length(e), h = max(.9 - abs(b.x - b.y), 0.) / .9, d = min(b.x, b.y) - h * h * .225;
  if (r > 5.) d = max(min(d, c - 1.), .62 - c);
  d = max(min(d, r - 3.6), -12.6 - q.x) + (diffuseColor.g - .4) * .09;      // the edge follows the stones a little
  float a = max(fwidth(d), .008), old = sin(p.x * .61 + sin(p.y * .43)) * sin(p.y * .52 + sin(p.x * .37));
  diffuseColor.rgb *= mix(vec3(1.), vec3(.19, .185, .18), 1. - smoothstep(-a, a, d)) * (1. + .07 * old) * mix(vec3(.72, .69, .64), vec3(1.), smoothstep(2.95, 3.5, r)); }`); };
  m.needsUpdate = true;
}

// jacarandas of the Largo (the city's Rossio ones, parts/trees_lamps), where the city grew its small trees. [x, y]
const TREES = [[-194.1, -165.3], [-186.4, -176], [-178.6, -171.8], [-179.4, -146.6], [-194.5, -139.2], [-185.4, -140.3], [-180.7, -134.1], [-195.5, -154.1]];
function plant(wood, ground) {
  const q = new THREE.Matrix4(), meshes = [];
  wood.traverse((o) => { if (o.isMesh) meshes.push(o); });
  for (const o of meshes) {
    o.removeFromParent();
    const shape = +o.name.match(/kerb(\d)/)[1], mine = TREES.map((p, i) => [p, i]).filter(([, i]) => i % 3 === shape), many = new THREE.InstancedMesh(o.geometry, o.material, mine.length);
    mine.forEach(([[x, y], i], n) => many.setMatrixAt(n, q.makeRotationY(i * 2.4).setPosition(x, ground(x, y, 40).z - .05, -y)));
    many.castShadow = many.receiveShadow = true; many.name = 'carmo jacaranda'; wood.add(many);
  }
}

// The same trees from afar: trunk, five limbs and some 230 small leaf cards each, one mesh, about 4,600 triangles in all. The page cuts the cards into feathers
function clumps(ground) {
  const parts = [], up = new THREE.Vector3(0, 1, 0); let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const paint = (g, colour) => { const n = g.attributes.position.count, c = new Float32Array(n * 3); for (let i = 0; i < n; i++) c.set(colour, i * 3); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; };
  const limb = (a, b, r0, r1) => { const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), 5, 1, true).toNonIndexed().translate(0, d.length() / 2, 0); return paint(g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, d.normalize())).translate(...a), [.13, .105, .08]); };
  for (const [i, [x, y]] of TREES.entries()) {
    const z = ground(x, y, 40).z, fork = new THREE.Vector3(.2 * Math.sin(i), 2.7, .2 * Math.cos(i)), heart = new THREE.Vector3(0, 4.6, 0), tree = [limb(new THREE.Vector3(0, -.2, 0), fork, .24, .17)];
    for (let k = 0; k < 12; k++) {      // twelve sprays: five at the ends of the limbs, the rest fill the crown between and above them
      const outer = k < 5, a = (outer ? k * 1.257 : k * 2.4) + i, d = outer ? 2.5 + .8 * rnd() : 1.7 * rnd(), c = new THREE.Vector3(Math.cos(a) * d, outer ? 5.2 + 1.1 * rnd() : 5.9 + 1.9 * rnd(), Math.sin(a) * d);
      if (outer) tree.push(limb(fork, c, .11, .04));
      for (let n = 0; n < 19; n++) {
        const w = rnd() * 6.283, h = 2 * rnd() - 1, r = 1.55 * Math.cbrt(rnd()), s = Math.sqrt(1 - h * h), at = new THREE.Vector3(Math.cos(w) * s * r, h * r * .6, Math.sin(w) * s * r).add(c), k_ = .5 + .5 * Math.min(1, Math.max(0, (at.y - 4.4) / 3.6)), tone = k_ * (.75 + .5 * rnd());
        const g = new THREE.PlaneGeometry(1.7, 1.05).toNonIndexed().rotateX(-1.57 + (rnd() - .5) * 1.5).rotateZ((rnd() - .5) * 1.1).rotateY(rnd() * 6.283), out = at.clone().sub(heart).normalize().add(new THREE.Vector3(0, .6, 0)).normalize(), nor = g.attributes.normal;
        for (let v = 0; v < nor.count; v++) nor.setXYZ(v, out.x, out.y, out.z);      // lit like a round crown, not card by card
        tree.push(paint(g.translate(...at), [.125 * tone, .205 * tone, .045 * tone]));
      }
    }
    for (const g of tree) parts.push(g.translate(x, z, -y));
  }
  const leaves = new THREE.MeshStandardMaterial({ name: 'carmo_far_trees', vertexColors: true, roughness: .95, side: THREE.DoubleSide, defines: { STANDARD: '', USE_UV: '' } });
  leaves.onBeforeCompile = (s) => { const at = '#include <color_fragment>'; if (!s.fragmentShader.includes(at)) throw new Error('carmo: three.js changed, no color_fragment'); s.fragmentShader = s.fragmentShader.replace(at, `${at}
  if (vColor.g > vColor.r) { float side = abs(vUv.y - .5) * 2., mid = abs(vUv.x * 2. - 1.), row = vUv.x * 8. + side * 1.3; if (side > 1. - mid * mid || (fwidth(row) < .6 && abs(fract(row) - .5) > .36 - .14 * side && side > .06)) discard; }`); };
  const m = new THREE.Mesh(mergeGeometries(parts), leaves); m.castShadow = m.receiveShadow = true; m.name = 'carmo far trees'; return m;
}

// one mesh per material (a draw call each), without the flat strip of the part itself: strip() lays that
function joined(group) {
  const strips = [];
  group.traverse((o) => { if (/^carmo_largo/.test(o.name)) strips.push(o); });
  for (const o of strips) o.removeFromParent();
  group.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  return merged(group);
}

export async function addCarmo(scene, kit) {
  const picture = async (url, space) => Object.assign(await new THREE.TextureLoader().loadAsync(url.href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const [walk, stones, relief] = await Promise.all([fetch(new URL('./data/walk.json', import.meta.url)).then((r) => r.json()), picture(new URL('./data/stones_c.webp', import.meta.url), THREE.SRGBColorSpace), picture(new URL('./data/stones_n.webp', import.meta.url), THREE.NoColorSpace)]); // stones.py
  const square = mergeGeometries([patch(walk.square), patch(walk.patch)]), edge = patch(walk.kerb, [.33, .265, .19]), wall = walk.face && yardWall(walk.face), back = walk.behind && patch(walk.behind), road = patch([...walk.road, ...walk.skirt ?? []]), floor = new THREE.Group(), laid = mergeGeometries([square, ...(walk.paved ? [patch(walk.paved)] : [])]);      // paved: the strip under the seam beside paving (skirt.py), seen but not walked on
 
  for (const [kind, tris] of Object.entries(walk.floor)) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(tris.flat().flatMap(([x, y, z]) => [x, z, -y]), 3)); floor.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: kind }))); }
  floor.add(new THREE.Mesh(square, new THREE.MeshStandardMaterial({ name: 'calcada' })));
  const uv = road.attributes.uv; for (let i = 0; i < uv.array.length; i++) uv.array[i] *= .5;      // road setts are twice as large as the pavement's stones
  const ground = kit.floor(floor, /./, Object.fromEntries(Object.keys(walk.floor).map((k) => [k, k])));
  for (const o of floor.children) { if (o.geometry !== square) o.geometry.dispose(); o.material.dispose(); }
  const lay = (group, material, ashlar) => { if (wall) { const face = Object.assign(ashlar.clone(), { name: 'carmo_yard_wall' }); face.normalScale.setScalar(.4); const w = new THREE.Mesh(wall, face);      // flatter: every bump caught the grazing sun
       w.name = 'carmo yard wall'; w.castShadow = w.receiveShadow = true; group.add(w); }
     const pale = Object.assign(material.clone(), { name: 'carmo_square', map: stones, normalMap: relief, roughness: .85 }); pale.color.setRGB(.80, .745, .65);
    if (back) { const m = new THREE.Mesh(back, Object.assign(pale.clone(), { name: 'carmo_behind' })); m.name = 'carmo behind the wall'; m.receiveShadow = true; group.add(m); }      // seen over the low wall, nobody gets there (face.py)
    pattern(pale); const m = new THREE.Mesh(laid, pale);
    m.name = 'carmo square'; m.receiveShadow = true; group.add(m);
    // the city's own kerb and the slivers of road beside it go with the ground we replace: laid again as they were
    const plain = Object.assign(material.clone(), { name: 'carmo_kerb', map: null, normalMap: null, vertexColors: true, roughness: .9 }); plain.color.setRGB(1, 1, 1); const k = new THREE.Mesh(edge, plain); k.name = 'carmo kerb'; k.receiveShadow = true; group.add(k);
    const sett = Object.assign(material.clone(), { name: 'carmo_road', map: stones, normalMap: relief, roughness: .9 }); sett.color.setRGB(.21, .19, .175); const w = new THREE.Mesh(road, sett); w.name = 'carmo road'; w.receiveShadow = true; group.add(w); };      // slivers of road and the strip under the seam (skirt.py)
  const named = (g, name) => { let found; g.traverse((o) => { if (o.isMesh && o.material.name === name) found = o.material; }); return found; };
  // dress: shapes and materials change before the page prepares them and the graphics card gets them. Afterwards everything is made a second time in the middle of the walk, and a cloned material has lost the page's shadow settings
  const [light, small] = await Promise.all([kit.load('carmo/far.glb', { dress: (g) => { const stone = named(g, 'carmo_stone'); joined(g); lay(g, stone, stone); g.add(clumps(ground)); } }), kit.load('carmo/fountain_far.glb', { dress: joined })]);
  light.add(small); scene.add(light);
  let near = null, job = 0;
  showFar(false);      // the city's own far convent (app/around.js, far/above.js), also when it arrives later
  const front = streetFront(kit.defines); scene.add(front);      // shops of the walkway house; Rua do Carmo has none for it either (its W5 begins at the next house)
  return {
    ground,
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: [...walk.posts, ...TREES.map(([x, y]) => [x, y, .35, ground(x, y, 40).z - 1, ground(x, y, 40).z + 3])].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() {
      if (near) return;
      const my = ++job, all = await Promise.all([
        kit.load('carmo/part.glb', { dress: (g) => { const paving = named(g, 'carmo_paving'), ashlar = named(g, 'carmo_ashlar'); joined(g); lay(g, paving, ashlar); } }),
        kit.load('carmo/fountain.glb', { dress: joined }),
        kit.load('carmo/trees.glb', { dress: (g) => plant(g, ground) }), // trees.mjs: only the three jacarandas of Rossio's file
      ]);
      if (my !== job) return all.forEach(kit.drop);
      const [got, fountain, wood] = all;
      got.add(fountain, wood); scene.add((near = got)); light.visible = false;
    },
    light() { job++; light.visible = true; if (near) kit.drop(near); near = null; },
    dispose() { this.light(); kit.drop(light); scene.remove(front); for (const o of front.children) { o.geometry.dispose(); o.material.dispose(); } square.dispose(); laid.dispose(); edge.dispose(); wall?.dispose(); back?.dispose(); road.dispose(); stones.dispose(); relief.dispose(); showFar(true); },
  };
}
