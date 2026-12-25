// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// São Vicente de Fora as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
//   far.glb and floor.glb stand at once and carry the walking; full() brings part.glb. Walls and posts: data/walk.json, made by floor.py
import { joined } from '../restauradores/near.js';
import { glaze } from '../windows/glass.js';
import { clothe, apart } from '../walls/surfaces.js';

// own rows instead of the ones in walls/places.js: `edges` reads the wall's height off the corners above each other, and our finely cut walls have none (hard triangles in the stains)
const WALLS = [
  { of: /plaster$/, look: 'church_side', foot: 56.8, top: 72.9, much: 1.2, box: [966, 1059, -209, -185] },
  { of: /plaster$/, look: 'arch_plaster', foot: 52.6, top: 74.3, much: 1.2, box: [1054, 1080, -204.2, -188] },
  { of: 'sao_vicente_rubble', look: 'garden_rubble', edges: true, much: 1 },
];
// the asphalt picture is bluer and darker than the street of the simple city it meets; warmer than this it turns brown in the sun
// our road runs on into the simple city's: its colour in the sun, and in the shade the warm light of far/tiles.js addLight instead of the blue sky (measured at the arch, 25 December)
const asphalt = (m) => {
  if (m.userData.asphalt) return; m.userData.asphalt = true; m.color.setRGB(1.34, 1.09, .86);
  const was = m.onBeforeCompile, key = m.customProgramCacheKey.bind(m); m.customProgramCacheKey = () => key() + 'vicenteroad'; m.needsUpdate = true;
  m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse *= vec3(1.41, 1.25, 1.10); reflectedLight.indirectSpecular *= vec3(1.41, 1.25, 1.10);'); };
};
const dress = (g) => { g.traverse((o) => { if (!o.isMesh) return; o.castShadow = o.receiveShadow = true; if (o.material.name === 'sao_vicente_road') asphalt(o.material); }); clothe(g, WALLS); joined(g, (o) => apart(o) || (/glass/.test(o.material.name) ? 'glass' : '')); };      // clothe: flaking plaster by the street, old garden wall (parts/walls); glaze: the monastery's rooms, the church's lattice windows are 'leaded' and stay dark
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
    async full() { if (near) return; const my = ++job, g = await kit.load('sao_vicente/part.glb', { dress }); if (my !== job) return kit.drop(g); glaze(g, { across: 200, defines: kit.defines }); scene.add((near = g)); light.visible = false; },
    light() { job++; light.visible = true; if (near) kit.drop(near); near = null; },
    dispose() { this.light(); kit.drop(light); kit.drop(floor); if (twin) twin.visible = true; },
  };
}
