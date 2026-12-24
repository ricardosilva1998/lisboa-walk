// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Milliseconds a frame in the views a walker meets, whatever stands there; run on the package with us and without (speed.sh). Best of three, everything loaded first
(async () => {
  const S = city.square.town, nap = (ms) => new Promise((r) => setTimeout(r, ms)), views = await (await fetch('/parts/aurea_south/views.json')).json(), out = {};
  for (const name of ['rossio_first', 'south', 'grandella', 'shops', 'assuncao', 'cut_south', 'vitoria', 'red', 'bank', 'north']) {
    const [pos, look, mm = 24] = views[name], f = ([x, y, z]) => [x, y, z - S.drop(pos[1])]; city.setCamera({ pos: f(pos), look: f(look), mm }); await nap(3000); for (let t = 0; S.spots.busy && t < 25; t++) await nap(1000); await nap(1500);
    const r = []; for (let i = 0; i < 3; i++) r.push(await city.bench(60)); const b = r.sort((p, q) => p.msPerFrame - q.msPerFrame)[0]; out[name] = { ms: +b.msPerFrame.toFixed(2), M: +(b.triangles / 1e6).toFixed(2), draws: b.calls, full: S.spots.all.filter((p) => p.full).map((p) => p.folder).join() };
  }
  return out;
})()
