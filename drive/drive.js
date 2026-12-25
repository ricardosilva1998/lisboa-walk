// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Mégane in a three.js scene: model, shadow, cameras, instruments, getting in and out. Any page can use it:
//   const drive = await addDrive({ scene, camera, renderer, toSun, ground, solid, sight, inSun, river, nameAt, walker, cull });
//   drive.place(x, y, heading);  then drive.each(now) once per frame, before the camera's matrices are worked out
// ground, solid, sight, inSun: see city.js. walker: { at() → [x, y], stand(x, y, z, heading) } the page's own walking; it gets the camera back when the driver gets out.
// press(): what E does, when the page has one key E for all vehicles (app/enter.js): then the car shows no "E Drive" and hears no E of its own, the page asks offer() and ask()
// cull(camera): if the page hides what its camera does not see, this shows what another camera sees
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { createCar } from './car.js';
import { driverInput } from './input.js';
import { carSound } from './sound.js';
import { wayBack } from './city.js';
import { dials, instruments, route } from './hud.js';
import { dent, mend } from './dent.js';

const { abs, min, max, exp, hypot, sin, cos, atan2, asin, PI } = Math,
  clamp = (v, a, b) => min(b, max(a, v)),
  ease = (rate, dt) => 1 - exp(-rate * dt), // the same movement at 60 and 144 pictures a second
  wrap = (a) => a - 2 * PI * Math.round(a / (2 * PI)),
  VIEWS = ['chase', 'seat', 'bonnet'],
  PARK = { up: 4, ahead: 0.3, near: 0.45 }, // the camera while backing up to a wall: metres higher, where it looks, and how much closer to the car's middle. Worked out so that the whole car, the foot of the wall and 2 m of road before the nose are in the picture
  // the two kinds of car file, both by parts/vehicles: names, axes and directions of turning. Everything that depends on the file is here
  FILES = {
    parked: { url: '/parts/vehicles/out/megane.glb', name: (n, l) => `megane_${n}_${l}`, levels: 3, yaw: 0, behind: 0, roll: 1, rim: -1 }, // nose +Z, left +X, origin in the middle between the axles
    driving: { url: '/parts/vehicles/megane.glb', name: (n, l) => (l ? '' : n), levels: 1, yaw: PI, behind: 0.5, roll: -1, rim: 1 }, // nose -Z, left -X, origin between the rear wheels (behind: in wheelbases)
  },
  EYE = { seat: [-0.1, 0.37, 1.21], bonnet: [0.95, 0, 1.32] }; // metres ahead of the middle of the wheelbase, to the left, above the road

export async function addDrive(world) {
  const { scene, camera, renderer, toSun, ground, walker } = world,
    car = createCar({ ground, solid: world.solid, traffic: world.traffic }),
    sound = carSound(),
    hud = instruments(world.hinted),
    { wheelbase, front, cg } = car.data,
    ahead = front * wheelbase - wheelbase / 2;

  // ---------- model
  const root = (await new GLTFLoader().loadAsync(world.model ?? FILES.driving.url)).scene,
    file = root.getObjectByName('body') ? FILES.driving : FILES.parked,
    levels = file.levels > 1 ? [0, 1, 2].map((n) => root.children.filter((o) => o.name.endsWith(`_${n}`))) : [],
    part = (name) => [0, 1, 2].map((n) => file.name(name, n) && root.getObjectByName(file.name(name, n))),
    lamps = {},
    paint = [];
  root.traverse((o) => {
    if (!o.isMesh) return;
    o.receiveShadow = true;
    const m = o.material;
    if (!paint.includes(m)) paint.push(m);
    if (/paint|parts/.test(m.name)) m.side = THREE.DoubleSide; // from the seat you would look through the bonnet at the road
    const lamp = /lamp_(\w+)/.exec(m.name)?.[1];
    if (lamp) lamps[lamp] = m;
  });
  const wheels = ['fl', 'fr', 'rl', 'rr'].map((n) => {
      const turn = part(`wheel_${n}`).filter(Boolean),
        hub = n[0] === 'f' ? part(`steer_${n}`).filter(Boolean) : turn;
      return { turn: turn.map((o) => [o, o.quaternion.clone()]), hub: hub.map((o) => [o, o.position.y]), front: n[0] === 'f' };
    }),
    rim = root.getObjectByName(file.name('steering_wheel', 0));
  const rim0 = rim?.quaternion.clone(),
    fit = new THREE.Matrix4().makeRotationY(file.yaw).setPosition(0, 0, -file.behind * wheelbase);
  // the page's tone curve bleaches bright red to pink and white: coloured lamps go round it
  const red = paint.find((m) => /lens_red/.test(m.name));
  for (const m of [red, lamps.tail, lamps.brake, lamps.indicator_left, lamps.indicator_right]) if (m) m.toneMapped = false;
  red?.emissive?.set(0xff0000);
  for (const m of [lamps.tail, lamps.brake]) if (m) Object.assign(m, { clearcoat: 0, specularIntensity: 0.35 }); // they lie behind the red lens, which takes the glare
  lamps.tail?.color.multiplyScalar(0.3); // so bright red by itself that in the sun it seemed always on
  root.matrixAutoUpdate = false;
  scene.add(root);
  // ---------- what the paint mirrors: the real street round the car, one side of a small cube in each picture while the car moves
  const cube = new THREE.CubeCamera(0.3, 4000, new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType })),
    seen = { side: 0, x: 1e9, y: 0 },
    // each side is painted here first: one broken number (not a number, or endless) in the river's glitter spreads over the whole blurred cube, and paint, lamps and plate turn black
    // in the format of the page's own picture (city/main.js, rt.scene): with another one the graphics card built 30 setups anew at the landing (25 December)
    raw = new THREE.WebGLRenderTarget(256, 256, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(256, 256, THREE.FloatType) }),
    clean = new THREE.Mesh(
      new THREE.PlaneGeometry(2, 2),
      new THREE.ShaderMaterial({
        uniforms: { raw: { value: raw.texture } },
        blending: THREE.NoBlending,
        depthTest: false,
        depthWrite: false,
        toneMapped: false,
        vertexShader: 'void main() { gl_Position = vec4(position.xy, 0., 1.); }',
        // by its bits: graphics cards may take `c == c` for always true
        fragmentShader: `uniform sampler2D raw;
void main() {
  vec3 c = texelFetch(raw, ivec2(gl_FragCoord.xy), 0).rgb;
  gl_FragColor = vec4(any(equal(floatBitsToUint(c) & uvec3(0x7f800000u), uvec3(0x7f800000u))) ? vec3(0.) : c, 1.);
}`,
      }),
    ),
    flat = new THREE.OrthographicCamera(); // a plain Camera cannot be drawn with: with reversed depth three.js calls its updateProjectionMatrix
  clean.frustumCulled = false;
  // the detailed walk blends each picture with the ones before; alpha 2 tells it that this belongs to the car, 9 (as in the fountains) that it changes by itself. See smear.js
  // Only while it moves: the page follows one thing at a time, and beside a passing bus the parked car would look for its past where the bus was, and be jagged
  const mark = { value: 1 },
    moves = (s) => {
      s.uniforms.ownMark = mark;
      s.fragmentShader = 'uniform float ownMark;\n' + s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = ownMark;');
    },
    changes = (s) => (s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 9.;'));
  // the eye is used to the shade, and then a sunlit yellow house over there paints a black door brown and hides the seats behind the panes: a third of the colour is left
  const greyer = (s) => (s.fragmentShader = s.fragmentShader.replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace('return envMapColor.rgb * envMapIntensity;', 'return mix(vec3(dot(envMapColor.rgb, vec3(.2126, .7152, .0722))), envMapColor.rgb, .35) * envMapIntensity;')));
  // nothing in the scene keeps the sun out of the cabin; the roof would. And the blue of the sky and the brown of the street mix in there
  const roofed = (s) =>
    (s.fragmentShader = s.fragmentShader.replace(
      '#include <lights_fragment_end>',
      `#include <lights_fragment_end>
reflectedLight.directDiffuse *= .1;
reflectedLight.directSpecular *= .1;
{ vec3 own = max(diffuseColor.rgb, .001), light = reflectedLight.indirectDiffuse / own;
  reflectedLight.indirectDiffuse = own * mix(vec3(dot(light, vec3(.2126, .7152, .0722))), light, .35); }`,
    ));
  // bare plastic (under the windscreen, sills, grille) is grained; as smooth as the file has it the low sun turns it white
  const grained = (s) => (s.fragmentShader = s.fragmentShader.replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nif (metalnessFactor < .1 && roughnessFactor > .5) roughnessFactor = max(roughnessFactor, .82);'));
  for (const m of paint) {
    if (!m.transparent) m.onBeforeCompile = /inside_/.test(m.name) ? (s) => (moves(s), greyer(s), roofed(s)) : /parts/.test(m.name) ? (s) => (moves(s), grained(s)) : moves;
    else if (/glass/.test(m.name) && m.name !== 'glass_inside') Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, ior: 1.5, onBeforeCompile: greyer }); // three.js would fade what the pane mirrors together with the pane; the file's higher ior made up for that
    if (!('envMap' in m)) continue;
    // a lit screen shows its own light only, or its black turns into a grey card; the pane over it does the mirroring
    if (/screen/.test(m.name)) m.onBeforeCompile = (s) => (moves(s), (s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'outgoingLight = totalEmissiveRadiance;\n#include <opaque_fragment>')));
    if (/lens_red/.test(m.name)) (Object.assign(m, { clearcoat: 0, ior: 1.5, specularIntensity: 0.35, opacity: 0.8 }), m.color.setRGB(0.12, 0.003, 0.004)); // as in the file it lies milky over the lamps, in the shade the grey housing showed through, from the side the paving in it
    m.envMap = cube.renderTarget.texture; // from the start: the page's own sky has another size, and with the change all 15 shaders of the car were made again in one picture, 3 s on a first visit
    // the walk turns fine bumps into roughness (Toksvig in app/shaders.js), whatever normalScale says: metal flakes then lie on the doors as specks of dirt
    if (/paint/.test(m.name)) m.normalMap = null;
    if (/paint/.test(m.name))
      // the black under the lacquer is stored as metal: without this it mirrors like chrome at flat angles, on top of what the lacquer mirrors
      m.onBeforeCompile = (s) => {
        moves(s);
        greyer(s);
        // where a crash folded it (dent.js) the lacquer is scraped off in streaks
        s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float scuff; varying float vScuff; varying vec3 vSkin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvScuff = scuff; vSkin = position;');
        s.fragmentShader = s.fragmentShader
          .replace('#include <common>', `#include <common>
varying float vScuff; varying vec3 vSkin;
float dot2(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float grain(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(dot2(i), dot2(i + vec2(1., 0.)), f.x), mix(dot2(i + vec2(0., 1.)), dot2(i + 1.), f.x), f.y); }`)
          .replace('#include <metalnessmap_fragment>', `#include <metalnessmap_fragment>
float scraped = vScuff > 0. ? smoothstep(.7, .78, grain(vec2(vSkin.x + vSkin.z, vSkin.y * 9.) * 14.) * .55 + grain((vSkin.xy + vSkin.zz) * 60.) * .15 + .25 * min(1., vScuff)) : 0.;
diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.045, .045, .048), scraped); roughnessFactor = mix(roughnessFactor, .62, scraped); metalnessFactor *= 1. - scraped;`);
        // three.js lets the lacquer mirror the sky lamp as well, on top of the real sky
        s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', 'radiance = clearcoatRadiance = vec3(0.);\n#include <lights_fragment_maps>');
        s.fragmentShader = s.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat *= 1. - scraped;\nmaterial.specularF90 *= min(1., 4. * max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b)));');
      };
    m.needsUpdate = true;
  }
  const drawCity = (from) => (world.draw ? world.draw(from) : renderer.render(scene, from)); // the shared scene is more than one
  function mirror(o, early) {
    if (!seen.side) {
      if (!early && (hypot(o[0] - seen.x, o[1] - seen.y) < 0.4 || hypot(camera.position.x - o[0], camera.position.z + o[1]) > 90)) return;
      Object.assign(seen, { x: early ? 1e9 : o[0], y: o[1] }); // early: taken again once somebody is near, by then the houses round it are there
      cube.position.set(o[0], o[2] + 0.9, -o[1]);
      if (cube.coordinateSystem !== renderer.coordinateSystem) ((cube.coordinateSystem = renderer.coordinateSystem), cube.updateCoordinateSystem());
      cube.updateMatrixWorld(true);
    }
    const was = renderer.getRenderTarget(),
      from = cube.children[seen.side];
    root.visible = shadow.visible = false;
    world.cull?.(from); // the page shows only what its own camera sees; it sorts that out again right after this
    renderer.setRenderTarget(raw);
    drawCity(from);
    renderer.setRenderTarget(cube.renderTarget, seen.side);
    renderer.render(clean, flat);
    renderer.setRenderTarget(was);
    root.visible = shadow.visible = true;
    seen.side = (seen.side + 1) % 6;
    if (seen.side) return void (seen.all || scene.environment || mirror(o)); // without a sky of the page's own the first six at once, or the car starts black
    cube.renderTarget.texture.needsPMREMUpdate = true;
    seen.all = true;
  }
  // all six sides before anyone sees the car, one in each picture. A page with a sky of its own calls it before it sends the car to the graphics card, or the car is black for six pictures
  async function reflect(o) {
    for (let i = 0; i < 6; i++) {
      mirror(o, true);
      await new Promise(requestAnimationFrame);
    }
  }

  // ---------- mirrors: from the seat each glass shows what is behind the car, one glass in each picture. Seen from the driver's place an adjusted mirror is a window
  // onto the world from the eye's mirror image, so a camera stands there and its frame is the edge of the glass. Outer glasses are curved: they show more (`wide`)
  const glasses = [];
  let turnOf = 0;
  root.updateMatrixWorld(true);
  root.traverse((o) => {
    const side = o.isMesh && /^mirror_(inside|left|right)$/.exec(o.material.name)?.[1];
    if (!side) return;
    const wide = side === 'inside' ? 1 : 1.4,
      out = new THREE.Vector3(...{ inside: [0, -0.035, -1], left: [0.13, -0.04, -1], right: [-0.2, -0.05, -1] }[side]).normalize(), // where it looks: left, up, forward
      own = new THREE.Matrix4().multiplyMatrices(fit, o.matrixWorld),
      at = o.geometry.attributes.position,
      points = Array.from({ length: at.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(at, i).applyMatrix4(own)),
      middle = new THREE.Box3().setFromPoints(points).getCenter(new THREE.Vector3()),
      from = new THREE.Vector3(EYE.seat[1], EYE.seat[2], EYE.seat[0]),
      n = out.clone().sub(middle.clone().sub(from).normalize()).normalize(),
      behind = from.clone().addScaledVector(n, -2 * from.clone().sub(middle).dot(n)),
      place = new THREE.Matrix4().lookAt(behind, behind.clone().add(n), new THREE.Vector3(0, 1, 0)).setPosition(behind),
      back = place.clone().invert(),
      seenAt = points.map((q) => q.applyMatrix4(back)),
      box = new THREE.Box2().setFromPoints(seenAt.map((q) => new THREE.Vector2(-q.x / q.z, -q.y / q.z))),
      near = Math.max(...seenAt.map((q) => -q.z)) + 0.01,
      size = box.getSize(new THREE.Vector2()),
      mid = box.getCenter(new THREE.Vector2()),
      [w, h] = [(size.x * wide * near) / 2, (size.y * wide * near) / 2],
      cam = new THREE.PerspectiveCamera(),
      pixels = side === 'inside' ? 640 : 400,
      high = Math.round((pixels * size.y) / size.x),
      target = new THREE.WebGLRenderTarget(pixels, high, { type: THREE.HalfFloatType, samples: 4, depthTexture: new THREE.DepthTexture(pixels, high, THREE.FloatType) }); // the same depth format as the page's picture, or the card builds every shader once more
    cam.matrixAutoUpdate = false;
    cam.far = 600;
    // three.js calls this again when the page keeps its depth reversed, and would put an ordinary lens in its place: then our own bonnet stands in the mirror
    cam.updateProjectionMatrix = function () {
      this.projectionMatrix.makePerspective(mid.x * near - w, mid.x * near + w, mid.y * near + h, mid.y * near - h, near, this.far, this.coordinateSystem, this.reversedDepth);
      this.projectionMatrixInverse.copy(this.projectionMatrix).invert();
    };
    cam.updateProjectionMatrix();
    o.geometry = o.geometry.clone();
    o.geometry.setAttribute('uv', new THREE.Float32BufferAttribute(seenAt.flatMap((q) => [(-q.x / q.z - box.min.x) / size.x, (-q.y / q.z - box.min.y) / size.y]), 2));
    if (side !== 'inside') {
      // the glass is flat in the file: from behind it would mirror one single spot of the sky. Bent like a real one, it shows sky, houses and road
      const centre = new THREE.Box3().setFromBufferAttribute(at).getCenter(new THREE.Vector3()),
        no = o.geometry.attributes.normal,
        bent = Array.from({ length: at.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(no, i).addScaledVector(new THREE.Vector3().fromBufferAttribute(at, i).sub(centre), 3).normalize().toArray());
      o.geometry.setAttribute('normal', new THREE.Float32BufferAttribute(bent.flat(), 3));
    }
    // seen from the eye itself the frame of the rear window hides the horizon and every car behind from its lights up: look from 10 cm lower, which nobody sees in the glass
    if (side === 'inside') place.premultiply(new THREE.Matrix4().makeTranslation(0, -0.1, 0));
    o.material.color.setScalar(0.3); // from outside: as bright as in the file the sky in it makes a white disc
    glasses.push({ o, cam, place, target, middle, plain: o.material, live: new THREE.MeshBasicMaterial({ map: target.texture, color: new THREE.Color().setScalar(0.8), side: THREE.DoubleSide }) });
    glasses.at(-1).live.onBeforeCompile = changes;
  });
  const cluster = paint.find((m) => m.name === 'screen_cluster'),
    own = cluster && dials(cluster, THREE),
    screen = paint.find((m) => m.name === 'screen'),
    plan = screen && route(screen, THREE);
  function lookBack() {
    const spot = new THREE.Vector3(),
      seen = glasses.filter((g) => spot.copy(g.middle).applyMatrix4(M).project(camera).z < 1 && abs(spot.x) < 1.25 && abs(spot.y) < 1.25), // only those in the picture, so each comes round sooner
      g = seen[++turnOf % seen.length],
      was = renderer.getRenderTarget();
    if (!g) return;
    g.cam.matrix.multiplyMatrices(M, g.place);
    g.cam.matrixWorldNeedsUpdate = true;
    g.cam.updateMatrixWorld();
    for (const e of glasses) e.o.visible = false;
    world.cull?.(g.cam);
    renderer.setRenderTarget(g.target);
    drawCity(g.cam);
    renderer.setRenderTarget(was);
    for (const e of glasses) e.o.visible = true;
  }

  // ---------- shadow: the city's own shadow map is drawn only now and then, so the moving car brings its own
  const lamp = scene.children.find((o) => o.isDirectionalLight && o.intensity > 0 && o.shadow.map?.depthTexture), // the walk's sun with the map of the houses' shade; /drive/ alone has none
    SPAN = 7,
    ink = new THREE.MeshBasicMaterial({ color: 0xffffff }),
    dark = new THREE.WebGLRenderTarget(256, 256, { depthBuffer: false }),
    sunEye = new THREE.OrthographicCamera(-SPAN / 2, SPAN / 2, SPAN / 2, -SPAN / 2, 0.1, 60),
    shape = new THREE.Scene(),
    copy = root.clone(true),
    CELLS = 18,
    sheet = new THREE.PlaneGeometry(9, 9, CELLS, CELLS).rotateX(-PI / 2),
    base = sheet.attributes.position.array.slice(),
    shadow = new THREE.Mesh(
      sheet,
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        polygonOffset: true,
        polygonOffsetFactor: -2, // towards the eye; three.js turns the sign itself for reversed depth
        polygonOffsetUnits: -2,
        uniforms: { map: { value: dark.texture }, toMap: { value: new THREE.Matrix4() }, toCar: { value: new THREE.Matrix4() }, sun: { value: 1 }, city: { value: null }, toCity: { value: lamp?.shadow.matrix ?? new THREE.Matrix4() }, has: { value: 0 } },
        vertexShader: 'uniform mat4 toMap, toCar; varying vec2 q; varying vec3 c, w; void main() { vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; q = (toMap * p).xy * .5 + .5; c = (toCar * p).xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
        fragmentShader: `uniform sampler2D map, city; uniform mat4 toCity; uniform float sun, has; varying vec2 q; varying vec3 c, w;
          void main() { float s = 0.; for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) s += texture2D(map, q + vec2(i, j) * .0032).r; s /= 25.;
            vec3 h = (toCity * vec4(w, 1.)).xyz; float lit = sun; // where a house already throws its shade there is no sun to take away, looked up for every spot of the ground as parts/vehicles does: asked once for the whole car, it stood without a shadow at the edge of the shade
            if (has > .5 && all(greaterThan(h.xy, vec2(.002))) && all(lessThan(h.xy, vec2(.998)))) { lit = 0.; for (int i = 0; i < 4; i++) lit += step(h.z - .0002, textureLod(city, h.xy + (vec2(i & 1, i >> 1) - .5) * .0016, 0.).r) / 4.; }
            vec2 d = abs(vec2(c.x, c.z + .07)) - vec2(.62, 1.85); float near = 1. - smoothstep(-.25, .55, length(max(d, 0.)) + min(max(d.x, d.y), 0.));
            float tyre = 1. - smoothstep(0., .16, length(max(abs(abs(c.xz) - vec2(.794, 1.335)) - vec2(.07, .06), 0.))); // where the four tyres touch, or the car seems to float
            float under = 1. - (1. - near * .72) * (1. - tyre * .8); gl_FragColor = vec4(vec3(0.), 1. - (1. - under) * (1. - s * lit * .62)); }`,
      }),
    );
  if (levels.length) copy.children.filter((o) => !/_2$/.test(o.name)).forEach((o) => o.removeFromParent());
  const within = []; // what the body hides anyway
  copy.traverse((o) => o.isMesh && (/inside|screen|mirror_/.test(o.material.name) ? within.push(o) : (o.material = ink)));
  within.forEach((o) => o.removeFromParent());
  copy.matrixAutoUpdate = false;
  shape.add(copy);
  shadow.frustumCulled = false;
  shadow.renderOrder = 1;
  scene.add(shadow);

  // ---------- spokes that run together at speed. After the shadow's copy, which does not need them
  const blurs = [];
  if (file === FILES.driving) {
    const c = Object.assign(document.createElement('canvas'), { width: 256, height: 256 }),
      g = c.getContext('2d'),
      ring = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    // what a turning rim looks like on average: hub and lip bright, between the spokes the dark behind them. By eye after the rim standing still
    for (const [r, v] of [[0.14, 120], [0.3, 104], [0.42, 78], [0.7, 66], [0.86, 80], [0.9, 150], [0.96, 165], [1, 70]]) ring.addColorStop(r, `rgb(${v},${v},${v + 3})`);
    g.fillStyle = ring;
    g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 40; i++) {
      g.strokeStyle = `rgba(${i % 2 ? '255,255,255' : '0,0,0'},.06)`;
      g.beginPath();
      g.arc(128, 128, 20 + i * 2.6, 0, 7);
      g.stroke();
    }
    const map = new THREE.CanvasTexture(c),
      disc = new THREE.RingGeometry(0.034, 0.229, 48);
    map.colorSpace = THREE.SRGBColorSpace;
    wheels.forEach((w, i) => {
      const hub = w.turn[0][0],
        skin = hub.isMesh ? hub : hub.getObjectByProperty('isMesh', true),
        p = skin.geometry.attributes.position,
        out = i % 2 ? 1 : -1; // the file's left is -X
      let face = 0;
      for (let k = 0; k < p.count; k++) if (hypot(p.getY(k), p.getZ(k)) < 0.225) face = max(face, out * p.getX(k));
      const m = new THREE.Mesh(disc, new THREE.MeshStandardMaterial({ map, roughness: 0.5, metalness: 0.35, transparent: true, opacity: 0, depthWrite: false, blending: THREE.CustomBlending, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor })); // alpha stays the car's own mark for the walk's blended picture
      m.rotation.y = (out * PI) / 2;
      m.position.x = out * (face + 0.002);
      m.visible = false;
      hub.add(m);
      blurs.push(m);
    });
  }

  // ---------- state
  let view = 0,
    lit = false,
    blink = 0, // indicators: 1 left, -1 right
    turned = false,
    leaving = false, // or the pedals that are down since before E
    before = null,
    inside = false,
    ready = false,
    asleep = 0,
    sunny = 1,
    sunnyNow = 1,
    frames = 0,
    fresh = false, // just got in, or another view
    bad = 0,
    aboard = 0, // seconds since E
    rests = 0, // seconds it has stood without a pedal
    nameNow = '',
    fovBefore = camera.fov;
  const eye = { yaw: 0, pitch: 0, roll: 0, z: 0, slope: 0, far: 5.4, push: 0, fov: 55, turnX: 0, turnY: 0, glance: 0, idle: 9, lean: 0, park: 0, swing: 0, aim: 0 },
    glance = { seat: { ahead: 0, left: 1.1, right: -1.1, back: -2.85 }, chase: { ahead: 0, left: 1.4, right: -1.4, back: PI } }, // Q, F, B while held
    way = wayBack(world),
    v3 = (x, y, z) => new THREE.Vector3(x, z, -y),
    M = new THREE.Matrix4(),
    Q = new THREE.Quaternion(),
    X = new THREE.Vector3(1, 0, 0),
    Z1 = new THREE.Vector3(0, 0, 1);
  // before driverInput, which keeps its keys to itself
  for (const type of ['keydown', 'pointerdown']) addEventListener(type, () => inside && !document.hidden && sound.start(), true);
  document.addEventListener('visibilitychange', () => inside && (document.hidden ? sound.stop() : sound.start()));
  const input = driverInput({
    camera: () => {
      view = (view + 1) % VIEWS.length;
      snap();
    },
    lights: () => (lit = !lit),
    left: () => ((blink = blink === 1 ? 0 : 1), (turned = false)),
    right: () => ((blink = blink === -1 ? 0 : -1), (turned = false)),
    stability: () => {
      car.stability = !car.stability;
      hud.say(car.stability ? 'Stability control on' : 'Stability control off');
    },
    leave: world.press ?? (() => (inside ? ask() : beside() && !busy() && enter())),
    rescue: () => rescue('Back on the road'),
  }, !!world.press);
  const ask = () => (leaving = !leaving); // brakes first, see each(); once more takes it back
  function snap() {
    // a new view starts where it belongs, it does not fly there
    fresh = true;
    const [f] = car.axes();
    Object.assign(eye, { yaw: car.heading(), pitch: asin(f[2]), roll: 0, z: car.p[2], slope: f[2], far: null, push: 0, turnX: 0, turnY: 0, lean: 0, swing: 0, aim: 0 });
  }
  function enter() {
    if (inside || !ready) return false;
    inside = true;
    aboard = rests = 0;
    input.active = true;
    fovBefore = camera.fov;
    asleep = 0;
    snap();
    sound.start();
    hud.show(true);
    world.onEnter?.();
    return true;
  }
  function leave() {
    if (!inside) return;
    leaving = false;
    if (abs(car.speed) > 1) return void (leaving = true); // brakes first, see each()
    const [spot] = sides();
    if (!spot) return void hud.say('No room to get out');
    inside = false;
    input.active = false;
    camera.fov = fovBefore;
    camera.near = near0;
    dress('chase');
    blink = 0;
    car.holding = true;
    hud.show(false);
    sound.stop();
    walker.stand(...spot, car.heading());
    world.onLeave?.();
  }
  // where somebody can stand beside the car, [x, y, z]: driver's door, other door, behind, in front
  function sides() {
    const [f, l] = car.axes();
    return [
      [0.1, 1.55],
      [0.1, -1.55],
      [-3, 0],
      [3.2, 0],
    ]
      .map(([a, b]) => [car.p[0] + f[0] * a + l[0] * b, car.p[1] + f[1] * a + l[1] * b])
      .map(([x, y]) => [x, y, ground(x, y, car.p[2] + 0.6)?.z])
      .filter(([x, y, z]) => z !== undefined && abs(z - (car.p[2] - cg)) < 0.8 && world.sight(car.p[0], car.p[1], x + (x - car.p[0]) * 0.3, y + (y - car.p[1]) * 0.3, car.p[2] + 0.4) === 1 && open(x, y));
  }
  // for app/enter.js: the free side nearest to somebody at x, y, z
  function offer(...at) {
    if (inside || !ready || !beside(at)) return null;
    const far = ([x, y]) => hypot(x - at[0], y - at[1]),
      [door] = sides().sort((a, b) => far(a) - far(b));
    // right beside the car one's own feet will do: its middle can lie in a wall, and E let out there but not in again
    const here = away(at) < 1 && abs(at[2] - (car.p[2] - cg)) < 0.8 && world.sight(at[0], at[1], ...edge(at), at[2] + 0.4) === 1;
    return door ? { door: here ? at : door, at: edge(at), far: away(at), line: [{ key: 'E', text: 'Drive' }], go: enter } : null;
  }
  // no pole and no other car in that place. Walls: sight
  const open = (x, y) =>
    world.solid(x, y, 0.4).every((o) => {
      if (o.nx !== undefined) return true;
      const [dx, dy] = [x - o.x, y - o.y];
      return o.r !== undefined ? hypot(dx, dy) > o.r + 0.3 : abs(dx * cos(o.h) + dy * sin(o.h)) > o.l + 0.3 || abs(dy * cos(o.h) - dx * sin(o.h)) > o.w + 0.3;
    });
  const busy = () => !!(document.querySelector('dialog[open]') || document.activeElement?.shadowRoot?.querySelector('dialog[open]')); // the list of places or the menu is open
  const near0 = camera.near;
  addEventListener(
    'keydown',
    (e) => {
      if (world.press || inside || !ready || e.code !== 'KeyE' || e.repeat || e.metaKey || e.ctrlKey || e.altKey || !beside() || busy()) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      enter();
    },
    true,
  );
  // the point of its outline nearest to somebody, and how many metres that is, also in front and behind
  const edge = (at) => {
    const h = car.heading(),
      [x, y] = [car.p[0] - ahead * cos(h), car.p[1] - ahead * sin(h)],
      [dx, dy] = [at[0] - x, at[1] - y],
      a = clamp(dx * cos(h) + dy * sin(h), -2.2, 2.2),
      b = clamp(dy * cos(h) - dx * sin(h), -0.9, 0.9);
    return [x + a * cos(h) - b * sin(h), y + a * sin(h) + b * cos(h)];
  };
  const away = (at) => {
    if (!at || abs((at[2] ?? car.p[2]) - car.p[2]) > 2.5) return Infinity; // not from under a bridge
    const [x, y] = edge(at);
    return hypot(at[0] - x, at[1] - y);
  };
  const beside = (at = walker.at?.()) => away(at) < 3;
  function aside() {
    // nobody walks through the car: out to the nearest side
    const at = walker.at?.();
    if (!at || at[2] === undefined || abs(at[2] - car.p[2]) > 1.5) return;
    const h = car.heading(),
      [dx, dy] = [at[0] - car.p[0] + ahead * cos(h), at[1] - car.p[1] + ahead * sin(h)],
      a = dx * cos(h) + dy * sin(h),
      b = dy * cos(h) - dx * sin(h),
      long = 2.45 - abs(a),
      wide = 1.2 - abs(b);
    if (long <= 0 || wide <= 0) return;
    // not into a wall that stands close to that side, nor to where one cannot get away from: the next nearest side then
    const ways = [[a, 1.2], [a, -1.2], [2.45, b], [-2.45, b]]
        .sort((p, q) => hypot(p[0] - a, p[1] - b) - hypot(q[0] - a, q[1] - b))
        .map(([A, B]) => [(A - a) * cos(h) - (B - b) * sin(h), (A - a) * sin(h) + (B - b) * cos(h)]),
      [x, y] = ways.find(([x, y]) => {
        const s = 1 + 0.3 / hypot(x, y); // room for the shoulders
        return world.sight(at[0], at[1], at[0] + x * s, at[1] + y * s, at[2] + 0.4) === 1;
      }) ?? ways[0];
    camera.position.x += x;
    camera.position.z -= y;
  }
  document.addEventListener('mousemove', (e) => {
    if (!inside || (document.pointerLockElement !== renderer.domElement && !(e.buttons & 1 && e.target === renderer.domElement))) return;
    look(e.movementX * 0.0022, e.movementY * 0.0018);
  });
  function look(x, y) {
    eye.turnX = clamp(eye.turnX - x, view ? -2.4 : -PI, view ? 2.4 : PI);
    eye.turnY = clamp(eye.turnY - y, -0.6, 0.5);
    eye.idle = 0;
  }
  function rescue(why) {
    if (!way.back(car)) return;
    mend(root); // back on the road is also: as good as new
    if (inside) input.active = true; // a pedal still down from before does not drive off
    snap();
    hud.fade();
    if (why) hud.say(why);
  }

  // ---------- each picture
  function stand() {
    // the model where the physics say
    const v = car.view,
      q = v.q,
      [f, l, u] = axesOf(q),
      o = v.p.map((p, i) => p - f[i] * ahead - u[i] * (cg - 0.008));
    M.makeBasis(v3(...l), v3(...u), v3(...f)).setPosition(v3(...o));
    root.matrix.multiplyMatrices(M, fit);
    root.matrixWorldNeedsUpdate = true;
    v.wheels.forEach((w, i) => {
      const k = car.wheels[i],
        m = wheels[i],
        lift = k.rest + cg + w.s + 0.008;
      for (const [o] of m.hub) {
        o.position.y = lift;
        if (m.front) o.rotation.y = w.steer;
      }
      Q.setFromAxisAngle(X, file.roll * (w.angle % (2 * PI)));
      for (const [o, q0] of m.turn) o.quaternion.copy(q0).premultiply(Q);
      if (blurs[i]) blurs[i].visible = (blurs[i].material.opacity = 0.92 * clamp((abs(k.spin) - 14) / 18, 0, 1)) > 0; // from 16 km/h on, all of it at 36
    });
    if (rim) rim.quaternion.copy(rim0).multiply(Q.setFromAxisAngle(Z1, file.rim * v.steer * 15.5));
    const away = hypot(camera.position.x - o[0], camera.position.y - o[2], camera.position.z + o[1]),
      n = away < 28 || inside ? 0 : away < 90 ? 1 : 2;
    levels.forEach((list, i) => list.forEach((x) => (x.visible = i === n)));
    return { f, l, u, o };
  }
  const axesOf = ([x, y, z, w]) => [
    [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
    [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
    [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)],
  ];
  let laid = '';
  function cast({ o }) {
    const s = toSun,
      cx = o[0] - s[0] * 0.8,
      cy = o[1] - s[1] * 0.8;
    shadow.visible = hypot(camera.position.x - cx, camera.position.z + cy) < 260;
    if (!shadow.visible) return;
    const { sun, city, has } = shadow.material.uniforms;
    sun.value = sunnyNow;
    city.value = lamp?.shadow.map?.depthTexture ?? null;
    has.value = city.value ? 1 : 0;
    // standing still it lies as it lay; now and then anew, because the ground under it can change when a place opens
    const lies = M.elements.join();
    if (lies === laid && frames % 60) return;
    laid = lies;
    const p = sheet.attributes.position,
      a = p.array;
    for (let i = 0; i < a.length; i += 3) {
      const g = ground(cx + base[i], cy - base[i + 2], o[2] + 0.8);
      a[i] = base[i];
      a[i + 1] = g ? g.z + 0.015 : o[2] - 1;
      a[i + 2] = base[i + 2];
    }
    // beside a kerb the sheet goes over its edge instead of through it, or a bright strip stays on top
    const low = a.slice(),
      row = 3 * (CELLS + 1);
    for (let i = 1; i < a.length; i += 3) for (const j of [i - 3, i + 3, i - row, i + row]) if (low[j] > low[i] + 0.04 && low[j] < low[i] + 0.3) a[i] = max(a[i], low[j]);
    p.needsUpdate = true;
    shadow.position.set(cx, 0, -cy);
    copy.matrix.copy(root.matrix);
    copy.matrixWorldNeedsUpdate = true;
    const mid = v3(...o).setY(o[2] + 0.6);
    sunEye.position.copy(mid).addScaledVector(v3(...s), 20);
    sunEye.lookAt(mid);
    sunEye.updateMatrixWorld();
    const u = shadow.material.uniforms;
    u.toMap.value.multiplyMatrices(sunEye.projectionMatrix, sunEye.matrixWorldInverse);
    u.toCar.value.copy(M).invert(); // not the file's own origin, which can lie between the rear wheels
    const was = renderer.getRenderTarget(),
      c = renderer.getClearColor(new THREE.Color()),
      alpha = renderer.getClearAlpha();
    renderer.setRenderTarget(dark);
    renderer.setClearColor(0, 1);
    renderer.clear();
    renderer.render(shape, sunEye);
    renderer.setRenderTarget(was);
    renderer.setClearColor(c, alpha);
  }
  function film(dt, { f, l, o }, look2) {
    // where the picture is taken from
    const mode = VIEWS[view] === 'bonnet' && look2 === 'back' ? 'chase' : VIEWS[view], // from the bonnet one would look into the own car
      speed = abs(car.view.speed),
      heading = atan2(f[1], f[0]);
    eye.idle += dt;
    if (eye.idle > 1.6 && speed > 2) {
      eye.turnX *= exp(-dt * 3);
      eye.turnY *= exp(-dt * 3);
    }
    const to = glance[mode === 'chase' ? 'chase' : 'seat'][look2];
    if (mode !== eye.mode || (mode === 'chase' && to !== eye.glance)) {
      // cut, or the camera flies through houses on its way round
      eye.glance = to;
      eye.far = null;
      if (mode !== eye.mode) Object.assign(eye, { yaw: heading, z: o[2], slope: f[2], push: 0 });
      eye.mode = mode;
    }
    eye.glance = look2 === 'back' || abs(eye.glance) > 2 ? to : eye.glance + (to - eye.glance) * ease(12, dt);
    const turn = mode === 'chase' ? eye.turnX + eye.glance : clamp(eye.turnX + eye.glance, -2.9, 2.6);
    let x, y, z, yaw, pitch, roll;
    if (mode === 'chase') {
      const drift = speed > 3 && car.speed > 0 ? atan2(car.v[1], car.v[0]) : heading;
      eye.yaw += wrap(heading + 0.6 * wrap(drift - heading) - eye.yaw) * ease(2.6 + speed * 0.09, dt);
      eye.slope += (f[2] - eye.slope) * ease(2.2, dt);
      eye.z += (o[2] - eye.z) * ease(9, dt);
      eye.z = clamp(eye.z, o[2] - 0.35, o[2] + 0.35);
      eye.push += (clamp(car.accel[0], -0.8, 0.5) * 0.55 - eye.push) * ease(2.5, dt);
      const want = 5.9 + speed * 0.012 + eye.push,
        up = 1.62 - eye.turnY * 4.5,
        space = (a) => {
          const seen = world.sight(o[0], o[1], o[0] - cos(a) * (want + 0.5), o[1] - sin(a) * (want + 0.5), o[2] + 1.35);
          let far = seen < 1 ? max(0.4, seen * (want + 0.5) - 0.45) : want;
          // some houses have no wall there, or too low a one: nearer, until the camera is out of what is closed to walkers. A mere bench or edge is less than 80 cm deep and may stay under it
          const closed = (px, py) => world.shut?.(px, py) === true;
          while (far > 0.9 && [[0, 0], [0.8, 0], [-0.8, 0], [0, 0.8], [0, -0.8]].every(([p, q]) => closed(o[0] - cos(a) * far + p, o[1] - sin(a) * far + q))) far -= 0.5;
          return far;
        };
      // standing or creeping with a wall or a car where the camera belongs: it goes round to the nearest side that is free
      if (speed > 4 || car.select === 'R' || abs(eye.turnX) > 0.3) eye.aim = 0;
      else if (eye.far === null || frames % 10 === 0) {
        const free = (a) => space(eye.yaw + turn + a) > 4.3;
        if (free(0)) eye.aim = 0;
        else if (!eye.aim || !free(eye.aim)) eye.aim = [0.6, -0.6, 1.1, -1.1, 1.7, -1.7, 2.3, -2.3].find(free) ?? 0;
      }
      eye.swing = eye.far === null ? eye.aim : eye.swing + (eye.aim - eye.swing) * ease(2.5, dt);
      yaw = eye.yaw + turn + eye.swing;
      const dx = -cos(yaw),
        dy = -sin(yaw),
        room = space(yaw);
      eye.far = eye.far === null ? room : min(room + 0.2, eye.far + (room - eye.far) * ease(room < eye.far ? 16 : 1.8, dt)); // smoothly, but never into the wall
      const over = clamp((4 - eye.far) / 1.8, 0, 1); // a wall close behind: look over the roof instead of into the tail
      eye.park += ((car.select === 'R' && look2 === 'ahead' ? min(1, 2 * over) : 0) - eye.park) * ease(4, dt); // backing up to a wall: down on the car like a parking camera, so that its tail and the wall are in the picture and left stays left
      const off = eye.far * (1 - PARK.near * eye.park);
      x = o[0] + dx * off;
      y = o[1] + dy * off;
      z = eye.z + max(0.5 + 1.8 * over, up * (0.55 + (0.45 * eye.far) / 5.9) + 1.15 * over) + PARK.up * eye.park - eye.slope * off * cos(turn);
      const g = ground(x, y, z + 1.5);
      if (g) z = max(z, g.z + 0.45);
      pitch = -atan2(z - (eye.z + 0.98 * (1 - eye.park)), off + (0.4 + 5 * over) * (1 - eye.park) + PARK.ahead * eye.park);
      roll = 0;
    } else {
      const aside = mode === 'seat' && look2 === 'back', // over the right shoulder, the head between the seats
        [a, b, c] = aside ? [EYE.seat[0] + 0.1, 0.06, EYE.seat[2]] : EYE[mode],
        [, , u] = [f, l, axesOf(car.view.q)[2]];
      x = o[0] + f[0] * a + l[0] * b + u[0] * c;
      y = o[1] + f[1] * a + l[1] * b + u[1] * c;
      z = o[2] + f[2] * a + l[2] * b + u[2] * c;
      // the neck takes out most of the shaking: small tilts pass, fast ones do not
      eye.pitch += (asin(f[2]) - eye.pitch) * ease(7, dt);
      eye.roll += (-asin(l[2]) * 0.6 - eye.roll) * ease(6, dt);
      eye.lean += (car.view.steer * 0.35 - eye.lean) * ease(3, dt);
      yaw = heading + turn + (mode === 'seat' ? eye.lean - 0.055 : 0); // a touch to the right, so that the inside mirror is whole in the picture
      // the head sits in the car: nose up is a tilt when looking to the side, and leaning is up or down
      pitch = eye.pitch * cos(turn) - eye.roll * sin(turn) + eye.turnY - (mode === 'seat' ? 0.13 : 0.09);
      roll = eye.roll * cos(turn) + eye.pitch * sin(turn);
    }
    camera.position.set(x, z, -y);
    camera.rotation.set(pitch, yaw - PI / 2, roll, 'YXZ');
    const wide = mode === 'chase' ? 55 : mode === 'seat' ? 66 : 58;
    eye.fov += (wide + min(9, max(0, speed - 12) * 0.28) - eye.fov) * ease(2, dt);
    camera.fov = eye.fov;
    camera.near = mode === 'chase' ? near0 : 0.1; // the detailed walk's picture steps calculate with 0.1
    dress(mode);
  }
  function dress(mode) {
    for (const m of paint) {
      // little sky comes into the cabin, and seen from there the panes are clear
      const cabin = mode === 'seat';
      if (/parts|glass|plate|lens/.test(m.name)) m.envMapIntensity = cabin ? 0.25 : /parts|lens/.test(m.name) ? 0.45 : /glass/.test(m.name) ? 0.6 : 1; // the cube knows no shade under the car: in full it turns tyres and red lenses milky
      if (/paint/.test(m.name)) m.envMapIntensity = mode === 'chase' ? 1 : 0.08; // seen flat along the bonnet the picture's soft tone curve makes black look white
      if (/inside|screen/.test(m.name)) m.envMapIntensity = /screen|glass/.test(m.name) ? 0.03 : /trim|gloss/.test(m.name) ? 1 : /leather|perf/.test(m.name) ? 0.8 - 0.3 * sunnyNow : 0.4 - 0.2 * sunnyNow; // what the cube mirrors is the street, not the cabin: only chrome and gloss parts show it in full
      // The roof keeps the sun out of the old parts. The cabin's plastics against the street as in a real photo from the front seats by day: top of the dashboard about 0.65 to 0.8 of a wall outside
      if (/parts|inside_/.test(m.name)) m.color.copy((m.userData.colour ??= m.color.clone())).multiplyScalar(!cabin || /trim|gloss/.test(m.name) ? 1 : /roof/.test(m.name) ? 5 : /soft/.test(m.name) ? 2.2 : /inside_/.test(m.name) ? 1.5 : 0.45);
      if (/glass/.test(m.name)) m.opacity = (m.userData.opacity ??= m.opacity) * (cabin ? 0.3 : 1);
    }
  }
  function each(now) {
    const dt = before === null ? 0 : clamp((now - before) / 1000, 0, 0.1);
    before = now;
    if (!ready) return;
    frames++;
    let say = null;
    if (inside) {
      say = input.read(dt, car.speed, car.select);
      if (say.look?.[0] || say.look?.[1]) look(say.look[0] * dt * 2.6, say.look[1] * dt * 1.6);
      // a new press on the throttle cancels it; the one from before E does not count
      if (leaving === true) leaving = say.pressed;
      const go = car.select === 'R' ? 'down' : 'up';
      if (say.pressed[go] && leaving && !leaving[go]) leaving = false;
      else if (leaving) leaving = { up: leaving.up && say.pressed.up, down: leaving.down && say.pressed.down };
      if (leaving) Object.assign(say, { throttle: 0, brake: 0.45, gear: car.select }); // as one stops to let somebody out
      car.update(dt, say);
      if (leaving && abs(car.speed) < 0.3) leave();
      // the list of keys has gone and the car stands: how to leave it
      aboard += dt;
      if (abs(car.speed) > 0.3 || say.pressed.up || say.pressed.down) rests = 0;
      else if ((rests += dt) > 1.5 && aboard > 10 && !leaving && (!hud.said || hud.said.key === 'E')) hud.say('Get out', 'E');
      if (inside && car.stuck > 2.5) hud.say('Back on the road', 'R');
      if (inside && car.waits && abs(car.speed) < 0.3 && say.pressed.up) hud.say('Waiting for the traffic');
      // the lever springs back after the bend
      if (blink && car.steer * blink > 0.12) turned = true;
      else if (turned && car.steer * blink < 0.03) ((blink = 0), (turned = false));
    } else if (asleep < 2) {
      car.update(dt, { handbrake: true });
      asleep = hypot(...car.v) < 0.02 ? asleep + dt : 0;
    }
    if (!inside && frames % 4 === 0 && world.traffic?.(car.p[0], car.p[1], 3).length) asleep = 0; // a tram or bus is about to touch it: asleep it would be driven through
    if (frames % 4 === 0) {
      // a place opened here and its floor lies higher than the simple one before it: up with the car, its wheels would find nothing under them and fall through
      const up = ground(car.p[0], car.p[1], car.p[2] + 1)?.z - (car.p[2] - cg);
      if (up > 0.35 && !car.upside()) ((car.p[2] += up), (car.v[2] = 0), (asleep = 0));
    }
    if (dt && inside) {
      // over the quay, off the map or on the roof: back to where it last stood well
      const lost = !ground(car.p[0], car.p[1], car.p[2] + 1),
        wet = car.p[2] < (world.river ?? -1e9) + 0.3;
      bad = lost || car.upside() || !car.p.every(Number.isFinite) ? bad + dt : 0;
      if (wet || bad > 2.5) {
        rescue(wet && !world.shut?.(car.p[0], car.p[1]) ? 'Out of the river' : 'Back on the road');
        bad = 0;
      }
      if (frames % 10 === 0 && !bad) way.mark(car);
    }
    const pose = stand();
    if (frames % 12 === 0 && (inside || frames < 60)) sunny = world.inSun(pose.o[0], pose.o[1], pose.o[2] + 0.8, toSun) ? 1 : 0;
    sunnyNow += (sunny - sunnyNow) * ease(6, dt);
    mark.value = inside || hypot(...car.v) > 0.05 ? 2 : 1;
    const braking = inside && say.brake > 0.04,
      flash = now % 680 < 340 ? blink : 0; // 88 a minute; the rules allow 60 to 120
    for (const [k, m] of Object.entries(lamps)) {
      const on = { head: lit, day: inside, tail: lit || braking, brake: braking, reverse: inside && car.select === 'R', indicator_left: flash === 1, indicator_right: flash === -1 }[k];
      m.emissive?.set(/tail|brake/.test(k) ? 0xff1408 : /indicator/.test(k) ? 0xff7a00 : 0xfff4e0);
      m.emissiveIntensity = on ? { head: 10, day: 6, tail: braking ? 6 : 4, brake: 6, reverse: 4 }[k] ?? 1.5 : 0;
    }
    if (red) red.emissiveIntensity = braking ? 0.6 : lit ? 0.25 : 0;
    if (inside) {
      film(dt, pose, say.glance);
      if (frames % 15 === 0) nameNow = world.nameAt?.(car.p[0], car.p[1], car.p[2]) || nameNow;
      const figures = { speed: abs(car.view.speed) * 3.6, rpm: car.view.rpm, torque: car.torque / 240, power: (car.torque * car.view.rpm) / 9549 / 103, gear: car.select === 'D' ? String(car.gear) : car.select, manual: car.manual > 0, esc: car.esc, abs: car.abs, off: !car.stability, lit, held: car.holding, left: flash === 1, right: flash === -1, street: nameNow };
      hud.draw(figures);
      hud.inCar(!!own && VIEWS[view] === 'seat');
      if (own && VIEWS[view] === 'seat') own(figures);
      if (plan && (fresh || (VIEWS[view] === 'seat' && frames % 12 === 0))) plan(car.p[0], car.p[1], car.heading(), nameNow);
      fresh = false;
      sound.update(car, { horn: say.horn, inside: view === 1 });
    } else {
      if (!world.press) hud.near(beside());
      aside();
      input.door();
    }
    if (car.knock) {
      root.updateMatrixWorld(true);
      const { knock } = car,
        base = pose.o[2];
      dent(root, { ...knock, h: car.heading() }, base);
      if (knock.other?.mesh) (knock.other.mesh.updateMatrixWorld(true), dent(knock.other.mesh, { ...knock, nx: -knock.nx, ny: -knock.ny, h: knock.other.h }, base));
      car.knock = null;
    }
    car.hit = car.thump = 0;
    car.scrape *= exp(-dt * 25);
    const seat = inside && VIEWS[view] === 'seat';
    for (const g of glasses) g.o.material = seat ? g.live : g.plain;
    if (seat && glasses.length && frames % 8) lookBack();
    else mirror(pose.o);
    cast(pose);
  }
  return {
    car,
    each,
    enter,
    leave,
    offer,
    ask,
    look,
    rescue,
    reflect,
    eye,
    root,
    sound,
    shadow, // stands in `scene`; a page that paints more scenes on top moves it to the last one
    // for a page that draws all hints itself: what the driver should read now
    get line() {
      const out = abs(car.speed) < 2 && rests < 8 ? [{ key: 'E', text: 'Get out' }] : []; // while it drives, and once read, the line only covers the back of the car
      if (hud.said && hud.said.key !== 'E') out.unshift(hud.said);
      return hud.said && !hud.said.key ? [hud.said] : out.length ? out : null;
    },
    veil: hud.veil, // true: the menu is open, nothing of the car's shows through it
    matrix: root.matrix, // where the car is in the picture, for smear.js
    get inside() {
      return inside;
    },
    get view() {
      return VIEWS[view];
    },
    set view(v) {
      if (!VIEWS.includes(v)) return;
      view = VIEWS.indexOf(v);
      snap();
    },
    place(x, y, heading, top) {
      ready = car.place(x, y, heading, top);
      mend(root);
      dress('chase');
      if (ready) ((asleep = 0), way.start(x, y, heading, car.p[2]), snap());
      return ready;
    },
  };
}
