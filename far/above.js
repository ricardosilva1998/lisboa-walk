// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The light versions of landmarks and finished places, seen from above and from away: one list for the page of the simple city and for the walk.
//   const above = addAbove(scene, far, { changed: () => ... });      far: what openFar gave. changed: something new stands there, draw the shadows again
//   above.follow(camera.position);                                   once a frame; returns how many are on their way
// Each comes by itself, the nearest first, four at a time: the city stands without any of them. Once one is there, far.stand takes the plain houses, ground and trees under it away.
// A new one: 1. parts/<name>/far.js with a function that adds one group named '<name> far' and returns it (the detailed place hides that group while it stands), or only parts/<name>/above.glb
// in our metres; 2. a line here; 3. what makes room for it in data/hide.json, "stands", mostly { "place": "<name>" } for the outline of its place.json; then python3 far/stands.py.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

// file, function, where it stands, from how far away it is fetched; seen: left out from further away than that
const LIST = [
  ['/parts/bridge/far.js', 'addFarBridge', [0, 0], Infinity],
  ['/parts/castle/far.js', 'addFarCastle', [0, 0], Infinity],
  ['/parts/panteao/far.js', 'addFarPanteao', [1240, -272], Infinity],
  ['/parts/alvalade/far.js', 'addFarAlvalade', [-134, 5581], 3000],
  ['/parts/luz/far.js', 'addFarLuz', [-2401, 5326], 3000],
  ['/parts/parque/far.js', 'addFarParque', [-626, 1883], 3000],
  ['/parts/sao_vicente/far.js', 'addFarSaoVicente', [1000, -223], 3000],
  ['/parts/cristo_rei/far.js', 'addFarCristoRei', [0, 0], Infinity],
  ['/parts/king_jose/far.js', 'addFarKing', [24, -741], 3000, 1600],
  ['/parts/arch/far.js', 'addFarArch', [34, -620], 3000],
  ['/parts/comercio/far.js', 'addFarComercio', [31, -735], 3000],
  ['/parts/lift/far.js', 'addFarLift', [-62, -177], 3000],
  ['/parts/carmo/far.js', 'addFarCarmo', [-130, -150], 3000],
  ['/parts/docas/far.js', 'addFarDocas', [-3633, -493], 2500],
  ['/parts/cordoaria/far.js', 'addFarCordoaria', [-4760, -330], 2500],
  ['/parts/maat/far.js', 'addFarMaat', [-5170, -425], 3000],
  ['/parts/jeronimos/far.js', 'addFarJeronimos', [-6100, 110], 3000],
  ['/parts/padrao/far.js', 'addFarPadrao', [-6172, -340], 3000],
  ['/parts/torre_belem/far.js', 'addFarTorreBelem', [-7088, -281], 3000],
];

async function model(scene, file, name) {
  // a plain above.glb: matt, because from above the low sky would wash out roofs and paving
  const { scene: root } = await new GLTFLoader().loadAsync(file);
  root.name = `${name} far`;
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = o.receiveShadow = true;
    o.material.roughness = 1;
    if (o.material.map) o.material.map.anisotropy = 8;
  });
  scene.add(root);
  return root;
}

export function addAbove(scene, far, { changed = () => {} } = {}) {
  const todo = LIST.map((q) => ({ file: q[0], add: q[1], x: q[2][0], y: q[2][1], within: q[3], seen: q[4], name: q[0].split('/')[2], wait: 0, tries: 0 })),
    small = []; // [group, middle, metres]
  let coming = 0;
  async function fetchOne(q) {
    coming++;
    try {
      const m = await (q.add ? import(q.file).then((f) => f[q.add](scene)) : model(scene, q.file, q.name));
      far.stand(q.name, m);
      if (q.name === 'padrao') {
        // the stairs of the tunnel come with the CCB: until then a plate closes the hole in the square
        const plate = new THREE.Mesh(new THREE.PlaneGeometry(8.6, 4.6).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: 0xb9b2a2 }));
        plate.position.set(-6150.4, -6.52, 227);
        scene.add(plate);
      }
      if (q.seen) small.push([m, new THREE.Box3().setFromObject(m).getCenter(new THREE.Vector3()), q.seen]);
      changed();
    } catch (e) {
      console.warn(q.file, e);
      if (++q.tries < 5) todo.push(Object.assign(q, { wait: performance.now() + 1000 * 2 ** q.tries })); // asked for again
    } finally {
      coming--;
    }
  }
  function follow(eye) {
    const d = (q) => Math.hypot(eye.x - q.x, eye.y, -eye.z - q.y),
      now = performance.now(),
      next = todo.filter((q) => q.wait < now && d(q) < q.within).sort((a, b) => d(a) - d(b));
    for (const q of next.slice(0, Math.max(0, 4 - coming))) {
      todo.splice(todo.indexOf(q), 1);
      fetchOne(q);
    }
    for (const [m, at, seen] of small) m.visible = eye.distanceTo(at) < seen;
    return coming + Math.max(0, next.length - 4);
  }
  return { follow };
}
