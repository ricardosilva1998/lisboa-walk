// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Ponte 25 de Abril for views from far away (from about 300 m): 60,000 triangles in 4 draw calls, made by far.py.
//   import { addFarBridge } from '/parts/bridge/far.js';  const bridge = await addFarBridge(scene);      // in its place in the city; bridge.visible = false hides it
// Works with any light, fog and shadow map of three.js. Our metres: x east, y north, z up are x, -z, y here.
// Bars and cables are strips that turn to the camera. A strip is never drawn thinner than a pixel and a bit; it fades instead, so nothing flickers or breaks into dots.
import * as THREE from 'three';
export async function addFarBridge(scene, { url = '/parts/bridge/far.bin' } = {}) {
  const answer = await fetch(url);
  if (!answer.ok) throw new Error(`${url}: ${answer.status}`);
  const data = await answer.arrayBuffer(),
    [corners, indices, lines, wires, loose] = new Uint32Array(data, 0, 5);
  let at = 20;
  const take = (Type, n) => {
    const a = new Type(data, at, n);
    at += a.byteLength;
    return a;
  };
  const group = new THREE.Group();
  group.name = 'bridge far';
  group.position.set(-3951.1, -10, 1545.7);
  group.rotation.y = THREE.MathUtils.degToRad(-8.2617);

  const solid = new THREE.BufferGeometry();
  solid.setAttribute('position', new THREE.BufferAttribute(take(Float32Array, corners * 3), 3));
  solid.setAttribute('color', new THREE.BufferAttribute(paint(take(Uint8Array, corners * 4)), 4));
  const all = take(Uint32Array, indices);
  solid.setIndex(new THREE.BufferAttribute(all.subarray(0, indices - loose), 1));
  const body = new THREE.Mesh(solid, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true }));
  // Splice bands, tones of the plates and dark soffits on the red steel are painted here, they cost no triangles. far.py marks this steel with alpha 0; heights and widths as leg_x and leg_w in build.py.
  body.material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vAt;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvAt = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vAt;').replace(
      '#include <color_fragment>',
      `#include <color_fragment>
      vec3 face = normalize(cross(dFdx(vAt), dFdy(vAt)));
      float high = vAt.y - 10.2, soft = max(fwidth(high), .03);
      if (vColor.a < .25) {
        if (abs(vAt.x) > (abs(vAt.z) < 700. ? 11.45 - high * .0089 : 10.3) && high < 172. && high > 0. && abs(face.y) < .5) {
          float n = floor(high / 8.35), d = high - 8.35 * n, side = step(.5, abs(face.x)) * 2. + step(0., face.x + face.z) + step(0., vAt.x) * 4.;
          float band = mix(smoothstep(6.9 - soft, 6.9 + soft, d) * (1. - smoothstep(8.35 - soft, 8.35, d)), .17, smoothstep(3., 9., soft));
          float tone = fract(sin(n * 12.99 + side * 78.23) * 43758.55) - .5;
          float flank = step(.5, abs(face.x)), off = abs(vAt.z) > 700. ? 0. : mix(abs(abs(vAt.x) - 13.8 + high * .01165) - 1.3, abs(abs(vAt.z) - 506.44) - 2.64 + high * .0047, flank); // over 0: the steps at the corners of a tower leg, no plates there
          diffuseColor.rgb *= off > .03 ? .80 : (1. + .22 * tone) * (1. - (.30 + .14 * tone) * band) * (1. - .10 * flank);
        } else if (abs(face.z) < .5) diffuseColor.rgb *= .62;
      } else if (vColor.a < .75) { // road: steel grating beside the middle and at the edges, asphalt between, lines; as road() in tex.py
        float a = abs(vAt.x), s = max(fwidth(vAt.x), .02), run = mix(step(fract(vAt.z / 11.51), .35), .35, smoothstep(.15, .5, fwidth(vAt.z) / 11.51));
        #define BAND(p, q) (smoothstep(p - s, p + s, a) * (1. - smoothstep(q - s, q + s, a)))
        #define LINE(p) clamp((.075 + s * .5 - abs(a - p)) / s, 0., min(.15 / s, 1.))
        diffuseColor.rgb *= 1. - .42 * BAND(.68, 3.56) - .3 * BAND(8.55, 9.35) + .1 * sin(vAt.z * .09) * sin(vAt.z * .031 + a);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.36), .7 * max(max(LINE(.56), LINE(9.86)), run * max(LINE(3.68), LINE(6.78))));
      }`,
    );
  };
  const plates = new THREE.BufferGeometry(); // the truss's joint plates: see-through in name only, so that the river leaves them out of its shadow like the bars they join
  plates.attributes = solid.attributes;
  plates.setIndex(new THREE.BufferAttribute(all.subarray(indices - loose), 1));
  const joints = new THREE.Mesh(plates, new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, transparent: true }));
  body.castShadow = true; // it takes no shadow itself: pages shift their shadow map by a metre or two, and the thin road would lie in its own shade

  const places = take(Float32Array, lines * 7),
    colours = paint(take(Uint8Array, lines * 4));
  solid.computeBoundingSphere();
  const strips = (first, last) => {
    const strip = new THREE.InstancedBufferGeometry(),
      ends = new THREE.InstancedInterleavedBuffer(places.subarray(first * 7, last * 7), 7);
    strip.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3));
    strip.setIndex([0, 1, 2, 0, 2, 3]);
    strip.setAttribute('from', new THREE.InterleavedBufferAttribute(ends, 3, 0));
    strip.setAttribute('to', new THREE.InterleavedBufferAttribute(ends, 3, 3));
    strip.setAttribute('wide', new THREE.InterleavedBufferAttribute(ends, 1, 6));
    strip.setAttribute('color', new THREE.InstancedBufferAttribute(colours.subarray(first * 4, last * 4), 4));
    strip.instanceCount = last - first;
    strip.boundingSphere = solid.boundingSphere;
    return strip;
  };
  const material = new THREE.MeshLambertMaterial({
      vertexColors: true,
      transparent: true,
      side: THREE.DoubleSide,
    }) /* writes depth: the file has the inner bars first and the outer planes last */,
    high = { value: 1080 },
    size = new THREE.Vector4();
  material.onBeforeCompile = (s) => {
    s.uniforms.high = high;
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec3 from, to; attribute float wide; uniform float high; varying float vFade; varying vec3 vSide;')
      .replace(
        '#include <defaultnormal_vertex>',
        `vec3 va = (modelViewMatrix * vec4(from, 1.)).xyz, vb = (modelViewMatrix * vec4(to, 1.)).xyz, along = normalize(vb - va), here = mix(va, vb, position.y);
        vec3 aside = cross(along, normalize(here)); aside = length(aside) > 1e-4 ? normalize(aside) : vec3(1., 0., 0.);
        float px = wide * projectionMatrix[1][1] * high * .5 / max(-here.z, .1), shown = max(px, 1.3); vFade = px / shown; vFade = min(vFade * (1. + .4 * smoothstep(.1, .5, vFade)), 1.);
        vec3 transformedNormal = normalize(cross(aside, along));
        vSide = normalize(normalMatrix * vec3(1., 0., 0.)); if (dot(vSide, here) > 0.) vSide = -vSide;
        if (dot(transformedNormal, here) > 0.) transformedNormal = -transformedNormal;`,
      )
      .replace('#include <begin_vertex>', 'vec3 transformed = mix(from, to, position.y);')
      .replace(
        '#include <project_vertex>',
        'vec4 mvPosition = vec4(here + aside * position.x * .5 * wide * shown / px, 1.); gl_Position = projectionMatrix * vec4(mvPosition.xyz * (1. - .6 * wide / length(here)), 1.);' /* half a width nearer: it lies on the plates it is fixed to instead of cutting them in steps */,
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying float vFade; varying vec3 vSide;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.a = vFade;')
      .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.') + 'if (vColor.a < .5) normal = normalize(vSide); // both bars of a V in the same light\n'); // the normal already looks at the camera;
  };
  const light = material.clone(); // faded wires must not hide the ones behind them
  light.depthWrite = false;
  light.onBeforeCompile = material.onBeforeCompile;
  const bars = new THREE.Mesh(strips(0, lines - wires), material),
    ropes = new THREE.Mesh(strips(lines - wires, lines), light);
  bars.onBeforeRender = ropes.onBeforeRender = (renderer) => {
    high.value = renderer.getCurrentViewport(size).w;
  };
  group.add(body, joints, bars, ropes);
  scene.add(group);
  return group;
}
// colours are stored as seen on a screen, three.js counts with light
const paint = (bytes) => Float32Array.from(bytes, (v, i) => (i % 4 === 3 ? v / 255 : (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
