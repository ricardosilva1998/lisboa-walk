// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// River terminal of Cais do Sodré: hall, turnstiles, waiting hall 3, gallery, gangway and pontoon of dock 3; the other piers as plain shapes. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: far.glb and shell.glb (light version: plain rest, and the station side with its concrete), floor.glb (exact ground for the feet, never drawn). full(): part.glb.
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/, NEAR = 60, C = Math.cos(5.26 * Math.PI / 180), S = Math.sin(5.26 * Math.PI / 180);
const ZONES = [[-10, 173, 0, 63], [96, 132, -48, 0]];      // building with canopy, dock 3: s from, to, t from, to (fframe.py)

// Is the real thing worth showing from here? Within 60 m of the building or of dock 3.
export function close(x, y) { const s = -C * (x + 741.8) + S * (y + 782.1), t = S * (x + 741.8) + C * (y + 782.1); return ZONES.some(([a, b, c, d]) => Math.hypot(Math.max(a - s, 0, s - b), Math.max(c - t, 0, t - d)) < NEAR); }

export async function addCaisFerry(scene, kit) {
  const [walk, light, shell, feet] = await Promise.all([json('./data/walk.json'), kit.load('cais_ferry/far.glb', { join: true }), kit.load('cais_ferry/shell.glb', { join: true }), kit.load('cais_ferry/floor.glb')]);
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  light.add(shell); scene.add(light); let real = null, job = 0, gone = false;
  const show = eye => { const n = !!real && close(eye.x, -eye.z); if (light.visible === !n) return false; light.visible = !n; if (real) real.visible = n; return true; };
  return {
    ground: kit.floor(feet, FLOOR, kinds), posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    walls: [...walk.walls, ...walk.door].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),      // door: the edge where one boards; leave it out once one may walk onto the boat
    async full(eye) { const my = ++job, g = await kit.load('cais_ferry/part.glb', { join: true }); if (gone || my !== job) return kit.drop(g); real = g; real.visible = false; scene.add(real); show(eye); },
    light() { job++; if (real) kit.drop(real); real = null; light.visible = true; },
    update(eye) { return show(eye); },
    dispose() { gone = true; this.light(); kit.drop(shell); kit.drop(light); kit.drop(feet); },
  };
}
