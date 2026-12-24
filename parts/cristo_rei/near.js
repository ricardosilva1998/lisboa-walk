// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Cristo Rei from close by, with finer ground round it. Loads within 300 m and then takes the place of the far monument: far.js gets a hole of 900 m. Beyond 380 m the far one is back.
//   import { addFarCristoRei } from '/parts/cristo_rei/far.js'; import { addNearCristoRei } from '/parts/cristo_rei/near.js';
//   const near = addNearCristoRei(scene, await addFarCristoRei(scene));   and once per frame:  if (near.follow(camera.position)) redraw the shadow map
//   near.join(far);   far = what openFar() returned: its under() and indoors() then know our ground, steps, walls and platform too
// In the walk (app/places.js) it is a place: place.json and addCristoRei at the end of this file.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { ROCK, WEATHER } from './far.js';

const HEART = new THREE.Vector3(-3853.1, 0, 2850.9), // CENTRE in shape.py
  TURN = THREE.MathUtils.degToRad(-18.1), // the front looks to true north
  ROUND = 900, // metres, as in shape.py: so far reaches round.bin, the ground, houses and trees made by around.py
  CLOSE = 30, // metres: trees with all their leaves
  GROWN = 130, // metres: their light versions; round crowns on a trunk beyond
  SMOOTH = 280, // metres: finer crowns
  KINDS = ['olive', 'broad', 'pine', 'small', 'palm'], // as in around.py
  SIZE = { olive_0: [3.48, 1.85], olive_1: [4.05, 2.3], broad: [9.1, 4.46], pine: [10.84, 5.3], palm: [6.3, 3.8] }, // height and crown radius of the models in woods.glb
  TINT = [0x74806a, 0x5c7034, 0x47593a, 0x6d7d3a, 0x66793a], // the crowns
  MANY = { near: 160, mid: 700 }, // most copies of one model
  BASE = { foot: 103.9, top: 180.9, wide: 11.87, slim: 8.32, gate: 2.5, door: 12.05, chapel: 121 }, // as in shape.py; between the pillars you can walk up to the doors
  PILGRIMS = [[-31, -175.4, 34, -165], [-1.3, -165, 4.3, -162.4], [-31.1, -188.6, -21.5, -175.4], [24.5, -188.6, 33.9, -175.4]], // the pilgrims' house in our own frame, build.py centre()
  DECK = 165; // height from which the inside of the platform can be seen
const NOISE = `float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float bumps(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + 1.), f.x), f.y); }
  float bumps3(vec3 p) { float z = floor(p.z), f = p.z - z; return mix(bumps(p.xy + z * vec2(37.3, 17.9)), bumps(p.xy + (z + 1.) * vec2(37.3, 17.9)), f * f * (3. - 2. * f)); }`;
export function addNearCristoRei(scene, far, { base = '/parts/cristo_rei/', kit = null } = {}) {
  const Matt = kit ? THREE.MeshStandardMaterial : THREE.MeshLambertMaterial, // the walk knows its soft sun only in standard materials
    matt = (o = {}) => { const m = new Matt(kit ? { roughness: 1, ...o } : o); if (kit) Object.assign(m.defines, kit.defines); return m; };
  const near = { group: new THREE.Group(), deck: new THREE.Group(), saints: new THREE.Group(), ready: null, deckReady: null, saintsReady: null, follow, join },
    loader = new GLTFLoader();
  near.group.name = 'cristo rei near';
  near.deck.name = 'cristo rei platform';
  near.saints.name = 'cristo rei evangelists';
  near.group.visible = near.deck.visible = near.saints.visible = false;
  scene.add(near.group, near.deck, near.saints);
  async function model(file, group) {
    const place = (g) => { g.position.copy(HEART); g.rotation.y = TURN; };
    // dress: in its place before the walk measures how far each picture is. Moved afterwards, platform and evangelists counted as 5 km away and stayed coarse
    const part = kit ? await kit.load('cristo_rei/' + file, { dress: place }) : (await loader.loadAsync(base + file)).scene;
    if (!kit) place(part);
    part.traverse((o) => {
      if (!o.isMesh) return;
      o.castShadow = o.receiveShadow = true;
      // the pages push their shadows a metre or two deeper; thin walls and bars would lie in their own shade
      if (!kit && !o.material.userData.uneven) o.material.onBeforeCompile = (s) => {
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.'));
      };
      if (!kit) for (const t of [o.material.map, o.material.normalMap]) if (t) t.anisotropy = 8;
      if (o.material.name.startsWith('cristo_stone') && !o.material.userData.uneven) {
        // one picture of 4 m on an 80 m pylon shows its repeat: large soft patches over it
        const m = o.material,
          first = m.onBeforeCompile,
          key = m.customProgramCacheKey.bind(m);
        m.userData.uneven = true;
        m.onBeforeCompile = (s, r) => {
          first.call(m, s, r);
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSpot, vFace;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = position; vFace = normal;');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vSpot, vFace; ${NOISE} ${WEATHER}`).replace('#include <map_fragment>', `#include <map_fragment>
            float spotPx = length(fwidth(vSpot)); if (vSpot.y < 180.95) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.42, .385, .33), .55 * smoothstep(.02, .10, spotPx)); // the pebbles melt into one tone from some way off`).replace('#include <color_fragment>', `#include <color_fragment>
            diffuseColor.rgb *= .80 + .26 * bumps3(vSpot * .19) + .14 * bumps3(vSpot * .53 + 7.); if (vSpot.y < 180.95) diffuseColor.rgb *= weather(vSpot, vFace, spotPx);`).replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.xy *= normalScale * (1. - .75 * smoothstep(.02, .10, length(fwidth(vSpot))));'));
        };
        m.customProgramCacheKey = () => key() + ' uneven';
        m.needsUpdate = true; // the walk has compiled it once already, plain
      }
      if (/_grass/.test(o.name)) {
        // one even green otherwise: dry and trodden patches, darker clumps, thin and earthy along the edges
        const was = o.material;
        o.material = was.clone();
        o.material.defines = { ...was.defines };
        o.material.onBeforeCompile = (s, r) => {
          was.onBeforeCompile?.call(o.material, s, r);
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSpot;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = position;');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vSpot; ${NOISE}`).replace('#include <color_fragment>', `#include <color_fragment>
            vec2 lawnAt = vSpot.xz; float away = length(lawnAt), broad = bumps(lawnAt / 8.), patchy = bumps(lawnAt / 2.4 + 5.), tuft = bumps(lawnAt / .45 + 9.);
            float rim = away < 48. ? min(min(away - 22.1, 47. - away), abs(min(abs(lawnAt.x), abs(lawnAt.y)) - 2.9)) : min(min(-lawnAt.y - 54., 84. + lawnAt.y), 11. + (-lawnAt.y - 54.) * .1333 - abs(lawnAt.x));
            float fray = bumps(lawnAt / 1.3 + 40.) * bumps(lawnAt / 5. + 8.) * 3.2 + .35 * tuft; // worn back by feet, here a hand wide, there a metre
            float bare = 1. - smoothstep(-.12, .16, rim - fray * .62 + .08), dryness = smoothstep(.38, .68, broad * .55 + patchy * .3 + tuft * .15), mud = smoothstep(.66, .8, patchy * .7 + tuft * .3);
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.24, .205, .085) * (.65 + .7 * tuft), dryness * .6);
            diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.20, .155, .095) * (.75 + .5 * tuft), max(bare * .85, mud * .6)); diffuseColor.rgb *= .68 + .42 * patchy + .22 * tuft;`);
        };
        o.material.customProgramCacheKey = () => was.customProgramCacheKey() + ' lawn';
      }
      if (/^ground_(brick|plain)/.test(o.name)) {
        // the lawn's edge: earth and tufts of grass come over kerb and paving
        const was = o.material;
        o.material = was.clone();
        o.material.defines = { ...was.defines };
        o.material.onBeforeCompile = (s, r) => {
          was.onBeforeCompile?.call(o.material, s, r);
          s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSpot, vFace;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = position; vFace = normal;');
          s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vSpot, vFace; ${NOISE}`).replace('#include <color_fragment>', `#include <color_fragment>
            { vec2 p = vSpot.xz; float away = length(p), side = min(abs(p.x), abs(p.y)), half_ = p.y > 30. && abs(p.x) < 6. ? 3.15 : 3.65, off = away > 46.9 ? away - 47. : side < half_ ? half_ - side : away < 22.3 ? 22.25 - away : .0; // metres from the grass
              float spread = bumps(p / 1.1 + 3.) * bumps(p / 3.7 + 17.) * 1.9 + .25 * bumps(p * 5.) , soil = smoothstep(.10, -.10, off - spread * .8), tuft = smoothstep(.04, -.04, off - spread * .42 + .12 * bumps(p * 11.)) * smoothstep(.42, .58, bumps(p * 3.1 + 60.));
              if (vFace.y > .4 && vSpot.y < 103.6 && (abs(p.x) > 7.8 || abs(p.y - 28.) > 8.8)) { diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.21, .165, .105) * (.7 + .6 * bumps(p * 13.)), soil * .72); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .135, .045) * (.55 + .9 * bumps(p * 24.)), tuft * .85); } }`);
        };
        o.material.customProgramCacheKey = () => was.customProgramCacheKey() + ' edge';
      }
      if (/^fence/.test(o.name)) {
        // bars of 16 mm: thicker from afar, or the railing would vanish
        const was = o.material;
        o.material = was.clone();
        o.material.defines = { ...was.defines };
        o.material.onBeforeCompile = (s, r) => {
          was.onBeforeCompile?.call(o.material, s, r);
          s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n transformed += normal * min(.016, max(0., -(modelViewMatrix * vec4(position, 1.)).z * .0004 - .006));');
        };
        o.material.customProgramCacheKey = () => was.customProgramCacheKey() + ' fence';
      }
    });
    group.add(part);
    if (!laid.has(file)) floors(part, 0, TURN); // the walk may load a file again
    laid.add(file);
    return part;
  }
  // ---------- ground, houses and trees around, made by around.py; axes of the project, not turned
  const laid = new Set(),
    pictures = [], // the ground's, from the middle outwards
    woods = [],
    trees = []; // place, ground, height, crown radius, kind
  let stood = null;
  async function surroundings() {
    const answer = await fetch(base + 'round.bin');
    if (!answer.ok) throw new Error(`round.bin: ${answer.status}`);
    const data = await answer.arrayBuffer(),
      [corners, indices, walls, crowns] = new Uint32Array(data, 0, 4);
    let from = 16;
    const next = (Kind, n) => ((from += n * Kind.BYTES_PER_ELEMENT), new Kind(data, from - n * Kind.BYTES_PER_ELEMENT, n));
    pictures.push(new THREE.Texture(), new THREE.Texture(), new THREE.Texture());
    const [inner, middle, outer] = pictures;
    for (const t of pictures) {
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      t.flipY = false;
    }
    const land = new THREE.BufferGeometry();
    land.setAttribute('position', new THREE.BufferAttribute(next(Float32Array, corners * 3), 3));
    land.setIndex(new THREE.BufferAttribute(next(Uint32Array, indices), 1));
    land.computeVertexNormals();
    const soil = matt();
    soil.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, { inner: { value: inner }, middle: { value: middle }, outer: { value: outer }, bank: { value: far.userData.picture } });
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vAt; uniform sampler2D inner, middle, outer, bank; ${NOISE} ${ROCK}`).replace(
        '#include <color_fragment>',
        `vec2 a = vec2(vAt.x, -vAt.z); vec3 wide = texture2D(outer, a / ${2 * (ROUND + 14)}. + .5).rgb; // the row at the bottom of the pictures is the south
        float far = max(abs(a.x), abs(a.y)); wide = mix(texture2D(middle, a / 840. + .5).rgb, wide, smoothstep(380., 415., far)); diffuseColor.rgb = mix(texture2D(inner, a / 240. + .5).rgb, wide, smoothstep(108., 118., far));
        vec3 slant = normalize(cross(dFdx(vAt), dFdy(vAt))); vec2 onBank = vec2(vAt.x + 1231.9, 624.1 - vAt.z) / vec2(2650., 1078.75); // BOX in far.py
        float wild = smoothstep(.985, .94, abs(slant.y) + .03 * (bumps(a / 9.) - .5)) * smoothstep(105., 135., far) * step(0., onBank.x) * step(onBank.x, 1.) * step(0., onBank.y) * step(onBank.y, 1.); vec3 seen = texture2D(bank, onBank, soften(slant)).rgb;
        if (wild > 0.) diffuseColor.rgb = mix(diffuseColor.rgb, hill(vAt, slant, length(fwidth(vAt)), seen), wild); // slopes wear the far version's scrub and rock
        float grey = diffuseColor.b / max(diffuseColor.r, .01), sharp = (1. - smoothstep(.06, .4, length(fwidth(a)))) * smoothstep(.58, .66, grey) * (1. - smoothstep(.85, .92, grey)) * (1. - smoothstep(104., 112., far));
        if (sharp > 0.) { float g = diffuseColor.g, lies = smoothstep(.285, .335, g + .11 * (bumps(a * 1.9) - .5) + .11 * (bumps(a * 7.) - .5) + .09 * (bumps(a * 27.) - .5)); diffuseColor.rgb *= mix(1., clamp(mix(.235, .385, lies) / g, .72, 1.4), sharp); } // the picture's soft gravel gets a grainy edge: it lies there or it does not
        float px = length(fwidth(a)), fine = 1. - smoothstep(.02, .2, px); if (fine > 0.) diffuseColor.rgb *= 1. + fine * (.5 * bumps(a * 41.) + .26 * bumps(a * 11.) + .16 * bumps(a * 2.3) - .46);
        float grit = 1. - smoothstep(.008, .05, px); if (grit > 0. && far < 170. && diffuseColor.g < diffuseColor.r * 1.02) { vec2 g = a * 19., c = floor(g), q = fract(g) - .5 - .5 * vec2(hash2(c) - .5, hash2(c + 7.) - .5); float s = hash2(c + 3.), heap = far < 110. ? smoothstep(.24, .40, diffuseColor.g) : 1., stone = smoothstep(.30 * s + .04, .30 * s, length(q)) * step(.85 - .5 * heap, s); // loose stones with their small shade
          diffuseColor.rgb *= mix(1., mix(mix(1., .62, smoothstep(.36 * s + .1, .30 * s, length(q + vec2(.12, .1))) * step(.85 - .5 * heap, s)), .8 + .75 * hash2(c + 5.), stone), grit); }
        float near = 1. - smoothstep(.02, .12, px); if (near > 0. && far < 170.) for (int i = 0; i < 2; i++) { vec2 g = a * (i == 0 ? 2.6 : 4.3) + float(i) * 17.3, c = floor(g), q = fract(g) - .5 - .6 * vec2(hash2(c + 1.) - .5, hash2(c + 9.) - .5); float t = 6.3 * hash2(c + 4.); q = mat2(cos(t), sin(t), -sin(t), cos(t)) * q; // fallen olive and plane leaves, thicker in some places
          float some = step(1. - .38 * smoothstep(.45, .8, bumps(a * .23 + 3.)), hash2(c + 2.)); diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(.20, .12, .045), vec3(.13, .125, .04), hash2(c + 6.)), near * some * smoothstep(1., .75, length(q / vec2(.13, .05)))); }`,
      );
    };
    const field = new THREE.Mesh(land, soil);
    field.name = 'cristo rei around';
    const block = new THREE.BufferGeometry();
    block.setAttribute('position', new THREE.BufferAttribute(next(Float32Array, walls * 3), 3));
    block.setAttribute('uv', new THREE.BufferAttribute(next(Float32Array, walls * 2), 2)); // metres along the wall and up
    const tone = next(Uint8Array, walls * 4);
    block.setAttribute('color', new THREE.BufferAttribute(Float32Array.from(tone, (v, i) => (i % 4 === 3 ? v / 255 : (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)), 4)); // 4th value: 1 wall with windows, .5 wall, 0 roof
    block.computeVertexNormals();
    const paint = matt({ vertexColors: true });
    paint.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt; varying vec2 vWall;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt = position; vWall = uv;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vAt; varying vec2 vWall; ${NOISE}`).replace(
        '#include <color_fragment>',
        `diffuseColor.rgb *= vColor.rgb; float px = length(fwidth(vAt)) * .7;
        if (vColor.a > .75) { vec2 q = vWall / vec2(3.1, 2.95), c = fract(q), n = floor(q); float w = px / 3.;
          float open = smoothstep(.29 - w, .29 + w, c.x) * smoothstep(.71 + w, .71 - w, c.x) * smoothstep(.36 - w, .36 + w, c.y) * smoothstep(.82 + w, .82 - w, c.y), some = hash2(n + floor(vAt.xz / 40.));
          diffuseColor.rgb = mix(diffuseColor.rgb, some < .35 ? vec3(.42, .41, .38) : vec3(.05, .06, .07) * (.6 + some), open * .9); diffuseColor.rgb *= 1. - .10 * smoothstep(.05 + w, .0, c.y); }
        else if (vColor.a < .25) diffuseColor.rgb *= mix(1., .84 + .3 * bumps(vAt.xz * 1.7) , .7) * (1. - .14 * step(.5, fract((vAt.x + vAt.z) * 1.6)) * (1. - smoothstep(.1, .5, px)));
        diffuseColor.rgb *= .93 + .14 * bumps(vec2(vAt.x + vAt.z, vAt.y) * .5); diffuseColor.a = 1.;`,
      );
    };
    const houses = new THREE.Mesh(block, paint);
    houses.name = 'cristo rei houses';
    field.receiveShadow = houses.castShadow = houses.receiveShadow = true;
    const place = next(Float32Array, crowns * 3),
      size = next(Float32Array, crowns * 3);
    for (let i = 0; i < crowns; i++) trees.push([...place.subarray(3 * i, 3 * i + 3), ...size.subarray(3 * i, 3 * i + 3)]);
    for (const o of [field, houses]) {
      o.position.copy(HEART);
      near.group.add(o);
    }
    floors(field, 46, 0);
    floors(houses, 0, 0);
    return { field, houses };
  }
  async function paintGround() {
    await Promise.all(['round_in.webp', 'round_mid.webp', 'round_out.webp'].map(async (f, i) => {
      const t = pictures[i],
        { image } = await new THREE.TextureLoader().loadAsync(base + f);
      t.image = image;
      t.needsUpdate = true;
    }));
  }
  async function grow() {
    // woods.py's trees near and light, and plain round ones for far away
    const many = (shape, m, data) => {
      const o = new THREE.InstancedMesh(shape, m, data.crown ? trees.length : MANY[data.level]);
      Object.assign(o.userData, data);
      o.position.copy(HEART);
      o.castShadow = o.receiveShadow = true;
      o.frustumCulled = false;
      o.count = 0;
      woods.push(o);
    };
    const leafy = matt();
    leafy.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt, vPos;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvPos = position; vAt = position * vec3(length(instanceMatrix[0].xyz), length(instanceMatrix[1].xyz), length(instanceMatrix[2].xyz));');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vAt, vPos; ${NOISE}`).replace(
        '#include <color_fragment>',
        `#include <color_fragment>
        float px = length(fwidth(vAt)), leaf = .3 * bumps3(vAt * 6.) + .7 * bumps3(vAt * 15. + 9.), tuft = bumps3(vAt * 1.9);
        if (vPos.y < -.86 && length(vPos.xz) < .1) diffuseColor.rgb = vec3(.10, .085, .07); else {
        leaf = mix(leaf, .5, smoothstep(.05, .3, px)); if (abs(dot(normalize(vNormal), normalize(vViewPosition))) < .9 * leaf + .34 * tuft) discard; // a ragged edge
        diffuseColor.rgb *= (.3 + 1.1 * leaf) * (.75 + .5 * tuft) * (.5 + .62 * smoothstep(-.6, .75, vPos.y)) * (.62 + .42 * smoothstep(.3, .85, length(vPos))); }`,
      );
    };
    const crown = (lumps, detail) => {
      // a handful of leafy lumps round a middle, not one ball
      const parts = [];
      for (let k = 0; k < lumps; k++) {
        const a = k * 2.4, up = k ? -0.42 + (1.05 * k) / lumps : 0.05, out = k ? 0.56 * Math.sqrt(1 - up * up * 0.8) : 0, size = k ? 0.42 + 0.1 * Math.sin(k * 5.1) : 0.62,
          g = new THREE.IcosahedronGeometry(size, detail).translate(out * Math.cos(a), up, out * Math.sin(a)),
          p = g.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const v = new THREE.Vector3().fromBufferAttribute(p, i), n = v.clone().normalize(), s = 1 + 0.09 * Math.sin(9 * v.x + 7 * v.z) * Math.cos(8 * v.y);
          p.setXYZ(i, v.x * s, v.y * s, v.z * s);
          const own = new THREE.Vector3(v.x - out * Math.cos(a), v.y - up, v.z - out * Math.sin(a)).normalize().lerp(n, 0.35).normalize();
          g.attributes.normal.setXYZ(i, own.x, own.y, own.z);
        }
        parts.push(g);
      }
      return mergeGeometries([...parts, new THREE.CylinderGeometry(0.05, 0.075, 0.9, 5, 1, true).translate(0, -1.05, 0).toNonIndexed()]); // with its trunk
    };
    many(crown(7, 1), leafy, { crown: true, smooth: true });
    many(crown(6, 0), leafy, { crown: true });
    const set = kit ? await kit.load('cristo_rei/woods.glb') : (await loader.loadAsync(base + 'woods.glb')).scene;
    set.traverse((o) => {
      const [, kind, v, level] = o.name.match(/^(olive|broad|pine|palm)_(\d)_(near|mid)_/) ?? [];
      if (!kind || !o.isMesh) return;
      let m = o.material;
      const leaf = m.alphaTest > 0;
      if (kit) return void many(o.geometry, m, { kind, level, odd: +v }); // the walk lights leaves itself
      if (leaf) m = matt({ map: m.map, alphaTest: m.alphaTest, side: THREE.DoubleSide, vertexColors: true, color: new THREE.Color(...(kind === 'olive' ? [0.62, 0.72, 0.54] : [0.72, 0.74, 0.85])) }); // brighter: light also comes through leaves
      m.customProgramCacheKey = () => `cristo tree ${leaf}`;
      m.onBeforeCompile = (s) => {
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.'));
        if (leaf)
          s.fragmentShader = s.fragmentShader
            .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.'))
            .replace('#include <alphatest_fragment>', 'vec2 wide = fwidth(vMapUv) * 1024.; diffuseColor.a *= 1. + .4 * max(0., log2(max(wide.x, wide.y))); if (diffuseColor.a < .4) discard;');
      };
      many(o.geometry, m, { kind, level, odd: +v });
    });
    near.group.traverse((o) => {
      const list = o.userData.olives; // from build.py: x, y, ground, height in our own frame
      if (list) for (let i = 0; i < list.length; i += 4) trees.push([list[i] * cos - list[i + 1] * sin, list[i + 2], -(list[i] * sin + list[i + 1] * cos), Math.max(2.9, list[i + 3] * 1.15), Math.max(2.9, list[i + 3] * 1.15) * 0.48, 0]); // the scan's 2 m grid misses their tops
    });
    for (const o of woods.slice(0, 2)) o.instanceMatrix = new THREE.InstancedBufferAttribute(new Float32Array(trees.length * 16), 16);
    near.group.add(...woods);
  }
  const size = (kind, odd) => SIZE[kind === 'olive' ? `olive_${odd}` : kind === 'small' ? `olive_${odd}` : kind];
  function plant(eye) {
    if (stood && stood.distanceTo(eye) < 5) return false;
    stood = eye.clone();
    const e = stood.clone().sub(HEART),
      m = new THREE.Matrix4(),
      tint = new THREE.Color();
    for (const o of woods) o.count = 0;
    trees.forEach(([x, y, z, h, r, kindex], i) => {
      const kind = KINDS[kindex],
        d = Math.hypot(x - e.x, y - e.y, z - e.z),
        [high, wide] = size(kind, i % 2),
        turn = i * 2.4;
      for (const o of woods) {
        const { crown, smooth, odd } = o.userData,
          model = kind === 'small' ? 'olive' : kind; // bushes on the slopes: small olives
        if (crown ? d < GROWN || !smooth !== d >= SMOOTH : o.userData.kind !== model || o.userData.level !== (d < CLOSE ? 'near' : d < GROWN ? 'mid' : '') || (model === 'olive' && odd !== i % 2) || o.count >= o.instanceMatrix.count) continue;
        m.makeRotationY(turn);
        if (crown) m.scale(new THREE.Vector3(r, h * 0.4, r)).setPosition(x, y + h * 0.6, z);
        else m.scale(new THREE.Vector3(r / wide, h / high, r / wide)).setPosition(x, y, z);
        if (crown) o.setColorAt(o.count, tint.setHex(TINT[kindex]).multiplyScalar(0.8 + 0.4 * ((i * 0.618) % 1)));
        o.setMatrixAt(o.count++, m);
      }
    });
    for (const o of woods) {
      o.instanceMatrix.needsUpdate = true;
      if (o.instanceColor) o.instanceColor.needsUpdate = true;
    }
    return true;
  }
  // ---------- walking: ground, steps, the platform's floor and the roofs around, in squares of 4 m
  const cells = new Map(),
    cos = Math.cos(TURN),
    sin = Math.sin(TURN),
    SIDE = 4;
  function floors(part, hole, turn) {
    const [c, s] = [Math.cos(turn), Math.sin(turn)];
    part.traverse((o) => {
      if (!o.isMesh || !/^ground_|^lawncross_(grass|cobble)|^doors_slabs|^base_slabs|^deck_slabs|rei (around|houses|far)/.test(o.name)) return;
      const p = o.geometry.attributes.position.array,
        idx = o.geometry.index?.array,
        roof = / houses/.test(o.name),
        kind = /grass/.test(o.name)  ? 'grass' : / /.test(o.name) ? 'asphalt' : 'calcada',
        n = idx?.length ?? p.length / 3;
      for (let i = 0; i < n; i += 3) {
        const [[ax, ay, az], [bx, by, bz], [cx, cy, cz]] = [0, 1, 2].map((k) => {
            const v = 3 * (idx ? idx[i + k] : i + k);
            return [p[v] * c + p[v + 2] * s, p[v] * s - p[v + 2] * c, p[v + 1]];
          }),
          d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
        if (!(d > 0.5 * Math.hypot((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az), d))) continue; // too steep to stand on, or a ceiling
        if (Math.max(Math.hypot(ax, ay), Math.hypot(bx, by), Math.hypot(cx, cy)) < hole) continue; // lies under our own ground
        const t = [ax, ay, az, bx, by, bz, cx, cy, cz, d, roof, kind];
        for (let x = Math.floor(Math.min(ax, bx, cx) / SIDE); x <= Math.max(ax, bx, cx) / SIDE; x++)
          for (let y = Math.floor(Math.min(ay, by, cy) / SIDE); y <= Math.max(ay, by, cy) / SIDE; y++) {
            const k = x * 4096 + y;
            cells.has(k) ? cells.get(k).push(t) : cells.set(k, [t]);
          }
      }
    });
  }
  function highest(X, Y, top, roofs, found) {
    const [x, y] = [X - HEART.x, Y + HEART.z];
    let z = -Infinity;
    if (kit || near.group.visible)
      for (const t of cells.get(Math.floor(x / SIDE) * 4096 + Math.floor(y / SIDE)) ?? []) {
        const [ax, ay, az, bx, by, bz, cx, cy, cz, d, roof] = t;
        if (roof && !roofs) continue;
        const v = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / d,
          w = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / d,
          h = az + v * (bz - az) + w * (cz - az);
        if (v > -1e-4 && w > -1e-4 && v + w < 1.0001 && h <= top && h > z) (z = h), found && (found.t = t);
      }
    return z;
  }
  function under(X, Y, top = Infinity) {
    const z = highest(X, Y, top, true);
    return z > -Infinity ? { z, way: null, name: 'Cristo Rei', kind: 'monument' } : null;
  }
  const own = (x, y) => [x * cos + y * sin, y * cos - x * sin];
  function inside(X, Y, feet) {
    // the houses around; the four pillars, and between them the walls round the doors
    if (!near.group.visible) return false;
    const [dx, dy] = [X - HEART.x, Y + HEART.z];
    const [px, py] = own(dx, dy);
    if (feet < 111 && PILGRIMS.some(([x0, y0, x1, y1]) => px > x0 && px < x1 && py > y0 && py < y1)) return true;
    if (Math.hypot(dx, dy) > 40) return highest(X, Y, Infinity, true) > Math.max(highest(X, Y, Infinity, false), feet) + 1.5;
    if (feet < BASE.foot - 3 || feet > BASE.top - 5) return false;
    const [x, y] = own(dx, dy).map(Math.abs);
    if (feet < BASE.foot + 3 && Math.abs(x - 12.9) + Math.abs(y - 12.9) < 0.72) return true; // plinths of the evangelists
    const half = BASE.wide + ((BASE.slim - BASE.wide) * (feet - BASE.foot)) / (BASE.top - BASE.foot),
      [small, big] = [Math.min(x, y), Math.max(x, y)];
    return big < half && !(small < BASE.gate && (big > BASE.door || feet > BASE.chapel));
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
  const once = (...parts) => Promise.all(parts).then(() => true, (e) => (console.error('cristo rei near:', e), false));
  let there = false,
    up = false,
    here = false;
  function follow(eye) {
    // true: something came or went, a shadow map that is drawn only once must be drawn again
    const d = Math.hypot(eye.x - HEART.x, eye.z - HEART.z);
    if (d < 300) near.ready ??= once(model('part.glb', near.group), surroundings().then(paintGround))
        .then((ok) => (there = ok))
        .then((ok) => ok && grow().then(() => (stood = null), console.error));
    if (d < 60 && eye.y > DECK) near.deckReady ??= once(model('deck.glb', near.deck)).then((ok) => (up = ok));
    if (d < 120 && eye.y < DECK) near.saintsReady ??= once(model('saints.glb', near.saints)).then((ok) => (here = ok));
    const shown = there && d < (near.group.visible ? 380 : 300),
      deck = shown && up && d < 60 && eye.y > DECK - 5,
      four = shown && here && d < 170 && eye.y < DECK,
      planted = shown && woods.length > 0 && plant(eye),
      changed = planted || shown !== near.group.visible || deck !== near.deck.visible || four !== near.saints.visible;
    near.group.visible = shown;
    near.deck.visible = deck;
    near.saints.visible = four;
    far.userData.hole.value = shown ? ROUND : 0;
    far.castShadow = !shown;
    return changed;
  }
  // the pieces the walk needs, see addCristoRei
  return Object.assign(near, { model, surroundings, paintGround, grow, floors, highest, plant, pictures, woods, again: () => (stood = null) });
}

// ---------- the same as a place of the walk (form: parts/sky/NOTES.md). The light version is the far monument, which the page shows anyway
export async function addCristoRei(scene, kit) {
  const far = scene.getObjectByName('cristo rei far');
  if (!far) throw new Error('cristo rei: the far version is not there yet'); // the page tries again
  const near = addNearCristoRei(scene, far, { kit }),
    { field, houses } = await near.surroundings();
  near.floors(far, ROUND, 0); // the bank beyond our own ground
  let real = [],
    wanted = 0,
    busy = null,
    grown = false,
    changed = false;
  const files = { deck: null, saints: null },
    show = (on) => {
      near.group.visible = on;
      Object.assign(far.userData.hole, { value: on ? ROUND : 0 });
      changed = true;
    };
  function ground(X, Y, top = Infinity) {
    const found = {},
      z = near.highest(X, Y, top, true, found);
    if (z === -Infinity) return null;
    const [ax, ay, az, bx, by, bz, cx, cy, cz, d, , kind] = found.t,
      u = bz - az,
      v = cz - az;
    return { z, sx: (u * (cy - ay) - v * (by - ay)) / d, sy: (v * (bx - ax) - u * (cx - ax)) / d, kind };
  }
  async function extra(name) {
    // the platform's inside and the evangelists: only for who comes that close
    const mine = wanted;
    files[name] = 'loading';
    try {
      const part = await near.model(name + '.glb', near[name]);
      if (mine === wanted && real.length) (files[name] = part), (changed = true);
      else kit.drop(part);
    } catch (e) {
      console.error('cristo rei:', e);
      files[name] = 'failed';
    }
  }
  const lift = addLift(() => files.deck?.isObject3D || (files.deck ?? extra('deck'), false));
  return {
    ground,
    walls: [...monumentWalls(), ...houseWalls(houses.geometry)],
    posts: [],
    async full() {
      const mine = ++wanted;
      await busy;
      busy = Promise.all([near.model('part.glb', near.group), near.paintGround()]);
      const [part] = await busy.finally(() => (busy = null));
      if (mine !== wanted) return kit.drop(part);
      real = [part];
      if (!grown) await near.grow();
      grown = true;
      near.again();
      show(true);
    },
    light() {
      wanted++;
      show(false);
      for (const n of ['deck', 'saints']) {
        if (files[n]?.isObject3D) kit.drop(files[n]);
        files[n] = null;
        near[n].visible = false;
      }
      real.forEach(kit.drop);
      real = [];
      for (const t of near.pictures) t.dispose();
    },
    update(eye) {
      lift.look(eye, near.group.visible);
      if (!near.group.visible) return changed && !(changed = false);
      const d = Math.hypot(eye.x - HEART.x, eye.z - HEART.z);
      for (const [n, at] of [['deck', d < 60 && eye.y > DECK], ['saints', d < 150 && eye.y < DECK]]) {
        if (at) files[n] ?? extra(n);
        const on = at && !!files[n]?.isObject3D;
        if (near[n].visible !== on) (near[n].visible = on), (changed = true);
      }
      if (near.woods.length && near.plant(eye)) changed = true;
      return changed && !(changed = false);
    },
    dispose() {
      this.light();
      lift.end();
      for (const o of [field, houses, ...near.woods]) o.geometry.dispose(), o.material.dispose(), o.dispose?.();
      for (const g of [near.group, near.deck, near.saints]) g.removeFromParent();
    },
  };
}
// The lift inside the pillars, as a game does it: E (or a tap) at one of the four doors takes you up to the platform, E anywhere up there takes you down again, so nobody is ever stuck
function addLift(ready) {
  const UP = BASE.top - 1.05, // the visitors' floor, FLOOR in shape.py
    c = Math.cos(TURN),
    s = Math.sin(TURN),
    out = (x, y) => [HEART.x + x * c - y * s, -HEART.z + x * s + y * c],
    host = document.createElement('div'),
    root = host.attachShadow({ mode: 'open' });
  // look of the car's messages, drive/hud.js
  root.innerHTML = `<style>
    button { position: fixed; left: 50%; bottom: 12%; translate: -50%; z-index: 9; border: 0; background: #101315e6; color: #f5f4ef; padding: 10px 18px; font: 500 22px/1.2 "Avenir Next Condensed", "Roboto Condensed", Bahnschrift, "Arial Narrow", sans-serif-condensed, sans-serif; cursor: pointer }
    button[hidden] { display: none } kbd { font: inherit; font-weight: 700; display: inline-block; padding: 0 .5em; background: #f5f4ef; color: #101315; border-radius: 2px; margin-right: 6px }
    i { position: fixed; inset: 0; z-index: 8; background: #000; opacity: 0; pointer-events: none; transition: opacity .35s } i.on { opacity: 1 }
  </style><i></i><button type="button" tabindex="-1" hidden></button>`;
  document.body.append(host);
  const [cover, button] = [root.querySelector('i'), root.querySelector('button')],
    wait = (ms) => new Promise((r) => setTimeout(r, ms));
  let spot = null, // 'up': at a door, 'down': on the platform
    side = [0, 1],
    riding = false;
  async function ride() {
    const walk = globalThis.walk;
    if (riding || !spot || !walk?.land || walk.paused || walk.car?.inside) return;
    riding = true;
    button.hidden = true;
    const up = spot === 'up',
      [a, b] = side;
    try {
      cover.className = 'on';
      await wait(400);
      const floor = up ? UP : BASE.foot,
        [x, y] = up ? out(1, 6.2) : out(a * 14.5, b * 14.5),
        [u, v] = up ? out(120, 900) : out(a * 60, b * 60), // up: over the river to the city
        there = () => (!up || ready()) && Math.abs((walk.ground(x, y, floor + 1)?.z ?? -99) - floor) < 1; // never set anyone down where no floor is
      for (let i = 0; !there() && i < 100; i++) await wait(100);
      if (there() && !walk.paused && !walk.car?.inside) walk.land({ x, y, z: floor + 1, look: [u, v, up ? 95 : floor + 1.6] });
      await wait(250);
    } finally {
      cover.className = '';
      spot = null; // asked again with the next picture
      riding = false;
    }
  }
  const key = (e) => e.code === 'KeyE' && !e.repeat && spot && ride();
  addEventListener('keydown', key);
  button.addEventListener('click', ride);
  return {
    look(eye, open) {
      if (riding) return;
      let now = null;
      if (eye && globalThis.walk?.land && !globalThis.walk.paused && !globalThis.walk.car?.inside) {
        const X = eye.x - HEART.x,
          Y = HEART.z - eye.z,
          x = X * c + Y * s,
          y = Y * c - X * s,
          far = Math.max(Math.abs(x), Math.abs(y)),
          off = Math.min(Math.abs(x), Math.abs(y)),
          feet = eye.y - 1.62;
        if (open && far < 13.6 && far > 11 && off < BASE.gate && Math.abs(feet - BASE.foot) < 2) now = 'up';
        else if (Math.abs(feet - UP) < 1 && far < BASE.slim) now = 'down';
        if (now === 'up') side = Math.abs(x) > Math.abs(y) ? [Math.sign(x), 0] : [0, Math.sign(y)];
        if (now === 'up') ready(); // load it while they stand at the door
      }
      if (now === spot) return;
      spot = now;
      button.hidden = !now;
      if (now) button.innerHTML = `<kbd>E</kbd>${now === 'up' ? 'Lift to the platform' : 'Lift down'}`;
    },
    end() {
      removeEventListener('keydown', key);
      host.remove();
    },
  };
}
// { ax, ay, bx, by, z0, z1 } in the city's metres, the free side on the left from a to b
function monumentWalls() {
  const c = Math.cos(TURN),
    s = Math.sin(TURN),
    out = (x, y) => [HEART.x + x * c - y * s, -HEART.z + x * s + y * c],
    list = [],
    ring = (points, z0, z1) => points.forEach((p, i) => { const [[ax, ay], [bx, by]] = [out(...p), out(...points[(i + 1) % points.length])]; list.push({ ax, ay, bx, by, z0, z1 }); }),
    { wide: w, gate: g, door: d, foot, chapel } = BASE,
    quarter = [[-w, w], [-g, w], [-g, d], [g, d], [g, w]]; // clockwise, along the north side with the way in to the door
  ring([0, 1, 2, 3].flatMap((k) => quarter.map(([x, y]) => [[x, y], [y, -x], [-x, -y], [-y, x]][k])), foot - 4, chapel);
  const [parapet, table, floor] = [BASE.slim - 0.8, 4.7, BASE.top - 1.05]; // on the platform: inside the railing, round the table
  ring([[-parapet, -parapet], [parapet, -parapet], [parapet, parapet], [-parapet, parapet]], floor - 0.5, floor + 3);
  ring([[-table, table], [table, table], [table, -table], [-table, -table]], floor - 0.5, floor + 3);
  ring([[5.8, 6.6], [6.9, 6.6], [6.9, 1.6], [5.8, 1.6]], floor - 0.5, floor + 1.2); // the desk, deck() in build.py
  for (const [x, y] of [[1, 1], [1, -1], [-1, -1], [-1, 1]]) ring([[-1, 0], [0, 1], [1, 0], [0, -1]].map(([a, b]) => [x * 12.9 + 0.72 * a, y * 12.9 + 0.72 * b]), foot - 1, foot + 3);
  for (const [x0, y0, x1, y1] of PILGRIMS) ring([[x0, y1], [x1, y1], [x1, y0], [x0, y0]], 96, 111);
  return list;
}
function houseWalls({ attributes: { position: { array: p }, color: { array: tone } } }) {
  const list = [];
  for (let i = 0; i < p.length / 3; i += 3) {
    if (tone[4 * i + 3] < 0.25) continue; // a roof
    const q = [0, 1, 2].map((k) => [HEART.x + p[3 * (i + k)], -HEART.z - p[3 * (i + k) + 2], p[3 * (i + k) + 1]]),
      [z0, z1] = [Math.min(...q.map((v) => v[2])), Math.max(...q.map((v) => v[2]))],
      [a, b] = q.map((v, k) => [v, q[(k + 1) % 3]]).reduce((m, e) => (Math.hypot(e[0][0] - e[1][0], e[0][1] - e[1][1]) > Math.hypot(m[0][0] - m[1][0], m[0][1] - m[1][1]) ? e : m)),
      up = (q[1][0] - q[0][0]) * (q[2][2] - q[0][2]) - (q[1][2] - q[0][2]) * (q[2][0] - q[0][0]), // the normal's y, and x below: where the wall looks
      nx = (q[1][1] - q[0][1]) * (q[2][2] - q[0][2]) - (q[1][2] - q[0][2]) * (q[2][1] - q[0][1]);
    const left = -(b[1] - a[1]) * nx + (b[0] - a[0]) * -up > 0,
      [m, n] = left ? [a, b] : [b, a];
    const w = { ax: m[0], ay: m[1], bx: n[0], by: n[1], z0, z1 },
      last = list.at(-1);
    if (!last || Math.hypot(last.ax - w.ax, last.ay - w.ay, last.bx - w.bx, last.by - w.by) > 0.01) list.push(w); // two triangles make one wall
  }
  return list;
}
