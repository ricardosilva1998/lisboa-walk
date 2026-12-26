// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Every landing spot of places.json on the real ground of a site, without a browser: free to stand on, and ways out of 16 that lead 8 m away. The simple city that check.mjs uses knows only its own plain blocks there.
// WALK=<site folder> python3 tools/slot.py node --expose-gc menu/stands.mjs      about 10 minutes, under 1 GB. The way of loading is from parts/vehicles/check/rides.mjs.
// Cristo Rei does not open without a browser (attachShadow): it says BAD with NOT LOADED, which proves nothing either way.
import { readFileSync, writeFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { registerHooks } from 'node:module';
const ROOT = new URL('../', import.meta.url).pathname; process.env.WALK = resolve(process.env.WALK ?? ROOT) + '/'; globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const LIMIT = 2e9, mb = () => Math.round(process.memoryUsage().rss / 1e6); let most = 0; const watch = () => { most = Math.max(most, mb()); if (most * 1e6 > LIMIT) { console.log(`stopped: ${most} MB`); process.exit(2); } }; setInterval(watch, 200).unref();
globalThis.slim = (f) => { // a glb with one dot instead of every picture; the pictures are most of it, and nobody looks here
  const b = readFileSync(f); if (!f.endsWith('.glb')) return b; const n = b.readUInt32LE(12), j = JSON.parse(b.subarray(20, 20 + n)), bin = b.subarray(28 + n); if (!j.images?.length) return b;
  const drop = new Set(j.images.map((q) => q.bufferView)), out = []; let at = 0;
  j.bufferViews.forEach((v, i) => { const q = v.extensions?.EXT_meshopt_compression, put = (o) => { if (o.buffer) return; const c = drop.has(i) ? Buffer.alloc(4) : bin.subarray(o.byteOffset ?? 0, (o.byteOffset ?? 0) + o.byteLength); o.byteOffset = at; o.byteLength = c.length; out.push(c, Buffer.alloc((4 - c.length % 4) % 4)); at += c.length + (4 - c.length % 4) % 4; }; put(v); if (q) put(q); });
  j.buffers[0].byteLength = at; const text = Buffer.from(JSON.stringify(j)), head = Buffer.concat([text, Buffer.alloc((4 - text.length % 4) % 4, 32)]), all = Buffer.concat([b.subarray(0, 20), head, Buffer.alloc(8), ...out]); all.writeUInt32LE(all.length, 8); all.writeUInt32LE(head.length, 12); all.writeUInt32LE(at, 20 + head.length); all.writeUInt32LE(0x004E4942, 24 + head.length); return all;
};
const change = (t, a, b) => { if (!t.includes(a)) throw new Error(`the page has changed: ${a}`); return t.replaceAll(a, () => b); };
registerHooks({ load: (u, c, next) => { const r = next(u, c); if (u.endsWith('/app/places.js')) r.source = change(change(String(r.source), 'OPEN = 400', 'OPEN = 40'), 'p.up?.full && !p.real && p.d < AHEAD', 'false'); if (!u.endsWith('/drive/route.mjs')) return r; let t = String(r.source);
  t = change(t, 'autoClear: true,', 'autoClear: true, initTexture() {},'); // the arch asks for it, 1066 lines of errors without
  t = change(t, 'new Response(readFileSync(f))', 'new Response(globalThis.slim(f))'); t = change(t, 'away(p.outline, 35, -300) < 400', 'false'); r.source = t; return r; } }); // the places along the car's route: only those at a stop, below

const { T } = await import('../drive/route.mjs'), { away } = await import('/app/places.js'), { Vector3 } = await import('three'); let bad = 0;
const FLOOR = String(readFileSync(process.env.WALK + 'app/game.js')).match(/FLOOR = (\[[^\]]*\])/); if (!FLOOR) throw new Error('no FLOOR in game.js'); const NOT = JSON.parse(FLOOR[1].replaceAll("'", '"'));
for (const p of JSON.parse(readFileSync(ROOT + 'menu/places.json')).filter((p) => p.stand)) {
  const [x, y] = p.stand, near = T.spots.all.filter((q) => away(q.outline, x, y) < 25), eye = new Vector3(x, 5, -y); for (const q of T.spots.all) if (q.up) q.up.update = null; globalThis.gc?.(); const t0 = performance.now(); let gone = 1;
  for (let i = 0; i < 3 || ((gone || T.spots.busy || near.some((q) => !q.up && q.tries < 2)) && performance.now() - t0 < 15000); i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, t0 + i * 300, null); await new Promise((r) => setTimeout(r, 10)); }
  const s = T.under(x, y), ok = T.detailed(x, y) ? 'streets of city/' : s && (!NOT.includes(s.kind) || s.open && s.kind === 'block') && !T.shut(x, y, s.z) && !T.house(x, y); let ways = 0;
  if (s) for (let i = 0; i < 16; i++) { let q = [x, y, s.z]; for (let k = 0; k < 160; k++) q = T.step(q[0], q[1], Math.cos(i * Math.PI / 8) * .1, Math.sin(i * Math.PI / 8) * .1, q[2], () => false) ?? q; if (Math.hypot(q[0] - x, q[1] - y) > 8) ways++; }
  if (!ok) bad++; console.log(ok ? 'ok  ' : 'BAD ', p.name.padEnd(30), String(p.stand).padEnd(18), ok === true ? '' : ok || '', s ? `${s.kind}, z ${s.z.toFixed(2)}` : 'no ground', `${ways} of 16 ways`, near.map((q) => q.folder + (q.up ? '' : ' NOT LOADED')).join(), `${mb()} MB`);
}
console.log(bad, 'bad'); process.exit(bad ? 1 : 0);
