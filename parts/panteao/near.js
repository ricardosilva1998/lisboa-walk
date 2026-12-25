// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Panteão Nacional as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
//   far.glb and floor.glb stand at once and carry the walking; full() brings part.glb. Walls and posts: data/walk.json, made by floor.py
import { joined } from '../restauradores/near.js';
import { glaze } from '../windows/glass.js';
import { clothe, apart } from '../walls/surfaces.js';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';

const dress = (g) => { g.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); clothe(g, 'panteao'); joined(g, (o) => apart(o) || (/glass/.test(o.material.name) ? 'glass' : '')); };      // clothe: climbers on the high wall, rain runs on the stone (parts/walls); the glass stays apart, glaze() finds it by its name
export async function addPanteao(scene, kit) {
  const [{ outline }, walk, light, floor] = await Promise.all([fetch(new URL('./place.json', import.meta.url)).then((r) => r.json()), fetch(new URL('./data/walk.json', import.meta.url)).then((r) => r.json()), kit.load('panteao/far.glb', { dress }), kit.load('panteao/floor.glb', { dress })]);
  const ground = kit.floor(floor, /panteao_(podium|step|stair|platform|grass)$/, { panteao_grass: 'green' });
      // dirt at walls and kerbs, relaid pieces, hollows, moss (parts/ground)
  lay(floor, { outline, walls: walk.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by })), posts: walk.posts.map(([x, y, r]) => ({ x, y, r })), use: 1, only: /^panteao_(platform|step|stair)$/ }); age(floor, { only: /^panteao_(platform|step|stair)$/, relaid: .3, sunk: .6, moss: .3 });
  scene.add(light, floor);
  // the city's own copy (far.js) makes way while the place stands
  let top = scene, near = null, job = 0; while (top.parent) top = top.parent;
  const twin = top.getObjectByName('panteao far'); if (twin) twin.visible = false;
  return {
    ground,
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() { if (near) return; const my = ++job, g = await kit.load('panteao/part.glb', { dress }); if (my !== job) return kit.drop(g); glaze(g, { across: 200, defines: kit.defines }); scene.add((near = g)); light.visible = false; },
    light() { job++; light.visible = true; if (near) kit.drop(near); near = null; },
    dispose() { this.light(); kit.drop(light); kit.drop(floor); if (twin) twin.visible = true; },
  };
}
