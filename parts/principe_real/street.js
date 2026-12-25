// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Street furniture of Praça do Príncipe Real: garden lamps, benches, hedge and shrubs along the beds, on the tram road masts, wires, posts, a stop post and the direction signs. All from the floor mesh (bed edges, kerbs), made in the page.
// street() is called once in addPrincipeReal (walls and posts must be there at once); shown with full().
// Photos 24, 73 (masts, wires), 49, 167, 168 (lamps), 169 (benches; the ring round the cedar is cedar.py's), 99, 115 (posts, signs).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

// the two tracks, from the map (ways 624996575, 625005982)
const TRACKS = [
  [[-556.1, 432.5], [-564.9, 439.2], [-572, 445.5], [-579.3, 452.8], [-585.2, 459.5], [-592.1, 469.7], [-599.9, 484.7], [-605.6, 496.7], [-610.7, 505.2], [-619.2, 517.6], [-629, 530.2], [-639.3, 543.3], [-651.2, 558.7], [-671.1, 583], [-691.8, 607.9], [-709.3, 627.6], [-717.9, 634.3]],
  [[-554.9, 427], [-568.7, 438.2], [-576.3, 444.9], [-587.3, 457.3], [-594.9, 467.7], [-602.6, 483.6], [-610, 500], [-617.1, 510.5], [-624.3, 519.8], [-637.6, 536.7], [-650.1, 551], [-690.2, 599.7], [-705.3, 617], [-719.8, 631]],
];
const MIDDLE = [-680, 510], STOP = [-626.3, 526.6], SIGN = [-606.4, 473.9], SIGNS = ['↑ Cais do Sodré', '↑ Bairro Alto', '↑ Chiado', 'R. Século →', 'S. Bento →'];
// nothing of this in these rounds [x, y, radius]: cedar and its benches, monument, basin with its fence, fig, the two kiosks, playground
const KEEP = [...[[-672, 520.12], [-657.62, 520.5], [-690, 532.25], [-712, 540], [-720.12, 484.75], [-666, 484], [-674.75, 501.4], [-648.35, 497.9]].map(([x, y]) => [x, y, 2.2]), // benches and busts of things.py
  [-634.9, 530.8, 1.5], [-621, 482.2, 2.4], [-727, 470.4, 2.5], [-655.9, 546.2, 2.5], [-637.8, 522.9, 2.5], [-586.8, 446.4, 2], // gaps where mapped ways go through (near.check.mjs)
  [-661.6, 499.1, 15], [-644, 487.6, 7], [-690, 503.2, 15], [-690.7, 549.1, 9], [-618.6, 487, 4.5], [-701.5, 587.7, 4.5], [-731, 508, 9]];
const IRON = [.022, .045, .033], DARK = [.015, .018, .017], WOOD = [.14, .034, .018], PANE = [.42, .40, .30], BIN = [.02, .06, .04], WHITE = [.75, .74, .70], YELLOW = [.75, .52, .04];

const tint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); g.deleteAttribute('uv'); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };
const box = (w, h, d, x, y, z, rgb) => tint(new THREE.BoxGeometry(w, h, d).translate(x, y, z), rgb);
const tube = (r0, r1, h, y, n, rgb, open = true) => tint(new THREE.CylinderGeometry(r1, r0, h, n, 1, open).translate(0, y + h / 2, 0), rgb);
// standing at plan x, y, height z; the local z axis looks towards (fx, fy), the local x axis rises `slope` a metre
const stand = (x, y, z, fx = 0, fy = -1, slope = 0, sx = 1, s = 1) => new THREE.Matrix4().makeBasis(new THREE.Vector3(-fy * sx, slope * sx, -fx * sx), new THREE.Vector3(0, s, 0), new THREE.Vector3(fx * s, 0, -fy * s)).setPosition(x, z, -y);

const lampShape = () => mergeGeometries([tube(.17, .1, .5, -.04, 6, IRON), tube(.07, .045, 2.75, .44, 5, IRON), tube(.05, .14, .16, 3.12, 4, IRON), tube(.13, .22, .44, 3.28, 4, PANE, false),
  tube(.29, .04, .22, 3.72, 4, IRON, false), tube(.035, 0, .16, 3.92, 4, IRON), ...[0, 1, 2, 3].map((i) => box(.022, .46, .022, 0, 3.5, 0, IRON).translate(.19 * Math.cos(i * Math.PI / 2), 0, .19 * Math.sin(i * Math.PI / 2)))]);
function benchShape() { const p = [0, 1, 2, 3].map((i) => box(1.8, .035, .085, 0, .44, -.14 + i * .11, WOOD)); for (const [y, z] of [[.62, -.23], [.78, -.27]]) p.push(box(1.8, .11, .03, 0, y, z, WOOD));
  for (const x of [-.75, .75]) p.push(box(.05, .46, .06, x, .2, .17, DARK), box(.05, .9, .06, x, .42, -.22, DARK), box(.05, .05, .44, x, .4, -.02, DARK), box(.05, .045, .42, x, .62, .0, DARK)); return mergeGeometries(p); }
// road mast: the arm reaches towards local +z, over the road
const mastShape = () => mergeGeometries([tube(.17, .13, .9, -.05, 6, IRON), tube(.1, .065, 7.1, .85, 6, IRON), box(.07, .07, 1.7, 0, 7.75, .85, IRON), box(.05, .05, 1.2, 0, 0, 0, IRON).rotateX(-.62).translate(0, 7.35, .5),
  tube(.06, .24, .22, 7.5, 8, IRON, false), tint(new THREE.CircleGeometry(.2, 8).rotateX(Math.PI / 2).translate(0, 7.49, 1.7), PANE)].map((g, i) => (i === 4 ? g.translate(0, 0, 1.7) : g)));
const postShape = () => mergeGeometries([tube(.055, .042, .86, -.03, 6, DARK), tint(new THREE.SphereGeometry(.068, 6, 4).translate(0, .87, 0), DARK)]);
const binShape = () => mergeGeometries([tube(.17, .21, .78, -.02, 8, BIN), tube(.23, .2, .08, .74, 8, DARK, false), tube(.03, .03, 1.05, -.02, 4, DARK).translate(0, 0, -.25)]);
// blue square with a white triangle, at the zebras (photo 116); grey cabinet with a plinth (photo 24)
const crossingShape = () => mergeGeometries([tube(.03, .03, 2.7, -.03, 6, [.32, .33, .34]), box(.6, .6, .03, 0, 2.55, .04, [.02, .09, .36]), tint(new THREE.CircleGeometry(.27, 3, Math.PI / 2).translate(0, 2.5, .058), WHITE), box(.05, .2, .004, 0, 2.5, .06, DARK), box(.6, .6, .01, 0, 2.55, .02, [.30, .31, .32])]);
const cabinetShape = () => mergeGeometries([box(.86, .12, .4, 0, .04, 0, [.30, .29, .27]), box(.8, 1.15, .34, 0, .66, 0, [.34, .36, .35]), box(.86, .05, .42, 0, 1.25, 0, [.40, .42, .41]), box(.012, 1.05, .01, 0, .66, .172, DARK), box(.03, .12, .02, .06, .72, .175, DARK)]);
const stopShape = () => mergeGeometries([tube(.035, .035, 2.55, -.03, 6, DARK), box(.36, .5, .05, 0, 2.72, 0, YELLOW), box(.3, .14, .056, 0, 2.62, 0, DARK), box(.3, .42, .03, 0, 1.45, .03, WHITE)]);
// hedge: one metre of clipped box, its top and sides uneven; bush: a lumpy ball, radius 1
function lumpy(g, k) { const p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const q = 1 + k * Math.sin(v.x * 9.1 + v.y * 5.3) * Math.sin(v.z * 7.7 + v.y * 8.9 + 1); if (v.y > -.03) p.setXYZ(i, v.x, v.y * q, v.z * q); } g.computeVertexNormals(); return g; }
const hedgeShape = () => lumpy(new THREE.BoxGeometry(1.04, .5, .36, 3, 1, 1).translate(0, .19, 0), .22);
const bushShape = () => lumpy(new THREE.IcosahedronGeometry(1, 1).scale(1, .8, 1).translate(0, .55, 0), .3);

// the loops round the beds, the bed on the left
function loops(at, { v, f }) {
  const P = (i) => [at[0] + v[3 * i] / 100, at[1] + v[3 * i + 1] / 100], edges = new Set(), next = new Map();
  for (let i = 0; i < f.length; i += 3) for (let k = 0; k < 3; k++) edges.add(`${f[i + k]} ${f[i + (k + 1) % 3]}`);
  for (const e of edges) { const [a, b] = e.split(' ').map(Number); if (!edges.has(`${b} ${a}`)) next.set(a, [...next.get(a) ?? [], b]); }
  const out = []; for (const [start, l] of next) while (l.length) { const loop = [P(start)]; for (let a = l.pop(); a !== undefined; a = next.get(a)?.pop()) loop.push(P(a)); out.push(loop); }
  return out;
}
// every `step` metres along a line: [x, y, ux, uy]
function along(line, step, from = step / 2) { const out = []; let gone = from; for (let i = 1; i < line.length; i++) { const [a, b] = [line[i - 1], line[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (!l) continue; const ux = (b[0] - a[0]) / l, uy = (b[1] - a[1]) / l; for (; gone < l; gone += step) out.push([a[0] + ux * gone, a[1] + uy * gone, ux, uy]); gone -= l; } return out; }
const cross = (ax, ay, bx, by, [cx, cy, dx, dy]) => { const d = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx); if (Math.abs(d) < 1e-9) return null; const t = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / d, u = ((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / d; return t >= 0 && t <= 1 && u >= 0 && u <= 1 ? t : null; };

export function street({ plan, ground, material }) {
  const posts = [], walls = [], things = [], made = new Map(), group = Object.assign(new THREE.Group(), { name: 'pr street' }), geometries = [], textures = [];
  const Z = (x, y) => ground(x, y)?.z, kind = (x, y) => ground(x, y)?.kind, road = (x, y) => /asphalt|sett/.test(kind(x, y) ?? '');
  const free = (x, y, r = 0) => KEEP.every(([a, b, c]) => Math.hypot(x - a, y - b) > c + r) && plan.trees.every(([a, b]) => Math.hypot(x - a, y - b) > .8 + r);
  const apart = (list, x, y, d) => list.every(([a, b]) => Math.hypot(x - a, y - b) > d);
  const put = (name, m) => (made.get(name) ?? made.set(name, []).get(name)).push(m);
  // a thing stands: its feet for the check, its circle for the walker
  const thing = (name, x, y, r, h, z = Z(x, y)) => { things.push({ name, x, y, z, r }); posts.push({ x, y, r, z0: z - .3, z1: z + h }); };

  // ---------- beds: lamps just inside their edge, benches before it on the path, hedge along the edges towards the road, shrubs inside
  const beds = loops(plan.at, plan.mesh.grass), edge = beds.flatMap((l) => along(l, 1)).filter(([x, y]) => kind(x, y) !== undefined);
  const lamps = [], benches = [];
  for (const [x, y, ux, uy] of edge) { const [X, Y] = [x - uy * .2, y + ux * .2]; if (kind(X, Y) === 'grass' && free(X, Y) && apart(lamps, X, Y, 19)) lamps.push([X, Y]); }
  for (const [x, y] of lamps) { put('lamp', stand(x, y, Z(x, y))); thing('lamp', x, y, .17, 3.5); }
  for (const [x, y, ux, uy] of edge) {
    const [fx, fy] = [uy, -ux], [X, Y] = [x + fx * .55, y + fy * .55], ends = [-.75, .75].map((s) => [X + ux * s, Y + uy * s]);
    if (![[X, Y], ...ends, [X + fx * 1.4, Y + fy * 1.4]].every(([a, b]) => kind(a, b) === 'loose') || ![-.8, .8].every((s) => kind(x - uy * .3 + ux * s, y + ux * .3 + uy * s) === 'grass') || !free(X, Y, 1) || !apart(benches, X, Y, 18) || !apart(lamps, X, Y, 2)) continue;
    const [za, zb] = ends.map(([a, b]) => Z(a, b)), z = (za + zb) / 2, slope = (zb - za) / 1.5; benches.push([X, Y]);
    // the local x axis of a bench facing f runs along -u
    put('bench', stand(X, Y, z, fx, fy, -slope));
    for (const s of [-.62, 0, .62]) posts.push({ x: X + ux * s, y: Y + uy * s, r: .32, z0: z - .3, z1: z + .9 });
    ends.forEach(([a, b], i) => things.push({ name: 'bench', x: a, y: b, z: z + (i - .5) * 1.5 * slope, r: .3 }));
    if (benches.length % 2 && kind(X + ux * 1.35, Y + uy * 1.35) === 'loose') { const [a, b] = [X + ux * 1.35, Y + uy * 1.35]; put('bin', stand(a, b, Z(a, b), fx, fy)); thing('bin', a, b, .24, .85); }
  }
  for (const loop of beds) {
    const pts = along(loop, 1.3, 0).map(([x, y, ux, uy]) => { const out = [uy, -ux], open = [...Array(24).keys()].some((i) => road(x + out[0] * (i + 1) * .5, y + out[1] * (i + 1) * .5)); return { p: [x - uy * .24, y + ux * .24], open }; });
    for (let i = 1; i < pts.length; i++) { const { p: [ax, ay], open } = pts[i - 1], { p: [bx, by] } = pts[i], l = Math.hypot(bx - ax, by - ay); if (!open || !pts[i].open || l < .4 || l > 1.6) continue;
      const [x, y] = [(ax + bx) / 2, (ay + by) / 2], za = Z(ax, ay), zb = Z(bx, by); if (za === undefined || zb === undefined || kind(x, y) !== 'grass' || !free(x, y) || !apart(lamps, x, y, .8)) continue;
      const ux = (bx - ax) / l, uy = (by - ay) / l, z = (za + zb) / 2; put('hedge', stand(x, y, z, uy, -ux, (zb - za) / l, l)); walls.push({ ax: bx, ay: by, bx: ax, by: ay, z0: z - .3, z1: z + .5 }); things.push({ name: 'hedge', x, y, z: Z(x, y), r: .18 }); }
  }
  const bushes = [], lamped = [...lamps];
  for (const [i, [x, y]] of plan.shrubs.entries()) { const r = .5 + .35 * Math.abs(Math.sin(i * 12.9)); if (kind(x, y) !== 'grass' || !free(x, y, r) || !apart(bushes, x, y, 7.5) || !apart(lamped, x, y, 1.2) || [0, 1, 2, 3, 4, 5].some((k) => kind(x + (r + .25) * Math.cos(k), y + (r + .25) * Math.sin(k)) !== 'grass')) continue;
    bushes.push([x, y]); const z = Z(x, y); put('bush', stand(x, y, z - .06, Math.cos(i), Math.sin(i), 0, r, r)); thing('bush', x, y, r * .7, 1, z); }

  // ---------- tram road: masts on the garden's kerb with cross wires to the houses opposite, wires over both tracks, posts near the zebras, the stop
  const toKerb = (x, y, nx, ny) => { for (let d = 0; d < 14; d += .1) { const k = kind(x + nx * d, y + ny * d); if (k === 'calcada') return d; if (k === undefined) return null; } return null; };
  const garden = ([, , ux, uy], x, y) => { const s = (MIDDLE[0] - x) * -uy + (MIDDLE[1] - y) * ux > 0 ? 1 : -1; return [-uy * s, ux * s]; };
  const wire = [], v = (x, y, z) => new THREE.Vector3(x, z, -y), line = (a, b, sag) => { const m = a.clone().lerp(b, .5); m.y -= sag; wire.push(a, m, m, b); };
  for (const track of TRACKS) { const pts = along(track, 6, 1).filter(([x, y]) => road(x, y)).map(([x, y]) => v(x, y, Z(x, y) + 5.8)); for (let i = 1; i < pts.length; i++) if (pts[i - 1].distanceTo(pts[i]) < 9) line(pts[i - 1], pts[i], .03); }
  const masts = []; let spans = 0;
  for (const q of along(TRACKS[1], 27, 9)) {
    const [x, y] = q, [nx, ny] = garden(q, x, y), d = toKerb(x, y, nx, ny); if (d === null) continue;
    const [X, Y] = [x + nx * (d + .3), y + ny * (d + .3)]; if (kind(X, Y) === undefined || road(X, Y) || !free(X, Y, -.5) || !apart(masts, X, Y, 12)) continue;
    masts.push([X, Y]); const z = Z(X, Y); put('mast', stand(X, Y, z, -nx, -ny)); thing('mast', X, Y, .17, 8, z);
    let reach = 26, hit = false; for (const [ax, ay, bx, by] of plan.walls) { const t = cross(X, Y, X - nx * 26, Y - ny * 26, [ax, ay, bx, by]); if (t !== null && t * 26 < reach && t * 26 > 5) { reach = t * 26; hit = true; } }
    if (hit) { spans++; line(v(X, Y, z + 6.5), v(X - nx * reach, Y - ny * reach, z + 6.5), .2); }
  }
  const zebra = []; { const { v: p } = plan.mesh.paint; for (let i = 0; i < p.length; i += 3) zebra.push([plan.at[0] + p[i] / 100, plan.at[1] + p[i + 1] / 100]); }
  // one sign and, at every third, a cabinet beside a zebra, on the pavement .4 m behind the kerb
  { const middles = []; for (const p of zebra) { const m = middles.find((q) => Math.hypot(q.x / q.n - p[0], q.y / q.n - p[1]) < 7); if (m) { m.x += p[0]; m.y += p[1]; m.n++; } else middles.push({ x: p[0], y: p[1], n: 1 }); }
    middles.forEach((q, i) => { const [x, y] = [q.x / q.n, q.y / q.n]; if (Math.hypot(x + 624, y - 527) < 9) return; /* the tram stop: mapped paths on both sides */ let best = null; for (let k = 0; k < 24; k++) { const [ux, uy] = [Math.cos(k * .2618), Math.sin(k * .2618)]; for (let d = 1; d < 9; d += .2) if (kind(x + ux * d, y + uy * d) === 'calcada') { const [X, Y] = [x + ux * (d + .45), y + uy * (d + .45)]; if (kind(X, Y) === 'calcada' && apart(zebra, X, Y, 2.3) && apart([...masts, ...plan.posts], X, Y, .9) && free(X, Y) && (!best || d < best[0])) best = [d, X, Y, ux, uy]; break; } }
      if (!best) return; const [, X, Y, ux, uy] = best; put('crossing', stand(X, Y, Z(X, Y), -uy, ux)); thing('crossing', X, Y, .06, 2.8); if (i % 3 === 1) { const [a, b] = [X + ux * .5 + uy * 1.6, Y + uy * .5 - ux * 1.6]; if (kind(a, b) === 'calcada' && free(a, b) && apart([...masts, ...plan.posts, ...zebra], a, b, 1.2)) { put('cabinet', stand(a, b, Z(a, b), -ux, -uy)); thing('cabinet', a, b, .42, 1.3); } } }); }
  const bollards = [];
  for (const q of along(TRACKS[1], 1.9)) for (const side of [1, -1]) {
    const [x, y] = q, [gx, gy] = garden(q, x, y), [nx, ny] = [gx * side, gy * side], d = toKerb(x, y, nx, ny); if (d === null) continue;
    const [X, Y] = [x + nx * (d + .3), y + ny * (d + .3)], [bx, by] = [x + nx * (d + 1.9), y + ny * (d + 1.9)];
    if (kind(X, Y) !== 'calcada' || kind(bx, by) === undefined || road(bx, by) || apart(zebra, X, Y, 8) || !apart(zebra, X, Y, 2.6) || !apart([...bollards, ...plan.posts, ...masts], X, Y, 1.6)) continue;
    bollards.push([X, Y]); put('post', stand(X, Y, Z(X, Y))); thing('post', X, Y, .07, .9);
  }
  { const q = along(TRACKS[1], 1).reduce((a, b) => (Math.hypot(a[0] - STOP[0], a[1] - STOP[1]) < Math.hypot(b[0] - STOP[0], b[1] - STOP[1]) ? a : b)), [x, y, ux, uy] = q, [nx, ny] = garden(q, x, y), d = toKerb(x, y, nx, ny);
    if (d !== null) { const [X, Y] = [x + nx * (d + .45), y + ny * (d + .45)]; put('stop', stand(X, Y, Z(X, Y), ux, uy)); thing('stop', X, Y, .08, 2.9); } }

  // ---------- direction signs on the small island (photo 115): names of districts and streets, read from both ways along the road
  const c = new OffscreenCanvas(512, 320), g = c.getContext('2d'); g.fillStyle = '#eeeee8'; g.fillRect(0, 0, 512, 320); g.font = 'bold 40px Helvetica, Arial, sans-serif'; g.textBaseline = 'middle';
  SIGNS.forEach((t, i) => { g.fillStyle = '#1a1a1a'; g.fillRect(0, i * 64, 512, 6); g.fillText(t, 24, i * 64 + 36); });
  const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; textures.push(map);
  const [sx, sy] = SIGN, sz = Z(sx, sy), face = stand(sx, sy, sz, -.45, .89);
  put('signpost', face); thing('signs', sx, sy, .09, 3.4, sz);
  const boards = mergeGeometries([0, Math.PI].map((turn) => new THREE.PlaneGeometry(1.3, .82).translate(0, 0, .06).rotateY(turn).translate(0, 2.85, 0))).applyMatrix4(face);

  const paint = material({ name: 'pr_street', vertexColors: true, roughness: .6, metalness: .2 });
  const green = material({ name: 'pr_hedge', color: new THREE.Color(.05, .08, .03), roughness: .95 });
  const SHAPES = { lamp: lampShape, bench: benchShape, mast: mastShape, post: postShape, bin: binShape, stop: stopShape, crossing: crossingShape, cabinet: cabinetShape, signpost: () => mergeGeometries([tube(.06, .06, 3.3, -.03, 6, DARK), box(1.34, .86, .1, 0, 2.85, 0, DARK)]), hedge: hedgeShape, bush: bushShape };
  const rest = [], one = [];      // hedge and bush stay instances: near.js takes their places from them; all else is one mesh, one draw
  for (const [name, list] of made) if (!/hedge|bush/.test(name)) { const geo = SHAPES[name](); for (const m of list) one.push(geo.clone().applyMatrix4(m)); geo.dispose(); } else rest.push([name, list]);
  if (one.length) { const geo = mergeGeometries(one), o = new THREE.Mesh(geo, paint); one.forEach((g) => g.dispose()); o.name = 'pr st furniture'; o.castShadow = o.receiveShadow = true; geometries.push(geo); group.add(o); }
  for (const [name, list] of rest) { const geo = SHAPES[name](), o = new THREE.InstancedMesh(geo, /hedge|bush/.test(name) ? green : paint, list.length); list.forEach((m, i) => o.setMatrixAt(i, m)); o.name = 'pr st ' + name; o.castShadow = o.receiveShadow = true; geometries.push(geo); group.add(o); }
  const signs = new THREE.Mesh(boards, material({ name: 'pr_signs', map, roughness: .5 })); signs.name = 'pr st sign names';
  const wireMaterial = new THREE.LineBasicMaterial({ color: 0x1c1d20 }), wires = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(wire), wireMaterial); wires.name = 'pr st wires'; group.add(signs, wires); geometries.push(boards, wires.geometry);
  textures.push(wireMaterial);
  return { group, posts, walls, things, geometries, textures, counts: { ...Object.fromEntries([...made].map(([k, l]) => [k, l.length])), crosswires: spans } };
}
