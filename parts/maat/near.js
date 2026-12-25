// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// MAAT, the Tejo power station and the quay between them, as a place of the walk (form: parts/sky/NOTES.md, "How a new place plugs in"; place.json names addMaat).
// far.glb is the light version; floor.json: walls and trunks, written by walk.py --write. addNearMaat alone, without the walk's loader: the test page view.html.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const TREE = 60, // metres from which a tree shows its light version
  LOW = { tuft: 50, dry: 50, laurel: 90, loose: 90, mound: 90, brown: 90, silver: 90 }, // metres from which grass and shrubs are not drawn: a pixel or two there, but 590,000 triangles with all of them
  GROW = 15, // metres in which they grow to full size, so that none jumps into view
  FINE = 25, // metres from which the tiles stop casting shadows of their own
  PIECES = ['museum', 'ground', 'station', 'green'],
  // weather by place, so that no two metres of a wall are alike: how much [clouds, dark rain runs, warm and cold]
  WEAR = { brick: [0.025, 0.03, 0.015], brick2: [0.035, 0.03, 0.02], painted: [0.02, 0.03, 0.008], white: [0.01, 0.07, 0.008], lime_: [0.012, 0.045, 0.008], tile: [0.1, 0, 0.05], cream: [0.05, 0.08, 0.03], tiles: [0.05, 0.1, 0.02], lip: [0.07, 0.22, 0.03], slabs: [0.12, 0, 0.05], calcada: [0.42, 0, 0.09], calcada_yard: [0.3, 0, 0.08], cream_wall: [0.04, 0.04, 0.02], step: [0.14, 0.08, 0.07], border: [0.26, 0, 0.06], tile: [0.3, 0.1, 0.12], metal_: [0.07, 0.08, 0.03], roofing: [0.2, 0, 0.05] };
const FLOORS = /calcada|basalt|slabs|step|border|floor|marble|lime|ochre|grass|rock|wet|soil|concrete|steel|greystone|roofing/;
const KINDS = { maat_grass: 'grass', maat_step: 'steps', maat_wetstep: 'steps', maat_rock: 'loose', maat_soil: 'loose' };
export async function addMaat(scene, kit) {
  const get = async (f) => { const r = await fetch(new URL(f, import.meta.url)); if (!r.ok) throw new Error(`maat/${f} ${r.status}`); return r.json(); },
    [low, { walls, posts }] = await Promise.all([kit.load('maat/far.glb'), get('floor.json')]),
    flat = [kit.floor(low, /./)];
  let floors = flat;
  low.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; });
  scene.add(low);
  let near = null, wanted = false, loading = null;
  const give = (n) => { for (const piece of Object.values(n.pieces)) { if (piece.deal) { piece.traverse((o) => o.isInstancedMesh && o.dispose()); scene.remove(piece); } kit.drop(piece.file ?? piece); } };
  const light = () => { wanted = false; low.visible = true; floors = flat; if (near) { give(near); near = null; } };
  return {
    ground(x, y, top) { let best = null; for (const under of floors) { const g = under(x, y, top); if (g && !(best?.z >= g.z)) best = g; } return best; },
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() {
      wanted = true;
      if (near) return;
      const n = await (loading ??= (async () => { const n = addNearMaat(scene, { kit }); try { for (const name of PIECES) await n.load(name); } catch (e) { give(n); throw e; } return n; })().finally(() => { loading = null; }));
      if (near) return;
      if (!wanted) return give(n);      // walked away while it was loading
      near = n; low.visible = false;
      floors = Object.entries(n.pieces).filter(([name]) => name !== 'green').map(([, piece]) => kit.floor(piece, FLOORS, KINDS));
      for (const piece of Object.values(near.pieces)) piece.visible = true;
    },
    light,
    update(eye) { near?.deal(eye); },
    dispose() { light(); kit.drop(low); },
  };
}
export function addNearMaat(scene, { base = '/parts/maat/', kit = null } = {}) {
  const fine = []; // the tiles: from far the sheet behind them casts the same shadow with a twentieth of the triangles
  const near = { pieces: {}, load, all: () => Promise.all(PIECES.map(load)), deal(eye) { near.pieces.green?.deal(eye); for (const [o, box] of fine) o.castShadow = box.distanceToPoint(eye) < FINE; } };
  const open = async (file) => (kit ? kit.load(`maat/${file}`) : (await new GLTFLoader().loadAsync(base + file)).scene);
  function material(m) {
    const kind = m.name.replace('maat_', ''),
      wear = WEAR[kind];
    const glow = { tiles: 2.0, lip: 0.9, reveal: 0.5, ceil: 0.5, step: 2.2, wetstep: 0.6, cream_wall: 1.8, painted: 0.7 }[kind],
      relief = kind === 'tiles' || kind === 'reveal';
    m.customProgramCacheKey = () => `maat ${wear || glow || /^(joint|glass|clear|basalt)$/.test(kind) ? kind : ''}`; // three.js tells patched materials apart by the text of the patch
    m.onBeforeCompile = (s) => {
      // the pages push their shadows a metre or two deeper; railings and tiles would lie in their own shade
      s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.'));
      // sunlit pale paving in front of the overhanging wall: brighter and warmer than the even ground of the sky's light
      if (glow) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\nirradiance += PI * ${glow.toFixed(1)} * ${kind === 'tiles' ? 'vec3(.245, .245, .248)' : 'vec3(.255, .238, .215)'} * (.5 - .5 * inverseTransformDirection(normal, viewMatrix).y);`);
      // From far a pixel covers whole joints, edges and their small shadows, and picks one of them by chance: fade to what they are on average.
      if (relief || kind === 'joint') s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nfloat away() { return smoothstep(.014, .06, length(fwidth(vViewPosition))); }')
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${relief ? 'roughnessFactor = mix(roughnessFactor, .13, away());' : 'diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.17, .17, .17), away());'}`);
      if (relief) s.fragmentShader = s.fragmentShader.replaceAll('directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, 0.', 'directionalLightShadow.shadowMapSize, directionalLightShadow.shadowIntensity, -.00025 * away()');
      // glaze and old panes mirror the sky brightly (photos 017, 214, 219)
      const shine = { glass: 1.1, clear: 1.7, tiles: 2.8, basalt: 0.15 }[kind]; // basalt: matt, or the low sky washes the dark lines out
      if (shine) s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>\nradiance *= ${shine.toFixed(1)};`);
      if (kind === 'basalt') s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.directSpecular *= .1; reflectedLight.indirectSpecular *= .3;');
      if (!wear) return;
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 place; varying float lying;').replace('#include <begin_vertex>', '#include <begin_vertex>\nplace = (modelMatrix * vec4(position, 1.)).xyz; lying = abs(normal.y);');
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>\nvarying vec3 place; varying float lying;
          float w1(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
          float w3(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); vec2 e = vec2(0., 1.); return mix(mix(mix(w1(i), w1(i + e.yxx), f.x), mix(w1(i + e.xyx), w1(i + e.yyx), f.x), f.y), mix(mix(w1(i + e.xxy), w1(i + e.yxy), f.x), mix(w1(i + e.xyy), w1(i + 1.), f.x), f.y), f.z); }`,
        )
        .replace(
          '#include <color_fragment>',
          `#include <color_fragment>
          { vec3 p = place + 9000.; float c = .5 * w3(p * .23) + .3 * w3(p * .9 + 7.) + .2 * w3(p * 3.1 + 3.) - .5, runs = smoothstep(.55, .82, .6 * w3(p * vec3(3.1, .25, 3.1)) + .4 * w3(p * vec3(.8, .11, .8) + 20.)) * (1. - lying), t = w3(p * .4 + 50.) - .5;
            ${/^brick/.test(kind) ? 'diffuseColor.rgb *= 1. - .24 * smoothstep(.55, .76, .62 * w3(p * .7 + 31.) + .38 * w3(p * 2.6 + 3.)); // darker patches' : ''}
            ${/^(slabs|border|lip)$/.test(kind) ? 'diffuseColor.rgb *= (1. - .3 * smoothstep(.56, .74, .6 * w3(p * .45 + 61.) + .4 * w3(p * 2.1))) * (1. - .2 * smoothstep(.58, .8, w3(p * vec3(6., .7, 6.) + 9.))); // damp patches and streaks (photos 015, 110)' : ''}
            ${kind === 'brick2' ? 'vec2 a = vec2(dot(p.xz, vec2(.953, .303)), dot(p.xz, vec2(-.303, .953))); float row = floor(p.y / .08); vec3 cell = vec3(floor(a.x / .24 + .5 * mod(row, 2.)), row, floor(a.y / .24 + .5 * mod(row, 2.))); diffuseColor.rgb *= mix(w1(cell) > .74 ? .34 : 1.12, .95, smoothstep(.05, .2, length(fwidth(p)))); // many almost black bricks (photo 180)' : ''}
            ${kind === 'tile' ? 'float orange = smoothstep(.55, .66, .6 * w3(p * 1.7 + 11.) + .4 * w3(p * 5.)); diffuseColor.rgb *= mix(vec3(1.), vec3(2., 1.55, 1.15), orange);' : ''}
            ${/^calcada/.test(kind) ? 'diffuseColor.rgb *= 1. - .34 * smoothstep(.6, .78, w3(p * 1.4 + 31.)) * w3(p * .21 + 5.);' : ''}
            diffuseColor.rgb *= (1. + ${(2 * wear[0]).toFixed(3)} * c) * (1. - ${wear[1].toFixed(3)} * runs) * (1. + ${(2 * wear[2]).toFixed(3)} * t * vec3(1., 0., -1.)); }`,
        );
    };
    if (kind === 'clear') Object.assign(m, { transparent: true, opacity: 0.72, depthWrite: false }); // the museum's glass: dark, the lit room shows
    if (kind === 'bulb') m.emissive.setRGB(1.6, 1.45, 1.2);
    if (kind === 'basalt') Object.assign(m, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }); // the dark lines lie on the paving: no dashes from afar
    m.needsUpdate = true; // the walk hands materials over ready made
    for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 16;
    return m;
  }
  // Trees and shrubs (green.py): every kind once, copies dealt out between the near and the light version after each 4 m of walking, as in Cais do Sodré.
  async function loadGreen() {
    const [file, stands] = await Promise.all([open('green.glb'), fetch(`${base}green.json`).then((r) => r.json())]),
      places = {}, // shrubs by squares of 40 m, so that only the beds in view are drawn
      all = new THREE.Group(),
      levels = {},
      up = new THREE.Vector3(0, 1, 0),
      at = new THREE.Matrix4(),
      size = new THREE.Vector3();
    for (const kind in stands) for (const p of stands[kind]) (places[stands[kind].length < 50 ? kind : `${kind} ${Math.floor(p[0] / 40)} ${Math.floor(p[1] / 40)}`] ??= []).push(p);
    file.updateMatrixWorld(true); // green.py stores short numbers: place and size of each mesh are on its node
    file.traverse((o) => {
      const [, name, level] = /^([a-z]+)_(near|mid)_/.exec(o.name) ?? [];
      if (!o.isMesh || !name) return;
      for (const kind of Object.keys(places).filter((k) => k.split(' ')[0] === name)) {
      const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length);
      many.userData.node = o.matrixWorld;
      Object.assign(many, { name: o.name, castShadow: level === 'near' || stands[name].length < 50, receiveShadow: true, frustumCulled: true });
      ((levels[kind] ??= { near: [], mid: [] })[level]).push(many);
      all.add(many);
      }
    });
    const spots = Object.entries(places).map(([kind, l]) => [kind, l.map(([x, y, z, turn, size]) => new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(up, (turn * Math.PI) / 180), new THREE.Vector3(size, size, size)))]);
    let last;
    all.deal = (eye) => {
      if (last && Math.hypot(eye.x - last.x, eye.z - last.z) < 2) return;
      last = { x: eye.x, z: eye.z };
      for (const [kind, l] of spots) {
        const n = { near: 0, mid: 0 };
        for (const m of l) {
          const away = Math.hypot(m.elements[12] - eye.x, m.elements[14] - eye.z);
          const grown = Math.min(1, ((LOW[kind.split(' ')[0]] ?? Infinity) - away) / GROW);
          if (grown <= 0) continue;
          const level = levels[kind].near.length && away < TREE ? 'near' : 'mid';
          for (const o of levels[kind][level]) o.setMatrixAt(n[level], at.copy(m).scale(size.setScalar(grown)).multiply(o.userData.node));
          n[level]++;
        }
        for (const level in n) for (const o of levels[kind][level]) [o.count, o.instanceMatrix.needsUpdate, o.boundingSphere] = [n[level], true, null];
      }
    };
    all.name = 'maat near green';
    all.file = file;
    all.visible = !kit; // a place shows everything at once, when all of it is there
    near.pieces.green = all;
    scene.add(all);
  }
  async function load(name) {
    if (name === 'green') return loadGreen();
    const piece = await open(`${name}.glb`);
    piece.name = `maat near ${name}`;
    piece.updateMatrixWorld(true);
    const ours = new Map(); // one patched material for all meshes that share it
    piece.traverse((o) => {
      if (!o.isMesh) return;
      if (!ours.has(o.material)) ours.set(o.material, material(o.material));
      o.castShadow = !/calcada|rock|wet|grass/.test(o.material.name);
      o.receiveShadow = true;
      if (/tiles|reveal/.test(o.material.name)) fine.push([o, new THREE.Box3().setFromObject(o)]);
    });
    piece.visible = !kit;
    near.pieces[name] = piece;
    scene.add(piece);
  }
  return near;
}
