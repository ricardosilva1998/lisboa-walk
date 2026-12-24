// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Puts the drivable Mégane into a walk through Lisbon. One call, nothing else to do each picture:
//   const drive = await addDriving(window.far, { at: [x, y, heading] });
// walk: { scene, camera, renderer, far, go(place), at() → [x, y], toggle(), keys, feet, wanted, flying }, as window.far of far/main.js offers it
// options: at: where the car stands (metres, radians) · ground, solid, sight, inSun: another world than the simple city (see city.js) · cars: other cars to bump into ·
//          also: { ground, solid } of detailed parts on top of the simple city (see streets() in city.js) · draw(camera): paints the whole city for a mirror, when it is more than one scene · model: address of the glb · onEnter, onLeave
//          traffic(x, y, r): the walls round trams and buses, for which the car brakes by itself
// Left on foot and 150 m away, the car goes back to `at`: it would hold up a tram line for good, and nobody would find it again.
// "E Drive" shows beside the car; getting out puts the visitor next to the driver's door.
import * as THREE from 'three';
import { addDrive } from './drive.js';
import { streets } from './city.js';

export async function addDriving(walk, { at, cars = [], also, onEnter, onLeave, ...own }) {
  const { scene, camera, renderer, far, go } = { ...walk, ...own },
    [layout, augusta] = await Promise.all(['/layout.json', '/city/data/rua-augusta.json'].map((u) => fetch(u).then((r) => r.json()))),
    to = layout.sun.to_sun_xyz,
    n = Math.hypot(...to),
    shut = noCars(augusta),
    city = { ...streets(far, [...shut.posts, ...cars], also), ...own };
  scene.add(shut.mesh);
  const drive = await addDrive({
    model: own.model,
    scene,
    camera,
    renderer,
    toSun: to.map((v) => v / n),
    ground: city.ground,
    solid: city.solid,
    traffic: own.traffic,
    sight: city.sight,
    inSun: city.inSun,
    shut: city.shut,
    river: far.index.river,
    cull: far.cull,
    draw: own.draw,
    nameAt: (x, y, z) => ((g) => g && !/tram/.test(g.kind) && g.name.replace(/^Ciclovia d[aeo]s? /, ''))(far.under(x, y, z)), // a tram line carries one name along its whole length
    walker: {
      at: () => (walk.flying || walk.wanted ? null : [...walk.at(), walk.feet]),
      stand(x, y, z, h) {
        // go() alone lands on the lowest surface, under a bridge: so arrive in the air at eye height and step down
        go({ pos: [x, y, z + 1.65], look: [x + 20 * Math.cos(h), y + 20 * Math.sin(h), z + 1.65] });
        walk.toggle();
      },
    },
    onEnter() {
      walk.keys.clear(); // a key held while getting in must not walk on afterwards
      onEnter?.();
    },
    onLeave,
    press: walk.enter?.press,
    hinted: () => !!walk.hint, // menu/controls.js draws every hint of the walk
  });
  let placed = false,
    frames = 0;
  const gone = ([x, y]) => Math.hypot(camera.position.x - x, camera.position.z + y) > 150; // the camera, not the feet: on a tram only that moves
  const step = () => {
    if (!placed && !walk.wanted && !walk.stats?.().missing) placed = drive.place(...at); // all tiles round it, or a bridge that comes later is above the car
    if (frames++ % 20 === 0) {
      shut.settle(city.ground, camera.position.x, -camera.position.z);
      const { p } = drive.car;
      if (placed && !drive.inside && Math.hypot(p[0] - at[0], p[1] - at[1]) > 3 && gone(p) && gone(at) && city.ground(at[0], at[1])) drive.place(...at);
    }
    drive.each(document.timeline.currentTime);
    return drive.inside; // then walking and the page's own lens rest
  };
  // the shared walk has one key E for car, trams and boats (app/enter.js). out() comes from app/car.js once the car is on the graphics card: before that nobody gets in
  if (walk.enter) walk.enter.add({ offer: (...at) => (drive.out ? drive.offer(...at) : null), step, mode: 'car', line: () => (walk.hint ? drive.line : null), leave: drive.ask, out: () => drive.out(), get inside() { return drive.inside; } });
  else if (walk.beforeDraw) walk.beforeDraw(step);
  else {
    // far/main.js has no such call, but it does this at the start of every picture
    const update = THREE.PerspectiveCamera.prototype.updateProjectionMatrix;
    camera.updateProjectionMatrix = function () {
      step();
      update.call(this);
    };
  }
  return Object.assign(drive, { city });
}

// Streets for people only: posts where other streets cross Rua Augusta and at its two ends. The middle of Rossio is open: a car bumps up its kerb, as a real one would.
// assumed: number and form of the posts; docs/later.md only says that there are some
function noCars({ axis: [[x0, y0], [x1, y1]], houses }) {
  const posts = [],
    mid = (y) => x0 + ((x1 - x0) * (y - y0)) / (y1 - y0),
    edge = houses.filter((h) => h.side === 'W').sort((a, b) => b.y[0] - a.y[0]),
    rows = [y0 - 1.5, Math.min(...houses.flatMap((h) => h.y)) + 1.5];
  for (let i = 1; i < edge.length; i++) if (edge[i - 1].y[1] - edge[i].y[0] > 5) rows.push(edge[i - 1].y[1] + 0.8, edge[i].y[0] - 0.8);
  for (const y of rows) for (let d = -6; d <= 6; d += 1.5) posts.push({ x: mid(y) + d, y, r: 0.07, z0: NaN, z1: NaN });
  const mesh = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.055, 0.07, 0.95, 10).translate(0, 0.475, 0), new THREE.MeshStandardMaterial({ color: 0x23282a, roughness: 0.5, metalness: 0.4 }), posts.length),
    M = new THREE.Matrix4();
  mesh.frustumCulled = false;
  posts.forEach((p, i) => mesh.setMatrixAt(i, M.makeScale(0, 0, 0)));
  function settle(ground, x, y) {
    // on the ground as soon as it is there
    posts.forEach((p, i) => {
      if (p.z0 === p.z0 || Math.hypot(p.x - x, p.y - y) > 200) return;
      const g = ground(p.x, p.y);
      if (!g) return;
      ((p.z0 = g.z), (p.z1 = g.z + 0.95));
      mesh.setMatrixAt(i, M.makeTranslation(p.x, g.z, -p.y));
      mesh.instanceMatrix.needsUpdate = true;
    });
  }
  return { posts, mesh, settle };
}
