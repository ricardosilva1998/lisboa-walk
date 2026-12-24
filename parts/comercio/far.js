// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Comércio for views from away, and all of it until the near version stands: wings with open arcades, towers, floor, river steps. Made by light.py.
//   import { addFarComercio } from '/parts/comercio/far.js';  const square = await addFarComercio(scene);      // in its place in the city; square.visible = false hides it
// Children: 'houses' and 'floor'. It replaces the simple city inside `outline` of place.json. The arch and the king bring their own (parts/arch/far.js, parts/king_jose/far.js).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// Limewash and roof tiles do not shine: with the usual 4 % mirror the low sky washes them out seen from the ground (roof 178,157,145 beside 133,88,67 in photo 99). Strong colours lose it, stone and glass keep it.
export function matt(material) {
  const before = material.onBeforeCompile,
    key = material.customProgramCacheKey;
  material.onBeforeCompile = function (s, renderer) {
    before.call(this, s, renderer);
    s.fragmentShader = s.fragmentShader.replace(
      '#include <aomap_fragment>',
      `#include <aomap_fragment>
      { vec3 c = diffuseColor.rgb; float most = max(c.r, max(c.g, c.b)), stone = 1. - smoothstep(.5, .75, 1. - min(c.r, min(c.g, c.b)) / max(most, 1e-4)); reflectedLight.directSpecular *= stone; reflectedLight.indirectSpecular *= stone; }`,
    );
  };
  material.customProgramCacheKey = function () {
    return key.call(this) + ' comercio matt';
  };
  material.needsUpdate = true; // the page has made its shader already, while loading
}

export async function addFarComercio(scene, { base = '/parts/comercio/', load, look = () => {} } = {}) {
  const get = load ?? (async (f) => (await new GLTFLoader().loadAsync(base + f)).scene),
    [houses, floor] = await Promise.all(['far.glb', 'floor.glb'].map(get)),
    group = new THREE.Group();
  group.name = 'comercio far';
  houses.name = 'houses';
  floor.name = 'floor';
  for (const part of [houses, floor])
    part.traverse((o) => {
      if (!o.isMesh) return;
      o.receiveShadow = true;
      o.castShadow = part === houses;
      if (o.material.map) o.material.map.anisotropy = part === floor ? 16 : 4;
      if (/tile/.test(o.material.name)) o.material.color.setRGB(1.35, 1.8, 2.2); // as the roofs of the near version, or they glow orange from above
      else if (part === houses) matt(o.material);
      look(o.material);
    });
  group.add(houses, floor);
  scene.add(group);
  return group;
}
