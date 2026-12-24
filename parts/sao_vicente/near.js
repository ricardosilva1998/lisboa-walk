// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// São Vicente de Fora as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
//   far.glb and floor.glb stand at once and carry the walking; full() brings part.glb. Walls and posts: data/walk.json, made by floor.py
import { joined } from '../restauradores/near.js';

const dress = (g) => { g.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); joined(g); };
export async function addSaoVicente(scene, kit) {
  const [walk, light, floor] = await Promise.all([fetch(new URL('./data/walk.json', import.meta.url)).then((r) => r.json()), kit.load('sao_vicente/far.glb', { dress }), kit.load('sao_vicente/floor.glb', { dress })]);
  const ground = kit.floor(floor, /sao_vicente_(terrace|step|cubes|road|yard)$/, { sao_vicente_road: 'asphalt', sao_vicente_step: 'steps', sao_vicente_yard: 'loose' });
  scene.add(light, floor);
  // the city's own copy (far.js) makes way while the place stands
  let top = scene, near = null, job = 0; while (top.parent) top = top.parent;
  const twin = top.getObjectByName('sao_vicente far'); if (twin) twin.visible = false;
  return {
    ground,
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() { if (near) return; const my = ++job, g = await kit.load('sao_vicente/part.glb', { dress }); if (my !== job) return kit.drop(g); scene.add((near = g)); light.visible = false; },
    light() { job++; light.visible = true; if (near) kit.drop(near); near = null; },
    dispose() { this.light(); kit.drop(light); kit.drop(floor); if (twin) twin.visible = true; },
  };
}
