// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Cristo Rei with the south bank from the laser scan, for views from far away (from about 250 m): two draw calls (land with monument, trees), made by far.py.
//   import { addFarCristoRei } from '/parts/cristo_rei/far.js';  const cristo = await addFarCristoRei(scene);      // in its place in the city; cristo.visible = false hides it
// Works with any light, fog and shadow map of three.js. Our metres: x east, y north, z up are x, -z, y here. The outline of the bank is BANK in shape.py: inside it the backdrop of far/ must be hidden.
import * as THREE from 'three';
// Both versions wear these, near.js imports them; hash2 and bumps have to stand before them. Lengths in metres, y is the height of the project.
export const WEATHER = `vec3 weather(vec3 p, vec3 n, float px) { // concrete pylons: pours, boards, rain streaks from the top, damp foot. p, n in the monument's own axes
    float side = abs(n.x) > abs(n.z) ? p.z : p.x, s = side + 40. * step(0., n.x + n.z) + 17. * step(abs(n.z), abs(n.x)), down = max(0., 180.9 - p.y), up = p.y - 103.9;
    float pour = p.y / 2.06 + .03 * bumps(vec2(s * .7, 3.)), lift = floor(pour), at = fract(pour), sharp = 1. - smoothstep(.03, .22, px), mild = 1. - smoothstep(.25, .9, px);
    float tone = .90 + .17 * hash2(vec2(lift, 5.)) * mild + .085 * (1. - mild);
    vec2 b = vec2(s / .19, lift); float board = hash2(floor(b)), gap = abs(fract(b.x) - .5);
    tone *= 1. + sharp * (.15 * (board - .5) - .16 * smoothstep(.43, .5, gap) * step(.35, hash2(floor(b + .5) + 9.))); // some joints between boards let the grout through
    tone *= 1. - mild * .20 * smoothstep(.035 + px * .3, 0., min(at, 1. - at)) * (.4 + .6 * bumps(vec2(s * .5, lift * 7.)));
    float thin = mix(bumps(vec2(s * 4.6, p.y / 17.)), .5, smoothstep(.1, .5, px)), broad = bumps(vec2(s * 1.25 + 31., p.y / 46.)), wide = bumps(vec2(s * .33 + 3., p.y / 60.));
    float reach = 12. + 66. * bumps(vec2(s * .62 + 11., .5)) , run = (1. - smoothstep(reach * .35, reach, down)) * smoothstep(.34, .72, broad * .55 + thin * .25 + wide * .2);
    float edge = exp(-down / 5.) * (.5 + .5 * bumps(vec2(s * 1.9, p.y / 3.))), pale = smoothstep(.62, .85, bumps(vec2(s * 2.3 + 70., p.y / 30.))) * smoothstep(75., 20., down);
    float damp = 1. - smoothstep(0., 3.5 + 9. * bumps(vec2(s * .55, 2.)) + 2. * thin, up);
    vec3 c = vec3(tone) * mix(vec3(1.), vec3(.50, .49, .47), run * .78) * mix(vec3(1.), vec3(.55, .54, .52), edge * .8) * mix(vec3(1.), vec3(1.16, 1.14, 1.09), pale * .5);
    return c * mix(vec3(1.), vec3(.60, .60, .53), damp * .85) * (.93 + .14 * bumps(vec2(s * .21, p.y * .13)));
  }`,
  ROCK = `vec4 rock(vec3 p, vec3 n, float px) { // yellow sandstone and grey marl in uneven beds with ledges, cracks and rubble. rgb linear, a: how deep in shade
    float a = p.x * .8 + p.z * .6, tilt = p.y + .035 * a + 1.5 * bumps(vec2(a / 34., p.y / 30.)) + .35 * bumps(vec2(a / 4.5, p.y / 3.)), bed = tilt / 1.55, n1 = floor(bed), f = fract(bed);
    float hard = hash2(vec2(n1, 3.)), k = 1. - smoothstep(.25, 1.1, px), m = 1. - smoothstep(.9, 3., px), thick = .16 + .3 * hash2(vec2(n1, 8.));
    float bed2 = tilt / .37, n2 = floor(bed2), f2 = fract(bed2), joint = a / (1.1 + 1.9 * hard) + n1 * .37 + .3 * bumps(vec2(a, p.y) * .9), c = abs(fract(joint) - .5);
    vec3 col = mix(vec3(.43, .325, .175), vec3(.29, .245, .17), smoothstep(.35, .75, hash2(vec2(n1, 1.)))); col = mix(col, vec3(.52, .42, .255), smoothstep(.72, .95, hard));
    float grit = bumps(vec2(a, p.y) * 7.) * .5 + bumps(vec2(a, p.y) * 19.) * .5, blot = bumps(vec2(a / 3.1, p.y / 1.9));
    float shade = m * .42 * smoothstep(thick, 0., f) * (.35 + .65 * hard) + k * (.24 * smoothstep(.3, 0., f2) * hash2(vec2(n2, 4.)) + .45 * smoothstep(.455, .497, c) * step(.4, hash2(vec2(floor(joint + .5), n1))));
    shade += .16 * (blot - .4) + k * .5 * (grit - .5); return vec4(col * (1. + m * .16 * smoothstep(.75, 1., f)), clamp(shade, -.25, .75));
  }
  float soften(vec3 up) { return 3.2 * smoothstep(.82, .5, abs(up.y)); } // mip bias of the picture on a steep face
  vec3 hill(vec3 p, vec3 up, float px, vec3 seen) { // the painted picture from above with leaves and stones finer than its dots. seen: its colour here
    float green = smoothstep(-.01, .02, seen.g - seen.r * .86), a = mix(bumps(vec2(p.x + p.z * .35, p.y * 1.5 + p.z * .8) / 1.5), .5, smoothstep(.8, 2.2, px)), b = mix(bumps(vec2(p.x + p.z * .35 - .4, p.y * 1.5 + p.z * .8 + .8) / 1.5), .5, smoothstep(.8, 2.2, px));
    float ragged = .09 * (bumps(vec2(p.x + p.z, p.y * 2.4) / 2.6) - .5) + .05 * (bumps(vec2(p.x + p.z, p.y * 2.) * 1.3) - .5), bare = (1. - green) * smoothstep(.10, .15, seen.r - seen.b + ragged) * smoothstep(.985, .93, abs(up.y)) * (1. - smoothstep(1.2, 4., px));
    float steep = smoothstep(.82, .5, abs(up.y)) * (1. - smoothstep(1.2, 4., px)); // the dots from above run down such a face: clumps drawn from the side break them
    vec2 side = vec2(dot(p.xz, normalize(vec2(-up.z, up.x) + 1e-5)), p.y * 1.35); seen *= 1. + steep * (.55 * (bumps(side / 2.3) - .5) + .4 * (bumps(side / .8 + 17.) - .5));
    vec4 stone = rock(p, up, px); return mix(seen * vec3(.92, .9, .92) * (1. + green * (.5 * (a - .5) + clamp((a - b) * 1.1, -.35, .4))), mix(seen, stone.rgb, .8) * .94 * (1. - 1.4 * stone.a), bare);
  }`;
export async function addFarCristoRei(scene, { url = '/parts/cristo_rei/far.bin' } = {}) {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(),
    [corners, indices, trees, photo] = new Uint32Array(data, 0, 4),
    shape = new THREE.BufferGeometry(),
    colour = new Float32Array(corners * 4);
  // colours are stored as seen on a screen, three.js counts with light
  new Uint8Array(data, 16 + corners * 12, corners * 4).forEach((v, i) => (colour[i] = (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  shape.setAttribute('position', new THREE.BufferAttribute(new Float32Array(data, 16, corners * 3), 3));
  shape.setAttribute('color', new THREE.BufferAttribute(colour, 4));
  shape.setIndex(new THREE.BufferAttribute(new Uint32Array(data, 16 + corners * 16, indices), 1));
  shape.computeVertexNormals(); // the walls of the base share no corners, so they stay flat
  const material = new THREE.MeshLambertMaterial({ vertexColors: true });
  // the bank from above, painted by far.py; the shader adds leaves and stones finer than its dots
  let at = 16 + corners * 16 + indices * 4;
  const plants = new Float32Array(data, at, trees * 6);
  at += trees * 24;
  const picture = new THREE.Texture(await createImageBitmap(new Blob([new Uint8Array(data, at, photo)], { type: 'image/webp' }), { colorSpaceConversion: 'none' }));
  Object.assign(picture, { colorSpace: THREE.SRGBColorSpace, flipY: false, anisotropy: 8, needsUpdate: true });
  const hole = { value: 0 }, // near.js takes the monument and its ground away up to this many metres from the middle
    tower = { value: 0 }; // 1: the monument itself stays in that hole
  material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, { hole, tower, picture: { value: picture } });
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vAt;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt = position;');
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>\nvarying vec3 vAt; uniform float hole, tower; uniform sampler2D picture;
        float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float bumps(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + 1.), f.x), f.y); }
        const mat3 OWN = mat3(.95052, 0., -.31068, 0., 1., 0., .31068, 0., .95052); // the monument's own axes, turned 18.1 degrees
        ${WEATHER} ${ROCK}`,
      )
      .replace(
        '#include <color_fragment>',
        `if (length(vAt.xz) < hole && (tower < .5 || length(vAt.xz) > 17.5 || vAt.y < 103.6)) discard;
        float px = length(fwidth(vAt));
        if (vColor.a > .8) {
          vec3 up = normalize(cross(dFdx(vAt), dFdy(vAt))), seen = texture2D(picture, vec2(vAt.x + 1231.9, 624.1 - vAt.z) / vec2(2650., 1078.75), soften(up)).rgb; // BOX in far.py
          diffuseColor.rgb = hill(vAt, up, px, seen); }
        else { diffuseColor.rgb *= vColor.rgb;
          if (vColor.a < .1 && vAt.y < 180.9) { vec3 n = normalize(cross(dFdx(vAt), dFdy(vAt))); diffuseColor.rgb *= weather(OWN * vAt, OWN * n, px); }
          if (vColor.a > .1 && vColor.b > vColor.r * .55) { vec2 q = fract(vec2((vAt.x + vAt.z) / 3.4, vAt.y / 3.)); diffuseColor.rgb *= 1. - .62 * step(.32, q.x) * step(q.x, .68) * step(.34, q.y) * step(q.y, .8) * (1. - smoothstep(.8, 2.5, px)); } }
        float fine = 1. - smoothstep(.03, .25, px); if (fine > 0.) diffuseColor.rgb *= 1. + fine * (.30 * bumps(vAt.xz * 23.) + .16 * bumps(vAt.xz * 2.3 + 7.) + .12 * bumps(vAt.xz * .4) - .29); // grain of asphalt and earth underfoot`,
      );
  };
  const mesh = new THREE.Mesh(shape, material);
  mesh.name = 'cristo rei far';
  Object.assign(mesh.userData, { hole, tower, picture });
  mesh.position.set(-3853.1, 0, 2850.9);
  mesh.castShadow = mesh.receiveShadow = true;
  mesh.add(foliage(plants, hole));
  scene.add(mesh);
  southLand(scene.getObjectByName('far: land beyond the map')?.material);
  return mesh;
}
// The made-up land beyond the map (far/tiles.js) keeps its shape. South of the river it gets other colours: low towns with dull roofs, fields in strips, pine woods, and it goes into the same haze sooner (haze: far/tiles.js).
function southLand(m) {
  if (!m || m.userData.south) return;
  m.userData.south = true;
  const first = m.onBeforeCompile,
    key = m.customProgramCacheKey();
  m.onBeforeCompile = (s, r) => {
    first.call(m, s, r);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSouth;').replace('#include <project_vertex>', 'vSouth = position;\n#include <project_vertex>');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vSouth;
        float southHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float southBumps(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(southHash(i), southHash(i + vec2(1, 0)), f.x), mix(southHash(i + vec2(0, 1)), southHash(i + 1.), f.x), f.y); }
        vec3 southColour(vec2 p, float px) {
          vec2 w = p + 90. * vec2(southBumps(p / 310.), southBumps(p / 310. + 40.)), area = floor(w / 620.); float turn = southHash(area) * 3.14, seen = 1. - smoothstep(60., 220., px);
          vec2 q = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * w, strip = floor(q / vec2(75., 190.)); float kind = southHash(strip + area * 7.);
          vec3 field = kind < .4 ? vec3(.215, .185, .105) : kind < .7 ? vec3(.135, .145, .07) : kind < .87 ? vec3(.175, .145, .095) : vec3(.095, .125, .05); field = mix(vec3(.15, .155, .078), field, seen);
          vec2 e = abs(fract(q / vec2(75., 190.)) - .5) * vec2(75., 190.); field = mix(field, vec3(.065, .08, .038), .7 * max(step(36. - southBumps(p / 9.) * 3., e.x), step(92., e.y)) * (1. - smoothstep(4., 20., px))); // hedges
          vec3 wood = vec3(.052, .07, .034) * (.8 + .5 * mix(southBumps(p / 13.), .5, smoothstep(6., 20., px)));
          float near_ = 1. - smoothstep(3., 13., px); vec2 h = q / vec2(13., 17.), c = floor(h), f = abs(fract(h) - .5); float tone = southHash(c + 5.);
          vec3 mean = mix(vec3(.165, .135, .108), vec3(.20, .18, .148), southBumps(p / 160.)), roof = tone < .5 ? mix(vec3(.225, .125, .085), vec3(.255, .165, .12), tone * 2.) : tone < .78 ? vec3(.27, .255, .225) : vec3(.085, .10, .05);
          roof *= .82 + .3 * step(.5, fract(h.x)); roof = mix(roof, vec3(.15, .145, .13), max(step(.38, f.y), step(.36, f.x) * step(.4, southHash(c + 11.)))); vec3 town = mix(mean, roof, near_ * .8);
          float close = smoothstep(9000., 1500., length(p - vec2(-2400., 3300.))), built = southBumps(p / 1700. + 3.) * .50 + southBumps(p / 520. + 8.) * .38 + southBumps(p / 120.) * .12 + .11 * close, trees = southBumps(p / 760. + 21.) * .6 + southBumps(p / 210. + 4.) * .4;
          return mix(mix(field, wood, smoothstep(.56, .64, trees)), town, smoothstep(.61, .70, built) * .92); }`)
      .replace('#include <alphamap_fragment>', `bool south = vSouth.z > 800.; // all of the south bank: the line lies in the river. At 2300 it cut the bank at Trafaria in two, and from the viewpoints the pale half looked like water
         if (south) diffuseColor.rgb = southColour(vSouth.xz, length(fwidth(vSouth)));\n#include <alphamap_fragment>`)
      .replace('#include <opaque_fragment>', `#ifdef USE_FOG
        if (south) outgoingLight = mix(outgoingLight, haze, 1. - exp(-pow(distance(vSouth, cameraPosition) / 19000., 1.5)));
        #endif\n#include <opaque_fragment>`);
  };
  m.customProgramCacheKey = () => key + ' south';
  m.needsUpdate = true;
}
// The scrub on the slopes stays when near.js has the ground, its own trees are few there.
// Trees and scrub: one upright card each, turned to the eye, cut to a leafy outline. No shadows: they are too small and the picture under them is dark already.
const LEAVES = [0x5b6147, 0x44532a, 0x33432a, 0x474c2c, 0x55622f]; // kinds as in around.py
function foliage(plants, hole) {
  const n = plants.length / 6,
    card = new THREE.InstancedBufferGeometry(),
    tint = new Float32Array(n * 3),
    c = new THREE.Color();
  card.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-0.5, 0, 0, 0.5, 0, 0, 0.5, 1, 0, -0.5, 1, 0]), 3));
  card.setAttribute('normal', new THREE.BufferAttribute(new Float32Array([0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0]), 3));
  card.setIndex([0, 1, 2, 0, 2, 3]);
  card.instanceCount = n;
  for (let i = 0; i < n; i++) {
    const dry = plants[6 * i + 5] === 3 && (i * 0.618) % 1 > 0.8; // reed and dry bushes
    c.setHex(dry ? 0x857a4e : LEAVES[plants[6 * i + 5]]).multiplyScalar(0.72 + 0.5 * ((i * 0.381) % 1)).toArray(tint, 3 * i);
  }
  const all = new THREE.InstancedInterleavedBuffer(plants, 6);
  card.setAttribute('spot', new THREE.InterleavedBufferAttribute(all, 3, 0));
  card.setAttribute('size', new THREE.InterleavedBufferAttribute(all, 3, 3));
  card.setAttribute('tint', new THREE.InstancedBufferAttribute(tint, 3));
  const leaf = new THREE.MeshLambertMaterial();
  leaf.onBeforeCompile = (s) => {
    s.uniforms.hole = hole;
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec3 spot, size, tint; uniform float hole; varying vec3 vTint; varying vec4 vLeaf; varying float vHigh;')
      .replace('#include <beginnormal_vertex>', `vec3 back = (modelMatrix * vec4(spot, 1.)).xyz - cameraPosition; vec3 side = normalize(vec3(-back.z, 0., back.x)); // to the right of who looks
        vec3 objectNormal = normalize(side * position.x * 1.5 + vec3(0., .35 + position.y, 0.) - normalize(back) * .6);`)
      .replace('#include <begin_vertex>', `vec3 transformed = length(spot.xz) < hole && (size.z < 2.5 || size.z > 3.5 || length(spot.xz) < 118.) ? vec3(0.) : spot + side * position.x * size.y + vec3(0., (position.y * 1.08 - .08) * size.x, 0.);
        vTint = tint; vHigh = position.y; vLeaf = vec4(position.xy * vec2(size.y, size.x), size.y, fract(dot(spot, vec3(.137, .311, .071))) * 90.);`);
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vTint; varying vec4 vLeaf; varying float vHigh;
        float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float bumps(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + 1.), f.x), f.y); }`)
      .replace('#include <color_fragment>', `vec2 p = vLeaf.xy + vLeaf.w; float px = length(fwidth(vLeaf.xy)), x = 2. * vLeaf.x / vLeaf.z;
        float lump = bumps(p / 2.3), fine = mix(bumps(p / .7), .5, smoothstep(.4, 1.2, px)), top = sqrt(max(0., 1. - x * x)) * (.55 + .45 * bumps(vec2(p.x / (vLeaf.z * .22), vLeaf.w)));
        float inside = top - vHigh; if (inside + (lump - .5) * .22 + (fine - .5) * .25 < 0.) discard;
        diffuseColor.rgb = vTint * (.5 + .62 * lump) * (.72 + .56 * fine) * (.62 + .55 * smoothstep(0., .9, vHigh));`);
  };
  const mesh = new THREE.Mesh(card, leaf);
  mesh.name = 'cristo rei scrub';
  mesh.frustumCulled = false;
  return mesh;
}
