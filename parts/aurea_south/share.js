// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What this street alone costs: each view measured with it and again with only its own objects hidden, everything else as it stands. (--speed of walkview.mjs compares two loads of the page, in which other places may stand in full.)
// python3 tools/slot.py --web node parts/aurea_south/walkview.mjs --res 1920x1080 --eval parts/aurea_south/share.js
(async () => {
  const S = city.square.town, nap = (ms) => new Promise((r) => setTimeout(r, ms)), views = await (await fetch('/parts/aurea_south/views.json')).json(), out = {}, worst = [0, 0, 1e9];
  for (const [name, [pos, look, mm = 24]] of Object.entries(views)) {
    const f = ([x, y, z]) => [x, y, z - S.drop(pos[1])], me = S.spots.all.find((p) => p.folder === 'aurea_south'); city.setCamera({ pos: f(pos), look: f(look), mm }); await nap(6000);
    const a = await city.bench(90), was = [...me.mine].map((r) => [r, r.visible]); for (const [r] of was) r.visible = false; const b = await city.bench(90); for (const [r, v] of was) r.visible = v;
    const row = [(a.triangles - b.triangles) / 1e6, a.calls - b.calls, 1000 / a.msPerFrame]; row.forEach((v, i) => { worst[i] = i < 2 ? Math.max(worst[i], v) : Math.min(worst[i], v); });
    out[name] = `${me.full ? 'full ' : 'light'} ours ${row[0].toFixed(2)} M, ${row[1]} draws | ${row[2].toFixed(0)} fps, ${(1000 / b.msPerFrame).toFixed(0)} without us | all ${(a.triangles / 1e6).toFixed(2)} M, ${a.calls} draws | full: ${S.spots.all.filter((p) => p.full).map((p) => p.folder)}`;
  }
  return { ...out, worst: `${worst[0].toFixed(2)} M, ${worst[1]} draws, ${worst[2].toFixed(0)} fps` };
})()
