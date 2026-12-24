// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Torre de Belém for views from far away (from about 100 m): three draw calls, two small pictures. far.glb is made by build.py -- --far.
//   import { addFarTorreBelem } from '/parts/torre_belem/far.js';  const belem = await addFarTorreBelem(scene);      // stands in its place; belem.visible = false hides it
// Tower, bastion, footbridge, steps, quays and sand inside a circle of 78 m round x -7087.7, y -280.6; no water. It replaces the map's own tower (ways 24341353 and 118490305) and footbridge (118490306).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
export async function addFarTorreBelem(scene, { url = '/parts/torre_belem/far.glb' } = {}) {
  const belem = new THREE.Group(),
    kinds = new Map(); // picture (or none) -> its pieces
  belem.name = 'torre de belem far';
  const { scene: made } = await new GLTFLoader().loadAsync(url);
  made.traverse((o) => {
    if (!o.isMesh) return;
    o.getWorldPosition(belem.position); // all pieces share one place; their points stay small numbers
    o.getWorldQuaternion(belem.quaternion);
    const { map } = o.material;
    if (!map) o.geometry.deleteAttribute('uv');
    if (!kinds.has(map)) kinds.set(map, []);
    kinds.get(map).push(o.geometry);
  });
  for (const [map, list] of kinds) {
    // the soft sun of the walk only knows MeshStandardMaterial
    const material = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, map }),
      mesh = new THREE.Mesh(mergeGeometries(list), material);
    // the pages push their shadows a metre or two deeper; battlements and turrets would lie in their own shade
    material.onBeforeCompile = (s) => (s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.')));
    material.customProgramCacheKey = () => 'belem far';
    mesh.castShadow = mesh.receiveShadow = true;
    belem.add(mesh);
  }
  scene.add(belem);
  return belem;
}
