// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Ponte 25 de Abril from close by, as a place of the shared walk (form: parts/sky/NOTES.md, "How a new place plugs in").
// It has no ground of its own: the outline in place.json is only the line of its axis, there and back, so nothing of the simple city is hidden.
import * as THREE from 'three';

export async function addBridge(scene, kit) {
  const far = scene.getObjectByName('bridge far'); // app/around.js puts it up
  if (!far) throw new Error('bridge: the far version is not there yet'); // the page tries again
  const answer = await fetch('/parts/bridge/walk.json'); // feet.py
  if (!answer.ok) throw new Error(`bridge/walk.json ${answer.status}`);
  const { walls } = await answer.json(), near = new THREE.Group();
  let root = null, wanted = 0, shown = far.visible;
  near.name = 'bridge near';
  near.visible = false;
  near.position.copy(far.position);
  near.quaternion.copy(far.quaternion);
  scene.add(near);
  // never both at once and never neither, also when the page itself lets the near one rest and wakes it again
  Object.defineProperty(far, 'visible', { configurable: true, enumerable: true, get: () => shown && !(root && near.visible), set: (v) => void (shown = v) });
  function light() {
    wanted++;
    near.visible = false;
    if (root) kit.drop(root);
    root = null;
  }
  return {
    ground: () => null,
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: [],
    async full() {
      const mine = ++wanted, part = await kit.load('bridge/part.glb', { join: true });
      if (mine !== wanted) return kit.drop(part); // walked away while it was loading
      part.traverse((o) => { if (o.isMesh && /^bridge_v?road$/.test(o.material.name)) o.receiveShadow = false; }); // 25 cm thick: it would lie in its own shade
      near.add((root = part));
      near.visible = true;
    },
    light,
    dispose() {
      light();
      near.removeFromParent();
      Object.defineProperty(far, 'visible', { configurable: true, enumerable: true, writable: true, value: shown });
    },
  };
}
