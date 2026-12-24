// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The page of the simple city: light, river, sky, a walking and a flying camera, the list of places. The city itself is in tiles.js.
// ?place=rossio starts there without the list · ?stats shows the speed · ?hide leaves out what detailed parts replace (data/hide.json), H switches it
import * as THREE from 'three';
import { addRiver } from '/parts/river/water.js';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { SKY_VS, SKY_FS } from '/app/shaders.js';
import { openFar } from './tiles.js';
import { addAbove } from './above.js';

const $ = (s) => document.querySelector(s),
  query = new URLSearchParams(location.search),
  canvas = $('canvas'),
  help = $('#help'),
  menu = $('#menu'),
  B = (x, y, z) => new THREE.Vector3(x, z, -y);
for (const e of ['error', 'unhandledrejection'])
  addEventListener(e, () => {
    help.textContent = 'This could not load. Details are in the browser console.';
    help.hidden = false;
  });
const PLACES = {
  // pos and look in our metres; without a height you stand on the ground there
  rossio: ['Rossio', [30, -78], [-20, 60]],
  comercio: ['Praça do Comércio', [-20, -655], [60, -860]],
  sodre: ['Cais do Sodré', [-558, -678], [-700, -600]],
  santos: ['Santos', [-1405, -256], [-1480, -275]],
  alcantara: ['Alcântara', [-2915, -16], [-3060, 60]],
  bridge: ['Under the bridge', [-3790, -560], [-3810, -900]],
  real: ['Príncipe Real', [-690, 440], [-640, 540]],
  avenida: ['Avenida da Liberdade', [-297, 729], [-420, 1050]],
  castle: ['Castle', [480, -346], [560, -250]],
  alfama: ['Alfama', [655, -375], [800, -520]],
  marques: ['Marquês de Pombal', [-520, 1420], [-600, 1560]],
  parque: ['Parque Eduardo VII, top', [-960, 2160], [-560, 1500, 30]],
  ajuda: ['Ajuda', [-4950, 640], [-4800, 560]],
  restelo: ['Restelo', [-6166, 503], [-6120, 300]],
  jeronimos: ['Belém, Jerónimos', [-6040, -60], [-6120, 120]],
  torre: ['Belém, tower', [-7000, -190], [-7090, -280]],
  above: ['Everything from above', [650, -2100, 1000], [-1250, -100, 0]],
  belem: ['Belém from above', [-5200, -1700, 700], [-6400, 200, 0]],
};

// ---------- light: Rossio's sun and sky, one sunlight whose shadow map covers what you can see: 240 m round you in a street, the whole city from high up
const layout = await fetch('/layout.json').then((r) => r.json()),
  toSun = B(...layout.sun.to_sun_xyz).normalize(),
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', reversedDepthBuffer: true });
renderer.toneMapping = THREE.AgXToneMapping;
renderer.toneMappingExposure = 1.5;
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
const scene = new THREE.Scene(),
  camera = new THREE.PerspectiveCamera(55, 1, 0.2, 60000),
  HAZE = new THREE.Color(0.5, 0.62, 0.72);
scene.fog = new THREE.FogExp2(HAZE, 0.00004);
const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.87, 0.68), 5);
sun.position.copy(toSun);
renderer.shadowMap.enabled = true;
renderer.shadowMap.autoUpdate = false;
renderer.shadowMap.type = THREE.PCFShadowMap;
sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096);
let shaded = null;
function shade() {
  // true when the shadow map has to be drawn again. Sharp shadows round you up to 160 m high; beyond them, and higher up, the baked ones in tiles.js
  const h = Math.max(0, camera.position.y);
  if (h > 160) return (far.live.w = 0);
  const size = Math.max(240, h * 2.2),
    ahead = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion),
    mid = camera.position
      .clone()
      .addScaledVector(new THREE.Vector3(ahead.x, 0, ahead.z), size * 0.6)
      .setY(0),
    n = far.loaded.size + 1000 * far.turns;
  if (far.live.w && shaded?.n === n && Math.abs(size / shaded.size - 1) < 0.25 && mid.distanceTo(shaded.mid) < size * 0.25) return false;
  shaded = { n, size, mid };
  const step = (2 * size) / 4096;
  const c = sun.shadow.camera;
  c.left = c.bottom = -size;
  c.right = c.top = size;
  c.near = 10;
  c.far = 9000;
  c.updateProjectionMatrix();
  sun.target.position.copy(mid);
  sun.position.copy(mid).addScaledVector(toSun, 4500);
  sun.shadow.normalBias = step * 1.2;
  sun.shadow.bias = 0.0002;
  far.live.set(mid.x, 0, mid.z, size * 0.9);
  return (renderer.shadowMap.needsUpdate = true);
}
scene.add(sun, sun.target, new THREE.HemisphereLight(new THREE.Color(0.8, 0.88, 1), new THREE.Color(0.52, 0.43, 0.33), 1.2));
const [clear, clouds] = await Promise.all([new EXRLoader().loadAsync('/parts/sky/clear.exr'), new THREE.TextureLoader().loadAsync('/parts/sky/clouds.webp')]);
clear.wrapS = clouds.wrapS = THREE.RepeatWrapping;
clouds.colorSpace = THREE.SRGBColorSpace;
clear.needsUpdate = true;
const end = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}',
  sky = new THREE.Mesh(
    new THREE.SphereGeometry(1, 32, 16),
    new THREE.ShaderMaterial({
      vertexShader: SKY_VS.replace('gl_Position.z = gl_Position.w;', 'gl_Position.z = 0.;'),
      fragmentShader: SKY_FS.replace('if (d.y < 0.) { gl_FragColor = vec4(ground, 1.); return; }', 'd.y = max(d.y, 0.);')
        .replace(/\}\s*$/, `gl_FragColor.rgb = mix(haze, gl_FragColor.rgb, smoothstep(0., .10, d.y));${end}`)
        .replace('varying vec3 dir;', 'varying vec3 dir; uniform vec3 haze;'),
      side: THREE.BackSide,
      depthWrite: false,
      uniforms: {
        clear: { value: clear },
        clouds: { value: clouds },
        toSun: { value: toSun },
        ground: { value: HAZE },
        haze: { value: HAZE },
        tone: { value: new THREE.Color(1, 1, 1) },
        power: { value: 1 },
        disc: { value: 1 },
      },
    }),
  );
sky.frustumCulled = false;
sky.renderOrder = -1;
scene.add(sky);

const far = await openFar(scene, { hide: query.has('hide'), houses: !query.has('streets') });
const above = addAbove(scene, far, { changed: () => (shaded = null) });
let coming = 0;
function around() {
  // what depends on where you are; returns how many tiles are still missing
  coming = above.follow(camera.position);
  return far.follow(camera.position);
}
const river = addRiver(scene, { level: far.index.river, toSun, sky, cull: far.cull });

// ---------- walking and flying
const EYE = 1.65,
  keys = new Set(),
  look = new THREE.Euler(0, 0, 0, 'YXZ'),
  speed = new THREE.Vector3(),
  KEY = {
    KeyW: 'f',
    ArrowUp: 'f',
    KeyS: 'b',
    ArrowDown: 'b',
    KeyA: 'l',
    ArrowLeft: 'l',
    KeyD: 'r',
    ArrowRight: 'r',
    ShiftLeft: 'run',
    ShiftRight: 'run',
    KeyE: 'up',
    Space: 'up',
    KeyQ: 'down',
  };
let flying = false,
  wanted = null,
  feet = 0,
  moved = true;
const at = () => [camera.position.x, -camera.position.z];
function go(place, instant) {
  // a name from PLACES, or { pos, look } in our metres
  const [, pos, to] = typeof place === 'string' ? PLACES[place] : [0, place.pos, place.look];
  flying = pos.length > 2;
  camera.position.copy(B(pos[0], pos[1], pos[2] ?? 90));
  camera.lookAt(B(to[0], to[1], to[2] ?? camera.position.y));
  look.setFromQuaternion(camera.quaternion);
  speed.set(0, 0, 0);
  wanted = flying ? null : { pos, to };
  missing = around();
  if (menu.open) menu.close();
  canvas.focus();
  hint();
  moved = true;
}
function land() {
  // stand on the ground as soon as the tile under you is there. The lowest surface: under a bridge, not on it
  let s = far.under(...wanted.pos),
    low = s;
  while (s && (s = far.under(...wanted.pos, s.z - 2))) low = s;
  if (!low) {
    if (missing) return;
    flying = true; // nothing to stand on: the river
    wanted = null;
    return void hint();
  }
  feet = low.z;
  camera.position.y = feet + EYE;
  if (wanted.to?.length > 2) {
    camera.lookAt(B(...wanted.to));
    look.setFromQuaternion(camera.quaternion);
  }
  wanted = null;
  moved = true;
}
function move(dt) {
  if (wanted) return void land();
  const f = keys.has('f') - keys.has('b'),
    s = keys.has('r') - keys.has('l'),
    u = keys.has('up') - keys.has('down'),
    run = keys.has('run'),
    a = Math.sin(look.y),
    c = Math.cos(look.y),
    target = new THREE.Vector3();
  if (flying) {
    const ground = far.under(...at())?.z ?? far.index.river,
      v = Math.max(12, (camera.position.y - ground) * 0.7) * (run ? 3 : 1);
    target.set(s, 0, -f).applyEuler(look);
    target.y += u;
    target.clampLength(0, 1).multiplyScalar(v);
  } else if (f || s)
    target
      .set(c * s - a * f, 0, -(c * f + a * s))
      .normalize()
      .multiplyScalar(run ? 6 : 2);
  speed.lerp(target, 1 - Math.exp(-dt * 9));
  if (speed.length() < 0.01) {
    speed.set(0, 0, 0);
    return;
  }
  moved = true;
  if (flying) {
    camera.position.addScaledVector(speed, dt);
    const g = far.under(...at(), camera.position.y + 1)?.z ?? far.index.river;
    camera.position.y = Math.min(6000, Math.max(camera.position.y, g + 1.2));
    return;
  }
  // blocked: turn the step to one side or the other until it runs along the wall, only as fast as the wall leaves of it
  const [x, y] = at(),
    now = touching(x, y);
  for (let turn = 0; turn < 80; turn += 8)
    for (const t of turn ? [turn, -turn] : [0]) {
      const r = (t * Math.PI) / 180,
        k = Math.cos(r) * dt,
        X = x + (speed.x * Math.cos(r) + speed.z * Math.sin(r)) * k,
        Y = y - (speed.z * Math.cos(r) - speed.x * Math.sin(r)) * k,
        g = far.under(X, Y, feet + 1.1);
      if (!g || g.z < feet - 1.2 || touching(X, Y) > now) continue; // no ground (the river, the end of the map), a drop, a house
      feet = g.z;
      camera.position.set(X, camera.position.y + (feet + EYE - camera.position.y) * (1 - Math.exp(-dt * 14)), -Y);
      return;
    }
  speed.set(0, 0, 0);
}
const touching = (x, y) => {
  // how much of a body 45 cm round the eye is inside houses: 0 free, more the deeper. Somebody set down too close to a wall can still walk away from it
  let n = far.indoors(x, y, feet) ? 20 : 0;
  for (let a = 0; a < 12; a++) if (far.indoors(x + 0.45 * Math.cos((a * Math.PI) / 6), y + 0.45 * Math.sin((a * Math.PI) / 6), feet)) n++;
  return n;
};
function toggle() {
  flying = !flying;
  if (!flying) {
    const g = far.under(...at(), camera.position.y + 1);
    if (!g) {
      flying = true;
      return;
    }
    feet = g.z;
    moved = true;
  }
  hint();
}
const hint = () => {
  help.hidden = false;
  help.textContent =
    (flying ? 'Flying: W A S D, E up, Q down' : 'Walking: W A S D or arrows') +
    ' · hold and drag, or click, to look round · Shift faster · F ' +
    (flying ? 'walk' : 'fly') +
    ' · M places · H hidden parts';
  clearTimeout(hint.t);
  hint.t = setTimeout(() => (help.hidden = true), 9000);
};
addEventListener('keydown', (e) => {
  if (e.metaKey || e.ctrlKey || e.altKey || menu.open) return;
  if (KEY[e.code]) {
    keys.add(KEY[e.code]);
    e.preventDefault();
  } else if (!e.repeat && e.code === 'KeyF') toggle();
  else if (!e.repeat && e.code === 'KeyM') openMenu();
  else if (!e.repeat && e.code === 'KeyH') {
    far.setHiding(!far.hiding);
    shaded = null;
    moved = true;
  }
});
addEventListener('keyup', (e) => keys.delete(KEY[e.code]));
addEventListener('blur', () => keys.clear());
canvas.addEventListener('click', () => canvas.requestPointerLock()?.catch?.(() => {}));
document.addEventListener('mousemove', (e) => {
  if (document.pointerLockElement !== canvas && !(e.buttons & 1 && e.target === canvas)) return;
  look.y -= e.movementX * 0.0018;
  look.x = Math.max(-1.55, Math.min(1.55, look.x - e.movementY * 0.0018));
  camera.quaternion.setFromEuler(look);
  moved = true;
});
function openMenu() {
  document.exitPointerLock?.();
  keys.clear();
  menu.showModal();
}
for (const [id, [name]] of Object.entries(PLACES)) {
  const b = document.createElement('button');
  b.textContent = name;
  b.onclick = () => go(id);
  $('#places').append(b);
}

// ---------- each frame
const times = [],
  box = $('#stats'),
  label = $('#street');
box.hidden = !query.has('stats');
let before = performance.now(),
  frames = 0,
  missing = 1,
  shown = '';
const draw = () => {
  const w = canvas.clientWidth,
    h = canvas.clientHeight,
    s = renderer.getSize(new THREE.Vector2());
  if (s.x !== w || s.y !== h) {
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
  }
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  far.cull(camera, shade());
  renderer.render(scene, camera);
};
const stats = () => ({
  fps: (1000 * times.length) / times.reduce((a, b) => a + b, 1e-9),
  triangles: renderer.info.render.triangles,
  calls: renderer.info.render.calls,
  tiles: far.loaded.size,
  missing,
  mb: far.bytes / 1e6,
});
renderer.setAnimationLoop((now) => {
  const dt = now - before;
  before = now;
  if (dt > 0) times.push(dt);
  if (times.length > 60) times.shift();
  frames++;
  move(Math.min(Math.max(dt, 0), 100) / 1000);
  if (frames % 10 === 0 || missing) missing = around();
  if (frames % 120 === 0 && [...far.tiles.values()].some((t) => t.state !== 'here' && t.tries > 2)) {
    help.textContent = 'Part of the city did not arrive. It is asked for again; check the connection.';
    help.hidden = false;
  }
  draw();
  if (frames % 15 === 0 && moved) {
    moved = false;
    const name = flying ? '' : (far.under(...at(), feet + 0.5)?.name ?? '');
    if (name !== shown) label.textContent = shown = name;
  }
  if (!box.hidden && frames % 20 === 0) {
    const s = stats(),
      [x, y] = at();
    box.textContent = `${s.fps.toFixed(0)} fps\n${(s.triangles / 1e6).toFixed(2)} M triangles, ${s.calls} calls\n${s.tiles} tiles, ${s.mb.toFixed(1)} MB\nx ${x.toFixed(0)}  y ${y.toFixed(0)}  z ${camera.position.y.toFixed(0)}`;
  }
});
const first = query.get('place');
go(first in PLACES ? first : 'above');
if (!(first in PLACES)) openMenu();
async function bench(n = 90) {
  const gl = renderer.getContext(),
    dot = new Uint8Array(4),
    t = performance.now();
  for (let i = 0; i < n; i++) {
    camera.rotation.y += 1e-5;
    draw();
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, dot);
  }
  return (performance.now() - t) / n;
}
window.far = {
  far,
  go,
  stats,
  bench,
  camera,
  renderer,
  scene,
  at,
  PLACES,
  toggle,
  get wanted() {
    return wanted;
  },
  get flying() {
    return flying;
  },
  get feet() {
    return feet;
  },
  walk: (key, s) => {
    keys.add(key);
    return new Promise((r) =>
      setTimeout(() => {
        keys.delete(key);
        r([...at(), feet]);
      }, s * 1000),
    );
  },
  move,
  keys,
  look,
  touching,
  get ready() {
    return !coming;
  },
};
