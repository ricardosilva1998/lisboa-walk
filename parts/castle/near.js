// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Castelo de São Jorge from close by. Loads when you come within 320 m and then takes the place of the far walls; beyond 380 m the far version is back.
//   import { addFarCastle } from '/parts/castle/far.js'; import { addNearCastle } from '/parts/castle/near.js';
//   const near = addNearCastle(scene, await addFarCastle(scene));   and once per frame:  near.follow(camera.position)
//   near.join(far);   far = what openFar() returned: its under() and indoors() then know our walks, stairs, gates and walls too
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const KINDS = ['pine', 'olive', 'broad', 'cypress', 'small'], // as in far.py
  TREES = 32, // metres: grown trees (10,000 triangles), at most MOST of them
  MOST = 20, // the yard's big oak is the nineteenth nearest; light ones (1,200) after them, at most LIGHT
  LIGHT = 110, // all within MID, or a tree 25 m away is a flat picture; none from high up, where the whole city is in the picture and takes nearly all the triangles
  MID = 65; // metres; further away stand pictures of the same trees (50)
const HEART = new THREE.Vector3(470, 90, 190);
// Eight hundred years of weather on the stone, by place, so that no picture repeats: ochre and pale lime patches of some metres, dark water runs, no two stones alike
function weather(s) {
  s.vertexShader = s.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 place; varying float flat_;')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\nplace = (modelMatrix * vec4(position, 1.)).xyz; flat_ = abs(normal.y);');
  s.fragmentShader = s.fragmentShader
    .replace(
      '#include <common>',
      `#include <common>\nvarying vec3 place; varying float flat_; float limed;
      float w1(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
      float w3(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); vec2 e = vec2(0., 1.); return mix(mix(mix(w1(i), w1(i + e.yxx), f.x), mix(w1(i + e.xyx), w1(i + e.yyx), f.x), f.y), mix(mix(w1(i + e.xxy), w1(i + e.yxy), f.x), mix(w1(i + e.xyy), w1(i + 1.), f.x), f.y), f.z); }`,
    )
    .replace(
      '#include <color_fragment>',
      `#include <color_fragment>
      { vec3 p = place + 300.; float wall = 1. - .7 * smoothstep(.5, .9, flat_), masonry = step(vMapUv.x, .625) + step(.625, vMapUv.y) * step(.625, vMapUv.x) * step(vMapUv.x, .75); // the part of wall.webp with stones in it
        float rough = w3(p * 7.), black = smoothstep(.60, .78, .6 * w3(p * .55 + 31.) + .28 * w3(p * 2.1 + 5.) + .12 * w3(p * 11.)), ochre = smoothstep(.48, .76, .5 * w3(p * .27) + .3 * w3(p * .8 + 7.) + .2 * w3(p * 2.3 + 3.)), each = w3(p * vec3(3.3, 5.2, 3.3) + 60.);
        float runs = smoothstep(.54, .80, .55 * w3(p * vec3(2.4, .22, 2.4)) + .30 * w3(p * vec3(.7, .13, .7) + 20.) + .15 * w3(p * 9.) + .10 * (w3(p * 31.) - .5));
        // old lime render: whole patches of wall are covered, single stones show through
        float coat = .62 * w3(p * .17 + 40.) + .30 * w3(p * .8 + 11.) + .16 * (rough - .5) + .10 * (w3(p * 13.) - .5) + .05 * (w3(p * 29.) - .5), gone = each + .14 * (rough - .5) + .06 * (w3(p * 24.) - .5);
        coat += .09 * (w3(p.zxy * 6.3 + 2.) - .5) + .05 * (w3(p.yzx * 17.) - .5); // the edge of the render breaks, it is no drawn curve
        limed = smoothstep(.56, .63, coat + .20 * (w3(p.yxz * 23.) - .5) + .12 * (w3(p.zyx * 57.) - .5)) * (1. - .92 * smoothstep(.615, .635, gone)) * masonry * wall;
        float rim = smoothstep(.560, .578, coat) * (1. - smoothstep(.578, .592, coat)) + step(.592, coat) * smoothstep(.612, .628, gone) * (1. - smoothstep(.632, .66, gone));
        diffuseColor.rgb *= mix(vec3(1.10, 1.08, 1.0) * (.84 + .24 * w3(p * 1.3 + 9.) + .16 * rough), vec3(1.), max(masonry, 1. - wall)); // plaster: browner, blotched
        diffuseColor.rgb *= mix(vec3(1.), mix(vec3(1.), vec3(.96, .88, .72), .45 * ochre) * vec3(1.06, 1.07, 1.08) * (1. + .14 * (each - .5)) * (.86 + .28 * w3(p * .21 + 77.)), masonry * wall);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.76, .70, .55) * (.66 + .22 * rough + .26 * w3(p * 1.7) + .22 * w3(p * 23.)), .40 * limed);
        diffuseColor.rgb *= 1. - .14 * rim * (.4 + 1.2 * w3(p * 19.)) * masonry * wall; // the broken edge of the render throws a little shade
        // from two metres: grain and small holes, finer than the picture
        float close = 1. - smoothstep(1.5, 8., length(vViewPosition));
        if (close > 0.) { vec3 r = mat3(.36, .48, -.80, -.80, .60, 0., .48, .64, .60) * p; // turned, so that the noise's own grid does not show
          diffuseColor.rgb *= 1. + close * (.16 * (w3(r * 47.) - .5) + .10 * (w3(r.zxy * 131.) - .5) - .16 * smoothstep(.66, .90, w3(r.yzx * 31.))); }
        diffuseColor.rgb *= mix(vec3(1.), vec3(.56, .55, .53), .8 * black * wall); // grey-black growth on old stone
        diffuseColor.rgb *= mix(vec3(1.), vec3(.36, .355, .335), .68 * runs * wall); }`,
    )
    .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.xy *= .75 * normalScale * (1. - .65 * limed);'));
}
// The yards and the square: sand and dust lie in drifts over the stones, trodden paths are paler, damp corners darker
function trodden(s, green) { // green: thin dry grass comes up through the gravel (photo 743)
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 spot;').replace('#include <begin_vertex>', '#include <begin_vertex>\nspot = (modelMatrix * vec4(position, 1.)).xz + 900.;');
  s.fragmentShader = s.fragmentShader
    .replace('#include <common>', `#include <common>\nvarying vec2 spot;
      float h1(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float h2(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1., 0.)), f.x), mix(h1(i + vec2(0., 1.)), h1(i + 1.), f.x), f.y); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
      { mat2 r = mat2(.8, .6, -.6, .8); vec2 a = r * spot; float n = .5 * h2(a * .16) + .3 * h2(r * a * .55) + .2 * h2(a * 2.3), low = dot(diffuseColor.rgb, vec3(.33)), dust = smoothstep(.46, .66, n + .10 * (h2(a * 9.) - .5) - .35 * (low - .35));
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.54, .45, .31) * (.88 + .24 * h2(a * 23.)), .55 * dust);
        ${green ? 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .32, .14) * (.7 + .6 * h2(a * 31.)), .45 * smoothstep(.58, .78, .6 * h2(a * .13 + 70.) + .3 * h2(a * .9 + 5.) + .2 * h2(a * 12.)));' : ''}
        diffuseColor.rgb *= .84 + .32 * h2(r * a * .09 + 40.) - .16 * smoothstep(.62, .8, h2(a * .31 + 90.)); }`);
}
// a packed model holds whole numbers and a scale on its node; the code below reads metres from the shapes themselves
export function plain(root) {
  root.updateMatrixWorld(true);
  const v = new THREE.Vector3();
  root.traverse((o) => {
    if (!o.isMesh || o.geometry.attributes.position.array instanceof Float32Array) return;
    const from = o.geometry.attributes.position, to = new Float32Array(3 * from.count);
    for (let i = 0; i < from.count; i++) v.fromBufferAttribute(from, i).applyMatrix4(o.matrixWorld).toArray(to, 3 * i);
    o.geometry.setAttribute('position', new THREE.BufferAttribute(to, 3));
    o.geometry.boundingBox = o.geometry.boundingSphere = null;
    o.userData.plain = true;
  });
  root.traverse((o) => {
    if (o.userData.plain) for (let n = o; n; n = n.parent) n.matrix.identity().decompose(n.position, n.quaternion, n.scale); // only sizes and places: packing never turns anything, so the normals stay
  });
  root.updateMatrixWorld(true);
}
export function addNearCastle(scene, far, { base = '/parts/castle/', held = false, defines } = {}) { // held: the page says when (addCastle below), not the distance
  const near = { walls: null, woods: null, ready: null, follow, join, under, inside };
  let cells = null;
  let stood = null,
    shaded = null;
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder); // online the models are packed (publish/build.py)
  function material(m, edge = 0) { // edge: leaves seen flatter than this are left out
    // leaves are matt: with normals that follow the crown any shine turns into a white veil
    if (m.alphaTest) m = new THREE.MeshLambertMaterial({ name: m.name, map: m.map, alphaTest: m.alphaTest, side: m.side, vertexColors: true }); // pictures of far trees stand there twice, once for each side
    const stone = m.name === 'castle_stone', floor = /^castle_(cobble|gravel|slabs)$/.test(m.name);
    if (defines) Object.assign((m.defines ??= {}), defines); // the page's sun shadow
    m.customProgramCacheKey = () => `castle ${stone} ${floor && m.name} ${!!m.alphaTest} ${m.side} ${edge}`; // three.js tells patched materials apart by the text of the patch, and that is the same for all of ours
    m.onBeforeCompile = (s) => {
      if (stone) weather(s);
      if (floor) trodden(s, m.name === 'castle_gravel');
      // the pages push their shadows a metre or two deeper; thin walls would lie in their own shade
      s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '.25 * directionalLightShadow.shadowBias'));
      if (m.alphaTest)
        // a spray is lit as part of its crown, from both sides alike; small in the picture it keeps its leaves
        // and some sun comes through
        s.fragmentShader = s.fragmentShader
          .replace('#include <lights_lambert_pars_fragment>', THREE.ShaderChunk.lights_lambert_pars_fragment.replace('saturate( dot( geometryNormal, directLight.direction ) )', 'saturate( ( dot( geometryNormal, directLight.direction ) + .45 ) / 1.45 )'))
          .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.'))
          .replace('#include <alphatest_fragment>', 'vec2 wide = fwidth(vMapUv) * 1024.; diffuseColor.a *= 1. + .22 * max(0., log2(max(wide.x, wide.y))); if (diffuseColor.a < .4) discard;' + (edge ? 'vec3 plane = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); if (abs(dot(plane, normalize(vViewPosition))) < ' + edge.toFixed(2) + ') discard;' : '')); // a picture seen from its edge is only a line
    };
    for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 16;
    if (m.transparent) {
      m.depthWrite = false;
      m.polygonOffset = true;
      m.polygonOffsetFactor = m.polygonOffsetUnits = -2;
    }
    return m;
  }
  async function load() {
    const [{ scene: walls }, { scene: grown }, { scene: light }] = await Promise.all(['part.glb', 'trees_near.glb', 'trees_mid.glb'].map((f) => loader.loadAsync(base + f)));
    for (const root of [walls, grown, light]) plain(root);
    walls.name = 'castle near';
    walls.traverse((o) => {
      if (!o.isMesh) return;
      o.material = material(o.material);
      o.castShadow = !o.material.transparent && !/_ground_/.test(o.name);
      o.receiveShadow = true;
    });
    near.small = walls.getObjectsByProperty('isMesh', true).filter((o) => /_(rail|plants)_/.test(o.name) && !o.name.endsWith('_soil'));
    for (const o of near.small) o.geometry.computeBoundingSphere();
    near.walls = walls;
    const woods = (near.woods = new THREE.Group());
    woods.name = 'castle trees near';
    const size = {}; // of each model as it was grown: height, half width
    const lamps = grown.getObjectByName('castle_all_lamps'); // they stand at their places already
    lamps?.removeFromParent();
    for (const [set, far_] of [[grown, false], [light, true]])
      set.traverse((o) => {
        if (!o.isMesh) return;
        const [, kind, v] = o.name.match(/_([a-z]+)_(\d)_/) ?? [];
        if (!kind) return;
        const picture = far_ && v === '2', edge = !far_ || kind === 'cypress' ? 0 : !picture ? 0.25 : kind === 'pine' ? 0 : 0.5,
          many = new THREE.InstancedMesh(o.geometry, material(o.material, edge), far_ ? 1000 : MOST);
        many.castShadow = !picture;
        many.receiveShadow = !picture; // its planes would shade each other
        if (o.material.alphaTest) {
          o.geometry.computeBoundingBox();
          const { min, max } = o.geometry.boundingBox;
          size[picture ? `${kind} far` : far_ ? `${kind} light` : `${kind}${v - 1}`] = [max.y, (max.x - min.x + max.z - min.z) / 4];
        }
        many.frustumCulled = false;
        // the camera gets only the trees in its picture, the shadow map all of them
        many.onBeforeRender = (renderer, _, camera) => {
          near.camera = camera;
          if (near.shade) renderer.shadowMap.needsUpdate = true;
          near.shade = false;
        };
        many.onBeforeShadow = () => (many.count = many.userData.all);
        many.onAfterShadow = () => (many.count = many.userData.seen);
        many.userData = { seen: 0, all: 0, set: picture ? `${kind} far` : far_ ? `${kind} light` : `${kind}${v - 1}` };
        woods.add(many);
      });
    woods.userData.size = size;
    if (!held) floors(); // in the walk floor.glb answers
    lamps?.traverse((o) => {
      if (!o.isMesh) return;
      const glass = o.material.transparent;
      if (!glass) o.material = material(o.material);
      o.castShadow = !glass;
      o.receiveShadow = true;
    });
    if (lamps) walls.add(lamps);
    scene.add(walls, woods);
    return near;
  }
  // ---------- walking: every face that is not upright, in squares of 2 m
  const at = (x, y) => Math.floor(x / 2) * 4096 + Math.floor(y / 2);
  function floors() {
    cells = new Map();
    near.walls.traverse((o) => {
      if (!o.isMesh || /_(stain|soil|flag|leaf)$|_rail_/.test(o.name)) return;
      const p = o.geometry.attributes.position.array,
        idx = o.geometry.index.array;
      for (let i = 0; i < idx.length; i += 3) {
        const [a, b, c] = [3 * idx[i], 3 * idx[i + 1], 3 * idx[i + 2]],
          [ax, ay, az, bx, by, bz, cx, cy, cz] = [p[a], -p[a + 2], p[a + 1], p[b], -p[b + 2], p[b + 1], p[c], -p[c + 2], p[c + 1]],
          d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax),
          up = d / Math.hypot((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az), d);
        if (!(Math.abs(up) > 0.1)) continue;
        const t = [ax, ay, az, bx, by, bz, cx, cy, cz, d, up];
        for (let x = Math.floor(Math.min(ax, bx, cx) / 2); x <= Math.max(ax, bx, cx) / 2; x++)
          for (let y = Math.floor(Math.min(ay, by, cy) / 2); y <= Math.max(ay, by, cy) / 2; y++) {
            const k = x * 4096 + y;
            cells.has(k) ? cells.get(k).push(t) : cells.set(k, [t]);
          }
      }
    });
  }
  function* over(x, y, crack = 0) {
    // height and slope of every face over or under this point
    for (const [ax, ay, az, bx, by, bz, cx, cy, cz, d, up] of cells?.get(at(x, y)) ?? []) {
      const v = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / d,
        w = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / d;
      const e = Math.min(0.1, 1e-4 + crack / Math.sqrt(Math.abs(d)));
      if (v > -e && w > -e && v + w < 1 + e) yield [az + v * (bz - az) + w * (cz - az), up];
    }
  }
  function under(x, y, top = Infinity) {
    // the stones are set a little uneven: nobody falls through a crack of 2 cm
    let z = -Infinity;
    if (near.walls?.visible) for (const [h, up] of over(x, y, 0.02)) if (up > 0.6 && h <= top && h > z) z = h;
    return z > -Infinity ? { z, way: null, name: 'Castelo de São Jorge', kind: 'castle' } : null;
  }
  function inside(x, y, feet) {
    // in the stone: going up from the knee, the first face met is a top
    let z = Infinity,
      top = false;
    if (near.walls?.visible) for (const [h, up] of over(x, y)) if (h > feet + 0.6 && h < z) [z, top] = [h, up > 0];
    return top;
  }
  function join(city) {
    const { under: ground, indoors } = city;
    city.under = (x, y, top) => {
      const a = ground(x, y, top),
        b = under(x, y, top);
      return b && (!a || b.z > a.z) ? b : a;
    };
    city.indoors = (x, y, feet) => indoors(x, y, feet) || inside(x, y, feet);
  }
  function follow(eye) {
    const d = held ? 0 : eye.distanceTo(HEART);
    if (d < 320) near.ready ??= load().catch((e) => (console.error('castle near:', e), null));
    if (!near.walls) return;
    near.walls.visible = d < (near.walls.visible ? 380 : 320);
    near.woods.visible = near.walls.visible;
    if (!stood || stood.distanceTo(eye) > 6 || !near.walls.visible) plant(eye);
    if (near.woods.visible) choose();
    for (const o of near.small) o.visible = eye.y < 100 && o.geometry.boundingSphere.center.distanceTo(eye) - o.geometry.boundingSphere.radius < 60; // nobody sees rails and grass from further away
  }
  // a crown squeezed or pulled too much falls apart into rags: at most 1.35 to 1, the rest is shared between height and width
  function even(s) {
    const r = s.y / s.x, k = Math.sqrt(Math.max(1, r / 1.35, 1 / (1.35 * r)));
    return r > 1 ? s.set(s.x * k, s.y / k, s.z * k) : s.set(s.x / k, s.y * k, s.z / k);
  }
  function plant(eye) {
    // the trees round you are grown ones, the others plain shapes
    if (!near.walls.visible) return void (stood = null);
    if (!shaded || shaded.distanceTo(eye) > 25) [shaded, near.shade] = [eye.clone(), true]; // other trees round you: their shadows once more
    stood = eye.clone();
    near.planted = (near.planted ?? 0) + 1;
    const m = new THREE.Matrix4(),
      at = new THREE.Vector3(),
      turn = new THREE.Quaternion(),
      size = new THREE.Vector3(),
      sets = {},
      trees = far.getObjectByName('trees').children.flatMap((plain, k) => Array.from({ length: plain.count }, (_, i) => {
        const a = plain.userData.all, d = at.fromArray(a, i * 16 + 12).distanceTo(eye);
        return { plain, kind: KINDS[k], i, d, rank: (d + (plain.userData.below?.[i] ? 30 : 0)) / Math.min(10, Math.max(4, a[i * 16 + 5])) }; // a tall tree counts before a shrub that stands nearer; the slope below the wall comes last
      }));
    trees.sort((a, b) => a.rank - b.rank);
    trees.forEach(({ plain, kind, i, d }, n) => {
      const model = kind === 'small' ? 'olive' : kind,
        set = d < TREES && n < (eye.y > 100 ? 4 : MOST) ? model + (i % 2) : d < MID && n < MOST + (eye.y > 100 ? 0 : LIGHT) ? `${model} light` : `${model} far`;
      (sets[set] ??= []).push(m.fromArray(plain.userData.all, i * 16).clone());
    });
    for (const many of near.woods.children) {
      const [high, wide] = near.woods.userData.size[many.userData.set];
      many.userData.list = (sets[many.userData.set] ?? []).map((q) => {
        q.decompose(at, turn, size);
        const ball = new THREE.Sphere(at.clone().setY(at.y + size.y / 2), Math.hypot(size.x, size.y / 2) + 2);
        return { m: new THREE.Matrix4().compose(at, turn, even(size.set(size.x / wide, size.y / high, size.z / wide))), ball };
      });
      many.userData.key = null;
    }
  }
  const view = new THREE.Frustum(),
    eyes = new THREE.Matrix4();
  function choose() {
    // trees in the picture come first in each list
    if (near.camera) view.setFromProjectionMatrix(eyes.multiplyMatrices(near.camera.projectionMatrix, near.camera.matrixWorldInverse));
    for (const many of near.woods.children) {
      const { list, key } = many.userData,
        seen = list.map((t) => !near.camera || view.intersectsSphere(t.ball)),
        now = seen.map(Number).join('');
      if (now === key) continue;
      [...list.filter((_, i) => seen[i]), ...list.filter((_, i) => !seen[i])].forEach((t, i) => many.setMatrixAt(i, t.m));
      many.instanceMatrix.needsUpdate = true;
      Object.assign(many.userData, { key: now, all: list.length, seen: (many.count = seen.filter(Boolean).length) });
    }
  }
  // the far castle stands exactly while the near one does not: the walk also hides a resting place without telling it (app/places.js)
  for (const name of ['walls', 'trees']) Object.defineProperty(far.getObjectByName(name), 'visible', { configurable: true, get: () => !near.walls?.visible, set() {} });
  near.load = () => load();
  near.away = () => {
    // back to the far castle, its trees too
    if (!near.walls) return;
    near.walls.visible = near.woods.visible = false;
    stood = null;
  };
  return near;
}

// the earth in the gaps looks like the gravel beside it: its picture lies flat on the ground, on upright sides it stands. Worked out here, packing drops what the model's own plain material does not use
function gravelled(earth, walls) {
  let gravel = null;
  walls.traverse((o) => o.isMesh && o.material.name === 'castle_gravel' && (gravel ??= o.material));
  if (!gravel) return;
  earth.traverse((o) => {
    if (!o.isMesh || o.material === gravel) return;
    const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry;
    g.computeVertexNormals();
    const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(2 * p.count);
    for (let i = 0; i < p.count; i++) uv.set(Math.abs(n.getY(i)) > 0.5 ? [p.getX(i) / 4, -p.getZ(i) / 4] : [(Math.abs(n.getX(i)) > Math.abs(n.getZ(i)) ? p.getZ(i) : p.getX(i)) / 4, p.getY(i) / 4], 2 * i);
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    o.geometry = g;
    o.material = gravel;
    o.receiveShadow = true;
  });
}
// ---------- as a place of the shared walk: /city/?places=castle. The far castle stands there already (app/around.js);
// this gives its floors and walls, and puts the near castle in its place when the visitor comes close.
export async function addCastle(scene, kit) {
  const [floor, hill, earth, { walls, posts }] = await Promise.all([kit.load('castle/floor.glb'), kit.load('castle/light.glb'), kit.load('castle/patch.glb'), fetch('/parts/castle/walls.json').then((r) => r.json())]);
  scene.add(hill); // the simple city's ground is gone inside our outline
  plain(earth); // before it hangs in the page: plain() sets everything above it to zero
  earth.visible = false;
  scene.add(earth); // strips the near castle leaves bare
  const ground = kit.floor(floor, /castle_floor/); // never put into the scene
  let near = null,
    up = false;
  const far = () => scene.getObjectByName('castle far');
  return {
    ground,
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r]) => ({ x, y, r })),
    async full() {
      for (let i = 0; !far() && i < 100; i++) await new Promise((r) => setTimeout(r, 100)); // it comes on its own
      near ??= addNearCastle(scene, far(), { held: true, defines: kit.defines });
      near.ready ??= near.load();
      await near.ready;
      if (!near.walls) throw Error('no near castle');
      if (!up) gravelled(earth, near.walls);
      up = true;
      hill.visible = false;
      earth.visible = true;
    },
    light() {
      up = false;
      hill.visible = true;
      earth.visible = false;
      near?.away();
    },
    update(eye) {
      if (!up) return false;
      const before = near.planted;
      near.follow(eye);
      return near.planted !== before; // other grown trees: their shadows once more
    },
    dispose() {
      up = false;
      near?.away();
      for (const root of [near?.walls, near?.woods])
        root?.traverse((o) => {
          o.geometry?.dispose();
          o.material?.map?.dispose();
          o.material?.normalMap?.dispose();
          o.material?.dispose();
        });
      near = null;
    },
  };
}
