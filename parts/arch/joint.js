// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Joint of Rua Augusta with the floor under the arch, every 2 cm: is there an open strip?  node city/check.mjs --res 1280x853 --js "$(cat parts/arch/joint.js)" --cams "{pos:[30,-625.2,1.65],look:[30,-626.6,0]}" "--ev=-99&places=comercio" --shot <folder>   (through tools/slot.py --pics)
(async () => {
  const nap = (ms) => new Promise((r) => setTimeout(r, ms)), t0 = performance.now(), say = [];
  city.setCamera({ pos: [28, -622, 1.65], look: [28, -640, 1] });
  const spot = () => city.town?.spots?.all.find((p) => p.folder === 'comercio');
  while (!(spot()?.full && !city.town.busy) && performance.now() - t0 < 150000) await nap(300);
  await nap(2500);
  const z = (x, y) => 1.6 - city.beneath(x, y, 1.6) + city.town.drop(y);
  for (let x = 10; x <= 43; x += 0.5) {
    const h = []; for (let y = -626; y >= -627.2; y -= 0.02) h.push([y, z(x, y)]);
    const top = Math.max(h[0][1], h.at(-1)[1]) , low = h.filter(([, v]) => v < Math.min(h[0][1], h.at(-1)[1]) - 0.05);
    say.push(`x ${x}: street ${h[0][1].toFixed(2)}, square ${h.at(-1)[1].toFixed(2)}, low ${low.length ? `${low[0][0].toFixed(2)} to ${low.at(-1)[0].toFixed(2)}, bottom ${Math.min(...low.map((v) => v[1])).toFixed(2)}` : 'none'}`);
    await nap(0);
  }
  return say.join('\n');
})()
