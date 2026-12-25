// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Riding the metro from platform A: E at an open door, stand and walk about in the train, out into the tunnel and in again at the next arrival on the boards. Only one station is built, so it is Rossio again.
// app/enter.js has the key E, the line of text and the time before every picture (its head says what it asks here).
import * as THREE from 'three';
import { STAND } from './run.js';
import { CAR, doorsOf } from './train.js';
export const BELL = STAND - 4.4, STEP_IN = 1.2;      // from the closing signal on nobody gets on; s from the platform to inside: long done before the doors move
const EYE = 1.62, PACE = 1.3, PLATFORM = -4.5;      // PACE, EYE as in ../ride.js. shortcut: its somebody() is not exported and that file waits for release 11.3; share it after that
const NOTE = 9000;      // ms: once a ride, when the doors have shut, it says where this train goes. Out again with the second station
export const doorsIn = [0, 1, 2].flatMap(n => doorsOf(n !== 1).map(d => (1 - n) * CAR + (n === 2 ? -d : d)));      // metres from the middle of a unit
// may the feet be at u (along the unit), y (to the left)? Wide by the doors, narrow between seats and through the joints, a cab at each end
export const room = (u, y) => Math.abs(u) <= CAR + 6.1 && Math.abs(y) <= (doorsIn.some(d => Math.abs(u - d) < .8) ? 1 : .22);
export function stroll(at, du, dy) {
  const [u, y] = at; let a = u + du, b = y + dy; if (!room(a, y)) { const s = Math.sign(-y) * Math.min(Math.abs(y), Math.abs(du)); if (room(u, y + s)) at[1] = b = y + s; a = u; } if (!room(a, b)) b = at[1];
  for (const d of doorsIn) { const l = Math.hypot(a - d, b); if (l < .18) { const s = b < 0 ? -1 : 1; b = s * Math.sqrt(Math.max(0, .18 ** 2 - (a - d) ** 2)); } }      // round the pole in the middle
  at[0] = a; at[1] = b;
}

const TUNNEL = `uniform float shift, blur; varying vec3 vL; void main() { float x = vL.x + shift, f = mod(x + 8., 16.) - 8., z = vL.y, pool = exp(-(f * f * .22 + (z - 1.75) * (z - 1.75) * .8)), lamp = smoothstep(.55 + blur, .55 - blur, abs(f)) * smoothstep(.07, .04, abs(z - 1.75));
  float cable = 0.; for (int i = 0; i < 4; i++) cable += smoothstep(.035, .015, abs(z - (i == 3 ? 2.25 : .5 + .13 * float(i)))); float seam = smoothstep(.06 + blur, .0, abs(mod(x, 1.5) - .75)) * .25 / (1. + blur * 12.);
  gl_FragColor = vec4(vec3(.30, .28, .245) * (.05 + 1. * pool) * (1. - .55 * min(cable, 1.)) * (1. - seam) + vec3(1.5, 1.42, 1.2) * lamp, 1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

let here = null, known = false;      // enter.js cannot take a vehicle out again: one for the whole visit, the station behind it opens and closes
export function addMetroRide(walk, scene, home, trains, end) {
  if (!walk?.enter) return { dispose() {} };
  const wall = new THREE.Mesh(new THREE.BoxGeometry(150, 4.6, 4.1), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { shift: { value: 0 }, blur: { value: 0 } }, vertexShader: 'varying vec3 vL; void main() { vL = position + vec3(0., 1.4, 0.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: TUNNEL })); wall.visible = false; wall.frustumCulled = false; scene.add(wall);
  const me = here = { home, trains, end, wall, on: false };
  if (!known) { known = true; walk.enter.add(vehicle(walk)); document.addEventListener('mousemove', e => { const canvas = walk.renderer?.domElement; if (!here?.on || walk.paused || (document.pointerLockElement !== canvas && !(e.buttons & 1 && e.target === canvas))) return; const k = .0018 * (walk.mouse ?? 1); here.yaw -= e.movementX * k; here.pitch = Math.max(-1.3, Math.min(1.2, here.pitch - e.movementY * k)); }); }
  return { dispose() { if (me.on) quit(); scene.remove(wall); wall.geometry.dispose(); wall.material.dispose(); if (here === me) here = null; } };
}
const quit = () => { here.on = false; here.trains.rider = null; here.wall.visible = false; };
function vehicle(walk) {
  const { camera: C } = walk, turned = new THREE.Euler(0, 0, 0, 'YXZ');
  const nearest = x => [-1.5 * CAR, 1.5 * CAR].flatMap(unit => doorsIn.map(d => ({ unit, d, far: Math.abs(unit + d - x) }))).sort((a, b) => a.far - b.far)[0];
  function off() { const p = here.trains.at, x = here.home + p.x + nearest(here.unit + here.spot[0]).d + nearest(here.unit + here.spot[0]).unit; quit(); walk.keys.clear(); walk.land({ x, y: -2, z: -7.5, look: [x + 2, 3, -6.6] }); }
  return {
    mode: 'ride', get inside() { return !!here?.on; },
    offer(x, y, z) {
      if (!here || z > -6 || z < -9) return null; const p = here.trains.at; if (!p || p.open < 1 || p.s > BELL) return null;
      const X = x - here.home - p.x, door = nearest(X), far = Math.hypot(door.far, y + 3); if (far > 3.2) return null;
      return { far, door: [x, y, z], line: [{ key: 'E', text: 'Get on the metro', more: here.end }], go() { turned.setFromQuaternion(C.quaternion); Object.assign(here, { on: true, want: false, fresh: true, left: -1e9, unit: door.unit, door: door.d, spot: [door.d + .3, .6], eye: [X - door.unit, y - PLATFORM], yaw: turned.y, pitch: turned.x, was: performance.now() }); here.trains.rider = { x: door.unit + door.d }; } };
    },
    step(now) {
      if (!here?.on) return; const h = here, dt = Math.min(.1, Math.max(0, now - h.was) / 1000), k = walk.keys, f = k.has('f') - k.has('b'), r = k.has('r') - k.has('l'); h.was = now;
      if (f || r) { const v = PACE * (k.has('run') ? 2 : 1) * dt / Math.hypot(f, r), s = Math.sin(h.yaw), c = Math.cos(h.yaw); stroll(h.spot, (c * r - s * f) * v, (c * f + s * r) * v); }
      const near = 1 - Math.exp(-dt * 6), out = h.eye[1] > 1.25 && Math.abs(h.eye[0] - h.door) > .4, [u, y] = out ? [h.door, h.eye[1]] : h.spot; h.eye[0] += (u - h.eye[0]) * near; h.eye[1] += (y - h.eye[1]) * near;      // out: along the platform to the door first, not through the wall
      h.trains.rider.x = h.unit + h.eye[0]; h.trains.lead(); const p = h.trains.at, { deep, speed, gone, x } = h.trains.ride;      // the train first, then the eye on it: else both shake
      if (h.fresh && (!p || p.open === 0)) { h.fresh = false; h.left = now; } if (h.want && !h.fresh && p?.open === 1) return off();
      h.wall.visible = deep > 0; h.wall.position.set(h.home + x, -6.6 - deep, -PLATFORM); h.wall.material.uniforms.shift.value = gone % 48; h.wall.material.uniforms.blur.value = speed * .012;
      C.position.set(h.home + x + h.unit + h.eye[0], EYE - 8 - deep, -(PLATFORM + h.eye[1])); C.quaternion.setFromEuler(turned.set(h.pitch, h.yaw, 0)); C.updateMatrixWorld();
    },
    line: () => !here?.on ? null : here.want ? [{ text: 'Getting off at Rossio', done: true }, { key: 'E', text: 'Stay on' }] : [...(performance.now() - here.left < NOTE ? [{ text: 'Only Rossio station is open. This train brings you back.' }] : []), { key: 'E', text: 'Get off at Rossio' }],
    leave() { if (!here?.on) return; if (here.trains.at?.open === 1) off(); else here.want = !here.want; }, out() { if (here?.on) quit(); },
  };
}
