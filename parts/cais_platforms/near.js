// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Platforms, tracks, concourse and old entrance hall of Cais do Sodré station. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: far.glb (canopies, masts, tracks), room.glb (dark room behind the front doors), floor.glb (exact ground for the feet, never drawn). full(): part.glb (platforms, gates), halls.glb (concourse, entrance hall).
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/, DOORS = [[-667.5, -692.2], [-728.2, -667.9], [-746.0, -711.5]];      // front, side ways out north and south (pf_exits.py)

// Metres west from the head of the tracks and across them. 2: on the platforms, inside, in the streets beside them: all of it. 1: before the open doors and side ways out: the halls, platforms in the light version. 0: from the square one sees only roofs, and the dark room behind the doors.
export function close(x, y) { const s = -(x + 757) * .9425 + (y + 662) * .334, t = (x + 757) * .334 + (y + 662) * .9425, d = Math.min(...DOORS.map(([a, b]) => Math.hypot(x - a, y - b))), out = (x - DOORS[0][0]) * .9 + (y - DOORS[0][1]) * .4337; return s > -20 && s < 330 && Math.abs(t) < 110 || s > -112 && t > (s > -36 ? -44 : -28) && t < 20 && s <= -20 && out < 0 ? 2 : d < 60 ? 1 : 0; }

export async function addCaisPlatforms(scene, kit) {
  const [walk, light, room, feet] = await Promise.all([json('./data/walk.json'), kit.load('cais_platforms/far.glb', { join: true }), kit.load('cais_platforms/room.glb', { join: true }), kit.load('cais_platforms/floor.glb')]);
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  room.name = 'cais_platforms room'; scene.add(light, room); let real = null, halls = null, job = 0, gone = false;
  const show = eye => { const n = real ? close(eye.x, -eye.z) : 0; if (light.visible === n < 2 && room.visible === !n) return false; light.visible = n < 2; room.visible = !n; if (real) { real.visible = n > 1; halls.visible = n > 0; } return true; };
  return {
    ground: kit.floor(feet, FLOOR, kinds), walls: walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) { const my = ++job, g = await Promise.all(['cais_platforms/part.glb', 'cais_platforms/halls.glb'].map(f => kit.load(f, { join: true }))); if (gone || my !== job) return g.forEach(q => kit.drop(q)); [real, halls] = g; real.visible = halls.visible = false; scene.add(real, halls); show(eye); },
    light() { job++; if (real) { kit.drop(real); kit.drop(halls); } real = halls = null; light.visible = room.visible = true; },
    update(eye) { return show(eye); },
    dispose() { gone = true; this.light(); kit.drop(light); kit.drop(room); kit.drop(feet); },
  };
}
