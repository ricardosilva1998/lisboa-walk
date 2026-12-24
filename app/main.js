// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import * as THREE from 'three';
import { EXRLoader } from 'three/addons/loaders/EXRLoader.js';
import { rossio, get, B, SUN, SUN_COLOR, SHADOW_M, SHADOW_NEAR, SHADOW_FAR, R, westWall } from './rossio.js';
import { patchMaterials, SKY_VS, SKY_FS, PASS_VS, AO_FS, TAA_FS, EYE_FS, FINAL_FS } from './shaders.js';

const $ = s => document.querySelector(s), query = new URLSearchParams(location.search);
const canvas = $('canvas'), help = $('#help');
addEventListener('unhandledrejection', () => { help.textContent = 'This could not load. Details are in the browser console.'; });
const L = await get('/layout.json', 'json');
const toSun = B(...L.sun.to_sun_xyz).normalize();

// ---------- renderer and light: same numbers as tools/render.py
const SKY = .6;
patchMaterials({ shadowSize: SHADOW_M, shadowRange: SHADOW_FAR - SHADOW_NEAR, westWall: westWall(toSun) });
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
renderer.info.autoReset = false; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.BasicShadowMap; renderer.shadowMap.autoUpdate = false;
const camera = new THREE.PerspectiveCamera(50, 1, .1, 700);

// ---------- sky
const [clear, clouds, lutData] = await Promise.all([
  new EXRLoader().loadAsync('/parts/sky/clear.exr'), new THREE.TextureLoader().loadAsync('/parts/sky/clouds.webp'), get('/parts/sky/agx.bin', 'arrayBuffer')]);
clouds.colorSpace = THREE.SRGBColorSpace; clouds.anisotropy = 4;
for (const t of [clear, clouds]) { t.wrapS = THREE.RepeatWrapping; t.needsUpdate = true; }
const sky = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 16), new THREE.ShaderMaterial({ vertexShader: SKY_VS, fragmentShader: SKY_FS, side: THREE.BackSide, depthWrite: false,
  uniforms: { clear: { value: clear }, clouds: { value: clouds }, toSun: { value: toSun }, ground: { value: new THREE.Color(.23, .25, .27) }, power: { value: SKY }, tone: { value: new THREE.Vector3(.15, .38, .8) }, disc: { value: 0 } } }));
sky.frustumCulled = false; sky.renderOrder = 1;

// ---------- parts
const names = query.has('parts') ? query.get('parts').split(',').filter(n => /^\w+$/.test(n)) : await get('/app/parts.json', 'json');   // ?parts=calcada,road is the test page; the list stays empty until the owner merges the parts
// plain stand-ins, same as tools/render.py
function around({ scene, loaded }) {
  const box = (x0, x1, y0, y1, z0, z1, col) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, z1 - z0, y1 - y0), new THREE.MeshStandardMaterial({ color: new THREE.Color(...col), roughness: .5 }));
    m.position.copy(B((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); m.castShadow = m.receiveShadow = true; scene.add(m);
  }, WALL = [.55, .5, .4], PAVE = [.35, .34, .31];
  if (loaded.has('south')) L.context_blocks[0].box[2] = -101;      // the yellow corner house starts there
  L.context_blocks.forEach(({ box: b, h, part }, i) => {      // stand-ins make way for the part that replaces them, as in tools/render.py
    if (i === 0 && loaded.has('buildings')) { box(-70, -46.8, b[2], -76.5, 0, h, WALL); box(-70, -46.8, -28, 90, 0, h, WALL); } else if (!loaded.has(part)) box(...b, 0, h, WALL);
  });
  box(-200, 200, -250, 250, -1, -.02, [.25, .24, .22]);
  if (!loaded.has('calcada')) { box(-22.4, 23.2, -74.8, 74, -.02, .12, PAVE); box(-46.8, -33.4, -100, 74, -.02, .12, PAVE); }
  if (loaded.has('east')) box(34.7, 48.4, -90, 88.7, -.02, .12, PAVE);
}
const { scene, sun, loaded, solid, groundAt, clear: offThings, contact, contactBox, shadeAt, baked, water, widest, renderMirror, flow, resize: resizeMirror } = await rossio({ renderer, camera, L, sky, names, around,
  fog: new THREE.FogExp2(new THREE.Color(.75, .95, 1.1), .0014) });   // about 3 % at the theatre
sky.material.uniforms.disc.value = 1;

// ---------- picture: scene (4x multisample) -> ambient occlusion -> blend over time -> glow, AgX, dither
const lut = new THREE.Data3DTexture(new Uint16Array(lutData), 48, 48, 48);
Object.assign(lut, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
const mips = { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter };
const rt = { scene: new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(1, 1, THREE.FloatType) }),
  ao: new THREE.WebGLRenderTarget(1, 1, { format: THREE.RedFormat, depthBuffer: false }), a: new THREE.WebGLRenderTarget(1, 1, mips), b: new THREE.WebGLRenderTarget(1, 1, mips) };
const dot1 = () => new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, depthBuffer: false }); let eyeNow = dot1(), eyeOld = dot1();
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), quadCam = new THREE.Camera(); quad.frustumCulled = false;
const pass = (fragmentShader, u) => new THREE.ShaderMaterial({ vertexShader: PASS_VS, fragmentShader, depthTest: false, depthWrite: false, uniforms: Object.fromEntries(Object.entries(u).map(([k, value]) => [k, { value }])) });
const px = new THREE.Vector2(), aoPass = pass(AO_FS, { depth: rt.scene.depthTexture, iproj: camera.projectionMatrixInverse, proj: camera.projectionMatrix, px, phase: 0, toWorld: camera.matrixWorld, contact, contactBox, baked }),
  taaPass = pass(TAA_FS, { cur: rt.scene.texture, ao: rt.ao.texture, depth: rt.scene.depthTexture, hist: null, toPrev: new THREE.Matrix4(), px, alpha: 1, same: false, moving: false }),
  eyePass = pass(EYE_FS, { pin: query.has('ev') ? +query.get('ev') : -99, img: null, before: null, scene: rt.scene.texture, depth: rt.scene.depthTexture, speed: 1, widest: 2.2, lod: 0, px, sunAt: new THREE.Vector3() }), finalPass = pass(FINAL_FS, { img: null, eye: null, lut, px, seed: 0, sunAt: new THREE.Vector3() });
const draw = (material, target) => { quad.material = material; renderer.setRenderTarget(target); renderer.render(quad, quadCam); };
const halton = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; };
let W = 0, H = 0, mm = 26, frame = 0, still = 0, history = false; const lastVP = new THREE.Matrix4(), VP = new THREE.Matrix4(), STILL_FRAMES = 150; let eyeTime = 0; const sunUv = new THREE.Vector3(), centre = new THREE.Vector3();

function resize() {
  const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return;
  const ratio = Math.max(1, Math.min(devicePixelRatio, Math.sqrt(4e6 / (w * h)))), nw = Math.round(w * ratio), nh = Math.round(h * ratio);   // at most about 4 megapixels
  if (nw === W && nh === H) return;
  W = nw; H = nh; renderer.setSize(W, H, false); px.set(1 / W, 1 / H); for (const t of Object.values(rt)) t.setSize(W, H); resizeMirror(W, H); history = false;
}
function renderFrame(force) {
  resize(); if (!W) return;
  camera.clearViewOffset(); camera.aspect = W / H; camera.fov = 2 * Math.atan(18 / mm / Math.max(1, camera.aspect)) * 180 / Math.PI;   // Blender lens: 36 mm across the longer side
  camera.updateProjectionMatrix(); camera.updateMatrixWorld(); VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
  const same = history && VP.equals(lastVP); still = same ? still + 1 : 0;
  if (still > STILL_FRAMES && !force && !water) return;                               // nothing changes any more: let the computer rest
  frame++; const j = frame % 32 + 1; renderer.info.reset(); renderMirror(VP);
  camera.setViewOffset(W, H, halton(j, 2) - .5, halton(j, 3) - .5, W, H);
  sun.shadow.radius = aoPass.uniforms.phase.value = frame % 64;              // the shadow shader reads radius as its noise phase
  renderer.setRenderTarget(rt.scene); renderer.render(scene, camera); draw(aoPass, rt.ao);
  const u = taaPass.uniforms; u.hist.value = rt.a.texture; u.same.value = same; u.moving.value = water; u.alpha.value = !history ? 1 : same ? 1 / (still + 8) : .12;
  u.toPrev.value.copy(VP).invert().premultiply(lastVP); draw(taaPass, rt.b); [rt.a, rt.b] = [rt.b, rt.a];
  sunUv.copy(camera.position).addScaledVector(toSun, 500).project(camera); const front = camera.getWorldDirection(centre).dot(toSun) > 0; for (const p of [eyePass, finalPass]) p.uniforms.sunAt.value.set(sunUv.x * .5 + .5, sunUv.y * .5 + .5, front ? 1 : 0);
  const e = eyePass.uniforms, now = performance.now(); e.img.value = rt.a.texture; e.before.value = eyeNow.texture; e.lod.value = Math.max(0, Math.log2(H / 8) - .5);
  e.speed.value = eyeTime ? 1 - Math.exp(-(now - eyeTime) / 1200) : 1; e.widest.value = widest(camera.position.x); eyeTime = now; draw(eyePass, eyeOld); [eyeNow, eyeOld] = [eyeOld, eyeNow]; finalPass.uniforms.eye.value = eyeNow.texture;
  finalPass.uniforms.img.value = rt.a.texture; finalPass.uniforms.seed.value = frame % 61; draw(finalPass, null);
  lastVP.copy(VP); history = true;
}

// ---------- walking, in layout coordinates
const C = L.corner, EYE = 1.62, me = { x: 0, y: 0, z: 0 }, keys = new Set(), speed = new THREE.Vector2(), look = new THREE.Euler(0, 0, 0, 'YXZ');
function place(x, y) {      // stay in the corner, off the facade and out of the basin
  [x, y] = offThings(x, y);
  me.x = Math.min(C.x[1], Math.max(L.west_facade.x + R, x)); me.y = Math.min(C.y[1], Math.max(C.y[0], y));
}
function setCamera(cam) {
  const c = typeof cam === 'string' ? L.cameras[cam] : cam; if (!c) throw new Error(`unknown camera ${cam}`);
  camera.position.copy(B(...c.pos)); camera.lookAt(B(...c.look)); look.setFromQuaternion(camera.quaternion); [me.x, me.y, me.z] = c.pos; if (c.mm) mm = c.mm; speed.set(0, 0); eyeTime = 0;
}
const KEY = { KeyW: 'f', ArrowUp: 'f', KeyS: 'b', ArrowDown: 'b', KeyA: 'l', ArrowLeft: 'l', KeyD: 'r', ArrowRight: 'r', ShiftLeft: 'run', ShiftRight: 'run' };
function walk(dt) {
  const f = keys.has('f') - keys.has('b'), s = keys.has('r') - keys.has('l'), v = f || s ? (keys.has('run') ? 4 : 1.5) / Math.hypot(f, s) : 0, sin = Math.sin(look.y), cos = Math.cos(look.y);
  speed.lerp(new THREE.Vector2((cos * s - sin * f) * v, (cos * f + sin * s) * v), 1 - Math.exp(-dt * 10));
  if (!v && speed.length() < .01) return void speed.set(0, 0);
  place(me.x + speed.x * dt, me.y + speed.y * dt); me.z += (groundAt(me.x, me.y) + EYE - me.z) * (1 - Math.exp(-dt * 12)); camera.position.copy(B(me.x, me.y, me.z));
}
addEventListener('keydown', e => { if (KEY[e.code] && !e.metaKey && !e.ctrlKey) { keys.add(KEY[e.code]); e.preventDefault(); } });
addEventListener('keyup', e => keys.delete(KEY[e.code])); addEventListener('blur', () => keys.clear());
canvas.addEventListener('click', () => canvas.requestPointerLock()?.catch?.(() => {}));   // the browser refuses for a second after Esc
document.addEventListener('mousemove', e => {
  if (document.pointerLockElement !== canvas && !(e.buttons & 1 && e.target === canvas)) return;   // dragging works where the mouse cannot be captured
  look.y -= e.movementX * .0018; look.x = Math.max(-1.5, Math.min(1.5, look.x - e.movementY * .0018)); camera.quaternion.setFromEuler(look);
});

// ---------- go
setCamera(query.get('cam') in L.cameras ? query.get('cam') : 'wide'); if (!query.has('cam')) mm = 26;
const times = [], statsBox = $('#stats'), showStats = query.has('stats'); let before = performance.now(); statsBox.hidden = !showStats;
const eyeStops = (k = 0) => { const b = new Uint16Array(4); renderer.readRenderTargetPixels(eyeNow, 0, 0, 1, 1, b); return THREE.DataUtils.fromHalfFloat(b[k]); };      // 0: stops of brightening, 2: how bright the sunlit surfaces in view are, 3: their share of the picture
const stats = () => ({ fps: times.length ? 1000 * times.length / times.reduce((a, b) => a + b, 0) : 0, triangles: renderer.info.render.triangles, calls: renderer.info.render.calls, textures: renderer.info.memory.textures, width: W, height: H, parts: [...loaded] });
renderFrame(true);
renderer.setAnimationLoop(now => {
  const dt = now - before; before = now; if (dt > 0) times.push(dt); if (times.length > 60) times.shift();
  const sec = Math.min(Math.max(dt, 0), 100) / 1000; flow(sec);
  walk(sec); renderFrame(showStats);
  if (showStats && frame % 20 === 0) { const s = stats(); statsBox.textContent = `${s.fps.toFixed(0)} fps  ${W}x${H}\n${(s.triangles / 1e6).toFixed(2)} M triangles\n${s.calls} draw calls`; }
});
// for tests: how long a frame really takes, not capped by the screen (waits for the GPU)
async function bench(n = 120) {
  const gl = renderer.getContext(), dot = new Uint8Array(4), keep = camera.position.clone(), t = performance.now();
  for (let i = 0; i < n; i++) { camera.position.x = keep.x + .05 * Math.sin(i / 3); renderFrame(true); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, dot); }
  camera.position.copy(keep); return { msPerFrame: (performance.now() - t) / n, ...stats() };
}
help.textContent = 'Click, or hold and drag, to look around · W A S D or arrows to walk · Shift to go faster · Esc to stop'; setTimeout(() => help.classList.add('off'), 7000);
window.rossio = { ready: true, setCamera, stats, bench, me, scene, renderer, camera, solid: () => solid.size, eyeStops, shadeAt,
  walk: (key, seconds) => { keys.add(key); return new Promise(r => setTimeout(() => { keys.delete(key); r({ ...me }); }, seconds * 1000)); } };
