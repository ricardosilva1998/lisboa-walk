// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua dos Fanqueiros from Praça da Figueira to Rua da Alfândega in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking), wires.glb (tram wires, traffic lights, signs) and the painted rows. full(): the houses of parts/chiado/rows.js with their shops, balconies and wall lanterns
import { rest } from '../ground/rest.js';
import { addRows, farMesh } from '../chiado/rows.js';
import { meet } from '../comercio/near.js';
import { lay } from '../ground/lay-next.js';
import { kerb } from '../kerb/kerb.js';

const KINDS = { fanqueiros_floor_asphalt: 'asphalt', fanqueiros_floor_calcada: 'calcada', fanqueiros_floor_calcada_stone: 'calcada', fanqueiros_floor_sett: 'sett', fanqueiros_floor_sett_rail: 'sett', fanqueiros_floor_key_calcada: 'calcada', fanqueiros_floor_key_wline: 'asphalt' };
const LIFT = { fanqueiros_floor_asphalt: 0.005, fanqueiros_floor_key_wline: 0.006, fanqueiros_floor_sett_rail: 0.008 }; // as in ground.py; beyond y -640 the only asphalt is the rails' grooves
const GOODS = /^(cakes|gold|souvenir|display|cafe|clothes)d?[012]solid$/; // behind shop glass: nobody sees their shadow, and in the sun map they were a quarter of our triangles
const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };

// Beyond 110 m rows.js draws every front as its own painted mesh, up to 77 draws in one view: where a whole block of ten is that far off, one mesh stands for it
export function blocks(rows, defines, scene) {
  let list = null;
  const drop = () => { list?.forEach((b) => { scene.remove(b.mesh); b.mesh.geometry.dispose(); }); list = null; };
  return { drop, update() {
    const painted = rows.group.visible ? rows.group.children.filter((o) => o.name === 'rows_far') : [];
    if (painted.length !== rows.list.length) return drop();
    if (!list) { list = []; const order = rows.list.map((f, i) => i).sort((a, b) => rows.list[b].a[1] - rows.list[a].a[1]); for (let i = 0; i < order.length; i += 10) { const part = order.slice(i, i + 10), mesh = farMesh(part.map((k) => rows.list[k]), defines, 10.6); mesh.material.dispose(); mesh.material = rows.far.material; mesh.name = 'rows_block'; scene.add(mesh); list.push({ mesh, own: part.map((k) => painted[k]) }); } }
    for (const b of list) { b.mesh.visible = b.own.every((o) => o.visible); for (const o of b.own) o.layers.mask = b.mesh.visible ? 0 : 1; }
  } };
}

export async function addFanqueiros(scene, kit) {
  const [place, houses, open, posts, line, floor, wires] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/open.json'), json('./data/posts.json'), json('./kerb.json'), kit.load('fanqueiros/floor.glb'), kit.load('fanqueiros/wires.glb')]);
  // Side streets and the south end run down or up to the ground that is there. Neighbours load on their own, so the edges ask again; our own floor stays silent then, or it would answer itself
  let ground = null, known = '', wait = 1;
  const heights = () => open.edges.flatMap(([ax, ay, bx, by]) => { const l = Math.hypot(bx - ax, by - ay); return [0.1, 0.5, 0.9].flatMap((t) => [-0.3, 0.3].map((d) => kit.ground(ax + (bx - ax) * t + ((by - ay) / l) * d, ay + (by - ay) * t - ((bx - ax) / l) * d)?.z.toFixed(2))); }).join();
  const level = (x, y, top) => { const g = kit.ground(x, y, top); return g && y < -640 && Math.abs(g.z - top + 1.5) > 0.08 ? null : g; }; // at the Cebolas' corner paving and kerb join their paving, not the road 12 cm lower beside it (top: the corner's own height + 1.5, from meet())
  const over = (up) => (x, y, top) => { const g = kit.ground(x, y, top); return g && y < -640 ? { ...g, z: g.z + up } : g; }; // rails, their grooves and the white stripes stay on top of the setts
  const join = () => { const own = ground; ground = null; const now = heights(); if (own && now === known) { ground = own; return; } known = now; todo.length = 0; floor.traverse((o) => o.isMesh && todo.push(o)); ground = own; };
  const todo = [], step = () => { const own = ground, o = todo.shift(); ground = null; meet(o, open.edges, /calcada/.test(o.material.name) ? level : over(LIFT[o.material.name] ?? 0)); ground = todo.length ? own : kit.floor(floor, /./, KINDS); }; // one surface a picture: all at once held up a walker on Rua Augusta for 64 ms (Windows, 24 December). Until the last one the floor from before carries
  join(); while (todo.length) { await rest(); step(); }
  const rows = addRows(scene, houses, { near: 14, street: 10.6, wear: 1, windows: 10.6, roofs: await json('./data/roofs.json') }), far = blocks(rows, kit.defines, scene);
  lay(floor, { outline: place.outline, walls: rows.walls, posts: posts.map(([x, y, r]) => ({ x, y, r })), use: 1 }); // worn asphalt and paving: parts/ground
  for (const [x, y, z, turn] of open.lamps) rows.spot('lamp', x, y, z, turn);
  scene.add(floor, wires);
  const poles = posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), row = kerb((x, y, top) => ground?.(x, y, top), line.lines, { posts: poles, walls: rows.walls, open: line.open }); let job = 0; // parked cars, signs and bins: kerb.json, lines by parts/kerb/rows.py
  return {
    ground: (x, y, top) => ground?.(x, y, top) ?? null, walls: [...rows.walls, ...row.walls], posts: [...poles, ...row.posts],
    async full() { const my = ++job; await Promise.all([rows.full(), row.load(kit)]); if (my !== job) return row.drop(kit); scene.add(row.root); },
    light() { job++; row.drop(kit); rows.light(); far.update(); },
    update(eye, dt = 0) { if (todo.length) step(); else if ((wait -= dt) < 0) { wait = 1; join(); } const parked = row.update(eye), changed = rows.update(eye); far.update(); if (changed) for (const o of rows.group.children) if (GOODS.test(o.name)) o.castShadow = false; return changed || parked; },
    dispose() { job++; row.drop(kit); far.drop(); rows.dispose(); kit.drop(floor); kit.drop(wires); },
  };
}
