// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The far version in the page of the simple city: loads, errors, draw calls, one picture in shots/08-browser.jpg. The browser of process.env.CHROME is used by far/check.mjs, which this starts.
// python3 tools/slot.py --pics node parts/docas/web.mjs ['{pos:[x,y,z],look:[x,y,z]}']          times count only with --web instead of --pics
// Before the picture it takes away the simple ground and piers inside basin and quay strip (hide.json): so it will look when far/ leaves them out.
import { spawnSync } from 'node:child_process';
import { writeFileSync } from 'node:fs';
const root = new URL('../../', import.meta.url).pathname,
  cam = process.argv[2] ?? '{pos:[-3535,-565,9],look:[-3670,-455,-6]}';
async function inPage() {
  const get = async (f) => (await fetch('/parts/docas/' + f)).json(),
    before = await far.bench(60),
    calls = far.renderer.info.render.calls,
    t = performance.now(),
    docas = await (await import('/parts/docas/far.js')).addFarDocas(far.scene),
    load = performance.now() - t,
    quay = (await get('map.json')).quay,
    areas = [(await get('hide.json')).areas[0].outline, quay.slice(quay.findIndex((p) => Math.abs(p[0] + 3535.9) < 0.3 && p[1] < -590), quay.findIndex((p) => Math.abs(p[0] + 3789.5) < 0.3) + 1)];
  await far.bench(5);
  const after = await far.bench(60),
    inside = (x, y) => areas.some((a) => a.reduce((n, p, i) => { const q = a.at(i - 1); return n ^ (p[1] > y !== q[1] > y && x < ((q[0] - p[0]) * (y - p[1])) / (q[1] - p[1]) + p[0]); }, 0));
  let gone = 0;
  for (const { mesh } of far.far.tiles.values()) {
    if (!mesh) continue;
    const g = mesh.geometry, P = g.attributes.position, v = mesh.position.clone(), at = [...(g.index?.array ?? Array(P.count).keys())], keep = [];
    mesh.updateMatrixWorld(true);
    for (let i = 0; i < at.length; i += 3) {
      let x = 0, y = 0;
      for (const k of [0, 1, 2]) { mesh.localToWorld(v.fromBufferAttribute(P, at[i + k])); x += v.x / 3; y -= v.z / 3; }
      if (inside(x, y)) gone++;
      else keep.push(at[i], at[i + 1], at[i + 2]);
    }
    if (keep.length < at.length) g.setIndex(keep);
  }
  await far.bench(5);
  return { before, after, load, objects: docas.children.length, calls: [calls, far.renderer.info.render.calls], gone, jpg: far.renderer.domElement.toDataURL('image/jpeg', 0.9) };
}
const r = spawnSync('node', [root + 'far/check.mjs', '--streets', '--res', '1280x800', '--cams', cam, '--js', `(${inPage})()`], { encoding: 'utf8', maxBuffer: 1e8 });
for (const l of r.stdout.split('\n')) {
  if (!l.startsWith('{"before"')) { console.log(l); continue; }
  const { jpg, ...rest } = JSON.parse(l);
  writeFileSync(root + 'parts/docas/shots/08-browser.jpg', Buffer.from(jpg.split(',')[1], 'base64'));
  console.log(JSON.stringify(rest));
}
console.error(r.stderr);
process.exit(r.status);
