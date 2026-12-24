// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lisbon windows, one shader for all: what stands behind a pane (dark or lit room, curtains, blind, inner shutters) and what the pane mirrors (houses opposite, sky). Nothing is loaded, everything is computed from the window's number.
// How to use it: NOTES.md. Numbers of a window: id = habit of the house (0 to 7) + its own share (0 to 1), so a house looks lived in by the same people and no two windows are alike.
import * as THREE from 'three';

export const WINDOWS = /* glsl */`
uniform float winAcross;      // metres to the houses opposite
float winHash(float x) { return fract(sin(x * 91.17) * 43758.5453); }
float winBar(float x, float a, float b, float px) { return clamp((min(x + px, b) - max(x - px, a)) / (2. * px), 0., 1.); }      // share of a pixel (half width px) that a..b covers: thin bars fade instead of flickering
// q: metres from the window's lower left corner, s: its size, d: the ray, x right, y up, z into the room, px: half a pixel in metres. rgb: colour, a: light of a lamp
vec4 winRoom(vec2 q, vec2 s, vec3 d, float id, float px) {
  float house = floor(id), r = fract(id), k = winHash(r * 17. + house), k2 = winHash(r * 31. + 3.), k3 = winHash(r * 57. + 9.), hh = winHash(house + .5); d.z = max(d.z, .14);
  // the room: a box 80 cm wider than the window, seen from the street mostly its ceiling
  vec2 e = vec2(d.x < 0. ? -1. : 1., d.y < 0. ? -1. : 1.) * max(abs(d.xy), 1e-3); vec3 t3 = vec3(((e.x > 0. ? s.x + .8 : -.8) - q.x) / e.x, ((e.y > 0. ? s.y + .35 : -1.) - q.y) / e.y, (2.6 + 2. * k2) / d.z); float t = min(t3.z, min(t3.x, t3.y)); vec3 h = vec3(q, 0.) + d * t;
  vec3 paint = mix(vec3(1., .95, .87), vec3(.84, .92, .95), k3), c = paint * (t == t3.y ? e.y > 0. ? .050 : .016 : .030) * exp(-.5 * h.z);
  if (t == t3.z) { float a = s.x * (k2 * 1.4 - .4); c *= 1. - .6 * winBar(h.x, a, a + .9, .03) * winBar(h.y, -1., 1.1, .03); }      // a wardrobe or a door
  float lamp = step(.97, winHash(r * 71. + house)); vec4 o = vec4(c + lamp * c * 2., lamp * (.55 + .45 * exp(-.7 * length(h - vec3(s.x * .5, s.y + .3, 1.6)))));
  // what hangs a hand behind the pane
  vec2 p = q + d.xy / d.z * .09, u = p / s; int kind = 0;      // 0 nothing, 1 net curtain, 2 curtains drawn aside, 3 blind, 4 shutters closed, 5 one leaf closed, 6 half curtain
  if (house < 3.) kind = k < .28 ? 0 : k < .48 ? 1 : k < .66 ? 2 : k < .88 ? 3 : k < .91 ? 4 : k < .97 ? 5 : 6; else if (house < 5.) kind = k < .20 ? 0 : k < .54 ? 2 : k < .84 ? 1 : 3; else kind = k < .32 ? 0 : k < .44 ? 4 : k < .64 ? 5 : k < .86 ? 1 : 3;      // shares counted in photos 09, 13, 19 of Rua dos Fanqueiros, some 80 windows: curtains 42 %, blinds 17, shutters or half covered 15, dark 26
  float n = 7. + 5. * k2, wave = p.x + .015 * sin(p.y * 2.3 + 9. * k3), fine = clamp(1.4 - px * n * 5., 0., 1.), fold = 1. + fine * .22 * (.6 * sin(wave * n * 6.283 + 1.5 * sin(wave * 9.)) + .4 * sin(wave * n * 13.7 + 1.)), on = 0.;
  vec3 cloth = mix(vec3(.40, .385, .35), vec3(.36, .39, .42), step(.6, hh)) * (.62 + .5 * k2), wood = (hh < .7 ? vec3(.40, .385, .34) : vec3(.20, .24, .20)) * (.85 + .2 * k2);
  if (kind == 0 && k2 > .35) { float w = .07 + .10 * k3; on = .94 * (1. - winBar(u.x, k2 > .7 ? -1. : w, 1. - w * 1.3, px / s.x)); cloth *= fold; }      // an open room mostly has a curtain at its side
  else if (kind == 1) { on = .82 * winBar(u.y, .015 + .05 * k3, 2., px); cloth *= fold; }
  else if (kind == 2) { float w = (.20 + .16 * k3) * (.80 + .20 * cos(u.y * 5. - .6)); on = .96 * (1. - winBar(u.x, w, 1. - w * (.7 + .5 * k2), px / s.x)); cloth *= fold; }
  else if (kind == 3) { float low = k3 < .2 ? .02 : .25 + .6 * k3 * k3; on = .97 * winBar(u.y, low, 2., px); cloth = mix(vec3(.41, .40, .37), vec3(.45, .45, .44), hh) * (1. - .16 * clamp(1. - px * 45., 0., 1.) * step(.72, fract(p.y / .045)) - .3 * winBar(p.y, low * s.y, low * s.y + .03, px)); }
  else if (kind == 4 || kind == 5) { float leaf = u.x * 2., own = floor(leaf), v = abs(fract(leaf) - .5), z = fract(u.y * 2.06); on = kind == 4 || own == step(.5, k3) ? 1. : winBar(u.x, own > .5 ? .93 : 0., own > .5 ? 1. : .07, px); cloth = wood * (1. - .5 * winBar(v, .47, .6, px) - .22 * (winBar(v, .30, .325, px) + winBar(z, .10, .125, px) + winBar(z, .90, .925, px))); }
  else if (kind == 6) { on = .9 * (1. - winBar(u.y, .52, 2., px)); cloth *= fold * 1.05; }
  o = mix(o, vec4(cloth * (.86 + .1 * sin(u.y * 3.)), o.a * .25), on);
  vec2 rim = min(q, s - q); o.rgb *= (.45 + .55 * smoothstep(-.02, .28, s.y - q.y)) * (.72 + .28 * smoothstep(0., .10, rim.x)); return o;      // the wall's thickness keeps light from the edges, most at the top
}
#ifdef STANDARD
// The row across the street: u along, h up, e: half the width in metres that one pixel of the pane shows. Frames, bars and stone round the openings: a bare dark square in a pane belongs to nothing
vec3 winRow(float u, float h, float e, float lit, vec3 sun) {
  float id = floor(u / 13.), r = winHash(id * .37), col = floor(u / 3.1), x = abs(fract(u / 3.1) - .5) * 3.1, fl = floor((h - 4.3) / 3.3), z = h - 4.3 - fl * 3.3, k = winHash(col * .71 + fl * 1.93), up = smoothstep(4., 4.3, h);
  vec3 wall = r < .3 ? vec3(.52, .49, .41) : r < .55 ? vec3(.60, .59, .56) : r < .8 ? vec3(.54, .53, .49) : vec3(.48, .45, .43), stone = vec3(.56, .55, .51), pane = k < .35 ? vec3(.36, .36, .35) : vec3(.03, .034, .04);
  float bars = max(max(winBar(x, -1., .05, e), winBar(z, 1.98, 2.08, e)), 1. - winBar(x, -1., .50, e) * winBar(z, .58, 2.67, e));
  vec3 high = mix(mix(wall * (1. - .3 * winBar(z, 0., .14, e)), stone, winBar(x, -1., .78, e) * winBar(z, .32, 2.93, e)), mix(pane, vec3(.55), bars), winBar(x, -1., .57, e) * winBar(z, .50, 2.75, e)), low = mix(stone * .9, vec3(.05), winBar(x, -1., 1.05, e) * winBar(h, .1, 3.2, e));
  return mix(low, high, up) * (vec3(.36, .40, .46) + sun * lit * .45);
}
// w: the spot in the page, V: from the eye to it, N: the pane. rgb: what it mirrors, a: how much
vec4 winMirror(vec3 w, vec3 V, vec3 N, float id, float win, float px) {
  vec3 T = normalize(cross(vec3(0., 1., 0.), N)); N = normalize(N + T * ((winHash(win * 5.3) - .5) * .05 + (winHash(id * 7.) - .5) * .012) + vec3(0., (winHash(win * 11.7) - .5) * .10 + (winHash(id * 13.) - .5) * .010, 0.) + .0022 * vec3(sin(w.z * 2.1 + w.y * 1.7), sin(w.y * 2.7 + w.z * .9 + w.x), sin(w.x * 2.3 + w.y * 1.9)));      // every window hangs a little out of true, so one shows sky and the next the house opposite, its panes a little less, old glass is faintly wavy. Computed: a picture of such small slopes tears into steps
  float c = abs(dot(N, V)), F = (.08 + .92 * pow(1. - c, 5.)) * (.45 + .75 * winHash(win * 23.1)); vec3 R = reflect(V, N); float far = winAcross / max(dot(R, N), .05), h = w.y + R.y * far - min(cameraPosition.y - 1.6, w.y - 3.), e = .012 + .0012 * far + px * (1. + far / distance(w, cameraPosition)), lit = 0.; vec3 sun = vec3(0.), sky = vec3(.50, .68, 1.);
#if NUM_DIR_LIGHTS > 0
  { vec3 S = normalize((vec4(directionalLights[0].direction, 0.) * viewMatrix).xyz); float on = max(dot(-N, S), 0.); sun = directionalLights[0].color * on * RECIPROCAL_PI; float shade = 17. - winAcross * S.y / max(on, .06); lit = smoothstep(shade - 1.5, shade + 1.5, h); }
#endif
#ifdef ENVMAP_TYPE_PMREM
  sky = textureLod(envMap, envMapRotation * normalize(vec3(R.x, max(R.y, .40), R.z)), roughnessToMip(.1)).rgb * envMapIntensity;
#endif
  vec3 row = winRow(dot(w + R * far, T), h, e, lit, sun), ground = vec3(.36, .34, .30) * (vec3(.42) + .3 * sun); row = mix(row, vec3(.33, .32, .30) * (vec3(.42) + .5 * lit * sun), smoothstep(60., 160., far));
  return vec4(mix(mix(ground, row, smoothstep(-e, e, h)), sky, smoothstep(17. - e, 17. + e, h)), F);
}
#endif`;

const NONE = '\n vec4 wm = vec4(0.); float wglass = 0.;\n';
// Goes after normal_fragment_maps. at: metres from the lower left corner, size, id: GLSL for one window; pane: a number that differs between its panes; when: which pixels are windows
const behind = ({ at, size, id, pane = 'wid', when = 'true', flat = false }) => /* glsl */`${NONE}
  { vec2 wq = ${at}, ws = ${size}; float wpx = .35 * length(fwidth(wq)) + 1e-4, wid = ${id}; if (${when}) {
    vec3 wN = normalize((vec4(normal, 0.) * viewMatrix).xyz), wV = normalize(vW - cameraPosition), wU = normalize(cross(vec3(0., 1., 0.), wN)), wd = vec3(dot(wV, wU), wV.y, -dot(wV, wN)); wglass = 1.; ${flat ? FLAT : `
    vec4 o = winRoom(wq, ws, wd, wid, wpx); diffuseColor.rgb = o.rgb; totalEmissiveRadiance += o.a * vec3(1., .78, .52) * .22;`}
    if (wglass > 0.) { wm = winMirror(vW, wV, wN, ${pane}, wid, wpx); wm.a *= wglass; } } }`;
// one flat quad in the wall: the stone reveal 17 cm deep, frame and sashes are drawn too. The frame's colour is in id: + 8 for each step in the list
const FLAT = /* glsl */`
    float ink = floor(wid / 8.); wid = mod(wid, 8.); vec3 stone = vec3(.42, .39, .33), wood = ink < .5 ? vec3(.010, .060, .042) : ink < 1.5 ? vec3(.54, .54, .51) : ink < 2.5 ? vec3(.10, .022, .018) : ink < 3.5 ? vec3(.20, .085, .034) : vec3(.018, .021, .021);
#ifdef STONE
    wq -= STONE; ws -= 2. * STONE;
#endif
    vec2 h = wq + wd.xy / max(wd.z, .14) * .17;
    if (min(wq.x, wq.y) < 0. || wq.x > ws.x || wq.y > ws.y) { diffuseColor.rgb = stone * 1.5; wglass = 0.; }
    else if (h.x < 0. || h.x > ws.x || h.y < 0. || h.y > ws.y) { diffuseColor.rgb = stone * (h.y > ws.y ? .35 : h.y < 0. ? 1. : .62); wglass = 0.; }
    else { vec2 m = min(h, ws - h); float leafs = max(2., floor(ws.x / .8 + .5)), wide = ws.x / leafs, mid = abs(fract(h.x / wide + .5) - .5) * wide, top = ws.y < 1.3 ? -9. : ws.y * .68, box = 1. - winBar(m.x, .05, 9., wpx) * winBar(m.y, .05, 9., wpx), sash = max(1. - winBar(m.x, .11, 9., wpx) * winBar(m.y, .11, 9., wpx), max(winBar(mid, -1., .055, wpx), max(winBar(h.y, top - .045, top + .045, wpx), max(winBar(h.y, top * .5 - .014, top * .5 + .014, wpx), ws.y > 2.4 ? winBar(h.y, 0., .55, wpx) : 0.))));
      vec4 o = winRoom(h, ws, wd, wid, wpx); diffuseColor.rgb = mix(mix(o.rgb, vec3(.56, .55, .51), sash), wood, box) * (.55 + .45 * smoothstep(0., .22, ws.y - h.y)); wglass = (1. - sash) * (1. - box); totalEmissiveRadiance += o.a * wglass * vec3(1., .78, .52) * .22; }`;
// Goes before aomap_fragment: the pane's own mirror takes the place of the blurred one
const BEFORE = /* glsl */`if (wglass > 0.) { reflectedLight.directDiffuse *= 1. - wm.a; reflectedLight.indirectDiffuse *= 1. - wm.a; reflectedLight.indirectSpecular = mix(reflectedLight.indirectSpecular * (1. - wglass), wm.rgb, wm.a); }\n`;

const put = (s, ...pairs) => { for (let i = 0; i < pairs.length; i += 2) { if (!s.includes(pairs[i])) throw new Error('windows: shader hook missing: ' + pairs[i]); s = s.replace(pairs[i], () => pairs[i + 1]); } return s; };
/** The fragment shader of a standard material whose pixels are panes. It must have vW, the place in the page */
export const paneShader = (s, how, declare) => put(s, '#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>\n${declare}\n${WINDOWS}`, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>' + behind(how), '#include <aomap_fragment>', BEFORE + '#include <aomap_fragment>');

const INK = ['green', 'white', 'wine', 'brown', 'iron'];
/** The number of a window: house: the house's name, y and z: the window's place in it. The same near and far, so nothing changes as one walks up to it */
export function windowId(house, y, z, joinery) { let h = 7; for (const c of house) h = Math.imul(h, 31) + c.charCodeAt(0) | 0; h = Math.imul(h ^ h >>> 15, 0x2c1b3c6d); let k = Math.imul(h ^ Math.round(y * 20) * 73856093 ^ Math.round(z * 20) * 19349663, 0x297a2d39); k ^= k >>> 15; return ((h >>> 5) & 7) + ((k >>> 0) % 997 + .5) / 1000 + (joinery === undefined ? 0 : 8 * Math.max(0, INK.indexOf(joinery))); }

/** Flat windows in a mesh of painted walls. Two attributes tell where: awin = metres from the window's lower left corner and its size, all 0 elsewhere; awid = windowId(...) with the joinery */
export function flatWindows(material, across = 11) {
  const was = material.onBeforeCompile, key = material.customProgramCacheKey(), far = { value: across };
  material.onBeforeCompile = (s, r) => { was.call(material, s, r); s.uniforms.winAcross = far;
    s.vertexShader = put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 awin; attribute float awid; varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;', '#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * vec4(transformed, 1.)).xyz; vWin = awin.xy; vSize = vec3(awin.zw, awid);');
    s.fragmentShader = paneShader(s.fragmentShader, { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', when: 'vSize.x > 0.', flat: true }, 'varying vec3 vW; varying vec2 vWin; flat varying vec3 vSize;'); };
  material.customProgramCacheKey = () => key + ' flat windows'; return material;
}

// ---------- finished houses from a .glb
const looks = new Map();
export const PANES = /^(?!.*(lamp|shop|sign|screen|door|prop|tram|lift)).*(glass|pane(?!l)|window)/i;      // house windows by their usual names; lamps, shops and signs keep their own glass
/** Gives the panes of a loaded model rooms and mirror. match: names of their materials; across: metres to the houses opposite; defines: kit.defines. Returns how many windows it found.
 *  Panes that lie in one plane less than 16 cm apart are one window: its curtain runs on behind the bars.  frame: green, white, wine, brown or iron: the model has bare squares, so frame, posts and 17 cm of depth are drawn too; stone: metres of stone surround inside the square. No triangles, no pictures, one material for all */
export function glaze(root, { match = PANES, across = 11, defines = {}, gap = .16, frame = '', stone = 0 } = {}) {
  let count = 0; root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh || Array.isArray(o.material) || o.material.name === 'windows' || !match.test(o.material.name)) return; const { geometry, windows } = panesOf(o, gap, frame || undefined); if (!windows) return; count += windows; o.geometry = geometry; const key = JSON.stringify([across, defines, !!frame, stone]); if (!looks.has(key)) looks.set(key, look(across, defines, !!frame, stone)); o.material = looks.get(key); });
  return count;
}
function look(across, defines, flat, stone) {
  const m = new THREE.MeshStandardMaterial({ name: 'windows', roughness: .04 }), far = { value: across }; Object.assign(m.defines, defines); if (stone) m.defines.STONE = stone.toFixed(3); if (flat) m.roughness = .6;
  m.onBeforeCompile = s => { s.uniforms.winAcross = far;
    s.vertexShader = put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 awin; attribute vec2 awid; varying vec3 vW; varying vec2 vWin; flat varying vec4 vSize;', '#include <project_vertex>', '#include <project_vertex>\n { vec4 p = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n p = instanceMatrix * p;\n#endif\n vW = (modelMatrix * p).xyz; } vWin = awin.xy; vSize = vec4(awin.zw, awid);');
    s.fragmentShader = paneShader(s.fragmentShader, { at: 'vWin', size: 'vSize.xy', id: 'vSize.z', pane: 'vSize.w', flat }, 'varying vec3 vW; varying vec2 vWin; flat varying vec4 vSize;'); };
  m.customProgramCacheKey = () => 'windows glaze' + flat; return m;
}
/** Splits a mesh of panes into panes and windows; writes awin and awid and one normal per pane */
export function panesOf(o, gap = .16, frame) {
  const g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone(), P = g.attributes.position, N = P.count / 3, W = Array.from({ length: P.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld)), up = Array.from({ length: N }, (_, i) => i), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; }, join = (a, b) => { up[root(a)] = root(b); };
  const n = [], area = []; for (let t = 0; t < N; t++) { const c = W[3 * t + 1].clone().sub(W[3 * t]).cross(W[3 * t + 2].clone().sub(W[3 * t])); area.push(c.length()); n.push(c.normalize()); }
  const seen = new Map(); W.forEach((v, i) => { const t = i / 3 | 0, k = [v.x, v.y, v.z].map(a => Math.round(a * 500)).join(); for (const q of seen.get(k) ?? []) if (n[q].dot(n[t]) > .97) join(q, t); seen.set(k, [...seen.get(k) ?? [], t]); });      // triangles that touch and look the same way: one pane
  const panes = new Map(); for (let t = 0; t < N; t++) { const k = root(t); if (!panes.has(k)) panes.set(k, { n: new THREE.Vector3(), tris: [] }); const p = panes.get(k); p.n.addScaledVector(n[t], area[t]); p.tris.push(t); }
  // everything is measured from a pane's own middle: seen from the city's zero point a leaf that hangs 1 degree askew would lie metres away
  const list = [...panes.values()].filter(p => p.n.lengthSq() > 0), corners = p => p.tris.flatMap(t => [W[3 * t], W[3 * t + 1], W[3 * t + 2]]), v0 = new THREE.Vector3(), boxOf = (points, f) => { const b = [1e9, 1e9, -1e9, -1e9]; for (const v of points) { const a = v0.copy(v).sub(f.c).dot(f.u); b[0] = Math.min(b[0], a); b[1] = Math.min(b[1], v.y); b[2] = Math.max(b[2], a); b[3] = Math.max(b[3], v.y); } return b; };
  for (const p of list) { p.n.normalize(); p.u = Math.abs(p.n.y) < .8 ? new THREE.Vector3(0, 1, 0).cross(p.n).normalize() : new THREE.Vector3(1, 0, 0); p.c = new THREE.Vector3(); const q = corners(p); for (const v of q) p.c.addScaledVector(v, 1 / q.length); p.box = boxOf(q, p); }
  list.forEach((p, i) => p.w = i); const top = i => { while (list[i].w !== i) i = list[i].w; return i; }, order = [...list.keys()].sort((a, b) => list[a].box[1] - list[b].box[1]);
  order.forEach((i, a) => { const p = list[i]; for (let b = a + 1; b < order.length; b++) { const j = order[b], q = list[j]; if (q.box[1] > p.box[3] + gap) break; if (p.n.dot(q.n) < .97) continue; const off = v0.copy(q.c).sub(p.c), side = off.dot(p.u); if (Math.abs(off.dot(p.n)) > .12 || q.box[0] + side > p.box[2] + gap || p.box[0] > q.box[2] + side + gap) continue; list[top(i)].w = top(j); } });
  const wins = new Map(); list.forEach((p, i) => { const k = top(i); wins.set(k, [...wins.get(k) ?? [], p]); });
  const win = new Float32Array(4 * P.count), wid = new Float32Array(2 * P.count), nor = new Float32Array(3 * P.count), back = new THREE.Matrix3().getNormalMatrix(o.matrixWorld.clone().invert());
  for (const [k, all] of wins) { const f = list[k], b = boxOf(all.flatMap(corners), f), id = windowId(`${Math.round(f.c.x / 14)} ${Math.round(f.c.z / 14)}`, (f.c.x * .9 + f.c.z * 1.1) / 10, b[1] / 10, frame);      // a house is about 14 m of wall here: the file does not say where one ends
    all.forEach((p, i) => { const m = p.n.clone().applyMatrix3(back).normalize(); for (const t of p.tris) for (let q = 0; q < 3; q++) { const v = 3 * t + q; win.set([v0.copy(W[v]).sub(f.c).dot(f.u) - b[0], W[v].y - b[1], b[2] - b[0], b[3] - b[1]], 4 * v); wid.set([id, id + .137 * (i % 7)], 2 * v); nor.set([m.x, m.y, m.z], 3 * v); } }); }
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); g.setAttribute('awin', new THREE.BufferAttribute(win, 4)); g.setAttribute('awid', new THREE.BufferAttribute(wid, 2)); return { geometry: g, windows: wins.size, panes: list.length };
}
