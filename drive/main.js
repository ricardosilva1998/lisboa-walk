// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Test page: the simple city's own page (far/main.js: light, river, sky, walking) with the Mégane in it.
//   ?place=sodre starts at another place of far/ · ?at=x,y,heading in degrees puts the car there · ?view=seat · ?walk starts beside the car
//   ?model=/path/of/another.glb · ?cars=x,y,heading;… parked cars to bump into
import '/far/main.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { addDriving } from './join.js';
import { obstacles } from '/app/places.js';

const walk = window.far,
  query = new URLSearchParams(location.search),
  START = { rossio: [105.8, -230, -91.5], sodre: [-560, -655, 170], avenida: [-300, 735, 110], alfama: [655, -375, 60], bridge: [-3700, -560, 180] },
  spot = query.get('at')?.split(',').map(Number) ?? START[query.get('place')] ?? START.rossio,
  start = [spot[0], spot[1], (spot[2] * Math.PI) / 180],
  parked = (query.get('cars') ?? '')
    .split(';')
    .filter(Boolean)
    .map((c) => c.split(',').map(Number))
    .map(([x, y, h]) => ({ x, y, h: (h * Math.PI) / 180, l: 2.1, w: 0.9, m: 1200, vx: 0, vy: 0, vh: 0, z0: -99, z1: 99 }));
const side = query.has('walk') ? 2.5 : 0; // on foot: beside the driver's door
walk.go({ pos: [start[0] - side * Math.sin(start[2]), start[1] + side * Math.cos(start[2])], look: [start[0] + 20 * Math.cos(start[2]), start[1] + 20 * Math.sin(start[2])] });
// round Praça do Comércio the simple houses make room for parts/comercio/far.js, a picture without walls: its walls and posts come from the same team's file
const { walls, posts } = await (await fetch('/parts/comercio/walk.json')).json(),
  solid = obstacles(walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })));
const drive = await addDriving(walk, { at: start, also: { solid }, cars: parked, model: query.get('model') ?? undefined, onEnter: () => (document.querySelector('#help').hidden = true) });
if (parked.length) {
  const one = (await new GLTFLoader().loadAsync('/parts/vehicles/out/hatch.glb')).scene;
  one.children.filter((o) => !/_1$/.test(o.name)).forEach((o) => o.removeFromParent());
  for (const o of parked) walk.scene.add((o.mesh = one.clone(true)));
}
let first = !query.has('walk');
const help = document.querySelector('#help');
(function tick() {
  requestAnimationFrame(tick);
  if (first) first = !drive.enter();
  document.querySelector('#street').style.visibility = drive.inside ? 'hidden' : '';
  if (/^Walking/.test(help.textContent)) help.textContent = 'W A S D walk · drag to look round · Shift faster'; // the simple city's own hint also names its builders' keys
  for (const o of parked) {
    const g = drive.city.ground(o.x, o.y);
    if (g) ((o.z0 = g.z), (o.z1 = g.z + 1.4), o.mesh.position.set(o.x, g.z, -o.y), o.mesh.rotation.set(0, o.h + Math.PI / 2, 0));
  }
})();
if (query.has('view')) drive.view = query.get('view');
window.drive = Object.assign(drive, { parked, far: walk.far, ready: true });
