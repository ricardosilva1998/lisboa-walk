// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Largo da Anunciada and the Lavra lane in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: the smooth floor with the garden walls (carries the walking), plain bodies of the houses, the row houses' light version. full(): PARTS and the real row houses
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { meet } from '../comercio/near.js';
import { bodies, thinner, unmirrored } from '../sao_domingos/near.js';
import { clothe } from '../walls/surfaces.js';

const dress = (g) => clothe(g, 'lavra'); // worn plaster of the garden walls, tiles of the upper stop

// The green over the garden walls: no shadow (saves draws), and none on the low wall beside house 66, where you walk along the leaves edge-on and they fall apart into black dots
function thinIvy(o) {
  if (!o.isMesh) return;
  o.castShadow = false;
  const p = o.geometry.attributes.position, i = [...o.geometry.index.array], there = (v) => p.getX(v) > -7.4 && p.getX(v) < 9.8 && p.getZ(v) < -488.5 && p.getZ(v) > -490.6;
  o.geometry.setIndex(i.filter((_, n) => !there(i[n - (n % 3)])));
}

// written out one by one: publish/build.py looks for these lines
export const PARTS = [
  (kit) => kit.load('lavra/floor.glb', { join: true }),
  (kit) => kit.load('lavra/things.glb', { join: true, dress }),
  (kit) => kit.load('lavra/trees.glb', { join: true }),
  (kit) => kit.load('lavra/car.glb'), // the lift car, parked at the lower stop
  async (kit) => { const g = await kit.load('trees_lamps/lavra_kit.glb'); g.getObjectByName('posts_far')?.removeFromParent(); g.getObjectByName('ivy')?.traverse(thinIvy); return g; }, // lift posts, green over the garden walls
];
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

export async function addLavra(scene, kit) {
  const [walk, houses, gone, light] = await Promise.all([json(new URL('./walk.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/gone.json', import.meta.url)), kit.load('lavra/floor_light.glb', { dress })]);
  // meet: only towards the simple city; the Avenida and Sao Domingos have floors of their own, ours is built to them
  // once the page has hidden the city it gives no heights any more: full() bends its floor with the answers from here
  const known = new Map(), city = (x, y, top) => { const k = `${x.toFixed(2)},${y.toFixed(2)},${top?.toFixed(1)}`, g = known.get(k) ?? kit.ground(x, y, top); if (g) known.set(k, g); return g; };
  meet(light, walk.meet, city);
  let real = [];
  const guard = unmirrored(() => [light, backs, rows.far, rows.group, ...real], () => kit.far.index.river);
  scene.add(guard);
  const rows = addRows(scene, houses, { wear: 1 }), backs = bodies(gone, kit), ground = kit.floor(light, /^lv_(field|sett|road|kerb)/); // the caps of the garden walls are lv_kerb too, 2 m and more up and outside
  [light.name, backs.name] = ['floor_light', 'backs'];
  scene.add(light, backs);
  let thin = null, filled = null, job = 0, over = false;
  const free = (g) => kit.drop(g);
  return {
    ground, // the smooth floor: the real steps lie at most 9 cm above or below it
    walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, got = await Promise.all(PARTS.map((load) => load(kit)));
      await rows.full(eye);
      if (over || my !== job) return got.forEach(free);
      meet(got[0], walk.meet, city);
      real = got;
      thin = thinner(rows);
      filled = null;
      this.update(eye);
      scene.add(...got);
      light.visible = false;
    },
    light() { job++; real.forEach(free); real = []; thin = null; rows.light(); light.visible = true; },
    update(eye) {
      const changed = rows.update(eye);
      if (!thin || (filled && filled.distanceTo(eye) < 2)) return changed; // the same 2 m as in rows.js: only after it has filled its lists again
      filled = eye.clone();
      return thin(eye) || changed;
    },
    dispose() { over = true; this.light(); rows.dispose(); free(light); scene.remove(guard, backs); backs.geometry.dispose(); backs.material.dispose(); },
  };
}
