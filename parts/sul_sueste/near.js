// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Sul e Sueste in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in". Trees are the kinds of Cais do Sodré, from its files.
import * as THREE from 'three';
import { addTrees } from '../ribeira_das_naus/near.js';
import { lay } from '../ground/lay.js';
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/;
// Plaster in the shade: the page's own light leaves it as grey as concrete, in the photos (25 to 28) it stays nearly as bright as the sunlit paving. Only light surfaces get more; windows and iron stay dark.
const bright = (m, from, to) => { const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `sul bright ${from} ${to} ${key}`;
  m.onBeforeCompile = (s, r) => { make.call(m, s, r); const at = '#include <lights_fragment_end>'; if (!s.fragmentShader.includes(at)) throw new Error('sul_sueste/near.js: three.js changed, no ' + at);
    s.fragmentShader = s.fragmentShader.replace(at, `${at}\nreflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.90, 1.82, 1.70), smoothstep(${from.toFixed(2)}, ${to.toFixed(2)}, max(diffuseColor.r, diffuseColor.b)));`); }; return m; };
const looks = g => { const inside = o => /hall_inside/.test(o.name + o.parent.name), made = new Map(), own = (o, change) => { const k = o.material; if (!made.has(k)) { const m = k.clone(); change(m); made.set(k, m); } o.material = made.get(k); };
  g.traverse(o => { if (!o.isMesh) return; const n = o.material.name;
    if (inside(o)) { if (n === 'sul_octagon' || n === 'cds_stone' && /floor/.test(o.name + o.parent.name)) { o.material.name === 'sul_octagon' ? (o.material.color.setRGB(.80, .64, .44), o.material.roughness = .5) : own(o, m => { m.color.setRGB(1.12, .93, .63); m.normalScale.multiplyScalar(.1); m.roughness = .5; }); } }      // the page's sky shines through the hall's roof: takes its blue and its gloss off the floor
    else if (n === 'cds_plaster') own(o, m => { m.normalScale.multiplyScalar(.2); bright(m, .40, .70); }); else if (n === 'sul_bluetile') own(o, m => bright(m, .05, .25)); else if (n === 'cds_plain') own(o, m => bright(m, .45, .70)); }); };
export async function addSulSueste(scene, kit) {
  const read = f => fetch(new URL(f, import.meta.url)).then(r => { if (!r.ok) throw new Error(`${f}: ${r.status}`); return r.json(); }), [walk, { outline }] = await Promise.all([read('./data/walk.json'), read('./place.json')]);
  const walls = walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts = walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }));
  const worn = g => { lay(g.getObjectByName('cds_ground_floor'), { outline, walls, posts, only: /forecourt|paving|sett|calcada/ }); };      // stains, patches, dirt along the walls
  const [light, forest, feet] = await Promise.all([kit.load('sul_sueste/far.glb', { join: true, dress: g => { looks(g); worn(g); } }), kit.load('cais_do_sodre/trees_far.glb'), kit.load('sul_sueste/floor.glb')]);
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  const trees = addTrees(walk.trees), start = new THREE.Vector3(198, 0, 846); trees.take(forest); trees.set(start, false); scene.add(light, trees.group);
  let real = null, job = 0, gone = false; const free = g => kit.drop(g);
  return {
    ground: kit.floor(feet, FLOOR, kinds), walls, posts,
    async full(eye) {
      const my = ++job, [g, wood] = await Promise.all([kit.load('sul_sueste/part.glb', { join: true, dress: g => { looks(g); worn(g); } }), kit.load('cais_do_sodre/trees_near.glb')]); if (gone || my !== job) return [g, wood].forEach(free);
      real = [g, wood]; scene.add(g); trees.take(wood); light.visible = false; trees.set(eye ?? start, true);
    },
    light() { job++; trees.drop(); real?.forEach(free); real = null; light.visible = true; trees.set(start, false); },
    update(eye) { return !!(real && trees.set(eye, true)); },
    dispose() { gone = true; this.light(); [light, trees.group, forest, feet].forEach(free); },
  };
}
