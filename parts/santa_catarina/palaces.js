// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the rule-built fronts of the two palaces lack: pilasters, pediment, chimneys, arched doors. One mesh with vertex colours, near and far alike. Photos 16, 20 (museum), 18, 09 (Verride).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { tint } from './things.js';

const STONE = [.78, .75, .66], YELLOW = [.71, .49, .13], WHITE = [.80, .77, .68], DARK = [.022, .024, .024], GREY = [.10, .10, .10];
export function palaces(houses) {
  const all = [];
  const face = (id) => { const f = houses.find((h) => h.id === id), [a, b] = [f.a, f.b], l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], at = new THREE.Matrix4().makeBasis(new THREE.Vector3(u[0], 0, -u[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(u[1], 0, u[0])).setPosition(a[0], 0, -a[1]);      // x along the wall, y height, z out of it
    const put = (g, rgb) => all.push(tint(g, rgb).applyMatrix4(at)); return { l, top: f.top, foot: Math.min(...f.z) - .2, bays: f.bays, put, box: (s0, s1, z0, z1, o0, o1, rgb) => put(new THREE.BoxGeometry(s1 - s0, z1 - z0, o1 - o0).translate((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), rgb) }; };
  const pilaster = (w, s, wide = .7, z1 = w.top - .5) => { w.box(s - wide / 2, s + wide / 2, w.foot, z1, -.05, .13, STONE); w.box(s - wide / 2 - .07, s + wide / 2 + .07, z1 - .28, z1, -.05, .2, STONE); w.box(s - wide / 2 - .07, s + wide / 2 + .07, w.foot, w.foot + 1.3, -.05, .2, STONE); };
  const arched = (s, w, z, h, r = w / 2) => { const o = new THREE.Shape([[s - w / 2, z], [s + w / 2, z], ...Array.from({ length: 9 }, (_, i) => [s + r * Math.cos(i * Math.PI / 8), z + h - r + r * Math.sin(i * Math.PI / 8)])].map((p) => new THREE.Vector2(...p))); return o; };
  const portal = (w, s, wide, z, h, back) => { const frame = arched(s, wide + .7, z, h + .35); frame.holes.push(new THREE.Path(arched(s, wide, z + .001, h).getPoints().reverse())); w.put(new THREE.ExtrudeGeometry(frame, { depth: .2, bevelEnabled: false }), STONE); w.put(new THREE.ShapeGeometry(arched(s, wide, z, h)).translate(0, 0, .11), back); for (const k of [-.25, 0, .25]) w.box(s + k * wide - .035, s + k * wide + .035, z, z + h - wide * (k ? .1 : 0), .1, .15, GREY); w.box(s - wide / 2, s + wide / 2, z + h - wide / 2 - .05, z + h - wide / 2 + .05, .1, .16, GREY); };

  const m = face('w242731077_0'), c = (m.bays[4] + m.bays[5]) / 2, z0 = m.top;      // museum, garden front
  for (const s of [.4, c - 3.2, c + 3.2, m.l - .4]) pilaster(m, s);
  m.box(0, m.l, 49.05, 49.4, -.05, .17, STONE); for (const s of [m.bays[4], m.bays[5]]) portal(m, s, 2.2, m.foot, 48.5 - m.foot, DARK);
  m.put(new THREE.ExtrudeGeometry(new THREE.Shape([[c - 3.65, z0], [c + 3.65, z0], [c, z0 + 1.9]].map((p) => new THREE.Vector2(...p))), { depth: .5, bevelEnabled: false }).translate(0, 0, -.2), YELLOW);
  m.box(c - 3.85, c + 3.85, z0 - .12, z0 + .16, -.2, .55, STONE); for (const s of [-1, 1]) m.put(new THREE.BoxGeometry(4.35, .26, .8).rotateZ(-s * Math.atan2(1.9, 3.65)).translate(c + s * 1.9, z0 + 1.06, .17), STONE);
  m.put(new THREE.TorusGeometry(.42, .1, 4, 12).translate(c, z0 + .82, .32), STONE); m.put(new THREE.CircleGeometry(.4, 12).translate(c, z0 + .82, .32), WHITE);
  for (const [s, h, o] of [[1.75, 2.1, -4.5], [6.55, 3.3, -2.2], [c - 3.1, 3.3, -2.2], [c + 3.1, 3.3, -2.2], [m.l - 6.65, 3.3, -2.2], [m.l - 1.9, 2.1, -4.5]]) { m.box(s - .4, s + .4, z0 - 1, z0 + h, o - .4, o + .4, WHITE); m.box(s - .24, s + .24, z0 + .9, z0 + h - .3, o - .42, o + .42, YELLOW); m.box(s - .5, s + .5, z0 + h - .12, z0 + h + .1, o - .5, o + .5, STONE); m.box(s - .25, s + .25, z0 + h + .1, z0 + h + .3, o - .25, o + .25, GREY); }

  const v = face('w272456332_0');      // Verride, square front
  for (const s of [.45, (v.bays[0] + v.bays[1]) / 2, (v.bays[5] + v.bays[6]) / 2, v.l - .45]) pilaster(v, s, .75); portal(v, v.bays[3], 1.9, v.foot, 46.6 - v.foot, DARK);
  for (const s of v.bays) v.box(s - 1, s + 1, 51.35, 51.55, -.05, .28, STONE);
  return mergeGeometries(all);
}
