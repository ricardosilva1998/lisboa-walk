// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Eça de Queirós and Truth. addEca(scene, { x, y, z, turn }) -> { group, update(camera.position) }; our metres: x east, y north, z = lawn; turn in degrees, 0 = looking south, 90 = east. dispose() takes it away again, also while a file is still loading.
// part.glb is loaded when someone comes within 1.5 x `near` metres and drawn within `near`; before that and farther away far.glb stands there. look(material): called once for every material.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
export async function addStatue(scene, base, { x, y, z, turn = 0, near = 50, look = () => {} }) {
  const load = async (file) => {
    const g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(base + file)).scene, seen = new Set();
    g.traverse((o) => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; if (!seen.has(o.material)) { seen.add(o.material); look(o.material); } });
    if (gone) drop(g); else group.add(g);
    return g;
  };
  const drop = (g) => g.traverse((o) => { if (!o.isMesh) return; o.geometry.dispose(); for (const t of Object.values(o.material)) if (t?.isTexture) t.dispose(); o.material.dispose(); });
  let gone = false;
  const group = new THREE.Group(); group.position.set(x, z, -y); group.rotation.y = turn * Math.PI / 180; scene.add(group);
  const far = await load('far.glb'); let full, loading;
  return { group, dispose() { gone = true; scene.remove(group); drop(group); }, update(p) {
    if (gone) return;
    const d = Math.hypot(p.x - x, p.z + y);
    if (d < near * 1.5 && !loading) loading = load('part.glb').then((g) => { full = g; g.visible = false; }, (e) => { loading = null; console.error(base, e); });
    if (full) { full.visible = d < near * (full.visible ? 1.1 : 1); far.visible = !full.visible; }
  } };
}
export const addEca = (scene, o = {}) => addStatue(scene, '/parts/eca/', { x: -466, y: -331, z: 22.64, turn: 66, ...o });
