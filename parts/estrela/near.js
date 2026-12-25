// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Basilica da Estrela, square, garden and Calcada da Estrela in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: far.glb (all buildings, plain), floor.glb (carries the walking), the houses from afar, trees over 16 m.   full(): part.glb, the house fronts, the near trees, tram wires. The trees stand in their own file: species and places
import * as THREE from 'three';
import { addTrees } from '../alcantara/trees.js';
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay.js';
import { glaze } from '../windows/glass.js';
import { retile } from '../roofs/roofs.js';
const KINDS = { road: 'asphalt', sett: 'asphalt', paving: 'calcada', stone: 'calcada', path: 'gravel', sand: 'gravel', grass: 'grass' }, FLOOR = /^estrela_(road|sett|paving|stone|path|sand|grass)$/;
const FIG = { x: -1601.7, y: 568, r: 1.6, z0: 65, z1: 70 };          // the big fig, a file of its own, comes with full(); the common tree on its place stays away
const dress = g => g.traverse(o => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
// the ponds lie under trees: hardly any of the open sky the page lends to everything, or the water is a white sheet (seen 25 December); dark like the simple city's ponds, at a low angle patches of sky between the mirrored crowns
// runs inside kit.load (dress): afterwards the card has the water already and the change is never seen
const shade = g => g.traverse(o => { const m = o.material; if (m?.name !== 'estrela_water') return; const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.fragmentShader = s.fragmentShader.replace('#include <aomap_fragment>', '#include <aomap_fragment>\n reflectedLight.indirectSpecular *= .04;').replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
    { vec2 w = (inverse(viewMatrix) * vec4(-vViewPosition, 1.)).xz; float low = 1. - clamp(abs(dot(normalize(vViewPosition), normal)), 0., 1.), rip = .5 + .5 * sin(w.x * 1.7 + 1.3 * sin(w.y * .9)) * sin(w.y * 3.1 + 2. * sin(w.x * .6)), tree = smoothstep(-.35, .6, sin(w.x * .31 + 1.1 * sin(w.y * .17)) + .5 * sin(w.y * .23 + .7));
    diffuseColor.rgb = mix(vec3(.05, .07, .055), mix(vec3(.06, .085, .055), vec3(.15, .23, .31), tree), low * low * low) * (.85 + .3 * rip); }`); }; m.customProgramCacheKey = () => key + ' estrela pond'; });
// trees_estrela.glb: one node a kind and one <kind>_far, instanced -> addTrees of alcantara (near shape up to 110 m, then the far one)
function forest(file, ground) {          // ground: every tree on our floor, whatever height its file had
  const parts = { near: new THREE.Group(), far: new THREE.Group() }, places = {}, M = new THREE.Matrix4(), P = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
  file.traverse(o => { if (!o.isInstancedMesh) return; const far = /_far$/.test(o.name), kind = o.name.replace(/_far$/, '').replace(/[^a-z]/g, '');
    for (const l of far ? ['far'] : ['near', 'mid']) { const m = new THREE.Mesh(o.geometry, o.material); m.name = `${kind}_${l}_`; parts[far ? 'far' : 'near'].add(m); }
    if (far) return; o.geometry.computeBoundingBox(); const top = o.geometry.boundingBox.max.y;
    places[kind] = Array.from({ length: o.count }, (_, i) => { o.getMatrixAt(i, M); M.decompose(P, Q, S); return [P.x, -P.z, (ground(P.x, -P.z)?.z ?? P.y) - .05, 2 * Math.atan2(Q.y, Q.w) * 180 / Math.PI, S.y, S.y * top]; }).filter(([x, y]) => Math.hypot(x - FIG.x, y - FIG.y) > 2); });
  if (!Object.keys(places).length || parts.far.children.length !== Object.keys(places).length) throw new Error('estrela: trees_estrela.glb has changed its form'); const trees = addTrees(places); trees.take(parts.far); return { trees, near: parts.near, places };
}
export async function addEstrela(scene, kit) {
  const json = async f => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`estrela/${f}: ${r.status}`); return r.json(); };
  const [walk, wires, houses, { outline }, plain, floor, wood] = await Promise.all([json('./data/walk.json'), json('./data/wire_posts.json'), json('./data/houses.json'), json('./place.json'), kit.load('estrela/far.glb', { dress }), kit.load('estrela/floor.glb', { dress: g => { dress(g); shade(g); } }), kit.load('trees_lamps/trees_estrela.glb')]);
  const ground = kit.floor(floor, FLOOR, Object.fromEntries(Object.entries(KINDS).map(([k, v]) => [`estrela_${k}`, v]))), { trees, near: close, places } = forest(wood, ground), eye0 = new THREE.Vector3(1e6, 0, 0);
  const walls = walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts = [FIG, ...[...walk.posts, ...wires].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ...Object.values(places).flat().map(([x, y, z, , s]) => ({ x, y, r: .2 * s, z0: z - .5, z1: z + 2.5 }))];
  lay(floor, { outline, walls, posts, use: .8, only: /^estrela_(road|paving)$/ }); trees.set(eye0, false); scene.add(plain, floor, trees.group);
  const rows = addRows(scene, houses, { near: 14, dense: true });
  let top = scene, near = null, job = 0, gone = false; while (top.parent) top = top.parent;
  const twin = top.getObjectByName('estrela far'); if (twin) twin.visible = false;          // the simple city's own copy (far.js) makes way while the place stands
  const light = () => { job++; plain.visible = true; trees.drop(); near?.forEach(g => kit.drop(g)); near = null; trees.set(eye0, false); };
  return {
    ground, walls: [...walls, ...rows.walls], posts,
    async full(eye) { if (near) return; const my = ++job, got = await Promise.all([kit.load('estrela/part.glb', { dress }), kit.load('props/tram_estrela.glb', { dress }), kit.load('trees_lamps/fig_estrela.glb', { dress }), rows.full(eye)]); if (gone || my !== job) { got.slice(0, 3).forEach(g => kit.drop(g)); return; } near = got.slice(0, 3); retile(near[0], /^estrela_tiles$/, { colour: 'd6865f', defines: kit.defines }); glaze(near[0], { across: 200, defines: kit.defines }); scene.add(...near); plain.visible = false; trees.take(close); trees.set(eye ?? eye0, true); },
    light() { light(); return rows.light(); },
    update(eye, dt) { const a = near && trees.set(eye, true), b = rows.update(eye, dt); return !!(a || b); },
    dispose() { gone = true; light(); rows.dispose(); for (const g of [trees.group, wood, plain, floor]) kit.drop(g); if (twin) twin.visible = true; },
  };
}
