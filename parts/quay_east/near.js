// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The quay edge of the river front as a place of the shared walk (form: parts/sky/NOTES.md, "How a new place plugs in"). Only a light version: no full(), so it never takes one of the two places for the real thing.
// Same builder and same rules as parts/quay/, one stretch further east.
import { lay } from '../ground/lay.js';
import { fit } from '../quay/edge.js';

export async function addQuayEast(scene, kit) {
  const json = (f) => fetch(f).then((r) => r.json()); // names in full: pack.py and the release look for them here
  const [dock, walk, spots, { outline }] = await Promise.all([kit.load('quay_east/dock.glb'), json('/parts/quay_east/data/walk.json'), json('/parts/quay_east/data/posts.json'), json('/parts/quay_east/place.json')]);
  dock.traverse((o) => { if (o.isMesh) { o.castShadow = !/floor|bed/.test(o.name); o.receiveShadow = true; } });
  const walls = walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts = spots.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }));
  lay(dock, { outline, walls, posts, use: 1.2, only: /^quay_floor/ });
  scene.add(dock);
  const { ground, update } = fit(dock, kit, outline, [688.73, -895.57], [1695.78, -348.53]); // the land side
  return {
    ground, update,
    walls, // along the water: nobody falls in
    posts, // lamps, loungers, bollards, the two lights
    dispose() { kit.drop(dock); },
  };
}
