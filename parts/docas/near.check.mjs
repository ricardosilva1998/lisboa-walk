// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/docas/near.check.mjs      our near.js with its real files in Node (no browser, no queue): the shared boats (parts/boats) take the place of the old ones near by and give it back, no invisible wall at an empty berth, nothing left after dispose. Stand-ins for the browser: parts/chiado/near.check.mjs
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
const here = new URL('./', import.meta.url); let s = readFileSync(new URL('../chiado/near.check.mjs', here), 'utf8'); s = s.slice(0, s.indexOf('for (const w of place.walls)'));
s = s.replaceAll('import.meta.url', JSON.stringify(new URL('near.check.mjs', here).href)).replace("import('./near.js')", `import(${JSON.stringify(new URL('near.js', here).href)})`).replaceAll('addChiado', 'addDocas').replace('kit = { defines: {},', 'kit = { defines: {}, far: { material: new THREE.MeshStandardMaterial() },');
s += `
const { choose } = await import(${JSON.stringify(new URL('../boats/addBoats.js', here).href)}), berths = JSON.parse(readFileSync(new URL('./berths.json', ${JSON.stringify(here.href)}))), all = JSON.parse(readFileSync(new URL('./walk.json', ${JSON.stringify(here.href)}))).walls.length;
const old = () => scene.getObjectByName('docas far').children.filter(o => o.isInstancedMesh && o.name !== 'cruiser' && o.visible).length, seen = () => { let t = 0, c = 0, b = 0; scene.traverseVisible(o => { if (!o.isMesh || !o.count && o.isInstancedMesh) return; const n = (o.geometry.index ?? o.geometry.attributes.position).count / 3 * (o.isInstancedMesh ? o.count : 1); t += n; c++; if (/^boats/.test(o.name)) b += n; }); return Math.round(t) + ' triangles (shared boats ' + Math.round(b) + '), ' + c + ' meshes, before the view is cut'; };
const gone = all - place.walls.length, empty = berths.length - choose(berths).length; console.log('berths', berths.length, 'empty', empty, 'walls left out', gone); assert.equal(gone, 5 * empty);
assert.equal(old(), 8); console.log('light', seen()); const eye = new THREE.Vector3(-3680, -4.8, 455);
for (let round = 0; round < 2; round++) {
  await place.full(eye); place.update(eye); assert.equal(old(), 0); assert.ok(scene.getObjectByName('boats')); for (const o of scene.getObjectByName('docas near').children) assert.ok(!/^(sail|motor)_/.test(o.name) || !o.count, 'an old boat is still there: ' + o.name);
  console.log('near', seen()); place.light(); assert.equal(old(), 8); assert.ok(!scene.getObjectByName('boats'));
}
{ const late = place.full(eye); place.light(); await late; assert.ok(!scene.getObjectByName('boats') && old() === 8, 'came although one had walked away'); await Promise.all([place.full(eye), place.full(eye)]); assert.equal(scene.children.filter(o => o.name === 'boats').length, 1); }
place.dispose(); console.log('left loaded', loaded.size, 'in the scene', scene.children.length, 'missing materials', [...missing]); assert.equal(loaded.size + scene.children.length, 0); console.log('ok'); process.exit(0);
`;
mkdirSync(new URL('cache/', here), { recursive: true }); const f = new URL('cache/near.check.mjs', here); writeFileSync(f, s); await import(f.href);
