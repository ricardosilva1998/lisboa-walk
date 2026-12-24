// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Doca de Santo Amaro for views from far away (from about 60 m): warehouse row, terraces, quay walls, pontoons, canopy in one draw call, about 200 boats in one per kind (9). far.glb is made by build.py -- --far.
//   import { addFarDocas } from '/parts/docas/far.js';  const docas = await addFarDocas(scene);      // stands in its place; docas.visible = false hides it
// Of the simple city it replaces the houses w765305458 to w765305480 and a strip of ground along the basin and both moles: see NOTES.md, "Where it meets the others".
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const TURN = (5.7248 * Math.PI) / 180,
  GROUND = { docas_paving: 1, docas_kerb: 2, docas_stone: 3, docas_wood: 4 },
  chance = (x, k) => Math.abs(Math.sin(x * 12.9898 * k) * 43758.5453) % 1,
  tone = new THREE.Color();
// no two boats are equally old: bleached or dark, a little yellow or grey, always the same for the same place. near.js uses it too
export function faded({ elements: e }, much) {
  const a = 1 - 0.42 * much * chance(e[12] + e[14], 1), b = 0.16 * much * (chance(e[12] - e[14], 2) - 0.5);
  return tone.setRGB(a * (1 + b), a, a * (1 - b));
}
// slabs, joints, rubble, boards and stains, drawn by the graphics card: no pictures to load. Fine lines fade out before they flicker
function weathered(material) {
  material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float ground; varying float ground_; varying vec3 at_, up_;').replace('#include <begin_vertex>', '#include <begin_vertex>\nground_ = ground; at_ = (modelMatrix * vec4(position, 1.)).xyz; up_ = mat3(modelMatrix) * normal;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', `#include <common>
        varying float ground_; varying vec3 at_, up_;
        float h1(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
        float soft(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + 1.), f.x), f.y); }
        vec2 slab(vec2 p, vec2 size, float gap) { vec2 q = p / size; q.x += .5 * mod(floor(q.y), 2.); vec2 e = min(fract(q), 1. - fract(q)) * size, w = fwidth(p) + .001; vec2 l = (1. - smoothstep(vec2(gap), gap + w, e)) * min(vec2(1.), 2. * gap / w); return vec2(max(l.x, l.y), h1(floor(q))); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        if (ground_ > .5) {
          const float c = ${Math.cos(TURN).toFixed(5)}, s = ${Math.sin(TURN).toFixed(5)};
          vec2 g = vec2(at_.x, -at_.z), p = vec2(g.x * c + g.y * s, g.y * c - g.x * s); float px = length(fwidth(at_)), dirt = .5 * soft(p * .13) + .3 * soft(p * .55) + .2 * soft(p * 2.3);
          float spots = smoothstep(.66, .80, soft(p * .8 + 40.)) * soft(p * 3.1), tint = .72 + .5 * dirt - .30 * spots;
          if (ground_ < 1.5) { vec2 a = slab(p, vec2(.9, .6), .02), b = slab(p.yx, vec2(6., 5.4), .05); tint *= (1. + .22 * (a.y - .5) * (1. - smoothstep(.15, .7, px))) * (1. - .45 * a.x) * (1. - .30 * b.x) * (.93 + .14 * b.y); }
          else if (ground_ < 2.5) { vec2 a = slab(p, vec2(1.3, 40.), .025), b = slab(p.yx, vec2(1.3, 40.), .025); tint *= (1. - .4 * max(a.x, b.x)) * (.85 + .3 * a.y * b.y); }
          else if (ground_ < 3.5) { vec3 n = abs(normalize(up_)); vec2 q = vec2(n.x > n.z ? p.y : p.x, at_.y * 1.25) / .55, i = floor(q), f = fract(q); float d1 = 9., d2 = 9., id = 0.;
            for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { vec2 o = vec2(x, y), r = o + vec2(h1(i + o), h1(i + o + 17.)) - f; float d = dot(r, r); if (d < d1) { d2 = d1; d1 = d; id = h1(i + o + 5.); } else d2 = min(d2, d); }
            float near_ = 1. - smoothstep(.2, 1., px); tint *= mix(.88, (.74 + .46 * id) * mix(.58, 1., smoothstep(.02, .14, sqrt(d2) - sqrt(d1))), near_); }
          else { vec2 a = slab(p, vec2(1.9, .7), .015); tint *= (1. - .3 * a.x) * (.80 + .4 * a.y); }
          diffuseColor.rgb *= tint * mix(vec3(1.), vec3(1.04, 1., .90), dirt);
        }`);
  };
}
export async function addFarDocas(scene, { url = '/parts/docas/far.glb', kit = null } = {}) {
  const docas = new THREE.Group(),
    material = new THREE[kit ? 'MeshStandardMaterial' : 'MeshLambertMaterial']({ vertexColors: true, side: THREE.DoubleSide, ...(kit && { roughness: 0.85, defines: { STANDARD: '', ...kit.defines } }) }), // umbrellas, railings and sheets are one face thick
    boat = material.clone(),
    solid = [],
    boats = new Map();
  docas.name = 'docas far';
  weathered(material);
  const root = kit ? await kit.load('docas/far.glb') : (await new GLTFLoader().loadAsync(url)).scene;
  root.updateMatrixWorld(true);
  const paint = (node) =>
    node.children.concat(node.isMesh ? node : []).map(({ geometry, material }) => {
      const { position, normal } = geometry.attributes,
        colour = new Float32Array(position.count * 3),
        ground = new Float32Array(position.count).fill(GROUND[material.name] ?? 0);
      for (let i = 0; i < colour.length; i += 3) material.color.toArray(colour, i);
      return new THREE.BufferGeometry().setAttribute('position', position).setAttribute('normal', normal).setAttribute('color', new THREE.BufferAttribute(colour, 3)).setAttribute('ground', new THREE.BufferAttribute(ground, 1)).setIndex(geometry.index);
    });
  for (const node of root.children) {
    const kind = node.name.match(/^docas_(sail_.|motor_.|cruiser)/)?.[1];
    if (!kind) solid.push(...paint(node));
    else if (boats.has(kind)) boats.get(kind).push(node);
    else boats.set(kind, [node]);
  }
  const show = (mesh) => {
    mesh.castShadow = mesh.receiveShadow = true;
    docas.add(mesh);
  };
  show(new THREE.Mesh(mergeGeometries(solid), material));
  for (const [kind, nodes] of boats) {
    const mesh = new THREE.InstancedMesh(mergeGeometries(paint(nodes[0])), boat, nodes.length);
    mesh.name = kind;
    nodes.forEach((n, i) => (mesh.setMatrixAt(i, n.matrixWorld), mesh.setColorAt(i, faded(n.matrixWorld, 0.35))));
    mesh.computeBoundingSphere();
    show(mesh);
  }
  kit?.drop(root); // everything was copied
  scene.add(docas);
  return docas;
}
