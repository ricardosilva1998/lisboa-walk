// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A piece opens when one comes near and lets go of everything far away, three times: WALK=$PWD/far/cache/look/piece/ node far/look/open-close.mjs saldanha
globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), name = process.argv[2], mine = () => [...T.far.tiles.keys()].filter((k) => String(k).includes(`far-${name}/`)).length;
const stay = async (x, y, z) => { const e = new Vector3(x, z, -y); for (let i = 0; i < 1500; i++) { const gone = T.far.follow(e); await new Promise((r) => setTimeout(r, 4)); if (i > 30 && !gone) break; } };
const seen = []; for (let k = 0; k < 3; k++) { await stay(0, 2300, 75); seen.push([mine(), !!T.ground(0, 2100, 200)]); await stay(-4500, -400, 10); seen.push([mine()]); }
console.log(JSON.stringify(seen)); const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
if (!(seen[0][0] > 0 && seen[1][0] === 0 && same(seen[0], seen[4]) && same(seen[1], seen[5]))) throw new Error('not the same after closing'); process.exit(0);
