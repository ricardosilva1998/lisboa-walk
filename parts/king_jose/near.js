// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The King José monument for people who stand near it. Loads by distance: figures.glb (king, groups, carving) and part.glb (stone, fence); farther than `far` metres only far.bin is drawn.
//   import { KingJose } from '/parts/king_jose/near.js';  const king = await new KingJose(scene).start();  ... each frame: king.update(camera.position)
// look(material): called once for every material, for the light of the place. Our metres: x east, y north, z up are x, -z, y here.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { addFarKing } from './far.js';
export class KingJose {
  constructor(scene, { base = '/parts/king_jose/', far = 60, look = () => {} } = {}) { Object.assign(this, { scene, base, far, look, near: null }); }
  async start() { this.light = this.scene.getObjectByName('king_jose far') ?? (await addFarKing(this.scene, { url: this.base + 'far.bin' })); return this; }
  async load() {
    const files = await Promise.all(['part.glb', 'figures.glb'].map((name) => new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(this.base + name)));
    const all = new THREE.Group(), same = new Map();
    for (const { scene } of files) {
      scene.updateMatrixWorld(true);
      scene.traverse((o) => { if (o.isMesh) same.set(o.geometry, [...(same.get(o.geometry) ?? []), o]); });
    }
    for (const [geometry, list] of same) {      // the sixteen pillars and all bars of the fence are one draw call each
      const { material, matrixWorld, name } = list[0], mesh = list.length > 1 ? new THREE.InstancedMesh(geometry, material, list.length) : new THREE.Mesh(geometry, material);
      if (list.length > 1) list.forEach((o, i) => mesh.setMatrixAt(i, o.matrixWorld)); else mesh.applyMatrix4(matrixWorld);
      mesh.name = name; mesh.castShadow = mesh.receiveShadow = true;
      all.add(mesh);
    }
    for (const m of new Set(all.children.map((o) => o.material))) this.look(m);
    all.name = 'king_jose near'; all.visible = false;
    this.scene.add(all);
    return all;
  }
  update(p) {
    const d = Math.hypot(p.x - 23.87, p.z - 740.78);
    if (d < this.far * 1.5 && !this.loading) this.loading = this.load().then((n) => { this.near = n; }, (e) => { this.loading = null; console.error('king_jose', e); });
    this.shown = d < this.far * (this.shown ? 1.1 : 1) && !!this.near;      // a little later back than there, or it flickers at the line
    if (this.near) this.near.visible = this.shown;
    // the map page (far/main.js) draws a far king of its own and sets its `visible` every frame, so the material is switched, on every one there is
    for (const o of this.scene.children) if (o.name === 'king_jose far') o.material.visible = !this.shown;
  }
}
