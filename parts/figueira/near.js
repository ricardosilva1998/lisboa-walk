// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça da Figueira in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addFigueira(scene, kit)   at once: floor.glb (carries the walking), painted houses, far king. full(): houses of parts/chiado/rows.js, front.glb, ground.glb, king.glb, things.glb
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js'; import { addLife } from './life.js'; import { roofs, sashes, strip } from './roof.js'; import { dress } from './dress.js';
const FAR = .55;
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, KIND = /^figueira_floor_(asphalt|sett|calcada|loose|grass|steps)/;

export async function addFigueira(scene, kit) {
  const sharp = g => { g.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) for (const k in m) if (m[k]?.isTexture) m[k].anisotropy = kit.renderer?.capabilities.getMaxAnisotropy() ?? 8; }); return g; };      // tiles and lettering stay readable at a slant
  const load = n => kit.load(`figueira/${n}.glb`).then(sharp).catch(e => { if (!n.startsWith('king')) throw e; console.warn(`figueira: no ${n}, the square stands without it`, e); return new THREE.Group(); });
  const [houses, map, floor, king] = await Promise.all([json(new URL('./data/houses.json', import.meta.url)), json(new URL('./ground.json', import.meta.url)), load('floor'), load('king_far')]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh) kinds[o.material.name] = KIND.exec(o.material.name)?.[1] ?? 'calcada'; });
  const own = f => f.id === 'ND', rows = addRows(scene, houses.filter(f => !own(f)), { near: 22, dense: true, wares: 45, dress: (h, P) => { const f = rows.list.find(f => f.id === h.id); f && dress(f, h, P); } }), sample = addRows(scene, houses.filter(own));      // ND, "Hospital de Bonecas", has a front of its own
  // Far version: the west row's roof is one steep slope there, away from the sun, and went black-brown. It takes the light of the flat upper slope, as the full version shows it
  const sunny = g => { const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) if (p.getX(i) > 58 && p.getX(i) < 71.5 && n.getY(i) > .5 && n.getY(i) < .9 && n.getX(i) > 0) n.setXYZ(i, .5, .866, 0); }; sunny(rows.far.geometry);
  // rows.js gives its plainest pieces from 95 m and painted fronts from 110 m: across this square that is one half of a house bare. Past 58 m a distance counts for less (only their level of detail reads it)
  const pick = rows.update, V = THREE.Vector3.prototype;
  rows.update = eye => { const was = V.distanceTo; V.distanceTo = function (v) { const d = was.call(this, v); return d < 58 ? d : 58 + (d - 58) * FAR; }; try { return pick(eye); } finally { V.distanceTo = was; } };
  const ground = kit.floor(floor, KIND, kinds), life = addLife(houses, ground);
  for (const h of houses) for (const [k, y] of h.pots ?? []) { const L = Math.hypot(h.b[0] - h.a[0], h.b[1] - h.a[1]), [ux, uy] = [(h.b[0] - h.a[0]) / L, (h.b[1] - h.a[1]) / L]; rows.spot('flowers figueira', h.a[0] + ux * y + uy * .55, h.a[1] + uy * y - ux * .55, h.base + h.floors[k][0] + .74, Math.atan2(-ux, uy)); }
  sashes(houses, rows);
  for (const q of rows.extras) q.at.distanceTo = THREE.Vector3.prototype.distanceTo;      // pots: true distance, or they alone cost 40,000 triangles from a corner
  scene.add(floor, king); let real = [], job = 0, gone = false;
  // Our tile patterns 4 (triangles), 5 (arrows, triangles, dashes) and 8 (white and pale grey diamonds, photo 90), over those of city/look.js. From far each is drawn twice as large instead of fading to plain paint
  const OURS = `float figTile(vec2 p, float kind, float up, float e) { vec2 t = fract(p); float tri = smoothstep(1. - e * 1.4, 1. + e * 1.4, t.x + t.y); if (kind < 4.5 || up >= 7.7 && up <= 14.2) return tri;
    if (up > 14.2) return step(.72, fract(sin(dot(floor(p), vec2(12.99, 78.23))) * 43758.5)) * smoothstep(.10 + e, .10 - e, abs(t.x - t.y)); float s = fract((p.y + abs(fract(p.x * .5) - .5) * 2. + mod(floor(p.x), 2.)) * .5), k = e * 1.2; return smoothstep(.25 + k, .25 - k, abs(s - .5)); }
    void main() {`, HOOKS = ['tiles.a > 6.5)', 'void main() {', 'diffuseColor.rgb = mix(diffuseColor.rgb, tiles.rgb, mix(m, ', '1. - .40 * joint'], NEW = ['tiles.a > 6.5 && tiles.a < 7.5)', OURS, `{ float px = max(w.x, w.y);
      if (tiles.a > 7.5) { vec2 d = vec2(p.x + p.y, p.x - p.y) * .7071; h = fract(sin(dot(floor(d), vec2(12.99, 78.23))) * 43758.5); q = abs(fract(d) - .5); m = smoothstep(.30, .85, h); h2_ = 0.; far = clamp(px * 1.1 - .3, 0., 1.); }
      else if (tiles.a > 3.5 && tiles.a < 5.5) { float up = vUv2.y * wall.y; m = mix(figTile(p, tiles.a, up, e), figTile(p * .5, tiles.a, up, e * .5), smoothstep(.22, .45, px)); far = clamp(px * .7 - .25, 0., 1.); } }
    diffuseColor.rgb = mix(diffuseColor.rgb, tiles.rgb, mix(m, `, '1. - (tiles.a > 7.5 ? .12 : .40) * joint'];
  const tiled = g => g.traverse(o => { const m = o.material; if (!m?.defines || !('FACADE' in m.defines) || m.userData.tiled) return; m.userData.tiled = true; const was = m.onBeforeCompile, key = m.customProgramCacheKey?.() ?? '';
    m.onBeforeCompile = (s, r) => { was(s, r); if (HOOKS.some(k => !s.fragmentShader.includes(k))) return console.warn('figueira: city/look.js has changed, no tile patterns'); HOOKS.forEach((k, i) => { s.fragmentShader = s.fragmentShader.replace(k, () => NEW[i]); }); }; m.customProgramCacheKey = () => key + ' figueira'; });
  const free = g => { scene.remove(g); kit.drop ? kit.drop(g) : g.traverse(o => o.geometry?.dispose()); }, show = on => { floor.visible = king.visible = sample.far.visible = !on; };
  function spread(things) {      // one InstancedMesh for every mesh of a thing that stands in several places
    const out = new THREE.Group(), by = new Map(), at = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0); things.updateMatrixWorld(true);
    for (const i of map.instances) by.has(i.node) ? by.get(i.node).push(i) : by.set(i.node, [i]);
    for (const [name, list] of by) { const src = things.getObjectByName(name); if (!src) { console.error(`things.glb has no "${name}"`); continue; }
      src.traverse(o => { if (!o.isMesh) return; const m = new THREE.InstancedMesh(o.geometry, o.material, list.length), f = list[0].from ?? [0, 0, 0], rel = new THREE.Matrix4().makeTranslation(-f[0], -f[2], f[1]).multiply(o.matrixWorld);      // from: the point of a piece modelled in its place that lands on x, y, z
        list.forEach((i, k) => { if (list.some(q => q.tint)) m.setColorAt(k, new THREE.Color(...(i.tint && o.material.name.includes(i.only ?? '') ? i.tint : [1, 1, 1]))); m.setMatrixAt(k, at.compose(new THREE.Vector3(i.x, i.z, -i.y), new THREE.Quaternion().setFromAxisAngle(up, (i.rot ?? 0) * Math.PI / 180), new THREE.Vector3().setScalar(i.s ?? 1)).multiply(rel)); }); m.castShadow = m.receiveShadow = true; m.name = name; m.computeBoundingSphere(); out.add(m); }); }
    return out;
  }
  return {
    ground, walls: [...rows.walls, ...sample.walls, ...map.walls], posts: [...map.posts, ...life.userData.stands.map(([x, y]) => ({ x, y, r: .2 }))],
    async full(eye) {
      const my = ++job, [paving, front, statue, things] = await Promise.all(['ground', 'front', 'king', 'things'].map(load)), all = [paving, front, statue, things]; front.traverse(o => { if (/_(wall|stone|attic)/.test(o.name + o.parent?.name)) o.receiveShadow = false; }); await rows.full(eye); strip(rows); tiled(rows.group); rows.group.traverse(o => { if (o.name === 'rows_far') sunny(o.geometry); });      // the late sun meets this wall at 4 degrees: its shadow squares turn into dots and dashes there
      if (gone || my !== job) { all.forEach(free); return; } const copies = spread(things); real = [paving, front, statue, copies, roofs(houses, scene.userData.defines ?? {})]; for (const g of real) scene.add(g); scene.add(life); real.push(things); show(true);
    },
    light() { job++; real.forEach(free); real = []; scene.remove(life); rows.light(); show(false); },
    update(eye) { const low = eye.y < 25; for (const o of rows.group.children) if (!o.isInstancedMesh) o.receiveShadow = low; return rows.update(eye); },      // from the air the house walls only get slanted streaks and stripes from the sun's shadow map
    dispose() { gone = true; this.light(); rows.dispose(); life.geometry.dispose(); life.material.dispose(); sample.dispose(); free(floor); free(king); },
  };
}
