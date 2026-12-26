// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Castelo de São Jorge for views from away (from about 100 m): walls, towers, gate bridge, flags and the hill's own trees, made by far.py. About 29,000 triangles, 6 draw calls.
//   import { addFarCastle } from '/parts/castle/far.js';  const castle = await addFarCastle(scene);      // in its place in the city; castle.visible = false hides it
// It has no ground: the city's own ground lies under it. castle.getObjectByName('trees') can stay when the near version takes over the walls.
import * as THREE from 'three';

const NOISE = `float h3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
  float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y), mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + 1.), f.x), f.y), f.z); }`;
const place = (material, fragment) => {
  material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
      vec4 atW = vec4(transformed, 1.);
      #ifdef USE_INSTANCING
        atW = instanceMatrix * atW;
      #endif
      vAt = (modelMatrix * atW).xyz;`,
    );
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vAt; ${NOISE}`).replace('#include <color_fragment>', `#include <color_fragment>\n${fragment}`)
      .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.')); // the pages push their shadows a metre or two deeper; thin walls would lie in their own shade
  };
  return material;
};

export async function addFarCastle(scene, { url = '/parts/castle/far.bin' } = {}) {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(),
    [corners, indices, trees] = new Uint32Array(data, 0, 3);
  let at = 16;
  const take = (Type, n) => {
    const a = new Type(data, at, n);
    at += a.byteLength;
    return a;
  };
  const group = new THREE.Group();
  group.name = 'castle far';
  const solid = new THREE.BufferGeometry();
  solid.setAttribute('position', new THREE.BufferAttribute(take(Float32Array, corners * 3), 3));
  solid.setAttribute('color', new THREE.BufferAttribute(paint(take(Uint8Array, corners * 4)), 4));
  solid.setIndex(new THREE.BufferAttribute(take(Uint32Array, indices), 1));
  const stone = new THREE.Mesh(
    solid,
    // patches, courses and dark water runs; they fade before they get smaller than a pixel
    place(
      new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }),
      `if (vColor.a < .5) { // the terrace wall: old grey rubble, dark growth in patches of some metres, ivy
        float px = length(fwidth(vAt)), big = n3(vAt * vec3(.16, .22, .16)) * .6 + n3(vAt * .47 + 9.) * .4, grow = smoothstep(.44, .66, big + .16 * (n3(vAt * 1.7) - .5)), run = n3(vec3(vAt.x * .9, vAt.y * .16, vAt.z * .9) + 40.);
        float ivy = smoothstep(.60, .64, n3(vAt * vec3(.11, .13, .11) + 70.) * .62 + n3(vAt * .5 + 3.) * .26 + n3(vAt * 1.9) * .16), stones = mix(.5, .55 * n3(vAt * vec3(1.6, 2.6, 1.6)) + .45 * n3(vAt * vec3(3.4, 5.5, 3.4)), 1. - smoothstep(.2, .7, px));
        diffuseColor.rgb *= mix(1.34, .50, grow) * (.86 + .28 * run) * (.55 + .9 * stones) * mix(vec3(1.), vec3(.94, 1., .92), grow);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.040, .052, .022) * (.6 + 1.0 * n3(vAt * 1.4)), .94 * ivy);
      } else if (vColor.r > .12 && vColor.r < .75) { float px = length(fwidth(vAt)), up = abs(normalize(cross(dFdx(vAt), dFdy(vAt))).y);
        float patches = n3(vAt * .35) * .6 + n3(vAt * 1.1) * .4, run = n3(vec3(vAt.x * 1.3, vAt.y * .07, vAt.z * 1.3)), grain = n3(vAt * vec3(2.2, 4., 2.2));
        diffuseColor.rgb *= mix(vec3(.72, .70, .66), vec3(1.2, 1.18, 1.14), patches) * mix(1., .62 + .6 * run, (1. - up) * .55) * mix(1., .75 + .5 * grain, 1. - smoothstep(.12, .5, px)); }`,
    ),
  );
  stone.name = 'walls';
  stone.castShadow = stone.receiveShadow = true;
  group.add(stone);

  const list = take(Float32Array, trees * 8),
    woods = new THREE.Group(),
    crowns = shapes(CROWNS),
    m = new THREE.Matrix4(),
    q = new THREE.Quaternion(),
    up = new THREE.Vector3(0, 1, 0),
    tint = new THREE.Color();
  woods.name = 'trees';
  const leaf = place(
    new THREE.MeshLambertMaterial({ vertexColors: true, map: sheet(CROWNS), alphaTest: 0.4 }),
    `vec3 plane = normalize(cross(dFdx(vAt), dFdy(vAt))); if (abs(dot(plane, normalize(vAt - cameraPosition))) < .30) discard; // a card seen from its edge is only a line
    diffuseColor.rgb *= .62 + .76 * (n3(vAt * .7) * .5 + n3(vAt * 2.1) * .5);`,
  );
  for (let kind = 0; kind < crowns.length; kind++) {
    const mine = [];
    for (let i = 0; i < trees; i++) if (list[i * 8 + 5] === kind) mine.push(i * 8);
    const mesh = new THREE.InstancedMesh(crowns[kind], leaf, mine.length);
    mine.forEach((o, i) => {
      const [x, y, z, high, wide, , turn, tone] = list.subarray(o, o + 8);
      mesh.setMatrixAt(i, m.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(up, turn), new THREE.Vector3(wide, high, wide)));
      mesh.setColorAt(i, tint.setScalar(0.78 + 0.44 * tone).multiply(new THREE.Color(1, 1, 0.8 + 0.3 * ((tone * 7) % 1))));
    });
    mesh.castShadow = true;
    mesh.userData.below = mine.map((o) => list[o + 6] > 7); // on the slope under the terrace wall
    mesh.userData.all = mesh.instanceMatrix.array.slice(); // near.js takes single trees away and gives them back
    woods.add(mesh);
  }
  group.add(woods);
  scene.add(group);
  return group;
}

// unit trees: height 1, crown radius 1, foot at 0. Order as KINDS in far.py: pine, olive, broad, cypress, small.
// Each is three upright cards and a flat one, cut out of one sheet of leaf clumps drawn here: ragged, open crowns for 14 triangles.
const CROWNS = [ // clumps fill an oval: middle height, half height, half width, clump size, colour; trunk up to `trunk`
  { y: 0.8, h: 0.17, w: 0.98, size: 0.2, colour: [54, 64, 42], trunk: 0.74 }, // umbrella pine
  { y: 0.63, h: 0.35, w: 0.93, size: 0.23, colour: [94, 102, 74], trunk: 0.4 }, // olive
  { y: 0.64, h: 0.34, w: 0.93, size: 0.22, colour: [66, 75, 50], trunk: 0.45 }, // broad
  { y: 0.52, h: 0.48, w: 0.62, size: 0.17, colour: [38, 52, 31], trunk: 0.1, narrow: true }, // cypress
  { y: 0.66, h: 0.32, w: 0.9, size: 0.25, colour: [72, 79, 56], trunk: 0.45 },
];
const WIDE = 1.15, // half width of a card, in crown radii
  CELL = 192; // pixels of the sheet for one drawing; three for each kind
// One soft crown for the trees of other pages: one metre high, one metre from the middle to the rim, foot at 0, 14 triangles, pale, so that the colour of each instance decides.
//   const { geometry, map } = softCrown();   new THREE.MeshLambertMaterial({ map, alphaTest: 0.4 })
// far/ loads this export while the page runs: keep the name and { geometry, map }, or its trees fall back to the old round ones. It paints everything below 0.27 of the height brown: keep the bare trunk there.
export function softCrown(crown = { y: 0.64, h: 0.34, w: 0.93, size: 0.22, colour: [205, 208, 196], trunk: 0.45 }) {
  return { geometry: shapes([crown])[0], map: sheet([crown]) };
}

function sheet(CROWNS) {
  const canvas = document.createElement('canvas');
  [canvas.width, canvas.height] = [CELL * 3 * CROWNS.length, 768];
  const c = canvas.getContext('2d', { willReadFrequently: true });
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const clumps = (x, y, w, h, size, colour, narrow) => {
    // first a closed dark body, then the lit clumps on it: no sky or wall shows through the middle of a crown
    c.fillStyle = `rgb(${colour.map((q) => q * 0.62).join()})`;
    c.beginPath();
    for (let i = 0; i <= 40; i++) {
      const a = (i / 40) * Math.PI * 2, r = 0.8 + (i % 40 ? 0.12 * (random() - 0.5) : 0), up = narrow ? Math.min(1, 1.15 - 0.75 * Math.max(0, -Math.sin(a))) : 1;
      c.lineTo(x + Math.cos(a) * r * w * up, y + Math.sin(a) * (narrow ? 1.15 : 1) * r * h);
    }
    c.fill();
    for (let k = 0; k < 46; k++) {
      const a = random() * 7, d = Math.sqrt(random()),
        cx = x + Math.cos(a) * d * (w - size * 0.6),
        cy = y + Math.sin(a) * d * (h - size * 0.4),
        light = 0.72 + 0.38 * (1 - (cy - (y - h)) / (2 * h)) + 0.2 * (random() - 0.5);
      for (let i = 0; i < 70; i++) {
        const t = random() * 7, r = Math.sqrt(random()) * size * (0.75 + 0.5 * random()), v = light * (0.8 + 0.4 * random());
        c.fillStyle = `rgb(${colour.map((q) => Math.min(255, q * v)).join()})`;
        c.beginPath();
        c.ellipse(cx + Math.cos(t) * r * (narrow ? 0.55 : 1), cy + Math.sin(t) * r * (narrow ? 1.4 : 0.8), 4.5, 3, random() * 3, 0, 7);
        c.fill();
      }
    }
  };
  for (let cell = 0; cell < CROWNS.length * 3; cell++) {
    const { y, h, w, size, colour, trunk, narrow } = CROWNS[(cell / 3) | 0], x = CELL * (cell + 0.5), px = CELL / 2 / WIDE, high = 512;
    c.strokeStyle = 'rgb(78,62,48)';
    c.lineCap = 'round';
    for (const [dx, wide] of [[0, 9], [-0.45, 4], [0.5, 4]]) {
      c.lineWidth = wide;
      c.beginPath();
      c.moveTo(x, high * (1 - (dx ? trunk * 0.7 : 0)));
      c.lineTo(x + dx * w * px * 0.7, high * (1 - (dx ? y : trunk)));
      c.stroke();
    }
    clumps(x, high * (1 - y), w * px, high * h, size * px, colour, narrow);
    if (cell % 3 === 0) clumps(x, 640, w * px, w * px, size * px, colour, false); // seen from above
  }
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  map.anisotropy = 4;
  return map;
}

function shapes(CROWNS) {
  return CROWNS.map(({ y }, k) => {
    const at = [], normal = [], col = [], uv = [], index = [];
    const card = (corners, uvs, both, drawing = 0) => {
      const o = at.length / 3;
      for (let i = 0; i < 4; i++) {
        const [px, py, pz] = corners[i];
        at.push(px, py, pz);
        const n = new THREE.Vector3(px * 0.8, (py - y) * 1.6 + 0.35, pz * 0.8).normalize(); // lit as a round crown, not as flat cards
        normal.push(n.x, n.y, n.z);
        col.push(1, 1, 1);
        uv.push((k * 3 + drawing + uvs[i][0]) / CROWNS.length / 3, uvs[i][1]);
      }
      index.push(o, o + 1, o + 2, o, o + 2, o + 3);
      if (both) index.push(o, o + 2, o + 1, o, o + 3, o + 2);
    };
    const UP = [[0, 1 / 3], [1, 1 / 3], [1, 1], [0, 1]];
    for (let i = 0; i < 3; i++) {
      const [a, b] = [Math.cos((i * Math.PI) / 3) * WIDE, Math.sin((i * Math.PI) / 3) * WIDE];
      card([[-a, 0, -b], [a, 0, b], [a, 1, b], [-a, 1, -b]], UP, true, i); // each card has a drawing of its own
    }
    card([[-WIDE, y, WIDE], [WIDE, y, WIDE], [WIDE, y, -WIDE], [-WIDE, y, -WIDE]], [[0, 0], [1, 0], [1, 1 / 3], [0, 1 / 3]], false);
    const out = new THREE.BufferGeometry();
    out.setAttribute('position', new THREE.Float32BufferAttribute(at, 3));
    out.setAttribute('normal', new THREE.Float32BufferAttribute(normal, 3));
    out.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    out.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    out.setIndex(index);
    return out;
  });
}
// colours are stored as seen on a screen, three.js counts with light
const paint = (bytes) => Float32Array.from(bytes, (v, i) => (i % 4 === 3 ? v / 255 : (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
