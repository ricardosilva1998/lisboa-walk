// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Does the arch survive a rest() of its place while the walk's loader works on it? node parts/arch/race.check.mjs [near.js] [places.js]
import fs from 'node:fs'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const THREE = await import('three'), [near = 'parts/arch/near.js', placesFile = 'app/places.js'] = process.argv.slice(2);
globalThis.requestAnimationFrame = f => setTimeout(f, 1);
const tmp = path.resolve('parts/arch/cache/race_near.mjs'); fs.writeFileSync(tmp, fs.readFileSync(near, 'utf8').replace(/^import .*'\.\/far\.js';$/m, 'const addFigures = async () => {}, shaded = m => m, streetLight = () => {};')); const { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'); let model; GLTFLoader.prototype.loadAsync = async () => ({ scene: model }); const { Arch } = await import(pathToFileURL(tmp)); fs.unlinkSync(tmp);
const line = fs.readFileSync(placesFile, 'utf8').split('\n').find(l => l.startsWith('  const looks = p =>')); if (!line) throw new Error('rest and wake not found');
for (const when of ['before', 'during', 'after']) {
  const town = { scene: new THREE.Scene() }, p = { folder: 'comercio', mine: new Set(), lit: new Map() }, all = [p], { rest, wake } = new Function('all', 'town', line + '\nreturn { rest, wake };')(all, town);
  const scene = Object.assign(Object.create(town.scene), { add: (...o) => { for (const q of o) p.mine.add(q); town.scene.add(...o); return scene; } });      // as stage() there
  const mesh = new THREE.Mesh(), part = new THREE.Group(); part.add(mesh); let open; const gate = new Promise(f => { open = f; });
  const renderer = { warm: async root => { const was = []; root.traverse(o => { if (o.isMesh) was.push([o, o.visible]); }); for (const [o] of was) o.visible = false; await gate; for (const [o, v] of was) o.visible = v; } };      // what warm() in app/rossio.js does to the flags
  const a = new Arch(scene, { renderer }); a.light = new THREE.Group(); model = part; const job = a.load(); a.loading = job; await new Promise(f => setTimeout(f, 5));
  const turn = () => { rest(p); wake(p); }; if (when === 'before') { turn(); open(); a.near = await job; } if (when === 'during') { rest(p); open(); a.near = await job; wake(p); } if (when === 'after') { open(); a.near = await job; turn(); }
  a.update({ x: 26.4, z: 633.75 }); if (!(part.visible && mesh.visible && part.parent)) process.exitCode = 1; console.log(when.padEnd(7), 'arch seen near by:', part.visible && mesh.visible && !!part.parent, '| far arch:', a.light.visible, '| in the place:', p.mine.has(part), '| in the scene once:', town.scene.children.filter(o => o === part).length === 1);
}
