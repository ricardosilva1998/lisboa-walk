// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Dents: pushes the skin of a car in where something hit it, and puts it right again.
//   dent(root, hit, base)   hit: car.knock (metres, y north) and h, where the nose points (the files do not agree on an axis), base: height of the road there. root: any car model whose world matrices are right → true if anything gave way
//   mend(root)
// A bonnet that is pushed from the front buckles upwards as well.
// assumed: how deep: 17 cm at 30 km/h, 26 cm at the most, and never deeper than the hardest hit in that place. Wheels, steering wheel and what hangs on them stay as they are; no pane breaks. Lamps do not bend, they are pushed in whole.
// The tyres stand flush with the skin and hold the sides up: there it gives HOLD at the most. Only something narrow between the axles goes in deep.
import * as THREE from 'three';
const { sin, cos, abs, min, max, hypot, PI } = Math,
  HOLD = 0.03,
  HOOD = 0.95, // metres from the nose to the windscreen's foot
  smooth = (a, b, v) => ((v = min(1, max(0, (v - a) / (b - a)))), v * v * (3 - 2 * v)),
  whole = Symbol('undented');

export function dent(root, { v, x, y, nx, ny, wide, other, h: way = 0 }, base) {
  const deep = min(0.26, (v - 1.5) * 0.025);
  if (deep <= 0.005) return false;
  let give; // loose, and stiff parts as one
  const zone = max(0.45, 3.2 * deep), // so much of the car folds up; more than three times the depth, or it would fold over itself
    ahead = new THREE.Vector3(cos(way), 0, -sin(way)),
    across = new THREE.Vector3(sin(way), 0, cos(way)),
    up = new THREE.Vector3(0, 1, 0),
    along = ahead.x * nx - ahead.z * ny,
    aside = across.x * nx - across.z * ny,
    frontal = along < -0.8,
    axles = [],
    // how far a point (three.js axes) moves along the push, most at the skin, less further in, to the sides, and above a bumper; how far up; and how much paint goes, only where it was touched
    loose = (X, Y, Z) => {
      const dx = X - x,
        dy = -Z - y,
        s = dx * nx + dy * ny,
        l = abs(dy * nx - dx * ny),
        h = Y - base;
      if (s > max(zone, HOOD) || s < -0.5 || h > 1.25 || l > wide + 0.45) return [0, 0, 0];
      const folds = 1 + 0.22 * sin(10 * X + 6 * Y) * sin(9 * Z - 8 * Y) + 0.07 * sin(24 * Y + 11 * X - 10 * Z), // sheet metal bends in long folds; short ones look like foil
        here = deep * folds * (1 - smooth(wide, wide + 0.45, l)),
        push = s < zone ? here * (1 - max(0, s) / zone) * (1 - smooth(other ? 0.75 : 0.95, other ? 1.05 : 1.25, h)) : 0,
        lift = frontal && s > 0 && s < HOOD ? here * 0.5 * sin((PI * s) / HOOD) ** 2 * smooth(0.55, 0.85, h) : 0;
      if (!push && !lift) return [0, 0, 0];
      const a = X * ahead.x + Z * ahead.z,
        room = !axles.length ? 1 : HOLD + (0.26 - HOLD) * (wide > 1 ? 0 : smooth(0.45, 0.9, min(a - min(...axles), max(...axles) - a))),
        side = push * aside * min(1, room / (deep * abs(aside) + 1e-9));
      return [push * along, lift, push * (1 - smooth(0.06, 0.22, s)), side];
    },
    P = new THREE.Vector3(),
    N = new THREE.Vector3(),
    [A, B, C, U, W] = Array.from({ length: 5 }, () => new THREE.Vector3()),
    // where a point ends up
    put = (to, X, Y, Z, [push, lift, , side = 0] = give(X, Y, Z)) => to.set(X + ahead.x * push + across.x * side, Y + lift, Z + ahead.z * push + across.z * side),
    // what a second hit adds to a dent: the deeper one of the two counts, from opposite sides both
    more = (was, now) => (was * now < 0 ? was + now : abs(now) > abs(was) ? now : was),
    turn = new THREE.Matrix3(),
    ball = new THREE.Sphere(),
    back = new THREE.Matrix4(),
    e = 0.01;
  root.traverse((o) => {
    if (!o.isMesh || !/(^|_)wheel_[fr][lr]/.test(o.name + ' ' + o.parent?.name)) return;
    if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere();
    P.copy(o.geometry.boundingSphere.center).applyMatrix4(o.matrixWorld);
    axles.push(P.x * ahead.x + P.z * ahead.z);
  });
  const middle = axles.length ? (min(...axles) + max(...axles)) / 2 : P.setFromMatrixPosition(root.matrixWorld).dot(ahead),
    mid = P.setFromMatrixPosition(root.matrixWorld).dot(across);
  const parts = [];
  root.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    for (let p = o; p && p !== root; p = p.parent) if (/wheel|steer|caliper/.test(p.name)) return;
    parts.push(o);
  });
  // plates and lamps are stiff: each goes in as one, as far as the skin behind it on average, and the skin right round it goes with it. Otherwise a plate stands out on a block, or sheet metal comes through it, and a lamp bends like rubber
  const hard = [],
    mean = (all, k) => all.reduce((sum, g) => sum + (g[k] ?? 0), 0) / all.length;
  for (const o of parts) {
    const lamp = /lamp_(day|head|tail)|lens/.test(o.material.name);
    if (!lamp && !/plate/.test(o.material.name)) continue;
    const at = (o[whole] ?? o.geometry).attributes.position,
      boxes = new Map();
    for (let i = 0; i < at.count; i++) {
      P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld);
      const a = P.dot(ahead),
        c = P.dot(across),
        k = `${a > middle} ${lamp && c > mid}`;
      if (!boxes.has(k)) boxes.set(k, { lamp, a0: a, a1: a, c0: c, c1: c, y0: P.y, y1: P.y });
      const q = boxes.get(k);
      Object.assign(q, { a0: min(q.a0, a), a1: max(q.a1, a), c0: min(q.c0, c), c1: max(q.c1, c), y0: min(q.y0, P.y), y1: max(q.y1, P.y) });
    }
    for (const q of boxes.values()) {
      const same = hard.find((h) => h.lamp && q.lamp && h.a0 < q.a1 && h.a1 > q.a0 && h.c0 < q.c1 && h.c1 > q.c0);
      if (same) Object.assign(same, { a0: min(q.a0, same.a0), a1: max(q.a1, same.a1), c0: min(q.c0, same.c0), c1: max(q.c1, same.c1), y0: min(q.y0, same.y0), y1: max(q.y1, same.y1) });
      else hard.push(q);
    }
  }
  for (const q of hard) {
    const a = q.lamp ? (q.a0 + q.a1) / 2 : q.a0 > middle ? q.a1 : q.a0,
      all = Array.from({ length: 65 }, (_, k) => U.copy(up).multiplyScalar(q.y0 + ((q.y1 - q.y0) * ((k / 13) | 0)) / 4).addScaledVector(across, q.c0 + ((q.c1 - q.c0) * (k % 13)) / 12).addScaledVector(ahead, a)).map((p) => loose(p.x, p.y, p.z));
    q.g = [mean(all, 0), mean(all, 1), 0, mean(all, 3)];
  }
  give = (X, Y, Z) => {
    let g = loose(X, Y, Z);
    const a = X * ahead.x + Z * ahead.z,
      c = X * across.x + Z * across.z;
    for (const q of hard) {
      if (a < q.a0 - 0.25 || a > q.a1 + 0.25) continue;
      const near = 1 - smooth(0.02, 0.12, hypot(max(q.c0 - c, 0, c - q.c1), max(q.y0 - Y, 0, Y - q.y1)));
      if (near) g = [0, 1, 2, 3].map((k) => (k === 2 ? g[2] : (g[k] ?? 0) + (q.g[k] - (g[k] ?? 0)) * near));
    }
    return g;
  };
  let any = false;
  for (const o of parts) {
    const from = o[whole] ?? o.geometry; // as it was before any hit
    if (!from.boundingSphere) from.computeBoundingSphere();
    ball.copy(from.boundingSphere).applyMatrix4(o.matrixWorld);
    if (hypot(ball.center.x - x, ball.center.z + y) > ball.radius + wide + 1) continue;
    const at = from.attributes.position,
      no = from.attributes.normal,
      moved = [];
    for (let i = 0; i < at.count; i++) {
      P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld);
      const g = give(P.x, P.y, P.z);
      if (abs(g[0]) + abs(g[1]) + abs(g[3] ?? 0) > 5e-4) moved.push([i, g]);
    }
    if (!moved.length) continue;
    const stiff = at.count <= 24 || /plate|badge|lamp|lens/.test(o.material.name); // their faces do not tilt
    any = true;
    if (!o[whole]) {
      // plain numbers of its own: the file's are packed, and shared with the car's shadow and other cars
      o[whole] = from;
      o.geometry = from.clone();
      for (const [k, a] of [['position', at], ['normal', no]]) if (a) o.geometry.setAttribute(k, new THREE.Float32BufferAttribute(Float32Array.from({ length: 3 * a.count }, (_, i) => a.getComponent((i / 3) | 0, i % 3)), 3));
      o.geometry.setAttribute('scuff', new THREE.Float32BufferAttribute(new Float32Array(at.count), 1));
    }
    const { position, normal, scuff } = o.geometry.attributes;
    turn.getNormalMatrix(o.matrixWorld);
    back.copy(o.matrixWorld).invert();
    const home = new THREE.Matrix3().getNormalMatrix(back);
    for (const [i, g] of moved) {
      P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld);
      U.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld).sub(P);
      const was = [U.dot(ahead), U.y, 0, U.dot(across)],
        now = was.map((w, k) => more(w, g[k] ?? 0));
      if (normal && !stiff && now.some((v, k) => abs(v - was[k]) > 1e-4)) {
        // the surface tilts as the push changes from place to place
        N.fromBufferAttribute(no, i).applyMatrix3(turn);
        put(W, P.x, P.y, P.z, g);
        put(A, P.x + e, P.y, P.z).sub(W);
        put(B, P.x, P.y + e, P.z).sub(W);
        put(C, P.x, P.y, P.z + e).sub(W);
        const { x: a, y: b, z: c } = N;
        N.copy(U.crossVectors(B, C).multiplyScalar(a)).add(U.crossVectors(C, A).multiplyScalar(b)).add(U.crossVectors(A, B).multiplyScalar(c));
        N.applyMatrix3(home).normalize();
        normal.setXYZ(i, N.x, N.y, N.z);
      }
      put(P, P.x, P.y, P.z, now).applyMatrix4(back);
      position.setXYZ(i, P.x, P.y, P.z);
      scuff.setX(i, min(1, scuff.getX(i) + g[2] / 0.2));
    }
    for (const a of [position, normal, scuff]) if (a) a.needsUpdate = true;
  }
  return any;
}

export function mend(root) {
  root.traverse((o) => {
    if (!o[whole]) return;
    o.geometry.dispose();
    o.geometry = o[whole];
    delete o[whole];
  });
}
