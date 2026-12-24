// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Dents: pushes the skin of a car in where something hit it, and puts it right again.
//   dent(root, hit, base)   hit: car.knock (metres, y north), base: height of the road there. root: any car model whose world matrices are right → true if anything gave way
//   mend(root)
// A bonnet that is pushed from the front buckles upwards as well.
// assumed: how deep: 17 cm at 30 km/h, 26 cm at the most. Wheels, steering wheel and what hangs on them stay as they are; no lamp breaks and no pane.
import * as THREE from 'three';
const { sin, abs, min, max, hypot, PI } = Math,
  HOOD = 0.95, // metres from the nose to the windscreen's foot
  smooth = (a, b, v) => ((v = min(1, max(0, (v - a) / (b - a)))), v * v * (3 - 2 * v)),
  whole = Symbol('undented');

export function dent(root, { v, x, y, nx, ny, wide, other }, base) {
  const deep = min(0.26, (v - 1.5) * 0.025);
  if (deep <= 0.005) return false;
  const zone = max(0.45, 3.2 * deep), // so much of the car folds up; more than three times the depth, or it would fold over itself
    ahead = new THREE.Vector3(1, 0, 0).transformDirection(root.matrixWorld),
    frontal = ahead.x * nx - ahead.z * ny < -0.8,
    // how far a point (three.js axes) moves along the push, most at the skin, less further in, to the sides, and above a bumper; how far up; and how much paint goes, only where it was touched
    give = (X, Y, Z) => {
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
      return [push, lift, push * (1 - smooth(0.06, 0.22, s))];
    },
    P = new THREE.Vector3(),
    N = new THREE.Vector3(),
    [A, B, C, U, W] = Array.from({ length: 5 }, () => new THREE.Vector3()),
    // where a point ends up
    put = (to, X, Y, Z, [push, lift] = give(X, Y, Z)) => to.set(X + nx * push, Y + lift, Z - ny * push),
    turn = new THREE.Matrix3(),
    ball = new THREE.Sphere(),
    back = new THREE.Matrix4(),
    e = 0.01;
  let any = false;
  root.traverse((o) => {
    if (!o.isMesh || !o.visible) return;
    for (let p = o; p && p !== root; p = p.parent) if (/wheel|steer|caliper/.test(p.name)) return;
    const from = o.geometry;
    if (!from.boundingSphere) from.computeBoundingSphere();
    ball.copy(from.boundingSphere).applyMatrix4(o.matrixWorld);
    if (hypot(ball.center.x - x, ball.center.z + y) > ball.radius + wide + 1) return;
    const at = from.attributes.position,
      no = from.attributes.normal,
      moved = [];
    for (let i = 0; i < at.count; i++) {
      P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld);
      const g = give(P.x, P.y, P.z);
      if (abs(g[0]) + abs(g[1]) > 5e-4) moved.push([i, g]);
    }
    if (!moved.length) return;
    // number plates and badges are stiff: they move as one, with the part that is pushed least, and stay in front of the skin
    const stiff = at.count <= 24 || /plate|badge/.test(o.material.name);
    if (stiff) {
      // piece by piece: the front and the rear plate are one mesh
      const left = new Set(Array.from({ length: at.count }, (_, i) => i));
      moved.length = 0;
      for (const first of left) {
        U.fromBufferAttribute(at, first).applyMatrix4(o.matrixWorld);
        const piece = [...left].filter((i) => P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld).distanceTo(U) < 0.6),
          least = min(...piece.map((i) => (P.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld), give(P.x, P.y, P.z)[0])));
        for (const i of piece) (left.delete(i), least > 5e-4 && moved.push([i, [least, 0, 0]]));
      }
      if (!moved.length) return;
    }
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
      P.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      if (normal && !stiff) {
        // the surface tilts as the push changes from place to place
        N.fromBufferAttribute(normal, i).applyMatrix3(turn);
        put(W, P.x, P.y, P.z, g);
        put(A, P.x + e, P.y, P.z).sub(W);
        put(B, P.x, P.y + e, P.z).sub(W);
        put(C, P.x, P.y, P.z + e).sub(W);
        const { x: a, y: b, z: c } = N;
        N.copy(U.crossVectors(B, C).multiplyScalar(a)).add(U.crossVectors(C, A).multiplyScalar(b)).add(U.crossVectors(A, B).multiplyScalar(c));
        N.applyMatrix3(home).normalize();
        normal.setXYZ(i, N.x, N.y, N.z);
      }
      put(P, P.x, P.y, P.z, g).applyMatrix4(back);
      position.setXYZ(i, P.x, P.y, P.z);
      scuff.setX(i, min(1, scuff.getX(i) + g[2] / 0.2));
    }
    for (const a of [position, normal, scuff]) if (a) a.needsUpdate = true;
  });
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
