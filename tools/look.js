// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Gives a test page the walk's own colours: call walkLook(renderer) once, after scene.environment is made and disc.value = 1. ?gain= sets the gain in stops, not ?ev=, which old scripts send for three.js's own curve (.35 on sunny ground, up to 1.1 looking into shade).
import * as THREE from 'three';
export async function walkLook(renderer) {
  const table = await (await fetch('/parts/sky/agx.bin')).arrayBuffer(), lut = new THREE.Data3DTexture(new Uint16Array(table), 48, 48, 48);
  Object.assign(lut, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, needsUpdate: true });
  const size = renderer.getDrawingBufferSize(new THREE.Vector2()), linear = new THREE.WebGLRenderTarget(size.x, size.y, { type: THREE.HalfFloatType, samples: 4 });
  const last = new THREE.Scene(), flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), ev = +(new URLSearchParams(location.search).get('gain') ?? .35), render = renderer.render.bind(renderer);
  last.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { img: { value: linear.texture }, lut: { value: lut }, ev: { value: ev } }, vertexShader: 'varying vec2 u; void main() { u = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'precision highp sampler3D; uniform sampler2D img; uniform sampler3D lut; uniform float ev; varying vec2 u; void main() { vec3 c = texture(img, u).rgb * exp2(ev); gl_FragColor = vec4(texture(lut, (log2(max(c, 2.5e-4)) + 12.) / 18. * (47. / 48.) + .5 / 48.).rgb, 1.); }' })));
  renderer.render = (scene, camera) => {
    if (renderer.getRenderTarget()) return render(scene, camera); // reflections and the like stay as they are
    renderer.getDrawingBufferSize(size); linear.setSize(size.x, size.y);
    renderer.setRenderTarget(linear); render(scene, camera); renderer.setRenderTarget(null);
    const auto = renderer.shadowMap.autoUpdate; renderer.shadowMap.autoUpdate = false; render(last, flat); renderer.shadowMap.autoUpdate = auto;
  };
}
