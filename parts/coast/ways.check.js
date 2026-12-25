// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// walks data/ways.json there and back in the page with the walk's own floor and obstacles (app/places.js), in the light and in the full form, and says where one is stopped: view.mjs --place coast --near ways.check.js --cams <any>
import { addCoast as add } from './look.js';
import { floorOf, obstacles } from '/app/places.js';
export async function addCoast(scene, kit) {
  const ways = await (await fetch(new URL('./data/ways.json', import.meta.url))).json(), p = await add(scene, { ...kit, floor: floorOf }), near = obstacles(p.walls, p.posts), full = p.full.bind(p);
  const walk = form => { for (const [name, way] of Object.entries(ways)) for (const line of [way, [...way].reverse()]) { let z = null, bad = [], steps = 0; for (let i = 1; i < line.length; i++) { const [a, b] = [line[i - 1], line[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .1); for (let k = 0; k < n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n, g = p.ground(x, y, z === null ? 0 : z + .5), hit = g && near(x, y, .25).find(t => t.z0 < g.z + 1.6 && t.z1 > g.z + .3); steps++; if (!g || hit || z !== null && Math.abs(g.z - z) > .2) bad.push([x.toFixed(1), y.toFixed(1), g ? g.z.toFixed(2) : 'no floor', hit ? 'hit ' + JSON.stringify(hit).slice(0, 120) : '']); if (g) z = g.z; } }
    console.warn(form, name, line === way ? 'there' : 'back', steps, 'steps', bad.length ? 'STOPPED ' + bad.length + ' ' + JSON.stringify(bad.slice(0, 3)) : 'free', 'ends at', z?.toFixed(2)); } };
  walk('light'); p.full = async e => { await full(e); walk('full'); }; return p;
}
