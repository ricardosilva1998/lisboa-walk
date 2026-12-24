// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Swaps the river of the simple city for water.js and adds the four test views. Only for looking; no page needs this file.
import * as THREE from 'three';
const query = new URLSearchParams(location.search),
  old = query.has('old');
const { addRiver } = old ? {} : await import('./water.js'); // before the city, for the wet band
await import('/far/main.js');
const { far, scene, camera, renderer } = window.far,
  there = scene.getObjectByName('river'), // on the page of Praca do Comercio with its real steps: check.mjs --real
  was = scene.children.find((o) => o.geometry?.type === 'CircleGeometry' && o.material.isShaderMaterial),
  sky = scene.children.find((o) => o.material?.uniforms?.clouds),
  B = (x, y, z) => new THREE.Vector3(x, z, -y);

// Stand-in for the Cais das Colunas until Praca do Comercio brings the real one: slope of steps, two columns with a ball
if (!there) {
  const stone = new THREE.MeshLambertMaterial({ color: 0xb5ab95 }),
    steps = new THREE.Group();
  // treads of 0.5 m with 0.147 of fall per metre down to the water, then a gentle slope below it, as proposed for the real ones
  const line = [];
  for (let i = 0; i < 23; i++) line.push([-871 - i / 2, -8.45 - i * 0.0735], [-871.5 - i / 2, -8.45 - i * 0.0735]);
  line.push([-896, -10.62], [-896, -12.5]);
  const q = [];
  for (let i = 1; i < line.length; i++) {
    const [[y0, z0], [y1, z1]] = [line[i - 1], line[i]],
      a = B(-1, y0, z0),
      b = B(43, y0, z0),
      c = B(43, y1, z1),
      d = B(-1, y1, z1);
    for (const v of [a, d, c, a, c, b]) q.push(v.x, v.y, v.z);
  }
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(q, 3));
  g.computeVertexNormals();
  steps.add(new THREE.Mesh(g, stone));
  for (const x of [15.5, 26.5]) {
    const c = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.68, 6.6, 24), stone),
      b = new THREE.Mesh(new THREE.SphereGeometry(0.52, 24, 16), stone);
    c.position.copy(B(x, -890.5, -8.4));
    b.position.copy(B(x, -890.5, -4.65));
    steps.add(c, b);
  }
  for (const m of steps.children) m.castShadow = true; // no shadow on them: at this grazing sun the big shadow map only gives dots
  steps.name = 'stand-in steps';
  scene.add(steps);
}
const river = there ? there : old ? was : addRiver(scene, { level: -10, toSun: sky.material.uniforms.toSun.value, sky, cull: far.cull });
if (query.get('view')?.startsWith('docas')) await (await import('/parts/docas/far.js')).addFarDocas(scene);
if (!old && was) scene.remove(was);

const VIEWS = {
  // place, looking at, degrees from bottom to top, the photos it stands beside
  shore: [[-4038, -537, -5.2], [-3951, -1400, 24], 52], // skyline 105
  shore2: [[-3909, -549, -5.4], [-3985, -1545, -4], 58], // 107
  under: [[-3812, -585, -5.4], [-3951, -1545, 15], 60], // 17, 201
  quay: [[-4374, -509, -5.4], [-4140, -740, -14], 52], // 402
  above: [[-3835, -2757, 101], [-3905, -1500, -52], 52], // 48
  deck: [[-3846, -2831, 183], [-3890, -1500, 20], 40], // 407
  bridge: [[-3962, -1500, 78], [-3300, -1350, -10], 55],
  steps: [[21, -871, -6.8], [21, -900, -9.6], 50], // 538
  steps2: [[21, -878, -7.9], [22, -900, -9.9], 60], // 565
  back: [[21, -835, -5.6], [21, -880, -8.4], 35], // the columns from further back, as usability stood
  cais: [[21, -848, -6.7], [21, -880, -9.4], 50], // 538, the real steps
  cais2: [[21, -855, -7.7], [21.5, -873, -9.7], 60], // 565
  wall: [[-60, -826, -5.4], [-90, -834, -10], 55], // the river wall close up
  air: [[650, -2100, 1000], [-1250, -100, 0], 55], // the menu
  line: [[394, -1581, 331], [220, -870, 226], 53], // the start screen's side: no straight line across the water at y -1024, the last tile of the far ground
  out: [[21, -846, -5.2], [150, -1400, -12], 55], // from the square's river edge over the same place, at eye height
  line2: [[620, -2250, 480], [220, -870, 0], 45], // the same from further off: here the coarse sheet is the ground everywhere (beyond 950 m)
  plane: [[-5600, -900, 700], [-3900, -2300, 0], 45], // 132
  feet: [[-3000, -1000, 300], [-3850, -900, 40], 50], // tower feet from the air, parts/bridge/shots/16
  foot: [[-3790, -1000, 25], [-3878, -1044, -10], 50],
  sodre: [[-300, -812, -4.6], [-335, -838, -10], 55], // the river steps of Cais do Sodre
  sodre2: [[-250, -829, -6.4], [-275, -838, -10], 55],
  beach: [[-95, -815, -5.6], [-125, -842, -10], 55], // west of the Cais das Colunas
  beach2: [[-40, -828, -6.4], [-60, -848, -10], 55],
  maat: [[-5290, -415, -3.4], [-5245, -458, -9], 55], // three old jetties
  ccb: [[-6100, -228, -3], [-6120, -150, -9], 65], // low garden inland: no tide marks
  beds: [[-5255, -400, -5.5], [-5255, -355, -9], 60], // the same at the MAAT
  dock: [[-338, -680, -4], [-338, -740, -9], 60], // dry dock
  rossio: [[-20, -40, 1.7], [0, 60, 6], 55],
  metro: [[-30, -60, 3], [-45, -80, -2], 60],
  augusta: [[5, -200, 1.7], [22, -560, 6], 55],
  docas: [[-3560, -470, -5], [-3700, -520, -10], 60], // Docas de Santo Amaro, the basin behind its quay
  docas_air: [[-3420, -760, 90], [-3660, -500, -10], 50],
  belem: [[-6010, -236, -4.8], [-5960, -340, -10], 60], // Doca de Belém from its north quay
  alcantara: [[-2700, -440, -4.8], [-2900, -545, -10], 60], // Doca de Alcântara from its north quay
  // parts/quay/ and parts/quay_east/ at eye height, west to east
  q_west: [[100, -819, -5.2], [109, -880, -8], 60],
  q_ferry: [[150, -915, -5.4], [230, -945, -8.6], 60],
  q_bank: [[365, -958, -6.5], [335, -908, -8], 60],
  q_dock: [[415, -834, -5.2], [520, -885, -8], 60],
  q_mole: [[470, -891, -5.5], [590, -830, -8.5], 60],
  q_cruise: [[745, -878.5, -5.1], [860, -849, -8], 60],
  q_beam: [[770, -905, -8], [850, -848, -8.2], 55],
  q_apolonia: [[1612, -426, -5], [1650, -372, -8], 60],
  q_dock2: [[866, -716, -5.2], [880, -775, -10.5], 65], // dock beside the cruise terminal, with --walk --places terreiro_do_trigo
  // streets of Martim Moniz: no water in sight, so no mirror picture may be drawn (--walk --places martim_moniz)
  bel_bank: [[-5440, -427, -4.8], [-5560, -424, -6], 53], // the riverside session's cameras, with --walk --places belem_river
  bel_pier: [[-5515, -419, -5.2], [-5550, -442, -8], 53],
  bel_dock: [[-5912, -290, -4.9], [-5970, -300, -8], 53],
  bel_mole: [[-5985, -376, -4.9], [-5850, -390, -7], 53],
  // far from the water: no mirror from 600 m on, every third picture from 150 m on
  s_rossio: [[36, -111, 1.7], [24, -560, 3], 50],
  s_augusta: [[32, -330, null], [24, -800, -3], 50],
  s_arch: [[27, -598, null], [21, -860, -6], 50],
  s_square: [[62, -648, null], [30, -880, -9], 50],
  s_near: [[30, -770, null], [20, -900, -10], 50], // about 30 m inland of the shore's line
  s_near2: [[-20, -740, null], [60, -900, -10], 50],
  v_castle: [[433, -150, 83.44], [250, -1000, -10], 50], // null: eye height above the ground there
  v_castle2: [[424, -346, 78.65], [180, -900, -10], 50], // the viewpoint over the city, Praça de Armas
  v_tower: [[477, -112.56, 96.07], [300, -900, -10], 50], // on top of the castle
  s_middle: [[62, -725, null], [30, -900, -9], 50], // the middle of Terreiro do Paço
  v_catarina: [[-839, -233, 36.3], [-760, -900, -10], 50],
  v_flight: [[330, -1250, 210], [60, -500, 0], 55], // on the way down from the menu
  v_ferry: [[150, -1250, -6], [40, -780, 0], 45],
  mm1: [[330, 150, 7], [322, 235, 20], 46],
  mm2: [[363, 203, 8.6], [440, 212, 11], 50],
  mm3: [[327, 108, 5.8], [369, 70, 14], 44],
  mm4: [[372, 88, 6], [420, 145, 9], 53],
  q_air: [[440, -1090, 110], [440, -860, -8], 60],
  f_quay: [[-520, -808, -5.4], [-600, -835, -9], 55], // the focus stretch, west to east, at eye height: Cais do Sodre
  f_naus: [[-300, -815, -5.2], [-360, -850, -9.5], 55], // steps of Ribeira das Naus
  f_caldeirinha: [[-150, -812, -5.2], [-152, -760, -8.5], 60],
  f_station: [[104, -880, -5.1], [130, -960, -9.5], 55], // beside the ferry station Sul e Sueste
  // --walk --places quay,quay_east,sul_sueste: cameras of parts/quay/cams.json
  // Praca da Figueira, looking west: no water to be seen, so mirror must be 0
  fig1: [[160, -25, 1.9], [60, -25, 3], 60],
  fig2: [[118, -52, 1.9], [20, -52, 3], 60],
  w_gate: [[596, -807.5, -5.05], [632, -850, -8.2], 40],
  w_jetty: [[560, -845, -5], [585, -868, -8.5], 55],
  w_dock: [[415, -834, -5.2], [520, -885, -8], 46],
  w_mole: [[470, -891, -5.5], [590, -830, -8.5], 46],
  w_bank: [[365, -958, -6.5], [335, -908, -8], 46],
  w_west: [[100, -819, -5.2], [109, -880, -8], 46],
  f_marinha: [[470, -826, -5.1], [560, -870, -9], 55], // Doca da Marinha, its north quay
  f_cruise: [[900, -828, -5.1], [1050, -800, -9], 55],
  f_apolonia: [[1850, -278, -5.1], [1990, -230, -9], 55],
  f_air: [[500, -1250, 260], [700, -700, -10], 55],
  r5_sun: [[-3970, -1500, 78], [-5500, -2150, -10], 55], // fifth review, from here
  r5_down: [[-3970, -1500, 78], [-4060, -1530, -10], 55],
  r5_east: [[-3930, -1500, 78], [-3000, -1200, -10], 55],
  r5_csun: [[12, -872, -7.5], [-300, -1010, -10], 55],
  r5_cnear: [[21, -888, -8.2], [19, -900, -10], 60],
  r5_cfar: [[21, -860, -6.7], [200, -2500, -10], 35],
  r5_bsun: [[-7060, -215, -5.5], [-7300, -330, -10], 55],
  r5_bfar: [[-7040, -330, -5], [-6500, -1500, -10], 50],
  r5_bnear: [[-7112, -240, -6.3], [-7130, -256, -10], 60],
  r5_beast: [[-7030, -320, -5], [-3900, -1500, 20], 40],
  r5_kn: [[-3851, -2843, 182], [-4300, -1500, -10], 55],
  r5_ksun: [[-3859, -2849, 182], [-6500, -2500, -10], 55],
  r5_ke: [[-3847, -2848, 182], [-1500, -1500, -10], 55],
  torre: [[-7014.7, -273.3, -5], [-7083.5, -271, 0], 40], // Torre de Belem from the east quay
  torre32: [[-7030, -236, -6.2], [-7084, -285, -4], 50], // its old stairs, the pool and the boulders
  torre_beach: [[-7083, -216.1, -6.3], [-7072, -250, -9.5], 50], // the sand north of the tower, photo 109
  torre_west: [[-7128, -235, -6.3], [-7088, -275, -6], 50], // photo 172
  torre_pool: [[-7107, -234, -7.2], [-7154, -282, -10], 55], // the pools west of the tower
  cais_west: [[10, -885, -7.5], [-200, -850, -9], 60], // from the water towards the beach
  naus: [[-150, -838, -7.6], [-185, -846, -10], 55], // Ribeira das Naus: the wall beside the sand
  naus607: [[-85, -828, -6.6], [-20, -900, -9], 45], // from the sand towards the two columns, 607
  quay_low: [[-4345, -532, -8.4], [-4385, -516, -9], 50], // the quay wall from the water, 402
  r5_west: [[-3970, -1500, 78], [-4300, -1505, -10], 60],
  r5_kwest: [[-3860, -2845, 183], [-4700, -2100, -10], 50],
  r5_cwest: [[-3, -885, -7.9], [-60, -887, -10], 60],
  r5_bwest: [[-7125, -300, -4], [-7300, -302, -10], 55],
  r5_bbeach: [[-7098, -238, -6.6], [-7112, -245, -10], 60],
  r5_bwest2: [[-7060, -335, -4.5], [-7300, -420, -10], 55],
  r5_ccols: [[21, -884, -8], [21, -905, -9.5], 60],
  arch: [[29, -635, 28], [15, -900, -10], 40], // 618
  hid_a: [[-598, -675, -3.4], [-594, -656, -1.5], 45.8], // Cais do Sodre, no water in the picture: the walk must not draw a mirror
  hid_b: [[-640, -668, -4.2], [-672, -692, -3], 53.7],
  hid_c: [[-575, -587, -4.6], [-560, -580, -1], 45.8],
  hid_d: [[-585, -635, -3.4], [-560, -580, -1], 45.8],
  lookout: [[-120, -60, 75], [-200, -1800, -10], 50], // over the roofs, only distant water
  r6_quay: [[-3400, -1300, 78], [-2700, -720, -10], 45], // sixth review: the dark wedge at the Alcantara quay
  r6_quay2: [[-3847, -2848, 184], [-2700, -720, -10], 14],
  r6_ksun: [[-3866, -2840, 184], [-6200, -1500, -10], 45], // Cristo Rei towards the sun
  r6_kdown: [[-3840, -2830, 183], [-3650, -2100, -10], 45],
};
window.river = {
  river,
  was,
  VIEWS,
  view(name) {
    const [pos, look, fov] = Array.isArray(name) ? name : VIEWS[name];
    camera.fov = fov;
    window.far.go({ pos, look });
  },
  show(what) {
    // one number of the shader as a grey picture, to find faults: show('dark'), show()
    const m = river.material;
    m.userData.whole ??= m.fragmentShader;
    m.fragmentShader = what ? m.userData.whole.replace('gl_FragColor = vec4(mix(', `gl_FragColor = vec4(vec3(${what}), 1.); return; gl_FragColor = vec4(mix(`) : m.userData.whole;
    m.needsUpdate = true;
  },
  swap(on) {
    // for the speed test: the old river and the new one in turn
    river.visible = on;
    if (!was) return;
    if (on) scene.remove(was);
    else scene.add(was);
    was.material.uniforms.time.value = 5;
    was.position.set(camera.position.x, -10, camera.position.z);
  },
};
if (query.get('view') in VIEWS) {
  document.querySelector('dialog').close();
  window.river.view(query.get('view'));
}
