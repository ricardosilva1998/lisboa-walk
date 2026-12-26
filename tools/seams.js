// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Runs inside the walk page, loaded by tools/seams.mjs. Looks straight down along a place's border with the walk's own materials, once at the place alone and once at everything else, and compares both with the floor one walks on.
import * as THREE from 'three';
import { inside } from '/city/road.js';
import { STEP, REACH, judge, group } from '/tools/seams-rules.js';

const N = 1024, S = 10.24, DEEP = 3, wait = ms => new Promise(r => setTimeout(r, ms));      // a picture is 10.24 m wide, 1 cm a point
const median = v => { const s = v.filter(Number.isFinite).sort((a, b) => a - b); return s.length ? s[s.length >> 1] : NaN; };
const vec = (a, b) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[0] - a[0]) / l, (b[1] - a[1]) / l, l]; };

export async function open(folder) {
  const Q = window.city.square; await Q.filled; await Q.together;
  const T = Q.town; while (!T.spots) await wait(100);
  const P = T.spots.all.find(p => p.folder === folder); if (!P) throw new Error(`no place ${folder}`);
  return { Q, T, P };
}

export async function stand({ T, P }, x, y) {      // go there and wait until everything round it has come
  const g = T.ground(x, y) ?? 0, d = T.drop(y); window.city.setCamera({ pos: [x, y, g + 1.7 - d], look: [x + 5, y + 5, g + 1 - d], mm: 20 });
  const began = performance.now(); while (performance.now() - began < 90000) { await wait(150); if (P.up && (P.full || !P.up.full) && !T.spots.busy && T.near(x, y, 60)) { await wait(300); return true; } }
  return false;
}

const rt = new THREE.WebGLRenderTarget(N, N, { type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(N, N, THREE.FloatType) }), flat = new THREE.WebGLRenderTarget(N, N, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
const copy = new THREE.Scene(), sheet = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); copy.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { c: { value: rt.texture }, d: { value: rt.depthTexture } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'uniform sampler2D c, d; varying vec2 u; void main() { gl_FragColor = vec4(texture2D(c, u).rgb, texture2D(d, u).r); }' })));

function look(scene, cx, cy, top, high, lift) {      // -> { z, rgb } at a point: true height and colour of the highest thing drawn below top
  const { renderer } = window.city, eye = new THREE.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, 0, high); eye.up.set(0, 0, -1); eye.position.set(cx, top - lift(cy), -cy); eye.lookAt(cx, top - lift(cy) - 1, -cy); eye.updateMatrixWorld(); eye.layers.enable(1);
  const was = [renderer.getRenderTarget(), renderer.autoClear, renderer.shadowMap.needsUpdate, renderer.getClearAlpha()], lamps = []; scene.traverse(o => { if (o.isDirectionalLight) { lamps.push([o, o.intensity]); o.intensity = 0; } });      // no sun: its shadows would look like jumps in colour
  renderer.shadowMap.needsUpdate = false; renderer.autoClear = true; renderer.setClearAlpha(0); renderer.setRenderTarget(rt); renderer.render(scene, eye); renderer.setRenderTarget(flat); renderer.render(copy, sheet);
  const p = new Float32Array(4 * N * N); renderer.readRenderTargetPixels(flat, 0, 0, N, N, p); for (const [o, i] of lamps) o.intensity = i; renderer.setRenderTarget(was[0]); renderer.autoClear = was[1]; renderer.shadowMap.needsUpdate = was[2]; renderer.setClearAlpha(was[3]);
  const at = (x, y) => { const i = Math.floor((x - cx + S / 2) / S * N), j = Math.floor((y - cy + S / 2) / S * N); return i < 0 || j < 0 || i >= N || j >= N ? -1 : 4 * (j * N + i); };
  return { z: (x, y) => { const k = at(x, y); return k < 0 || p[k + 3] >= .99999 ? NaN : top - lift(cy) - p[k + 3] * high + lift(y); }, rgb: (x, y) => { const k = at(x, y); return k < 0 ? null : [p[k], p[k + 1], p[k + 2]]; } };
}

function only({ T, P }, own, draw) {      // town.scene with nothing but the place, or with everything but the place
  const stands = o => !own && o.isInstancedMesh && !T.spots.all.some(p => p.mine?.has(o));      // the simple city's trees, lanterns and cars: a trunk at the kerb is no floor (its ground is plain meshes)
  const off = T.scene.children.filter(o => o.visible && !o.isLight && (o === T.dome || P.mine.has(o) !== own || stands(o))); for (const o of off) o.visible = false; try { return draw(); } finally { for (const o of off) o.visible = true; } }

function walkable({ P }) {      // the place's own streets: squares of half a metre one can reach, without closed rooms and yards
  const xs = P.outline.map(q => q[0]), ys = P.outline.map(q => q[1]), C = .5, x0 = Math.min(...xs), y0 = Math.min(...ys), w = Math.ceil((Math.max(...xs) - x0) / C), h = Math.ceil((Math.max(...ys) - y0) / C), z = new Float32Array(w * h).fill(NaN), of = new Int32Array(w * h).fill(-1), sizes = [];
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const x = x0 + (i + .5) * C, y = y0 + (j + .5) * C; if (!inside(P.outline, x, y)) continue; const g = P.up.ground(x, y); if (g && !P.solid(x, y, .25).some(t => t.z0 < g.z + 1.6 && t.z1 > g.z + .3)) z[j * w + i] = g.z; }
  for (let s = 0; s < w * h; s++) { if (of[s] >= 0 || Number.isNaN(z[s])) continue; const id = sizes.length, todo = [s]; of[s] = id; let n = 0; while (todo.length) { const k = todo.pop(), i = k % w; n++; for (const [m, ok] of [[k - 1, i > 0], [k + 1, i < w - 1], [k - w, k >= w], [k + w, k < w * (h - 1)]]) if (ok && of[m] < 0 && Math.abs(z[m] - z[k]) < 1.1) { of[m] = id; todo.push(m); } } sizes.push(n); }
  const most = Math.max(...sizes), good = sizes.map(n => n > .1 * most); return { squares: sizes.filter((n, i) => good[i]).reduce((a, b) => a + b, 0) * C * C, at: (x, y) => { const i = Math.floor((x - x0) / C), j = Math.floor((y - y0) / C); return i >= 0 && j >= 0 && i < w && j < h && good[of[j * w + i]] === true; } };
}

const probe = new THREE.Raycaster(); probe.layers.enableAll();
function wall({ T, Q }, q, z) {      // from above a wall without thickness cannot be seen: look across the border at three heights
  for (const [scene, lift] of [[T.scene, 0], [Q.scene, 0], [window.city.scene, T.drop(q.y)]]) { const list = []; scene.traverseVisible(o => { if (o.isMesh && o !== T.dome) list.push(o); }); for (const h of [.35, .8, 1.4]) { const [x, y] = q.at(-.6); probe.set(new THREE.Vector3(x, z + h - lift, -y), new THREE.Vector3(q.out[0], 0, -q.out[1])); probe.far = 1.3; if (probe.intersectObjects(list, false).length) return true; } }
  return false;
}

function bare({ T, Q }, [x, y], z) {      // nothing drawn from 1.2 m above the floor to 25 cm below it. In a shop, where the border runs through its room, there is a counter or a floor
  const list = []; for (const scene of [T.scene, Q.scene]) scene.traverseVisible(o => { if (o.isMesh && o !== T.dome) list.push(o); }); probe.set(new THREE.Vector3(x, z + 1.2, -y), new THREE.Vector3(0, -1, 0)); probe.far = 1.45; return !probe.intersectObjects(list, false).length;
}

export async function measure(folder, say = () => {}, near = null, lower = 0) {      // near: [x, y, metres], only the border there. lower: sinks the place by so many metres, a border known to be bad
  const A = await open(folder), { Q, T, P } = A, [cx, cy] = P.outline[0]; if (!await stand(A, cx, cy)) throw new Error(`${folder} did not come`);
  for (const g of P.mine) g.position.y -= lower;
  const free = walkable(A), blocked = (x, y, z) => T.detailed(x, y) ? !window.city.free(x, y) : T.far.indoors(x, y, z) || T.spots.solid(x, y, .25).some(t => t.z0 < z + 1.6 && t.z1 > z + .3), turn = P.outline.reduce((s, a, i) => { const b = P.outline[(i + 1) % P.outline.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) > 0 ? 1 : -1;
  const points = [], line = []; let whole = 0; P.outline.forEach((a, i) => { const [u, v, l] = vec(a, P.outline[(i + 1) % P.outline.length]), out = [v * turn, -u * turn]; whole += l; for (let s = STEP / 2; s < l; s += STEP) { const x = a[0] + u * s, y = a[1] + v * s, at = t => [x + out[0] * t, y + out[1] * t]; if (inside(P.outline, ...at(-.5)) && !inside(P.outline, ...at(.5)) && !(near && Math.hypot(x - near[0], y - near[1]) > near[2])) { const q = { x, y, out, at, z: P.up.ground(...at(-.5))?.z, on: free.at(...at(-.5)) || free.at(...at(-1)) }; line.push(q); if (q.on) points.push(q); } } });
  say(`${Math.round(whole)} m of border, ${Math.round(points.length * STEP)} m of it beside ground one can walk on (${Math.round(free.squares)} m2)`);
  const all = []; let last = null; for (let i = 0; i < points.length;) {      // as many points as fit one picture
    const some = []; let box = [Infinity, -Infinity, Infinity, -Infinity]; for (; i < points.length; i++) { const { x, y } = points[i], b = [Math.min(box[0], x), Math.max(box[1], x), Math.min(box[2], y), Math.max(box[3], y)]; if (Math.max(b[1] - b[0], b[3] - b[2]) > S - 2 * REACH - .3) break; box = b; some.push(points[i]); }
    const mx = (box[0] + box[1]) / 2, my = (box[2] + box[3]) / 2, home = some[some.length >> 1].at(-1.5); if (!last || Math.hypot(home[0] - last[0], home[1] - last[1]) > 25) { if (!await stand(A, ...home)) say(`not everything came at ${home.map(Math.round)}`); last = home; }
    for (const q of some) { q.zi = P.up.ground(...q.at(-.4))?.z ?? P.up.ground(...q.at(-.8))?.z ?? NaN; } const levels = some.map(q => q.zi).filter(Number.isFinite); if (!levels.length) continue;
    const top = Math.max(...levels) + .9, high = top - Math.min(...levels) + DEEP, zero = () => 0, ours = only(A, true, () => look(T.scene, mx, my, top, high, zero)), rest = [['simple city', only(A, false, () => look(T.scene, mx, my, top, high, zero))], ['Rossio', look(Q.scene, mx, my, top, high, zero)], ['street page', look(window.city.scene, mx, my, top, high, T.drop)]];
    for (const q of some) { const n = Math.round(REACH / .01), a = [], b = [], who = [], rgb = []; for (let k = -n; k <= n; k++) { const at = q.at(k * .01), za = ours.z(...at); let best = NaN, name = '', from = null; for (const [w, l] of rest) { const z = l.z(...at); if (Number.isFinite(z) && !(best >= z)) [best, name, from] = [z, w, l]; } a.push(za); b.push(best); who.push(name); rgb.push((Number.isFinite(za) && !(best > za) ? ours : from)?.rgb(...at) ?? null); }
      const far = q.at(.5), zo = T.under(...far, q.zi + 1.2), next = T.spots.all.find(p => p !== P && p.up && inside(p.outline, ...far)), shut = blocked(...far, zo?.z ?? q.zi) || blocked(...q.at(.25), zo?.z ?? q.zi);
      const found = { x: q.x, y: q.y, out: q.out, shut, ...judge({ a, b, rgb, walk: t => T.under(...q.at(t), q.zi + 1.2)?.z ?? NaN, kinds: [P.up.ground(...q.at(-.4))?.kind ?? 'calcada', zo?.kind ?? 'calcada'], shut }), next: next?.folder ?? who[n + 30] ?? (who.find(Boolean) || 'nothing') }; if (['nofloor', 'gap', 'step'].some(k => found.faults[k]) && wall(A, q, q.zi)) { found.shut = true; found.faults = {}; } all.push(found); }
    await wait(0);      // the page may breathe
  }
  // our own floor missing for up to 3 m between two walkable stretches: such points count above as not walkable or shut, and a hole of 1 x 1 m passed (26 December 2026, tools/faults.py)
  for (const [i, q] of line.entries()) { if (q.z !== undefined) continue; const [a, b] = [-1, 1].map(d => { for (let k = 1; k <= 12; k++) { const o = line[(i + d * k + 12 * line.length) % line.length]; if (o.on && o.z !== undefined) return o; } }); if (!a || !b || Math.hypot(a.x - b.x, a.y - b.y) > 3.3 || T.spots.solid(...q.at(-.5), .4).length) continue;
    if (!last || Math.hypot(q.x - last[0], q.y - last[1]) > 25) { last = a.at(-1); if (!await stand(A, ...last)) say(`not everything came at ${last.map(Math.round)}`); }
    const zo = T.under(...q.at(.5), a.z + 1.2)?.z; if (Math.abs(zo - a.z) < .3 && !blocked(...q.at(.5), zo) && bare(A, q.at(-.5), a.z) && !wall(A, q, a.z)) all.push({ x: q.x, y: q.y, out: q.out, faults: { nofloor: { value: 1 } }, next: 'itself, a hole' }); }
  const found = group(all, STEP); for (const f of found) { const t = T.ground(f.x, f.y), back = [4, 2.5, 1.5].find(m => { const x = f.x - f.out[0] * m, y = f.y - f.out[1] * m; return free.at(x, y); }) ?? 1; const d = T.under(f.x - f.out[0] * back, f.y - f.out[1] * back)?.z ?? t ?? 0; f.camera = { pos: [f.x - f.out[0] * back, f.y - f.out[1] * back, d + 1.62].map(v => +v.toFixed(2)), look: [f.x, f.y, t ?? d].map(v => +v.toFixed(2)) }; }
  const met = {}; for (const q of all) if (!q.shut) { const m = met[q.next] ??= { metres: 0, step: 0, at: null }; m.metres += STEP; if (Number.isFinite(q.step) && Math.abs(q.step) > Math.abs(m.step)) { m.step = q.step; m.at = [+q.x.toFixed(1), +q.y.toFixed(1)]; } }
  return { place: folder, border: Math.round(whole), judged: Math.round(all.filter(q => !q.shut).length * STEP), covered: Math.round(all.filter(q => q.covered).length * STEP), neighbours: met, found };
}
