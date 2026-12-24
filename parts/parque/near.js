// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Parque Eduardo VII in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (ground, water, houses, pillars, flag, simple hedges; carries the walking), trees over 16 m.   full(): part.glb (stairs, hedges, pavilion fronts, balustrade) and the near trees
import * as THREE from 'three';
import { addTrees } from '../alcantara/trees.js';
import { lay } from '../ground/lay.js';
const KINDS = { asphalt: 'asphalt', paving: 'calcada', slabs: 'calcada', gravel: 'gravel', grass: 'grass', bank: 'loose', steps: 'steps' }, FLOOR = /^parque_floor_(asphalt|paving|slabs|gravel|grass|bank|steps)$/, ROUGH_ONLY = /^parque_(light_|floor_steps$)/, WOOD = 'cais_do_sodre/trees_';      // 1.35: the lawn's picture is darker than the city's lawns (build.py, GAIN). ROUGH_ONLY: goes when part.glb stands; the plain ramps under the stairs keep carrying whoever walks

// the cloth: hangs at the pole (u 0), swings more towards its free end, sinks a little; about 300 points
function waver(cloth) {
  const g = cloth.geometry, P = g.attributes.position, uv = g.attributes.uv, rest = P.array.slice(), n = P.count, w = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(); let i0 = 0, i1 = 0, t = 0;
  for (let i = 0; i < n; i++) { if (uv.getX(i) + uv.getY(i) < uv.getX(i0) + uv.getY(i0)) i0 = i; if (uv.getX(i) - uv.getY(i) > uv.getX(i1) - uv.getY(i1)) i1 = i; }
  w.subVectors(b.fromArray(rest, 3 * i1), a.fromArray(rest, 3 * i0)).normalize().cross(new THREE.Vector3(0, 1, 0)); cloth.frustumCulled = false;
  return dt => { t += Math.min(dt || 0, .1); for (let i = 0; i < n; i++) { const u = uv.getX(i), v = uv.getY(i), k = u * (1.15 * Math.sin(5.2 * u - 2.1 * t + 1.1 * v) + .45 * Math.sin(11 * u - 3.7 * t + 2.3 * v)); P.setXYZ(i, rest[3 * i] + w.x * k, rest[3 * i + 1] - 1.1 * u * u - .12 * u * Math.sin(1.3 * t + 3 * u), rest[3 * i + 2] + w.z * k); } P.needsUpdate = true; g.computeVertexNormals(); };
}

// small-objects' trees for addTrees: <kind> up to 32 m, <kind>_far beyond; places come from data/trees.json, which leaves out those on roads and roofs
function named(group, level, far) { const all = new THREE.Group(); group.traverse(o => { const [, kind, f] = /^([a-z]+?)(_far)?$/.exec(o.name) ?? []; if (!o.isMesh || !kind || !!f !== far) return; const m = new THREE.Mesh(o.geometry, o.material); m.name = `k${kind}_${level}_`; all.add(m); }); return all; }
// their walk lamp on the places of our plain masts
function lamps(group, masts) { const all = new THREE.Group(), m = new THREE.Matrix4(); group.updateMatrixWorld(true); group.traverse(o => { if (!o.isMesh || (o.name !== 'park_lamp' && o.parent.name !== 'park_lamp')) return; const many = new THREE.InstancedMesh(o.geometry, o.material, masts.count); for (let i = 0; i < masts.count; i++) { masts.getMatrixAt(i, m); many.setMatrixAt(i, m.premultiply(masts.matrixWorld)); } many.castShadow = many.receiveShadow = true; many.frustumCulled = false; all.add(many); }); if (!all.children.length) throw new Error('parque: kit_garden.glb has no park_lamp'); return all; }

export async function addParque(scene, kit) {
  const json = async f => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`parque/${f}: ${r.status}`); return r.json(); };
  const [{ walls, posts }, places, { outline }, far, wood, own] = await Promise.all([json('./data/walk.json'), json('./data/trees.json'), json('./place.json'), kit.load('parque/floor.glb'), kit.load(`${WOOD}far.glb`), kit.load('trees_lamps/trees_parque.glb')]);
  const ground = kit.floor(far, FLOOR, Object.fromEntries(Object.entries(KINDS).map(([k, v]) => [`parque_floor_${k}`, v]))), trees = addTrees(places), eye0 = new THREE.Vector3(1e6, 0, 0), lines = walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }));
  const stops = [...posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ...Object.values(places).flat().map(([x, y, z, , s]) => ({ x, y, r: .2 * s, z0: z - .5, z1: z + 2.5 }))], simple = []; let real = null, job = 0, gone = false, wave = null, mast = null;
  far.traverse(o => { if (!o.isMesh) return; if (ROUGH_ONLY.test(o.material.name)) simple.push(o); if (/floor_grass$/.test(o.material.name)) o.material.color.setScalar(1.35); if (/light_mast$/.test(o.material.name)) mast = o; if (/parque_flag/.test(o.material.name)) wave = waver(o); });
  lay(far, { outline, walls: lines, posts: stops, use: .6, only: /^parque_floor_(asphalt|paving)$/ }); trees.take(wood); trees.take(named(own, 'far', true)); trees.set(eye0, false); scene.add(far, trees.group);
  const light = () => { job++; trees.drop(); real?.forEach(g => kit.drop(g)); real = null; for (const o of simple) o.visible = true; trees.set(eye0, false); };
  return {
    ground, walls: lines, posts: stops,
    async full(eye) { const my = ++job, got = await Promise.all([kit.load('parque/part.glb'), kit.load(`${WOOD}near.glb`), kit.load('trees_lamps/hedges_parque.glb'), kit.load('trees_lamps/kit_garden.glb')]); if (gone || my !== job) return got.forEach(g => kit.drop(g)); real = got; for (const o of simple) o.visible = false; got[2].position.y = -.08; got.push(lamps(got[3], mast)); scene.add(got[0], got[2], got[4]); trees.take(got[1]); trees.take(named(own, 'near', false)); trees.take(named(own, 'mid', true));      // 8 cm: their hedges stand on the laser's ground, ours is a little smoother
      trees.set(eye ?? eye0, true); },
    light, update(eye, dt) { wave?.(dt); return !!real && trees.set(eye, true); }, dispose() { gone = true; light(); kit.drop(trees.group); kit.drop(wood); kit.drop(own); kit.drop(far); },
  };
}
