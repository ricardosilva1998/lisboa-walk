// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Still water of the small dock: the facades mirrored in it (photo p701). One picture all round, taken once from the middle of the dock; the look-up is corrected for the two house fronts, so windows stand where they belong.
import * as THREE from 'three';
const MIDDLE = new THREE.Vector3(-150, -8.72, 781), NORTH = 751.3, EAST = -118.1;      // page coordinates (x east, y up, z south): the fronts' planes
const CODE = /* glsl */`{
  vec3 v = normalize(vDock - cameraPosition); float d = distance(vDock, cameraPosition); vec2 p = vDock.xz;
  vec2 k = .022 * vec2(sin(p.x * 1.7 + p.y * .6 + dockTime * .9) + .6 * sin(p.x * 3.9 - p.y * 1.1 - dockTime * 1.3), sin(p.y * 2.1 - p.x * .5 + dockTime * .8) + .6 * sin(p.y * 4.7 + p.x * 1.3 + dockTime * 1.4)) / (1. + d * .02);
  vec3 n = normalize(vec3(k.x, 1., k.y)), r = reflect(v, n); r.y = max(r.y, .003);
  float t = min(r.z < -.001 ? (${NORTH.toFixed(1)} - vDock.z) / r.z : 1e5, r.x > .001 ? (${EAST.toFixed(1)} - vDock.x) / r.x : 1e5);
  vec3 to = t < 300. ? vDock + r * t - vec3(${MIDDLE.toArray().map(q => q.toFixed(2)).join(', ')}) : r;
  float f = .02 + .98 * pow(1. - clamp(dot(-v, n), 0., 1.), 5.);
  outgoingLight = mix(reflectedLight.directDiffuse + reflectedLight.indirectDiffuse, textureCube(dockAround, to).rgb, f * dockOn);
}`;
export function addDockWater(group, kit) {
  let mesh = null; group.traverse(o => { if (o.isMesh && /dockwater/.test(o.material.name)) mesh = o; }); if (!mesh) { console.error('Ribeira das Naus: no dock water in part.glb'); return null; }
  const around = new THREE.WebGLCubeRenderTarget(768, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), cam = new THREE.CubeCamera(.1, 900, around); cam.position.copy(MIDDLE);
  const own = mesh.material.clone(), old = mesh.material, u = { dockAround: { value: around.texture }, dockTime: { value: 0 }, dockOn: { value: 0 } }; own.defines = { ...old.defines, ...kit.defines };
  own.map = null; own.vertexColors = false; own.color.setRGB(.036, .071, .051);      // linear, as parts/river/water.js near a quay (clear water with 60 % silt); mirror law and ripples follow it too
  own.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vDock;').replace('#include <project_vertex>', '#include <project_vertex>\nvDock = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vDock; uniform samplerCube dockAround; uniform float dockTime, dockOn;').replace('#include <opaque_fragment>', CODE + '\n#include <opaque_fragment>'); }; own.customProgramCacheKey = () => 'ribeira dock water'; mesh.material = own;
  let wait = 20;      // frames: pictures and shadows of the fronts must have arrived
  function take() {
    let top = mesh; while (top.parent) top = top.parent; const { renderer } = kit, dome = top.children.find(o => o.material?.uniforms?.clouds), was = dome?.visible, due = renderer.shadowMap.needsUpdate, clear = renderer.autoClear, tone = renderer.toneMapping;
    try { mesh.visible = false; if (dome) dome.visible = true; renderer.shadowMap.needsUpdate = false; renderer.autoClear = true; renderer.toneMapping = THREE.NoToneMapping; cam.updateMatrixWorld(); cam.update(renderer, top); u.dockOn.value = 1; }
    finally { mesh.visible = true; if (dome) dome.visible = was; renderer.shadowMap.needsUpdate = due; renderer.autoClear = clear; renderer.toneMapping = tone; }
  }
  return { update(eye, dt) { u.dockTime.value += dt || 0; if (wait > 0 && Math.hypot(eye.x - MIDDLE.x, eye.z - MIDDLE.z) < 200 && !--wait) take(); }, dispose() { mesh.material = old; own.dispose(); around.dispose(); } };
}
