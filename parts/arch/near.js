// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Arco da Rua Augusta for people who stand near it. Farther than `far` metres only far.glb is drawn, nearer part.glb, loaded a little before.
//   import { Arch } from '/parts/arch/near.js';  const arch = await new Arch(scene, { renderer, camera }).start();  ... each frame: arch.update(camera.position)
// In the street page also pass { ground: 0, volume: shared } with `shared` from /city/look.js. The yellow bays from 16.5 m on belong to parts/comercio.
// Our metres: x east, y north, z up are x, -z, y here. ground: height of the passage floor.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { addFarArch, addFigures, shaded, streetLight } from './far.js';
export class Arch {
  constructor(scene, { base = '/parts/arch/', ground = -6.35, far = 90, volume, renderer, camera } = {}) { Object.assign(this, { scene, base, ground, far, volume, renderer, camera, near: null }); }
  async start() {
    const street = globalThis.city?.scene;      // the walk's street page: its houses throw light on our north side, and it has a light arch of its own at the same place
    if (street && this.volume === undefined) this.volume = (await import('/city/look.js')).shared;
    this.light = await addFarArch(this.scene, { url: this.base + 'far.glb', ground: this.ground, volume: this.volume });
    if (street && street !== this.scene) this.instead(street);
    return this;
  }
  // The street's own arch is not drawn while ours stands (two in one place flicker), but still throws its shade there. Asked again in every picture: whoever takes ours out of the scene brings it back.
  // Ours counts from the first picture that really shows it: a place that opens holds its things back unseen until their shaders are ready, and for 1.5 s no arch stood there (24 December)
  instead(street) {
    const other = street.getObjectByName('arch far'), ours = this.light; let drawn = false;
    ours.traverse((o) => { if (o.isMesh) o.onBeforeRender = (r, s, camera) => { if (camera.layers.mask & 1) drawn = true; }; });      // the loader's test drawings look at another layer
    other?.traverse((o) => { if (o.isMesh) for (const k of ['colorWrite', 'depthWrite']) Object.defineProperty(o.material, k, { configurable: true, get: () => !(drawn &&= !!ours.parent), set() {} }); });
  }
  fetch() {
    return (this.loading ??= (async () => {
      const job = (this.job = {}), n = await this.load().catch((e) => { this.loading = null; throw e; });
      if (this.job === job) this.near = n; else this.free(n);      // sent away while it was loading
    })());
  }
  free(n) { n?.removeFromParent(); n?.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); for (const v of Object.values(o.material)) if (v?.isTexture) v.dispose(); o.material.dispose(); } }); }
  forget() { this.free(this.near); this.near = this.loading = this.job = null; this.shown = false; if (this.light) this.light.visible = true; }      // gives the detailed version back
  dispose() { this.forget(); this.light?.removeFromParent(); }
  async load() {
    const load = (f) => new GLTFLoader().loadAsync(f.replace('arch/', this.base)), part = (await load('arch/part.glb')).scene;      // publish/build.py finds a place's model by this very form
    const { defines } = this.scene.userData;
    part.position.y = this.ground;
    part.traverse((o) => {
      if (!o.isMesh) return;
      streetLight(shaded(o.material, defines), this.volume, false, this.ground);
      for (const k of ['map', 'normalMap', 'roughnessMap']) if (o.material[k]) o.material[k].anisotropy = 8;      // walls seen along their length were blurred
      o.castShadow = o.receiveShadow = true;
    });
    await Promise.all(['/parts/arch_men/men.glb', '/parts/arch/figs.glb'].map((f) => addFigures(part, f, this.volume, this.ground, defines)));
    part.visible = false;
    THREE.Object3D.prototype.add.call(this.scene, part);      // in the picture, but not yet noted by the place: the walk's loader switches the pieces off for seconds, and a place that goes to rest just then would keep them off for good (rest() in app/places.js)
    try { if (this.renderer) await this.warm(part); } catch (e) { this.free(part); throw e; }
    this.scene.add(part);
    return part;
  }
  // pictures and shaders go to the graphics card before the first look: without it the first frame stood for 1.3 s
  async warm(part) {
    const r = this.renderer, seen = new Set(), meshes = [];
    if (r.warm) { part.visible = true; try { await r.warm(part); } finally { part.visible = false; } return; }      // the walk has a loader for this: big pictures in strips, shaders waited for
    part.traverse((o) => { if (o.isMesh) meshes.push(o); });
    for (const o of meshes) for (const k of ['map', 'normalMap', 'roughnessMap']) { const t = o.material[k]; if (t && !seen.has(t)) { seen.add(t); r.initTexture(t); await new Promise(requestAnimationFrame); } }
    const as = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }), was = r.getRenderTarget();      // the page draws into such a picture, and the shaders differ by it
    part.visible = true; r.setRenderTarget(as); const done = r.compileAsync(part, this.camera ?? new THREE.PerspectiveCamera(), this.scene); r.setRenderTarget(was); part.visible = false;
    await done; as.dispose();
  }
  update(p) {
    const d = Math.hypot(p.x - 26.4, p.z - 633.75), close = d < this.far * (this.shown ? 1.1 : 1);      // a little later back than there, or it flickers at the line
    if (d < this.far * 1.4 && !this.loading) this.fetch().catch((e) => console.error('arch', e));
    this.shown = close && !!this.near;
    if (this.near) this.near.visible = this.shown;
    if (this.light) this.light.visible = !this.shown;
  }
}

// As a place of the shared scene (place.json, parts/sky/NOTES.md), for as long as Praça do Comércio is not there: that place brings this same arch itself, so app/places.json names one of the two, never both.
// shortcut: no walls or floor of its own, the street page holds the piers; give walls here if a visitor gets through one
export async function addArch(scene, kit) {
  const a = await new Arch(scene, { renderer: kit.renderer }).start();
  return {
    ground: () => null,
    full: () => a.fetch(),
    light: () => a.forget(),
    update(eye) { const was = a.shown; a.update(eye); return was !== a.shown; },
    dispose: () => a.dispose(),
  };
}
