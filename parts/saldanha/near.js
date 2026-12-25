// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Duque de Saldanha as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). Houses: houses.js on data/shape.json
import * as THREE from 'three';
import { offices } from '../windows/offices.js';
import { house } from './houses.js';
import { Skin } from './kit.js';
import { strew } from '../ground/strew.js';
import { MID, Many, bands, floorOf, lists, models, monument, monumentWalls, stairs } from './street.js';

const json = (f) => fetch(new URL(f, import.meta.url)).then((r) => { if (!r.ok) throw new Error('saldanha: ' + f + ' ' + r.status); return r.json(); });
// rooms and mirror of parts/windows, and the glass keeps its own colour: blue at the hotel, sea green on the balconies
export function glassOf(m) { offices(m, 70); const was = m.onBeforeCompile, key = m.customProgramCacheKey(), put = (s, a, b) => { if (s.split(a).length !== 2) throw new Error('saldanha: not once in the shader: ' + a); return s.replace(a, () => b); };
  m.onBeforeCompile = (s, r) => { was.call(m, s, r); s.fragmentShader = put(put(s.fragmentShader, 'diffuseColor.rgb = o.rgb;', 'vec3 wown = diffuseColor.rgb; diffuseColor.rgb = o.rgb * .8 + wown * .5;'), 'wm.a *= wglass;', 'wm.rgb *= mix(vec3(1.), diffuseColor.rgb / max(max(diffuseColor.r, diffuseColor.g), max(diffuseColor.b, .02)), wroom > .5 ? 0. : .45); wm.a *= wglass;'); }; m.customProgramCacheKey = () => key + ' own colour'; return m; }
export function joined(list) { const out = new Skin(); for (const s of list) { const k = out.pos.length / 3; for (const n of ['pos', 'nor', 'col', 'uv', 'win', 'wid']) for (const v of s[n]) out[n].push(v); for (const i of s.idx) out.idx.push(i + k); } return out; }

const TREES = ['tipuana', 'jacaranda', 'pear', 'plane', 'pagoda', 'lime'], SHRUB = /^small_/;
export async function addSaldanha(scene, kit) {
  const [shape, plan, walk, wood] = await Promise.all([json('./data/shape.json'), json('./data/floor.json'), json('./data/walk.json'), kit.load('saldanha/trees.glb')]), own = [], material = (o) => { const m = new THREE.MeshStandardMaterial({ vertexColors: true, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  const stone = material({ name: 'saldanha stone', roughness: .82 }), glass = glassOf(material({ name: 'saldanha glass', roughness: .06 })), bronze = material({ name: 'saldanha bronze', roughness: .5, metalness: .35 });
  const set = (fine) => { const all = Object.entries(shape).map(([n, b]) => house(n, b, fine)), g = new THREE.Group(); g.name = 'saldanha houses ' + (fine ? 'near' : 'far'); g.add(joined(all.map((h) => h.S)).mesh(stone, 'saldanha walls'), joined(all.map((h) => h.G)).mesh(glass, 'saldanha panes', true)); return g; };
  const base = await floorOf(plan, material), walls = walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), flat = kit.floor(base.group, /^saldanha_/, base.kinds), level = flat(...MID)?.z; if (level === undefined) throw new Error('saldanha: no ground under the monument');
  base.group.add(stairs(level, material)); const ground = kit.floor(base.group, /^saldanha_/, { ...base.kinds, saldanha_monument_steps: 'steps' }); walls.push(...monumentWalls(level));
  const all = lists(plan), tree = models(wood), posts = [...plan.trees.map(([x, y, z]) => ({ x, y, r: .28, z0: z, z1: z + 4 })), ...plan.lamps.map(([x, y, z]) => ({ x, y, r: .14, z0: z, z1: z + 6 })), ...['bench', 'shelter', 'metro', 'hydrant', 'charger', 'kiosk'].flatMap((n) => plan.things[n].map(([x, y, z]) => ({ x, y, r: { bench: .5, shelter: .3, kiosk: 2.1 }[n] ?? .2, z0: z, z1: z + 1 })))];
  const far = set(false), afar = TREES.filter((n) => all[n]).map((n) => new Many(scene, all[n], null, tree[n + '_far'], 0)), plain = monument(level, stone, bronze); scene.add(far, base.group, plain); for (const m of afar) m.update(new THREE.Vector3());
  let near = null, many = [], loaded = [], fine = null, on = false, gone = false; const last = new THREE.Vector3(), show = (v) => { far.visible = !v; plain.visible = !fine || !v; for (const m of afar) m.group.visible = !v; };
  return {
    ground, walls, posts,
    async full() {
      if (on) return; on = true; const got = await Promise.all([kit.load('props/road_kit.glb'), kit.load('props/shrubs.glb'), kit.load('saldanha/figures.glb'), kit.load('ground/basalt.glb', { dress: strew(ground, bands(ground)) }), kit.load('props/terrace_kit.glb')]); if (gone || !on) { got.forEach((g) => kit.drop(g)); return; }
      loaded = got; near = set(true); fine = monument(level, stone, bronze, got[2]); scene.add(near, fine, got[3]); const m = { ...tree, ...models(got[0]), ...models(got[1]), ...models(got[4]) }, reach = (n) => (TREES.includes(n) ? 70 : SHRUB.test(n) ? 22 : 45);
      many = Object.entries(all).map(([n, list]) => new Many(scene, list, m[n], m[n + '_far'], reach(n), !SHRUB.test(n))); for (const q of many) q.update(last); show(true);
    },
    light() { on = false; many.forEach((m) => m.dispose()); many = []; if (near) { near.traverse((o) => o.geometry?.dispose()); near.removeFromParent(); near = null; } if (fine) { fine.removeFromParent(); fine = null; } loaded.forEach((g) => kit.drop(g)); loaded = []; show(false); },
    update(eye) { last.copy(eye); let moved = false; for (const m of many) moved = m.update(eye) || moved; return moved; },
    dispose() { gone = true; this.light(); afar.forEach((m) => m.dispose()); for (const g of [far, base.group, plain]) { g.traverse((o) => o.geometry?.dispose()); g.removeFromParent(); } kit.drop(wood); base.drop(); own.forEach((m) => m.dispose()); },
  };
}
