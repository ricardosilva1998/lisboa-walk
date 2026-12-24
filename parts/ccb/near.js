// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Centro Cultural de Belém, garden of the Praça do Império, avenues and the tunnel to the river, as a place of the walk (form: parts/sky/NOTES.md, "How a new place plugs in").
// far.glb is also the floor for walking: its stairs are smooth slopes. floor.json: walls and posts, written by walls.py.
import * as THREE from 'three';
const FLOOR = /^(slab|calc|ramp|street|lawn|path|pat|asphalt|kerb|gravel|smooth)$/;
const DOORS = [[-6333, 70.05, .82], [-6333, 67.35, .82]];      // x, z of the middle, how far a leaf slides (plan.S)
// Leaves and water: no shine (it turns crowns into a white veil) and one normal for both sides of a card. As in parts/castle/near.js.
function matt(m, kit, more) {
  const l = new THREE.MeshStandardMaterial({ name: m.name, map: m.map, roughness: 1, side: THREE.DoubleSide, ...more }), chunk = THREE.ShaderChunk;
  Object.defineProperty(l, 'map', { get: () => m.map, set: (t) => { m.map = t; }, enumerable: true });      // the walk swaps pictures by distance on the material it loaded and throws the old one away: a copy of its own would turn black
  Object.assign(l.defines, kit.defines);
  l.customProgramCacheKey = () => 'ccb matt, one-sided normals';
  l.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader
      .replace('#include <normal_fragment_begin>', chunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.'))
      .replace('#include <lights_physical_fragment>', chunk.lights_physical_fragment + '\nmaterial.specularColor = material.specularColorBlended = vec3(0.); material.specularF90 = 0.;');
  };
  return l;
}
// Paving lies in the light of the walls round it: without that bounce the sky alone turns shaded stone slate blue (photos 6, 11, 12).
function bounce(m, tint = '1.34, 1.14, .96') {
  const make = m.onBeforeCompile, key = m.customProgramCacheKey();
  m.customProgramCacheKey = () => `ccb bounce ${tint} ${key}`;
  m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse *= vec3(' + tint + ');'); };
}
// Extra light or tint by the fragment's place or view, on materials whose light ends in the usual chunk.
function after(m, key, code) {
  const make = m.onBeforeCompile, old = m.customProgramCacheKey();
  m.customProgramCacheKey = () => `ccb ${key} ${old}`;
  m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + code); };
}
const SKY_ON = (k) => `{ float f = pow(1. - clamp(dot(normal, normalize(vViewPosition)), 0., 1.), 3.); reflectedLight.indirectSpecular += vec3(.30, .46, .62) * f * ${k}; }`;
const DRY = `{ vec2 w = (inverse(viewMatrix) * vec4(- vViewPosition, 1.)).xz; float d = .8 * sin(w.x * .13 + 3. * sin(w.y * .07)) * sin(w.y * .11 + 2.6 * sin(w.x * .05)) + .3 * sin(w.x * .37 + 2. * sin(w.y * .23)) * sin(w.y * .31 + w.x * .09) + .5 * sin(w.x * .61 + w.y * .47) * sin(w.y * .83 - w.x * .29);
  vec3 t = mix(vec3(.98, .82, .72), vec3(1.65, 1.05, .60), smoothstep(-.3, 1.1, d)); reflectedLight.directDiffuse *= t; reflectedLight.indirectDiffuse *= t; }`;
// Canal: dark green, small ripples break up the sky in it (photos 195, 645); they fade out before they flicker.
const CANAL = `{ vec2 w = (inverse(viewMatrix) * vec4(- vViewPosition, 1.)).xz; float n = sin(w.x * 7. + 2.4 * sin(w.y * 2.3)) * sin(w.y * 15. + 2. * sin(w.x * 1.7)) + .6 * sin(w.x * 17. + 3. * sin(w.y * 5.)) * sin(w.y * 31. + 2. * sin(w.x * 4.1)); n *= smoothstep(1.2, .2, max(fwidth(w.x), fwidth(w.y)) * 15.);
  float f = pow(1. - clamp(dot(normal, normalize(vViewPosition)) + .07 * n, 0., 1.), 3.); reflectedLight.indirectSpecular += vec3(.13, .24, .25) * f; }`;
const PAVED = /^(slab|calc|ramp|street|smooth|path|pat|kerb|sett|stripe)$/;
function prepare(group, kit, casts) {
  const made = new Map(), water = [], seen = new Set();
  group.traverse((o) => {
    if (!o.isMesh) return;
    for (const t of [o.material.map, o.material.normalMap]) if (t) t.anisotropy = kit.renderer?.capabilities.getMaxAnisotropy() ?? 8;      // without it joints and paving patterns blur away 15 m off
    const m = o.material, jets = m.name === 'jets';
    if (!seen.has(m)) { seen.add(m); if (PAVED.test(m.name)) bounce(m, '1.72, 1.46, 1.24'); else if (/^(split|smooth|plain)$/.test(m.name)) bounce(m, '1.55, 1.45, 1.35'); }
    if (m.name === 'water') {
      if (!made.has(m)) { const l = matt(m, kit, { side: THREE.FrontSide, color: m.color }); after(l, 'canal', CANAL); made.set(m, l); }
      o.material = made.get(m);
    }
    if (m.name === 'lawn' && !made.has(m)) { made.set(m, m); after(m, 'dry', DRY); }
    if (m.name === 'pool') {      // no mirror: seen flat it turned the whole pool the pale colour of the sky; photo 606 shows the yellow-green of the water itself
      if (!made.has(m)) { const l = matt(m, kit, { normalMap: m.normalMap, normalScale: new THREE.Vector2(2.5, 2.5), side: THREE.FrontSide, color: new THREE.Color(1.3, 1.32, 1.9) }); after(l, 'pool', SKY_ON('.3')); made.set(m, l); }
      o.material = made.get(m);
    }
    if (jets || m.name === 'leaf') {
      if (!made.has(m)) made.set(m, matt(m, kit, jets ? { transparent: true, depthWrite: false } : { alphaTest: m.alphaTest }));
      o.material = made.get(m);
    }
    if (jets) {      // spray is lit from all sides: every card looks at the sun
      const n = o.geometry.attributes.normal, s = kit.toSun;
      for (let i = 0; i < n.count; i++) n.setXYZ(i, s.x, s.y, s.z);
      water.push(o.material.map);
    }
    o.receiveShadow = !jets;
    o.castShadow = casts && !m.transparent && !/^(pool|water|lamp|grass)$/.test(m.name);
  });
  return water;
}
export async function addCcb(scene, kit) {
  const [low, { walls, posts }] = await Promise.all([kit.load('ccb/far.glb'), fetch(new URL('floor.json', import.meta.url)).then((r) => { if (!r.ok) throw new Error(`ccb/floor.json ${r.status}`); return r.json(); })]);
  prepare(low, kit, false); scene.add(low);
  const ground = kit.floor(low, FLOOR);
  let real = null, wanted = false, loading = null, flowing = [], doors = [];
  const light = () => {
    wanted = false; low.visible = true; flowing = []; doors = [];
    if (real) { kit.drop(real); real = null; }
  };
  return {
    ground,
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() {
      wanted = true;
      if (real) return;
      const group = await (loading ??= kit.load('ccb/part.glb').finally(() => { loading = null; }));
      if (real) return;
      if (!wanted) { kit.drop(group); return; }      // walked away while it was loading
      real = group; flowing = prepare(real, kit, true); scene.add(real);
      real.traverse((o) => { const d = /^door(\d+)_([ns])/.exec(o.name); if (d && DOORS[d[1]] && !/^door/.test(o.parent.name)) doors.push({ o, at: DOORS[d[1]], way: d[2] === 'n' ? -1 : 1, open: 0 }); }); low.visible = false;
    },
    light,
    update(eye, dt) {
      for (const map of flowing) map.offset.y = (map.offset.y + dt) % 1;      // one sheet of the picture is one second of falling
      for (const d of doors) {      // glass doors of the foyer slide open for whoever comes within 5 m
        const to = Math.hypot(eye.x - d.at[0], eye.z - d.at[1]) < 5 ? 1 : 0;
        if (d.open === to) continue;
        d.open = Math.min(1, Math.max(0, d.open + (to ? dt : -dt) / .7)); d.o.position.z = d.way * d.open * d.at[2]; d.o.updateMatrix(); d.o.updateMatrixWorld(true);
      }
    },
    dispose() { light(); kit.drop(low); },
  };
}
