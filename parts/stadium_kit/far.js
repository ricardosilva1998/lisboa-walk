// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The two stadiums for views from above and from far away: the light version the walk loads anyway (floor.glb). parts/luz/far.js, parts/alvalade/far.js; the detailed place hides the group.
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
export async function addFarStadium(scene, name) {
  const { scene: all } = await new GLTFLoader().loadAsync(`/parts/${name}/floor.glb`); all.name = `${name} far`;
  all.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.material.roughness = 1; } });
  scene.add(all); return all;
}
