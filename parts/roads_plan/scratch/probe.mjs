// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What lies at a point, from above: node tools/slot.py --pics node parts/roads_plan/scratch/probe.mjs <site> <places> <out folder> x,y x,y ...   (CHROME: tools/walkpage.mjs)
import { walkPage } from 'tools/walkpage.mjs';
const [site, places, out, ...at] = process.argv.slice(2), w = await walkPage(places, { site, say: t => console.log(t) });
try {
  for (const [n, p] of at.map(a => a.split(',').map(Number)).entries()) {
    const r = await w.run(`(async () => { const THREE = await import('three'), { open, stand } = await import('/tools/seams.js'), A = await open('${places.split(',')[0]}'), [x, y] = ${JSON.stringify(p)}; await stand(A, x, y);
      const z = A.T.ground(x, y), ray = new THREE.Raycaster(), list = []; ray.layers.enableAll(); A.T.scene.traverseVisible(o => { if (o.isMesh && o !== A.T.dome) list.push(o); });
      const res = []; for (const [u, v] of [[0, 0], [.03, 0], [-.03, 0], [0, .03], [0, -.03], [.08, 0], [-.08, 0], [.2, .06], [-.2, -.06]]) { ray.set(new THREE.Vector3(x + u, z + 1, -(y + v)), new THREE.Vector3(0, -1, 0)); ray.far = 2; res.push([u, v, ...ray.intersectObjects(list, false).slice(0, 5).map(h => { let o = h.object, s = []; for (; o && !o.isScene; o = o.parent) s.push(o.name || o.type + (o.isMesh ? '{' + [o.material.name || o.material.type, o.geometry.index?.count, o.position.toArray().map(v => v.toFixed(1)), Object.keys(o.userData)].join(';') + '}' : '')); return h.point.y.toFixed(3) + ' ' + s.join('<') + (h.instanceId !== undefined ? ' #' + h.instanceId : ''); })]); } return { z, res }; })()`);
    console.log(p.join(), 'walked', r.z?.toFixed(3)); for (const l of r.res) console.log('  ', l.join(' | '));
    await w.shot(`${out}/probe-${n}.jpg`, [p[0] - 1.6, p[1] - .6, r.z + 1.2], [p[0], p[1], r.z], 24);
  }
} finally { await w.close(); }
process.exit(0);
