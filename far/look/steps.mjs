// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Views over the simple city in a finished package. VIEWS=name,name: only these. Run: STEPS=$PWD/far/look/steps.mjs ROOT=$PWD/far/cache/look/new python3 tools/slot.py --pics node parts/sky/cache/w/gshot_pub.mjs --shot <folder> --res 1280x800
import { existsSync, readFileSync } from 'node:fs';
const V = {
  portas: [[722, -398], [967, -186, 45], 24], luzia: [[690, -466], [950, -640, 5], 24],
  alcantara: [[-326, 270], [470, -180, 72], 24], monte: [[717, 380], [460, -180, 80], 24], monte_w: [[717, 380], [-300, 100, 40], 24], castle: [[418, -335], [0, -300, 20], 24],
// from "avenida": ball trees at the right edge, bottom right, on the ring; paving in the shade at the right edge. Eye with three numbers: true height
  marques: [[-466.66, 1425.95, 45.14], [-484.32, 1498.9, 61.81], 24], fig_north: [[-478.01, 1538.32, 46.94], [-484.01, 1498.32, 67.34], 24], ring: [[-532.72, 1435.2, 45.72], [-467.27, 1519.35, 51.63], 24], salitre: [[-303.08, 750.28, 17.08], [-330.82, 752.77, 23.73], 26], salitre_low: [[-303.08, 750.28, 17.08], [-330.82, 757, 17.2], 35], salitre_up: [[-311, 757, 17.5], [-345, 777.5, 19], 28],
  gable: [[-690, 440, 88], [-560, 330, 72], 35], lane: [[-326, 330, 60], [-430, 420, 58], 28],   mo_yellow: [[737.6, 379.6, 93.5], [748, 393, 94.4], 26], mo_yellow_up: [[728, 396.5, 93.6], [751, 393, 95.2], 28], gr_wall: [[724, 62, 78], [737, 79, 70], 28], gr_wall_up: [[718, 86, 74], [737, 79, 72], 28], mo_piece: [[704, 350, 88], [718, 357, 82], 28], mo_piece_up: [[711, 351, 86], [718, 357, 83], 28],
  sv_north: [[940.5, -176.5, 55.2], [980, -186, 58.5], 22], sv_nclose: [[950, -177, 55.3], [963, -170.5, 57], 24], sv_nup: [[953, -184, 66], [964, -170, 57], 28], sv_garden: [[985, -266, 44], [945, -250, 47], 22], sv_garden_up: [[1010, -335, 62], [1010, -275, 42], 24],
  sv_lane: [[960.5, -172.2, 55.6], [975, -174, 57.5], 24], sv_lane_down: [[983, -176, 59.4], [966, -172, 56], 24], sv_lane_up: [[972, -186, 68], [975, -172, 57], 28],
  sv_ledge: [[972, -174.6, 66], [977, -171.6, 60.7], 30], sv_mouth: [[963, -176, 56], [966.2, -174.1, 54.3], 35],
  mq_way: [[-556, 1545], [-600, 1570, 49.5], 26], mq_left: [[-592, 1532], [-625, 1566, 50.5], 24], mq_air: [[-540, 1480, 90], [-625, 1575, 48], 26],
  ne_out: [[-13, 5665], [-20.5, 5656, 72], 24], ne_air: [[14, 5712, 104], [-18, 5668, 70], 30], ne_street: [[-27, 5700], [-18, 5664, 71.5], 26], ne_top: [[-8, 5648], [-20, 5668, 73.5], 24],
  lz_cars: [[-2525, 5450], [-2580, 5474, 88], 24], lz_carsair: [[-2500, 5400, 130], [-2580, 5480, 84], 24], al_lawn: [[14, 5470], [80, 5440, 75], 24], al_lawnair: [[50, 5370, 120], [55, 5450, 73], 24],
  w3_parque: [[-150, 900, 180], [-626, 1850, 80], 24], w3_principe: [[-560, 420, 110], [-700, 560, 60], 24], w3_vicente: [[900, -330, 120], [1000, -223, 60], 24], pq_air: [[-300, 1300, 260], [-650, 1900, 60], 24], pq_ne: [[-330, 2120, 95], [-560, 2060, 70], 24], pq_sw: [[-840, 1530, 85], [-700, 1700, 60], 24], jq_new: [[-4440, -380, 30], [-4540, -360, 0], 24], jq_air: [[-4300, -700, 130], [-4500, -420, 0], 24], br_air: [[-5450, -700, 160], [-5450, -330, 0], 24],
  sv_west: [[925, -238], [950, -235, 52], 24], sv_west_up: [[905, -262, 80], [945, -238, 48], 24], sv_pond: [[1000, -300, 57], [1003, -276, 52.5], 24], sv_pond_eye: [[985, -288], [1010, -275, 53], 24], sv_pond_low: [[968, -280], [1000, -272, 52.6], 24],
  sv_portas: [[722, -398], [1000, -223, 55], 50], sv_castle: [[560, -300, 95], [1000, -223, 55], 50], sv_near: [[880, -150, 75], [1000, -223, 50], 24], sv_south: [[1010, -420, 85], [1000, -223, 45], 28], sv_high: [[1000, -700, 330], [1000, -223, 40], 35],
avenida: [[-137, 391], [-142, 425, 9], 24], real: [[-690, 440], [-640, 540, 70], 24], street: [[655, -375], [800, -520, 40], 24], sunny: [[690, -372], [800, -455, 38], 24], pond: [[-690, 500, 74], [-660, 555, 64], 28], sunny2: [[-690, 500], [-640, 580, 66], 24],
  // the small cities: Luz, Alvalade
  lz_air: [[-2401, 4780, 380], [-2401, 5326, 70], 24], lz_west: [[-2600, 5290], [-2440, 5326, 95], 24], lz_south: [[-2380, 5120], [-2401, 5290, 95], 24], lz_east: [[-2230, 5420], [-2401, 5326, 95], 24], lz_edge: [[-2401, 4960], [-2401, 4900, 72], 24], lz_wide: [[-3100, 4700, 220], [-2401, 5326, 70], 28],
  al_air: [[-134, 5030, 380], [-134, 5581, 70], 24], al_west: [[-330, 5560], [-180, 5581, 95], 24], al_south: [[-100, 5400], [-134, 5540, 95], 24], al_east: [[60, 5700], [-134, 5581, 95], 24], al_edge: [[-134, 5945], [-134, 6010, 80], 24], al_wide: [[600, 5000, 220], [-134, 5581, 70], 28],
  lz_alcada: [[-2112, 5277], [-2113, 5320, 82], 24], lz_reinaldo: [[-2492, 5117], [-2540, 5138, 84], 24], lz_militar: [[-2527, 5547], [-2440, 5420, 90], 24], lz_pinto: [[-2589, 5022], [-2561, 5010, 92], 24],
  al_jose: [[-99, 5888], [-60, 5876, 84], 24], al_moniz: [[11, 5558], [12, 5600, 78], 24], al_vitor: [[-357, 5535], [-310, 5522, 84], 24], al_stromp: [[186, 5706], [180, 5660, 78], 24],
  // the piece north of the edge at Saldanha
  sa_air: [[100, 1650, 420], [330, 2700, 70], 24], sa_edge: [[-60, 1940], [30, 2030, 74], 24], sa_back: [[120, 2140], [10, 2010, 76], 24], sa_square: [[180, 2205], [250, 2290, 84], 24], sa_rep: [[262, 2420], [300, 2560, 88], 24], sa_campo: [[430, 3092], [500, 3180, 74], 24], sa_dona: [[455, 1780], [480, 1870, 76], 24], sa_over: [[0, 1700, 150], [150, 2250, 80], 24], sa_sq: [[258, 2470], [225, 2495, 86], 24], sa_mid: [[300, 2700], [340, 2850, 80], 24], sa_glass: [[100, 2060], [60, 2110, 90], 24], sa_low: [[-150, 2330], [-120, 2440, 84], 24], sa_rail: [[300, 3440], [330, 3500, 82], 24], sa_belt: [[1000, 3650, 120], [1300, 3950, 70], 24], sa_far: [[0, 200, 300], [250, 2600, 80], 24],
  al_wall: [[52, 5480], [-60, 5560, 84], 24], al_court: [[-160, 5760, 87.06], [-140, 5660, 90], 30],
  au_top: [[60, -230, 170], [28, -139, 0], 24], sa_shop1: [[-150.3, 2741.6], [-153, 2724.3, 65.6], 30], sa_shop2: [[383.7, 2395.1], [397.3, 2384.1, 74.2], 30], sa_shop3: [[612.9, 2720.5], [626.7, 2709.8, 70.2], 30],
  sa_tun: [[343, 2975], [354, 3080, 62], 24], sa_steep: [[-933, 2926], [-933, 2903, 68], 24], sa_wall: [[366, 3345], [386, 3372, 62], 24], sa_joao: [[500, 3072], [600, 3070, 62], 24], sa_fora: [[-182, 3492], [-200, 3450, 66], 24],
  // wave 1: a street and Joao XXI over the edge from Saldanha to Arroios, a tunnel at Nacoes, the mouth at Arroios
  wf_pascoal: [[525, 1919], [600, 1885, 56], 24], wf_joao: [[895, 3044], [975, 3034, 75], 24], wt_nacoes: [[5658, 5253], [5625, 5170, -2.5], 24], wt_arroios: [[2130, 3215], [2170, 3172, 62], 24],
  high: [[387.6, -1554.2, 330], [101.6, -595.9, 58.6], 41.8], higher: [[0, -1500, 1100], [0, 0, 0], 28],
};
if (existsSync(new URL('../cache/look/wave1-views.json', import.meta.url))) Object.assign(V, JSON.parse(readFileSync(new URL('../cache/look/wave1-views.json', import.meta.url)))); // wave1views.py
export default async ({ run, shot, sleep, log }) => {
  const wait = async (code, most) => { const t = Date.now(); while (Date.now() - t < most * 1000) { if (await run(`!!(${code})`)) return true; await sleep(100); } return false; };
  log('menu', await wait(`window.walk?.progress?.() >= 1 && document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('[data-do=play]')`, 90)); await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()`);
  log('landed', await wait('!far.flying', 90)); const want = process.env.VIEWS?.split(',');
  await run(`(c => { c.dataset.view = 1; const s = document.createElement('style'); s.textContent = 'body * { visibility: hidden !important } canvas[data-view] { visibility: visible !important }'; document.head.append(s); })(joined.city.renderer.domElement)`);      // only the city, no buttons
  for (const [n, [e, l, mm]] of Object.entries(V)) {
    if (want && !want.includes(n)) continue;
    const cam = `(() => { const t = joined.city.town, z = ${e.length > 2 ? e[2] : `(t.ground(${e}) ?? t.spots?.ground(${e})?.z ?? 0) + 1.65`}, h = (x, y, q) => [x, y, q - t.drop(y)]; joined.city.setCamera({ pos: h(${e[0]}, ${e[1]}, z), look: h(${l}), mm: ${mm} }); return +z.toFixed(2); })()`;
    const z = await run(cam); await sleep(4000); const calm = await wait(`(${cam}, !joined.city.town.busy)`, 25); await sleep(3000); await shot(n);
    if (process.env.COUNT) log(await run(`(() => { const S = joined.city.town.scene ?? joined.city.square?.town.scene, F = joined.city.square?.town?.far ?? joined.city.town.far, all = {}; S.traverseVisible(o => { if (!o.isMesh) return; let q = o; while (q.parent && q.parent !== S) q = q.parent; const g = o.geometry, k = (g.index?.count ?? g.attributes.position.count) / 3, n = Math.min(g.drawRange.count / 3, k) * (o.isInstancedMesh ? o.count : 1), key = (q.name || q.type) + (o.isInstancedMesh ? ' many ' + Math.round(k) : ''); all[key] = (all[key] ?? 0) + n; }); return JSON.stringify(Object.entries(all).sort((a, b) => b[1] - a[1]).slice(0, 14).map(([k, v]) => [k, Math.round(v)])); })()`));
    log(n, 'eye', z, calm ? '' : 'still loading', JSON.stringify(await run('(({ render: r, programs: p, memory: m }) => [r.triangles, r.calls, p.length + " programs", m.textures + " textures"])(joined.city.renderer.info)')));
  }
};
