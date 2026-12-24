// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node patch.mjs <far folder>     prints { at, rings, tris, hide }: ground of ours at the open borders where the page hides the simple city's triangles by their middle although they reach past our line.
//   Run it from the tree whose place.json and near.js count. at: a height of that city, near.js leaves the patch out on another one. Then: node parts/ground/borders.mjs --city --online --all --far <far folder> sao_domingos
import { readFileSync } from 'node:fs';
const here = f => new URL(f, import.meta.url), { load, city } = await import('../ground/borders.mjs'), THREE = await import('three'), { floorOf } = await import('/app/places.js'), { addSaoDomingos } = await import('./near.js');
const far = process.argv[2], pl = JSON.parse(readFileSync(here('place.json'))), hide = [pl.outline, ...pl.hide], STREET = /asphalt|sett|tram|steps|lane|square|pavement|path/, STEP = .3, r3 = v => Math.round(v * 1e3) / 1e3;
// each spot: our open lines there, ours on the left; the corner between two of them bulges outwards
const SPOTS = [[[122, 103], [122.7, 112]], [[80.5, 134], [87.3, 148.3]], [[91.2, 166.5], [88.2, 171.5], [86, 173.3]]].map((l, i) => i === 1 ? l.reverse() : l);
const ins = (r, x, y) => { let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) { const [a, b] = r[i], [u, v] = r[j]; if (b > y !== v > y && x < (u - a) * (y - b) / (v - b) + a) c = !c; } return c; };
const side = ([a, b], [c, d], [x, y]) => ((c - a) * (y - b) - (d - b) * (x - a)) / Math.hypot(c - a, d - b);
const clip = (p, a, b, s) => p.flatMap((q, i) => { const n = p[(i + 1) % p.length], u = side(a, b, q) * s, v = side(a, b, n) * s, o = u >= 0 ? [q] : []; if (u * v < 0) { const t = u / (u - v); o.push([q[0] + (n[0] - q[0]) * t, q[1] + (n[1] - q[1]) * t]); } return o; });
const size = p => Math.abs(p.reduce((t, a, i) => { const b = p[(i + 1) % p.length]; return t + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2, B = [60, 90, 135, 180], full = city(B, far);
const kit = { load, floor: floorOf, drop() {}, bring() {}, defines: {}, renderer: { capabilities: { getMaxAnisotropy: () => 1 } }, far: new THREE.Group(), ground: full, toSun: new THREE.Vector3(-.766, .643, .025) }, us = await addSaoDomingos(new THREE.Scene(), kit), rings = [], tris = [];
const top = (x, y) => { const g = full(x, y); return g && (STREET.test(g.kind) || g.kind === 'stone') ? g.z : null; };
const smooth = (x, y) => { const z = [top(x, y)].filter(v => v !== null); for (let k = 0; k < 6; k++) { const a = k * Math.PI / 6, dx = .2 * Math.cos(a), dy = .2 * Math.sin(a), p = top(x + dx, y + dy), q = top(x - dx, y - dy); if (p !== null && q !== null) z.push(p, q); } return z.length ? z.reduce((a, b) => a + b) / z.length : null; };      // slopes the kerb
for (const line of SPOTS) {
  const inner = SPOTS.indexOf(line) === 0 ? 1 : side(line[0], line[1], [84, 160]) > 0 ? 1 : -1, legs = line.slice(1).map((b, i) => [line[i], b]);
  const height = (x, y) => { let best = .5, at = null; for (const [[ax, ay], [bx, by]] of legs) { const l = (bx - ax) ** 2 + (by - ay) ** 2, t = Math.max(0, Math.min(1, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l)), px = ax + t * (bx - ax), py = ay + t * (by - ay), d = Math.hypot(px - x, py - y); if (d < best) { best = d; const m = .02 * inner / Math.sqrt(l); at = [px - (by - ay) * m, py + (bx - ax) * m]; } } const z = smooth(x, y), g = at && us.ground(...at); return g ? z === null ? g.z : g.z + (z - g.z) * best / .5 : z; };
  const b = [Math.min(...line.map(p => p[0])) - 4, Math.min(...line.map(p => p[1])) - 3, Math.max(...line.map(p => p[0])) + 4, Math.max(...line.map(p => p[1])) + 3];
  city(b, far, (x, y, v, kind) => {
    if (!STREET.test(kind) || !hide.some(r => ins(r, x, y))) return false;
    let rest = v.map(p => [p[0], -p[2]]); if (size(rest) < .02) return false;
    for (const [a, c] of legs) { const out = clip(rest, a, c, -inner); rest = clip(rest, a, c, inner);
      if (out.length < 3 || size(out) < .01) continue; const m = out.reduce((t, p) => [t[0] + p[0] / out.length, t[1] + p[1] / out.length], [0, 0]);
      if ([pl.outline, pl.hide[0], pl.hide[1]].some(r => ins(r, ...m))) continue;
      rings.push(out.map(p => p.map(r3))); const todo = out.slice(2).map((p, i) => [out[0], out[i + 1], p]);
      while (todo.length) { const t = todo.pop(), l = t.map((p, i) => Math.hypot(p[0] - t[(i + 1) % 3][0], p[1] - t[(i + 1) % 3][1])), k = l.indexOf(Math.max(...l)); if (l[k] > STEP) { const p = t[k], q = t[(k + 1) % 3], o = t[(k + 2) % 3], c = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2]; todo.push([p, c, o], [c, q, o]); continue; }
        const w = side(t[0], t[1], t[2]) > 0 ? t : [t[0], t[2], t[1]], z = w.map(p => height(...p)); if (size(w) > 1e-5 && z.every(h => h !== null)) tris.push(w.flatMap((p, i) => [r3(p[0]), r3(p[1]), r3(z[i])])); } }
    return false; });
}
// two faults of the simple city: a point 1 m too high in the corner of the bank (olive spike by the green door), and two pieces of ground under the white house that reach over our lane, their middles just outside our outline.
// hide: a tiny ring round the middle of each such triangle, for place.json. The spike's triangles come back with the point as low as our floor; the others lie under our lane and under the house
const SPIKE = [121.3, 103.3], hides = [], known = [pl.outline, ...pl.hide.filter(r => size(r) > .02)];
city([115, 95, 130, 110], far, (x, y, v, kind) => { const t = v.map(p => [p[0], -p[2], p[1]]), k = t.findIndex(p => Math.hypot(p[0] - SPIKE[0], p[1] - SPIKE[1]) < .02 && p[2] > 5.8); if (kind !== 'block' || k < 0 || known.some(r => ins(r, x, y))) return false;
  hides.push([x, y]); t[k][2] = us.ground(...SPIKE).z - .05; tris.push(t.flat().map(r3)); return false; });
const spike = hides.length;
if (spike) tris.push([[120.09, 102.83, 4.996], [...SPIKE, us.ground(...SPIKE).z - .05], [120.09, 103.66, us.ground(120.09, 103.7).z - .02]].flat().map(r3));      // the slit the spike covered, between the bank and our edge (Ground, 24 Dec)
city([84, 146, 93, 158], far, (x, y, v, kind) => { if (kind === 'block' && !known.some(r => ins(r, x, y)) && v.some(p => Math.hypot(p[0] - 85.81, -p[2] - 150.62) < .02) && v.some(p => Math.hypot(p[0] - 91.09, -p[2] - 155.91) < .02)) hides.push([x, y]); return false; });
if (spike !== 6 || hides.length !== 8) console.error(`far-2200 has 6 and 2, far-2350 none; here: ${spike} spike triangles, ${hides.length - spike} under the white house; look at both spots again`);
// the simple city's low walls along the edge of our terrace: ours, with its railing, stands there, and our line cuts them so that some keep one side only and show their inside (City, 24 Dec). What is left of them goes. On far-2350 the wall at x 95.5 to 97.3 and the hump at x 109 are still there, says City
const [EA, EB] = [[84.5, 115], [122, 103]], low = hides.length; city([86, 100, 124, 118], far, (x, y, v, kind) => { if (known.some(r => ins(r, x, y)) || v.some(p => Math.abs(side(EA, EB, [p[0], -p[2]])) > 1.2)) return false;
  const t = ((x - EA[0]) * (EB[0] - EA[0]) + (y - EA[1]) * (EB[1] - EA[1])) / ((EB[0] - EA[0]) ** 2 + (EB[1] - EA[1]) ** 2), floor = us.ground(EA[0] + t * (EB[0] - EA[0]), EA[1] + t * (EB[1] - EA[1]) + .1)?.z ?? 99;
  if (kind === 'stone' || kind === 'block' && v.some(p => p[1] > floor + .35)) hides.push([x, y]); return false; });      // block: humps of its garden ground that stick out of our edge, up to 1 m near (109.8, 107)
console.error(`${hides.length - low} triangles of low walls and humps`);
const at = [[122.9, 108.5], [123.8, 110.8]].map(([x, y]) => [x, y, r3(full(x, y).z)]);      // inside the box of our outline, borders.mjs hands us no more; on a street that stays: the page knows no ground elsewhere
console.error(`${rings.length} pieces, ${rings.reduce((t, r) => t + size(r), 0).toFixed(1)} m2, ${tris.length} triangles`); console.log(JSON.stringify({ at, rings, tris, hide: hides.map(([x, y]) => [[x - .03, y - .03], [x + .03, y - .03], [x, y + .04]].map(p => p.map(r3))) })); process.exit(0);
