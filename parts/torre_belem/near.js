// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Torre de Belém from close by, to walk to over the footbridge and round on the shore. Loads when you come within 330 m and then takes the place of the far version; beyond 390 m the far one is back.
//   import { addFarTorreBelem } from '/parts/torre_belem/far.js'; import { addNearTorreBelem } from '/parts/torre_belem/near.js';
//   const near = addNearTorreBelem(scene, await addFarTorreBelem(scene));   and once per frame:  near.follow(camera.position)
//   near.join(far);   far = what openFar() returned: its under() and indoors() then know our bridge, steps, sand, walls and railings too
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

const HEART = new THREE.Vector3(-7087.7, 0, 280.6),
  IN = 330,
  OUT = 390,
  WADE = -10.2; // metres: ankle deep; the river stands at -10
// As a place of the walk (form: parts/sky/NOTES.md, "How a new place plugs in"). floor.json: walls and boulders, written by floors.mjs.
export async function addTorreBelem(scene, kit) {
  const get = async (f) => {
      const r = await fetch(new URL(f, import.meta.url));
      if (!r.ok) throw new Error(`torre_belem/${f} ${r.status}`);
      return r.json();
    },
    [low, exact, { walls, posts }] = await Promise.all([kit.load('torre_belem/far.glb'), kit.load('torre_belem/floor.glb'), get('floor.json')]),
    // one exact floor for the light and the full version, never drawn (lean.mjs): nobody sinks when they change places. The light version's own only counts where nobody walks (roofs)
    floor = kit.floor(exact, /^/, { belem_sand: 'loose', belem_cobble: 'loose' }),
    roofs = kit.floor(low, /^/);
  kit.drop(exact);
  low.traverse((o) => o.isMesh && (o.castShadow = o.receiveShadow = true));
  scene.add(low);
  let near = null,
    loading = null,
    wanted = false;
  const light = () => {
    wanted = false;
    low.visible = true;
    if (near) kit.drop(near.belem);
    near = null;
  };
  return {
    ground: (x, y, top) => floor(x, y, top) ?? roofs(x, y, top),
    walls: walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })),
    posts: posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), // boulders above the knee
    async full() {
      wanted = true;
      if (near) return;
      const n = addNearTorreBelem(scene, low, { kit });
      await (loading ??= n.load().finally(() => (loading = null)));
      if (!n.belem) return;
      if (!wanted) return kit.drop(n.belem); // walked away while it was loading
      near = n;
      low.visible = false;
    },
    light,
    dispose() {
      light();
      kit.drop(low);
    },
  };
}
export function addNearTorreBelem(scene, far, { base = '/parts/torre_belem/', kit = null } = {}) {
  const near = { belem: null, ready: null, follow, join, under, inside, load },
    cells = new Map(), // floors and tops, in squares of 2 m
    rails = new Map(); // railings, in squares of 10 cm: their height
  const cell = (x, y, s) => Math.floor(x / s) * 65536 + Math.floor(y / s);
  function pave(s, slab) {
    // the ground: every slab its own tone wherever the picture repeats, blown sand in the hollows, dirt, and green near the water (photos 34, 99, 156)
    s.uniforms.slab = { value: slab };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSpot;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = (modelMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D slab; varying vec3 vSpot;
      float belemHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float belemNoise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(belemHash(i), belemHash(i + vec2(1., 0.)), f.x), mix(belemHash(i + vec2(0., 1.)), belemHash(i + 1.), f.x), f.y); }`)
      .replace('#include <map_fragment>', `#include <map_fragment>
      {
        vec2 id = textureLod(slab, vMapUv, 0.).rg * 255., cell = floor(vMapUv) + vec2(floor(id.y + .5), 0.), at = mod(vSpot.xz, 1000.), w = fwidth(at);
        float one = belemHash(cell * 7.3 + id.x), two = belemHash(cell * 3.1 + id.x + 40.), near_ = 1. - smoothstep(.10, .45, max(w.x, w.y));
        vec3 tone = vec3(.90 + .20 * two) * mix(vec3(1.02, .99, .95), vec3(.97, 1., 1.03), belemHash(cell + id.x * 1.7));
        tone *= one < .12 ? vec3(.70, .71, .72) : one > .93 ? vec3(1.16) : vec3(1.);
        diffuseColor.rgb *= mix(vec3(.98), tone, near_);
        float big = belemNoise(at * .22), mid = belemNoise(at * 1.1), fine = belemNoise(at * 5.), grit = belemNoise(at * 38.), low = 1. - smoothstep(-8.1, -6.9, vSpot.y);
        float dirt = smoothstep(.50, .82, .55 * big + .35 * mid + .22 * fine);
        diffuseColor.rgb *= mix(vec3(1.), vec3(.70, .67, .60), dirt * .8);
        float hollow = 1. - smoothstep(.05, .13, dot(diffuseColor.rgb, vec3(.33))); // the joints are the darkest
        float sand = smoothstep(.77, .91, .45 * belemNoise(at * .31 + 17.) + .30 * mid + .16 * fine + .10 * grit + .06 * low + .22 * hollow * near_);
        diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.40, .315, .215) * (.62 + .22 * grit + .20 * fine + .34 * mix(.5, belemNoise(at * 170.), 1. - smoothstep(.002, .006, max(w.x, w.y)))), sand * .85);
        float green = (1. - smoothstep(-8.35, -7.86, vSpot.y + .35 * (mid - .5))) * smoothstep(.30, .65, .6 * big + .5 * mid);
        diffuseColor.rgb *= mix(vec3(1.), vec3(.62, .72, .40), .75 * green * (1. - .6 * sand));
      }`);
  }
  function material(m, weather, slabs) {
    // the pages push their shadows a metre or two deeper; ropes and battlements would lie in their own shade
    const shade = (s) => (s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replaceAll('directionalLightShadow.shadowBias', '0.')));
    // three different texts on purpose: three.js tells patched materials apart by the text of the patch, also after the page has copied one
    if (m.name === 'belem_wall') m.onBeforeCompile = (s) => (shade(s), age(s, weather));
    else if (slabs[m.name]) m.onBeforeCompile = (s) => (shade(s), pave(s, slabs[m.name]));
    else m.onBeforeCompile = (s) => shade(s);
    for (const t of [m.map, m.normalMap]) if (t) t.anisotropy = 8;
  }
  function age(s, weather) {
    // five hundred years of weather: every place on the big walls has its own on this sheet (painting.py)
    s.uniforms.weather = { value: weather };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv2; varying vec2 vWeather;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWeather = uv2;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform sampler2D weather; varying vec2 vWeather;')
      .replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb *= 2. * texture2D(weather, vWeather).rgb;');
  }
  async function load() {
    const ids = async (file) => {
      const t = new THREE.DataTexture(new Uint8Array(await (await fetch(file)).arrayBuffer()), 256, 256, THREE.RGFormat);
      t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.needsUpdate = true;
      return t;
    };
    const [belem_steps, belem_floor, weather, rows] = await Promise.all([ids(`${base}tex/steps_id.bin`), ids(`${base}tex/floor_id.bin`), new THREE.TextureLoader().loadAsync(`${base}tex/weather.webp`), fetch(`${base}stones.json`).then((r) => r.json())]);
    weather.flipY = false;
    weather.anisotropy = 8;
    // before the walk prepares it and the graphics card gets it: afterwards everything would be made a second time, in the middle of a step
    const dress = (belem) => {
      belem.updateMatrixWorld(true);
      const seen = new Set();
      belem.traverse((o) => {
        if (!o.isMesh) return;
        if (!seen.has(o.material)) seen.add(o.material), material(o.material, weather, { belem_steps, belem_floor });
        o.receiveShadow = true;
        if (!kit && !loose(o)) floors(o);
      });
      scatter(belem, rows);
    };
    let belem;
    if (kit) belem = await kit.load('torre_belem/part.glb', { dress });
    else dress((belem = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(base + 'part.glb')).scene));
    belem.name = 'torre de belem near';
    // the walk has made everything throw a shadow. Of the loose stones only the large types do (shore.py TYPES): the small ones cost too much
    belem.traverse((o) => o.isMesh && (o.castShadow = !(o.isInstancedMesh ? +o.name.slice(12) > 3 : /sand/.test(o.material.name))));
    near.belem = belem;
    scene.add(belem);
    return near;
  }
  const loose = (o) => /^belem_stone_/.test(o.name) || /^belem_stone_/.test(o.parent?.name ?? '');
  function scatter(belem, rows) {
    // loose stones: copies of a few shapes (shore.py, stones)
    const shapes = new Map(),
      M = new THREE.Matrix4(),
      up = new THREE.Vector3(0, 1, 0),
      tone = new THREE.Color();
    belem.traverse((o) => {
      const n = /^belem_stone_(\d+)/.exec(o.name) ?? /^belem_stone_(\d+)/.exec(o.parent?.name ?? '');
      if (n && o.isMesh) shapes.set(+n[1], o);
    });
    for (const [i, o] of shapes) {
      const mine = rows.filter((r) => r[0] === i),
        many = new THREE.InstancedMesh(o.geometry, o.material, mine.length),
        own = o.matrixWorld.clone(); // unpacks the short numbers of the file
      mine.forEach(([, x, y, z, turn, a, b, c, ...rgb], k) => {
        many.setMatrixAt(k, M.compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(up, turn), new THREE.Vector3(a, c, b)).multiply(own));
        many.setColorAt(k, tone.setRGB(...rgb));
      });
      many.receiveShadow = true;
      many.name = `belem_stone_${i}`;
      o.removeFromParent();
      belem.add(many);
    }
  }
  function floors(o) {
    const at = o.geometry.attributes.position,
      idx = o.geometry.index.array,
      v = new THREE.Vector3(),
      p = [];
    for (let i = 0; i < at.count; i++) p.push(v.fromBufferAttribute(at, i).applyMatrix4(o.matrixWorld).x, -v.z, v.y);
    const rail = /_rail$/.test(o.material.name),
      kind = /_(sand|cobble|rock)$/.test(o.material.name) ? 'loose' : 'calcada';
    for (let i = 0; i < idx.length; i += 3) {
      const [a, b, c] = [3 * idx[i], 3 * idx[i + 1], 3 * idx[i + 2]],
        t = [p[a], p[a + 1], p[a + 2], p[b], p[b + 1], p[b + 2], p[c], p[c + 1], p[c + 2]],
        [ax, ay, az, bx, by, bz, cx, cy, cz] = t;
      if (rail) {
        for (const [ux, uy, uz, wx, wy, wz] of [[ax, ay, az, bx, by, bz], [bx, by, bz, cx, cy, cz], [cx, cy, cz, ax, ay, az]]) {
          const n = Math.ceil(Math.hypot(wx - ux, wy - uy) / 0.05) || 1;
          for (let k = 0; k <= n; k++) rails.set(cell(ux + ((wx - ux) * k) / n, uy + ((wy - uy) * k) / n, 0.1), uz + ((wz - uz) * k) / n);
        }
        continue;
      }
      const d = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax),
        up = d / Math.hypot((by - ay) * (cz - az) - (bz - az) * (cy - ay), (bz - az) * (cx - ax) - (bx - ax) * (cz - az), d);
      if (!(Math.abs(up) > 0.1)) continue;
      if (/_deck$/.test(o.material.name) && d < -1) {
        // the closed sheet 5 cm under the planks: walk on it as if it lay at their height, or feet drop through the gaps
        for (const j of [2, 5, 8]) t[j] += 0.05;
        t.push(d, 1, kind);
      } else t.push(d, up, kind);
      for (let x = Math.floor(Math.min(ax, bx, cx) / 2); x <= Math.max(ax, bx, cx) / 2; x++)
        for (let y = Math.floor(Math.min(ay, by, cy) / 2); y <= Math.max(ay, by, cy) / 2; y++) {
          const k = x * 65536 + y;
          cells.has(k) ? cells.get(k).push(t) : cells.set(k, [t]);
        }
    }
  }
  function* over(x, y) {
    // height and slope of every face over or under this point
    for (const [ax, ay, az, bx, by, bz, cx, cy, cz, d, up, kind] of cells.get(cell(x, y, 2)) ?? []) {
      const v = ((x - ax) * (cy - ay) - (y - ay) * (cx - ax)) / d,
        w = ((bx - ax) * (y - ay) - (by - ay) * (x - ax)) / d;
      if (v > -1e-4 && w > -1e-4 && v + w < 1.0001) yield [az + v * (bz - az) + w * (cz - az), up, kind];
    }
  }
  function under(x, y, top = Infinity) {
    let z = -Infinity,
      kind;
    if (near.belem?.visible) for (const [h, up, k] of over(x, y)) if (up > 0.6 && h <= top && h > z) [z, kind] = [h, k];
    return z > -Infinity ? { z, way: null, name: 'Torre de Belém', kind } : null;
  }
  function inside(x, y, feet) {
    // in the stone (going up from the knee, the first face met is a top), against a railing or in deep water
    if (!near.belem?.visible) return false;
    let z = Infinity,
      top = false,
      floor = -Infinity;
    for (const [h, up] of over(x, y)) {
      if (h > feet + 0.6 && h < z) [z, top] = [h, up > 0];
      if (up > 0.6 && h <= feet + 0.6 && h > floor) floor = h;
    }
    return top || (floor > -Infinity && floor < WADE) || Math.abs((rails.get(cell(x, y, 0.1)) ?? Infinity) - feet - 0.6) < 1;
  }
  function join(city) {
    const { under: ground, indoors } = city;
    city.under = (x, y, top) => {
      const a = ground(x, y, top),
        b = under(x, y, top);
      return b && (!a || b.z > a.z) ? b : a;
    };
    city.indoors = (x, y, feet) => indoors(x, y, feet) || inside(x, y, feet);
  }
  function follow(eye) {
    const d = Math.hypot(eye.x - HEART.x, eye.z - HEART.z);
    if (d < IN) near.ready ??= load().catch((e) => (console.error('torre de belem near:', e), null));
    if (!near.belem) return;
    near.belem.visible = d < (near.belem.visible ? OUT : IN);
    far.visible = !near.belem.visible;
  }
  return near;
}
