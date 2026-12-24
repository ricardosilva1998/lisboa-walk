// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Runs inside the walk page, loaded by tools/zonecheck.mjs: every street that crosses a zone's outline, walked both ways with the walk's own steps, what is reached on foot, and what the place adds to a view.
// The walking is the one of parts/martim_moniz/walk.mjs, with the streets of the whole city (far/cache/ways.json) instead of that zone's own list.
import * as THREE from 'three';
import { open, stand } from '/tools/seams.js';
import { crossings } from '/tools/zonecheck-rules.js';

const wait = ms => new Promise(r => setTimeout(r, ms)), no = () => false;

export async function ways(folder, say = () => {}) {
  const A = await open(folder), { T, P } = A;
  const all = crossings(await (await fetch('/far/cache/ways.json')).json(), P.outline);
  const go = path => { const g0 = T.ground(...path[0]); if (g0 === null) return { at: path[0], why: 'no ground' }; let [x, y] = path[0], z = g0; for (const [u, v] of path.slice(1)) for (let i = 0; i < 200; i++) { const d = Math.hypot(u - x, v - y); if (d < .7) break; const k = .1 / d, to = T.step(x, y, (u - x) * k, (v - y) * k, z, no); if (!to || i === 199) return { at: [x, y], z, why: to ? 'no way through' : 'stopped' }; [x, y, z] = to; } return null; };
  const blocked = [], house = []; let last = null, of = 0;
  for (const c of all) {
    if (!last || Math.hypot(c.at[0] - last[0], c.at[1] - last[1]) > 30) { await stand(A, ...c.at); last = c.at; }
    const outside = p => !T.detailed(...p) && T.far.indoors(...p, T.ground(...p) ?? 0);
    if (outside(c.path[0]) || outside(c.path.at(-1))) { house.push({ name: c.name, kind: c.kind, at: c.at }); continue; }
    of++;
    const l = Math.hypot(c.path.at(-1)[0] - c.path[0][0], c.path.at(-1)[1] - c.path[0][1]) || 1, side = [(c.path[0][1] - c.path.at(-1)[1]) / l, (c.path.at(-1)[0] - c.path[0][0]) / l];
    for (const [dir, path] of [['in', c.path], ['out', [...c.path].reverse()]]) {
      let first = null, way = false;
      for (const k of [0, .5, -.5, 1, -1, 1.5, -1.5]) { const r = go(path.map(([x, y]) => [x + side[0] * k, y + side[1] * k])); if (!r) { way = true; break; } first ??= r; }
      if (way) continue;
      const [x, y] = first.at, from = path[0], d = Math.hypot(x - from[0], y - from[1]), eye = d > 1 ? [x - (x - from[0]) / d * Math.min(d, 4), y - (y - from[1]) / d * Math.min(d, 4)] : from, ahead = d > 1 ? [x, y] : path.at(-1), g = first.z ?? T.ground(...eye) ?? 0;
      blocked.push({ name: c.name, kind: c.kind, dir, why: first.why, at: first.at, pos: [...eye, g + 1.62].map(v => +v.toFixed(2)), look: [...ahead, g + 1.2].map(v => +v.toFixed(2)) });
      break;      // one finding per crossing
    }
  }
  say(`${of} street crossings walked, ${blocked.length} blocked; now what is reached`);
  // reach: half-metre steps from the inner end of every way; all have to be one piece
  const xs = P.outline.map(q => q[0]), ys = P.outline.map(q => q[1]), S = .5, x0 = Math.min(...xs) - 20, y0 = Math.min(...ys) - 20, w = Math.ceil((Math.max(...xs) + 20 - x0) / S), h = Math.ceil((Math.max(...ys) + 20 - y0) / S);
  await stand(A, x0 + w * S / 2, y0 + h * S / 2);
  const comp = new Int32Array(w * h).fill(-1), height = new Float32Array(w * h), sizes = []; let t = performance.now();
  const cell = (x, y) => { const i = Math.round((x - x0) / S), j = Math.round((y - y0) / S); return i < 0 || j < 0 || i >= w || j >= h ? -1 : j * w + i; };
  const flood = async (x, y) => { const s = cell(x, y), g = T.ground(x0 + (s % w) * S, y0 + Math.floor(s / w) * S); if (s < 0 || g === null || comp[s] >= 0) return; const id = sizes.length, todo = [s]; comp[s] = id; height[s] = g; let n = 0;
    while (todo.length) { const k = todo.pop(), i = k % w, j = Math.floor(k / w); n++; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const m = k + a + b * w; if (i + a < 0 || i + a >= w || j + b < 0 || j + b >= h || comp[m] >= 0) continue; const to = T.step(x0 + i * S, y0 + j * S, a * S, b * S, height[k], no); if (!to || Math.hypot(to[0] - x0 - (i + a) * S, to[1] - y0 - (j + b) * S) > .02) continue; comp[m] = id; height[m] = to[2]; todo.push(m); } if (performance.now() - t > 200) { await wait(0); t = performance.now(); } }
    sizes.push(n); };
  const inner = all.filter(c => !house.some(q => q.at === c.at));
  for (const c of inner) await flood(...c.path.at(-1));
  const main = sizes.indexOf(Math.max(...sizes, 0)), reached = c => { const k = cell(...c.path.at(-1)); for (let a = -3; a <= 3; a++) for (let b = -3; b <= 3; b++) if (comp[k + a + b * w] === main) return true; return false; };
  return { of, blocked, house, cut: inner.filter(c => !reached(c)).map(c => ({ name: c.name, kind: c.kind, at: c.at })), area: (sizes[main] ?? 0) * S * S, entries: inner.map(c => ({ name: c.name, from: c.path[0], to: c.path.at(-1) })) };
}

// eye-height views looking in at (up to n) ways, spread round the outline
export async function entrances(folder, list, n) {
  const { T } = await open(folder), every = Math.max(1, list.length / n), out = [];
  for (let i = 0; i < list.length && out.length < n; i += every) { const e = list[Math.floor(i)], a = T.ground(...e.from), b = T.ground(...e.to); if (a !== null && b !== null) out.push({ name: `way-${out.length + 1}`, pos: [...e.from, a + 1.62], look: [...e.to, b + 1.62], mm: 20 }); }
  return out;
}

// waits until the place itself is there, where the camera already stands. 20 s at most: a neighbour that fails to open must not use up the run
export async function loaded(folder) {
  const { T, P } = await open(folder);
  for (let i = 0; i < 130 && !(P.up && (P.full || !P.up.full) && !T.spots.busy); i++) await wait(150);
  await wait(600);
}
// which holes and missing ground of tools/seams.js are a house front: the outline runs along walls, and inside a house nothing is floored. A wall seen from the street,
// at knee and chest height, both at the worst point and in the middle of the stretch -> no hole
export async function walls(folder, found) {
  const A = await open(folder), { T } = A, ray = new THREE.Raycaster(), out = []; let last = null; ray.layers.enableAll(); ray.far = 1.6;
  // a model's root is switched off while the page draws the place another way: that does not take its walls away
  const seen = o => { for (; o; o = o.parent) if (!o.visible && o.name !== 'Scene' && !o.isScene) return false; return true; };
  for (const [i, f] of found.entries()) {
    if (!f.bad || (f.kind !== 'gap' && f.kind !== 'nofloor')) continue;
    const [u, v] = f.out; if (!last || Math.hypot(f.x - last[0], f.y - last[1]) > 25) { await stand(A, f.x - u, f.y - v); last = [f.x, f.y]; }
    const mid = [(f.from[0] + f.to[0]) / 2, (f.from[1] + f.to[1]) / 2], wall = [[f.x, f.y], mid].every(([x, y]) => {
      const from = [x - .7 * u, y - .7 * v], z = T.under(...from)?.z ?? T.ground(...from) ?? 0;
      return [.5, 1.2].every(h => { ray.set(new THREE.Vector3(from[0], z + h, -from[1]), new THREE.Vector3(u, 0, -v).normalize()); return ray.intersectObject(T.scene, true).some(hit => hit.object !== T.dome && seen(hit.object)); });
    });
    if (wall) out.push(i);
  }
  return out;
}

// what the place adds to this view: one frame with it, one without. bench() draws at once; on its own the page skips frames while nothing moves. Call after the picture: the next frames would blend with these.
// The river's mirror draws the scene a second time and is the river's cost, so it is counted apart (the zones' own speed scripts switch it off the same way).
export async function adds(folder) {
  const { P } = await open(folder), river = window.city.scenes.map(s => s.userData.river).find(Boolean), update = river?.update;
  const mine = async () => {
    const whole = await window.city.bench(3), off = [...P.mine].filter(o => o.visible); for (const o of off) o.visible = false;
    const without = await window.city.bench(3); for (const o of off) o.visible = true;
    return { triangles: whole.triangles - without.triangles, calls: whole.calls - without.calls, frame: [whole.triangles, whole.calls] };
  };
  const mirrored = await mine();
  if (river) river.update = () => {};
  const n = await mine();
  if (river) river.update = update;
  return { ...n, mirrored: [mirrored.triangles, mirrored.calls], there: !!P.up };
}
