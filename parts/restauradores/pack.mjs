// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/restauradores/pack.mjs [names]      last step of every build: <name>.glb -> <name>_public.glb, the file visitors get (publish/build.py takes it). About 45 s for all, only what changed otherwise.
// No logos (brand_), no second UV, equal corners once, numbers rounded (places .5 mm, pictures 1/8192, turn and colour 1/256) and packed with meshopt. They unpack to plain floats, so near.js finds what it finds in <name>.glb.
import { createHash } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import assert from 'node:assert';
import { MeshoptEncoder } from 'meshoptimizer';
import sharp from 'sharp';
const HERE = new URL('.', import.meta.url).pathname, QUALITY = 80, FINE = { POSITION: 11, NORMAL: 8, TEXCOORD_0: 13, COLOR_0: 8 }, // steps of 1 / 2^n
  MOST = { ashlar_n: 1024, station_ashlar_n: 1024, avenida_ashlar_n: 1024, dressed_n: 512, station_dressed_n: 512, foz_slate_n: 512, foz_slate_c: 512, soil_n: 512, pane_n: 256, signs_signs_glass: 512 }, // longest side in pixels where no visitor can tell; others 2048, and so all of the station's. Nameless pictures (stock) go by their material
  TYPES = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array }, WIDE = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 };
const md5 = (b) => createHash('md5').update(b).digest('hex'), RULES = md5(readFileSync(new URL(import.meta.url)));
export const stamp = (file) => md5(readFileSync(file)); // of the raw file, kept in the public one: near.check.mjs finds old ones
export function read(file) { const b = readFileSync(file), n = b.readUInt32LE(12); return { J: JSON.parse(b.subarray(20, 20 + n)), B: b.subarray(28 + n) }; }
const pictures = new Map(); // by content: many houses use the same
async function picture(d, most) {
  const k = md5(d) + most;
  if (!pictures.has(k)) { const { width, height } = await sharp(d).metadata(), fits = Math.max(width, height) <= most, b = await sharp(d).resize({ width: most, height: most, fit: 'inside', withoutEnlargement: true }).webp({ quality: QUALITY, effort: 6 }).toBuffer(); pictures.set(k, fits && b.length > d.length ? d : b); }
  return pictures.get(k);
}
async function pack(name) {
  const from = `${HERE}${name}.glb`, to = `${HERE}${name}_public.glb`, was = stamp(from);
  if (existsSync(to)) { const e = read(to).J.asset.extras; if (e?.from === was && e.rules === RULES) return; }
  const { J, B } = read(from), out = [], views = [], accessors = []; let at = 0, raw = 0;
  assert(!J.animations && !J.skins, name);
  const add = (b) => { const o = at; out.push(b, Buffer.alloc(-b.length & 3)); at += b.length + (-b.length & 3); return o; };
  const numbers = (i) => { const a = J.accessors[i], v = J.bufferViews[a.bufferView], C = TYPES[a.componentType], w = WIDE[a.type], size = C.BYTES_PER_ELEMENT; assert(!v.byteStride || v.byteStride === w * size, name); const o = B.byteOffset + (v.byteOffset ?? 0) + (a.byteOffset ?? 0), c = new C(B.buffer.slice(o, o + a.count * w * size)); return { w, count: a.count, c: a.normalized ? Float32Array.from(c, (x) => x / (2 ** (8 * size) - 1)) : c }; };
  function put(array, count, stride, mode) { // one packed list; the plain one is named in the file but not there
    const bytes = MeshoptEncoder.encodeGltfBuffer(new Uint8Array(array.buffer, array.byteOffset, array.byteLength), count, stride, mode), attribute = mode === 'ATTRIBUTES';
    views.push({ buffer: 1, byteOffset: raw, byteLength: count * stride, ...(attribute && { byteStride: stride }), target: attribute ? 34962 : 34963, extensions: { EXT_meshopt_compression: { buffer: 0, byteOffset: add(Buffer.from(bytes)), byteLength: bytes.length, byteStride: stride, count, mode, ...(attribute && { filter: 'EXPONENTIAL' }) } } });
    raw += count * stride + (-count * stride & 3); return views.length - 1;
  }
  function primitive(p, m) {
    const textured = JSON.stringify(m).includes('Texture"'), lists = Object.entries(p.attributes).filter(([k]) => k !== 'TEXCOORD_1' && (k !== 'TEXCOORD_0' || textured)).map(([k, i]) => { const x = numbers(i); assert(k in FINE, k); const q = Int32Array.from(x.c, (v) => Math.round(v * 2 ** FINE[k])); assert(q.every((v) => Math.abs(v) < 2 ** 23), `${name}: ${k} too large`); return { k, q, w: x.w }; });
    const known = new Map(), first = [], one = Uint32Array.from({ length: J.accessors[p.attributes.POSITION].count }, (_, i) => { let s = ''; for (const { q, w } of lists) for (let j = 0; j < w; j++) s += q[i * w + j] + ','; if (!known.has(s)) known.set(s, first.push(i) - 1); return known.get(s); });
    const old = numbers(p.indices).c, tris = []; for (let i = 0; i < old.length; i += 3) { const t = [one[old[i]], one[old[i + 1]], one[old[i + 2]]]; if (new Set(t).size === 3) tris.push(...t); }
    const index = Uint32Array.from(tris), [place, count] = MeshoptEncoder.reorderMesh(index, true, true), source = new Uint32Array(count); place.forEach((n, i) => { if (n !== 0xffffffff) source[n] = first[i]; }); // best order for the packing
    const attributes = {}; for (const { k, q, w } of lists) {
      const a = new Int32Array(count * w), low = Array(w).fill(Infinity), high = Array(w).fill(-Infinity); source.forEach((s, i) => { for (let j = 0; j < w; j++) { const v = q[s * w + j]; a[i * w + j] = (-FINE[k] << 24) | (v & 0xffffff); low[j] = Math.min(low[j], v); high[j] = Math.max(high[j], v); } });
      accessors.push({ bufferView: put(a, count, 4 * w, 'ATTRIBUTES'), componentType: 5126, count, type: 'VEC' + w, ...(k === 'POSITION' && { min: low.map((v) => v / 2 ** FINE[k]), max: high.map((v) => v / 2 ** FINE[k]) }) }); attributes[k] = accessors.length - 1;
    }
    const small = count < 65536; accessors.push({ bufferView: put(small ? Uint16Array.from(index) : index, index.length, small ? 2 : 4, 'TRIANGLES'), componentType: small ? 5123 : 5125, count: index.length, type: 'SCALAR' });
    return { ...p, attributes, indices: accessors.length - 1 };
  }
  const only = (kind, users) => { const keep = [...new Set(users.map(([o, k]) => o[k]))].sort((a, b) => a - b); for (const [o, k] of users) o[k] = keep.indexOf(o[k]); J[kind] = keep.map((i) => J[kind][i]); }; // drops what nothing uses any more
  const slots = (o) => Object.values(o).flatMap((v) => (v && typeof v === 'object' ? [...(Number.isInteger(v.index) ? [[v, 'index']] : []), ...slots(v)] : []));
  J.nodes = J.nodes.map((n) => (n.name?.startsWith('brand_') ? { name: 'empty' } : n)); only('meshes', J.nodes.filter((n) => 'mesh' in n).map((n) => [n, 'mesh']));
  for (const m of J.meshes) m.primitives = m.primitives.map((p) => primitive(p, J.materials[p.material]));
  only('materials', J.meshes.flatMap((m) => m.primitives.map((p) => [p, 'material']))); only('textures', J.materials.flatMap(slots)); only('images', J.textures.flatMap((t) => [t, ...Object.values(t.extensions ?? {})].filter((o) => 'source' in o).map((o) => [o, 'source'])));
  const user = (i) => J.materials.find((m) => slots(m).some(([o]) => J.textures[o.index].extensions.EXT_texture_webp.source === i)).name.split('__')[0];
  for (const [i, im] of J.images.entries()) { const v = J.bufferViews[im.bufferView], o = v.byteOffset ?? 0, b = await picture(B.subarray(o, o + v.byteLength), (!name.startsWith('station') && MOST[im.name === 'p' ? user(i) : im.name]) || 2048); views.push({ buffer: 0, byteOffset: add(b), byteLength: b.length }); im.bufferView = views.length - 1; }
  J.accessors = accessors; J.bufferViews = views; J.buffers = [{ byteLength: at }, { byteLength: raw, extensions: { EXT_meshopt_compression: { fallback: true } } }];
  for (const k of ['extensionsUsed', 'extensionsRequired']) J[k] = [...new Set([...(J[k] ?? []), 'EXT_meshopt_compression'])];
  for (const k of ['textures', 'images', 'samplers']) if (!J[k]?.length) delete J[k];
  J.asset.extras = { from: was, rules: RULES };
  let j = Buffer.from(JSON.stringify(J)); assert(!j.includes('brand_'), name + ': a logo is left'); j = Buffer.concat([j, Buffer.alloc(-j.length & 3, ' ')]);
  const head = Buffer.alloc(20), mid = Buffer.alloc(8); head.write('glTF'); [2, 28 + j.length + at, j.length, 0x4e4f534a].forEach((v, i) => head.writeUInt32LE(v, 4 + 4 * i)); mid.writeUInt32LE(at, 0); mid.writeUInt32LE(0x004e4942, 4);
  writeFileSync(to + '.part', Buffer.concat([head, j, mid, ...out])); renameSync(to + '.part', to);
  console.log(`${name}_public.glb`, (B.length / 1e6).toFixed(2), '->', ((28 + j.length + at) / 1e6).toFixed(2), 'MB');
}
if (process.argv[1] === new URL(import.meta.url).pathname) {
  await MeshoptEncoder.ready; const all = readdirSync(HERE).filter((f) => /^\w+\.glb$/.test(f) && !f.endsWith('_public.glb')).map((f) => f.slice(0, -4));
  for (const n of process.argv.length > 2 ? process.argv.slice(2) : all) await pack(n);
}
