// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Puts the square into the simple city, only for looking and testing; no page needs this file.
import * as THREE from 'three';
import { VIEWS } from './views.js';
const query = new URLSearchParams(location.search),
  place = await (await fetch('./place.json')).json(),
  real = window.fetch;
window.fetch = async (url, o) => {
  // the simple city leaves out what stands inside our outline, as it will once the list has it
  const r = await real(url, o);
  if (!String(url).endsWith('hide.json')) return r;
  const list = await r.json();
  list.areas.push({ name: place.name, outline: place.outline });
  return new Response(JSON.stringify(list));
};
history.replaceState(null, '', '?hide&' + query);
const water = query.has('river') && (await import('/parts/river/water.js'));
if (water) water.wetBand(-10);
await import('/far/main.js');
const { far, scene, camera } = window.far,
  { addComercio } = await import('./near.js'),
  { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'),
  loader = new GLTFLoader();
// a small stand-in for the kit of the shared walk
const kit = {
  load: async (f) => (await loader.loadAsync('/parts/' + f)).scene,
  ground: (x, y, top) => far.under(x, y, top),
  floor(group, names) {
    const cells = new Map(),
      S = 4,
      v = [0, 1, 2].map(() => new THREE.Vector3());
    group.updateMatrixWorld(true);
    group.traverse((o) => {
      if (!o.isMesh || !names.test(o.material.name)) return;
      const { index, attributes } = o.geometry;
      for (let i = 0; i < index.count; i += 3) {
        const t = v.map((q, k) => (q.fromBufferAttribute(attributes.position, index.getX(i + k)).applyMatrix4(o.matrixWorld), [q.x, -q.z, q.y]));
        if (Math.abs((t[1][0] - t[0][0]) * (t[2][1] - t[0][1]) - (t[2][0] - t[0][0]) * (t[1][1] - t[0][1])) < 1e-7) continue;
        const lo = [0, 1].map((k) => Math.floor(Math.min(...t.map((q) => q[k])) / S)),
          hi = [0, 1].map((k) => Math.floor(Math.max(...t.map((q) => q[k])) / S));
        for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) (cells.get(a + ',' + b) ?? cells.set(a + ',' + b, []).get(a + ',' + b)).push(t);
      }
    });
    return (x, y, top = Infinity) => {
      let best = null;
      for (const [a, b, c] of cells.get(Math.floor(x / S) + ',' + Math.floor(y / S)) ?? []) {
        const d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]),
          s = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d,
          t = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d,
          z = a[2] + s * (b[2] - a[2]) + t * (c[2] - a[2]);
        if (s > -1e-6 && t > -1e-6 && s + t < 1 + 1e-6 && z <= top && !(best?.z > z)) best = { z };
      }
      return best;
    };
  },
};
const square = (window.square = await addComercio(scene, kit));
if (query.has('near')) await square.full();
(function each() {
  if (square.update(camera.position)) window.far.renderer.shadowMap.needsUpdate = true;
  requestAnimationFrame(each);
})();
if (water) {
  const was = scene.children.find((o) => o.geometry?.type === 'CircleGeometry' && o.material.isShaderMaterial),
    sky = scene.children.find((o) => o.material?.uniforms?.clouds);
  water.addRiver(scene, { level: -10, toSun: sky.material.uniforms.toSun.value, sky, cull: far.cull });
  scene.remove(was);
}
window.test = {
  // the walk's own light and colours (tools/look.js), for judging tones: --pre "test.walk()"
  async walk() {
    const { renderer, scene } = window.far,
      sky = scene.children.find((o) => o.material?.uniforms?.clouds),
      only = new THREE.Scene(),
      { disc } = sky.material.uniforms;
    disc.value = 0;
    only.add(sky);
    scene.environment = new THREE.PMREMGenerator(renderer).fromScene(only, 0, 0.1, 10).texture;
    scene.add(sky);
    disc.value = 1;
    for (const o of scene.children) {
      if (o.isHemisphereLight) o.intensity = 0;
      if (o.isDirectionalLight && o.intensity) (o.color.setRGB(1, 0.96, 0.9), (o.intensity = 4.2));
    }
    await (await import('/tools/look.js')).walkLook(renderer);
  },
  VIEWS,
  view(name) {
    const [pos, look, fov] = VIEWS[name];
    window.far.camera.fov = fov;
    window.far.camera.updateProjectionMatrix();
    window.far.go({ pos, look });
  },
};
