// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the new piece with the lines on, through the front door (city's far/look/steps.mjs with other views). PAINT=0: without the lines. SPOTS='{"name": [[x, y, z], [look], mm]}': other views.
// STEPS=$PWD/parts/roads_plan/steps.mjs ROOT=$PWD/parts/roads_plan/cache/page python3 tools/slot.py --pics node parts/sky/cache/w/gshot_pub.mjs --shot <folder> --res 1280x800
// before: cp -RP far/cache/look/piece parts/roads_plan/cache/page; cp -R <paint.py's folder> parts/roads_plan/cache/page/paint; cp parts/roads_plan/paint.js parts/roads_plan/cache/page/paint/
const V = process.env.SPOTS ? JSON.parse(process.env.SPOTS) : {
  square: [[172, 2189], [240, 2262, 72.5], 30], republica: [[254, 2322], [300, 2560, 68.5], 35], campo: [[425, 3098], [340, 3108, 61.5], 30], above: [[190, 2150, 112], [238, 2262, 70], 26],
  edge: [[-30, 1968], [60, 2065, 68], 30], tunnel: [[352, 3125], [368, 3230, 55], 30],
};
export default async ({ run, shot, sleep, log }) => {
  const wait = async (code, most) => { const t = Date.now(); while (Date.now() - t < most * 1000) { if (await run(`!!(${code})`)) return true; await sleep(100); } return false; };
  log('menu', await wait(`window.walk?.progress?.() >= 1 && document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('[data-do=play]')`, 90)); await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()`);
  log('landed', await wait('!far.flying', 90)); const want = process.env.VIEWS?.split(',');
  await run(`(c => { c.dataset.view = 1; const s = document.createElement('style'); s.textContent = 'body * { visibility: hidden !important } canvas[data-view] { visibility: visible !important }'; document.head.append(s); })(joined.city.renderer.domElement)`);
  if (process.env.PAINT !== '0') await run(`(async () => { const { addPaint } = await import('/paint/paint.js'), T = joined.city.town; window.P = await addPaint(T.scene ?? joined.city.square.town.scene, '/paint/'); })()`);
  for (const [n, [e, l, mm]] of Object.entries(V)) {
    if (want && !want.includes(n)) continue;
    const cam = `(() => { const t = joined.city.town, z = ${e.length > 2 ? e[2] : `(t.ground(${e}) ?? 0) + 1.65`}, h = (x, y, q) => [x, y, q - t.drop(y)]; joined.city.setCamera({ pos: h(${e[0]}, ${e[1]}, z), look: h(${l}), mm: ${mm} }); return +z.toFixed(2); })()`;
    await run(cam); await sleep(4000); const calm = await wait(`(${cam}, !joined.city.town.busy)`, 25), z = await run(cam); await wait(`!window.P || !P.follow(${e[0]}, ${e[1]})`, 10); await sleep(3000); await shot(n);
    log(n, 'eye', z, calm ? '' : 'still loading', 'lines', await run('window.P ? (joined.city.town.scene ?? joined.city.square.town.scene).children.filter(o => o.name === "road_paint").length : 0'));
  }
};
