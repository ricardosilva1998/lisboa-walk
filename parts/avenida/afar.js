// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The far versions of the hand-built houses (40 to 95 m away and more): walls with weather, windows with frames and curtains, shops with something behind the glass, railings one sees through. All drawn in one shared material from the pieces' own sizes: no picture, no triangle, fewer draws than before (one material instead of one a house).
// Not parts/windows/glass.js flatWindows(): its rooms and mirrors do not show at this distance and its program takes long to make.
import * as THREE from 'three';

export const PLAIN = 0, PANE = 1, WINDOW = 2, SHOP = 3, RAIL = 4;
const light = (c) => .3 * c[0] + .6 * c[1] + .1 * c[2], grey = (c) => Math.max(...c) - Math.min(...c) < .13;
// what a flat upright piece is, by its colour, size and height above the house's foot. divided: narrower pieces stand before it
export function kindOf(c, w, h, up, divided) {
  const L = light(c); if (L > .32 || !grey(c)) return PLAIN;
  if (h > .82 && h < 1.08 && L > .045 && up > 2.5) return RAIL;
  if (up < 5.2 && h >= 2 && w >= .85 && w < 20 && L < .3 && !divided) return SHOP;
  if (L > .075) return PLAIN;
  return w >= .75 && h >= 1 && h < 3.8 && !divided ? WINDOW : PANE;
}

// attributes: aface = metres from the piece's lower left corner and its size, aid = kind + a number of its own. mesh: world coordinates, y up, as joined() in near.js leaves it
export function mark(mesh) {
  const g = mesh.geometry, P = g.attributes.position, C = g.attributes.color, I = g.index.array, up = Int32Array.from({ length: P.count }, (_, i) => i), top = (i) => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  let foot = Infinity; for (let i = 0; i < P.count; i++) foot = Math.min(foot, P.getY(i));
  for (let i = 0; i < I.length; i += 3) { up[top(I[i])] = top(I[i + 1]); up[top(I[i + 2])] = top(I[i + 1]); }
  const by = new Map(); for (let i = 0; i < I.length; i += 3) { const k = top(I[i]); if (!by.has(k)) by.set(k, []); by.get(k).push(I[i], I[i + 1], I[i + 2]); }
  const v = [0, 1, 2].map(() => new THREE.Vector3()), flat = [];
  for (const t of by.values()) { const n = new THREE.Vector3(); let area = 0; for (let i = 0; i < t.length; i += 3) { v.forEach((q, k) => q.fromBufferAttribute(P, t[i + k])); const e = v[1].sub(v[0]).cross(v[2].sub(v[0])); area += e.length() / 2; n.add(e); }
    if (!area || n.length() / 2 < .98 * area || Math.abs(n.normalize().y) > .1) continue; const u = new THREE.Vector3(n.z, 0, -n.x).normalize(), q = { t, n, u, lo: [Infinity, Infinity], hi: [-Infinity, -Infinity], d: 0 };
    for (const i of t) { v[0].fromBufferAttribute(P, i); const e = [v[0].dot(u), v[0].y]; for (const k of [0, 1]) { q.lo[k] = Math.min(q.lo[k], e[k]); q.hi[k] = Math.max(q.hi[k], e[k]); } } q.d = v[0].dot(n); q.w = q.hi[0] - q.lo[0]; q.h = q.hi[1] - q.lo[1]; q.c = [0, 1, 2].map((k) => C.getComponent(t[0], k)); if (area > .8 * q.w * q.h) flat.push(q); }
  const face = new Float32Array(4 * P.count), id = new Float32Array(P.count), counts = [0, 0, 0, 0, 0];
  for (const q of flat) { if (light(q.c) > .32 || q.w < .15 || q.h < .3) continue;
    const divided = flat.some((o) => o !== q && o.w < .6 * q.w && o.n.dot(q.n) > .98 && o.d - q.d > -.01 && o.d - q.d < .4 && o.lo[0] > q.lo[0] - .05 && o.hi[0] < q.hi[0] + .05 && o.lo[1] > q.lo[1] - .05 && o.hi[1] < q.hi[1] + .05), kind = kindOf(q.c, q.w, q.h, q.lo[1] - foot, divided); counts[kind]++; if (kind === PLAIN) continue;
    const own = Math.abs(Math.sin(Math.round((q.lo[0] + q.hi[0]) / 2.8) * 12.9898 + Math.round(q.lo[1] / 3.1) * 78.233 + Math.round(q.d) * 3.7) * 43758.5453) % 1 * .98 + .01;      // panes of one window lie within about 1.4 m and share it
    for (const i of q.t) { v[0].fromBufferAttribute(P, i); face.set([v[0].dot(q.u) - q.lo[0], v[0].y - q.lo[1], q.w, q.h], 4 * i); id[i] = kind + own; } }
  g.setAttribute('aface', new THREE.BufferAttribute(face, 4)); g.setAttribute('aid', new THREE.BufferAttribute(id, 1)); g.deleteAttribute('uv'); return counts;
}

const HEAD = /* glsl */`
varying vec2 vFace; varying vec3 vAt; flat varying vec3 vPiece;
float aHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float aNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(aHash(i), aHash(i + vec2(1., 0.)), f.x), mix(aHash(i + vec2(0., 1.)), aHash(i + 1.), f.x), f.y); }
float aBar(float x, float a, float b, float px) { return clamp((min(x + px, b) - max(x - px, a)) / (2. * px), 0., 1.); }      // share of a pixel that a..b covers: thin bars fade instead of flickering`;
const BODY = /* glsl */`
{ int kind = int(floor(vPiece.z)); float own = fract(vPiece.z), px = .5 * length(fwidth(vAt)) + 1e-4, slant = 1. - abs(dot(normalize(vNormal), normalize(vViewPosition))); vec2 q = vFace, s = vPiece.xy;
  if (kind == ${PLAIN}) { vec2 p = vec2(vAt.x - vAt.z, vAt.y); float broad = aNoise(p / vec2(4.3, 6.1)), run = aNoise(p * vec2(1.7, .13)) * aNoise(p * vec2(.31, .22) + 9.), fine = aNoise(p * 1.9 + 40.);
    diffuseColor.rgb *= vec3(1., .985, .955) * (.80 + .16 * broad + .08 * fine * (1. - smoothstep(.2, .8, px))) * (1. - .34 * smoothstep(.30, .62, run)); }
  else if (kind == ${RAIL}) { float off = abs(fract(q.x / .115) - .5) * .115, a = max(mix(aBar(off, -1., .010, px), .20, smoothstep(.04, .10, px)), max(aBar(s.y - q.y, -.1, .05, px), aBar(q.y, -.1, .04, px))); a = mix(a, 1., .55 * slant * slant); float whole = smoothstep(.012, .024, px); if (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) > max(a, whole)) discard; diffuseColor.rgb = mix(vec3(.03, .034, .034), diffuseColor.rgb, whole * (1. - .75 * a)); }      // bars thinner than a pixel: holes would make a chequered pattern, so the plate stays, darkened by the bars' share
  else { float sky = .10 + .75 * slant * slant * slant, up = q.y / s.y, side = min(q.x, s.x - q.x); vec3 dark = vec3(.030, .034, .040), glass, wood = vec3(.52, .515, .49);
    float k = fract(own * 7.31), drawn = k < .28 ? 1. : k < .62 ? step(.35 + .5 * fract(own * 17.7), up) : 0.; vec3 cloth = mix(vec3(.36, .345, .30), vec3(.30, .31, .32), step(.5, fract(own * 3.7))) * (.8 + .3 * fract(own * 29.));      // a curtain, a blind part of the way down, or a dark room
    glass = mix(dark, cloth, .75 * drawn); float frame = 0.;
    if (kind == ${WINDOW}) { float n = s.x < 2.6 ? 2. : floor(s.x / 1.3 + .5), one = s.x / n, mid = abs(fract(q.x / one + .5) - .5) * one, high = s.y > 1.5 ? s.y * .70 : -9.; frame = max(1. - aBar(side, .09, 99., px) * aBar(min(q.y, s.y - q.y), .09, 99., px), max(aBar(mid, -1., .05, px), aBar(q.y, high - .035, high + .035, px))); if (s.x > 2.6) wood = vec3(.24, .245, .24); }
    if (kind == ${SHOP}) { float n = max(1., floor(s.x / 1.25 + .5)), one = s.x / n, mid = abs(fract(q.x / one + .5) - .5) * one, head = min(2.6, s.y - .5), goods = aNoise(vec2(q.x * 2.3 + own * 90., q.y * 2.9)); wood = own < .5 ? vec3(.045, .05, .05) : vec3(.10, .055, .035);
      glass = mix(vec3(.17, .135, .095) * (.55 + .7 * goods) * (.45 + .75 * smoothstep(0., 2.4, q.y)), vec3(.05), step(.78, fract(own * 11.3))); glass = mix(glass, vec3(.045, .042, .04), (1. - smoothstep(.60, .62, goods)) * step(q.y, 1.5) * step(.35, q.y) * .7); frame = max(1. - aBar(side, .07, 99., px) * aBar(q.y, .38, s.y - .10, px), max(aBar(mid, -1., .035, px), aBar(q.y, head - .04, head + .04, px))); }
    glass = mix(glass, vec3(.33, .39, .46), sky); diffuseColor.rgb = mix(glass, wood, frame) * (.50 + .50 * smoothstep(0., .30, s.y - q.y)); } }`;
const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`avenida/afar.js: three.js changed, no ${at}`); return s.replace(at, at + code); };
export function material(defines) {
  const m = new THREE.MeshStandardMaterial({ name: 'av_afar', vertexColors: true, roughness: .8 }); Object.assign(m.defines, defines);
  m.onBeforeCompile = (s) => { s.vertexShader = put(put(s.vertexShader, '#include <common>', '\nattribute vec4 aface; attribute float aid; varying vec2 vFace; varying vec3 vAt; flat varying vec3 vPiece;'), '#include <project_vertex>', '\nvAt = (modelMatrix * vec4(transformed, 1.)).xyz; vFace = aface.xy; vPiece = vec3(aface.zw, aid);');
    s.fragmentShader = put(put(s.fragmentShader, '#include <common>', HEAD), '#include <color_fragment>', BODY); };
  m.customProgramCacheKey = () => 'avenida afar'; return m;
}
