# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The ponds in the walk before avenida has built them in: python3 parts/avenida_water/trial.py pond,grotto_w,...      cameras of parts/avenida/cams.json and data/cams.json here; pictures in cache/trial/
Serves a folder of links to the project in which only near.js of avenida is a changed copy (it loads ponds.glb, takes out avenida's own water, sills and inner walls inside data/ponds.json) and avenida_water holds cache/ponds/. Nothing of theirs is written. BEFORE=1: the page as it is."""
import json, os, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; R = HERE / 'cache/root'; OUT = HERE / 'cache' / os.environ.get('OUT', 'trial'); before = 'BEFORE' in os.environ; B = pathlib.Path(os.environ.get('BASE', ROOT / 'parts/avenida/cache/next/r33'))      # the page it goes into: avenida's set for r33; BASE=. the project itself
def links(src, dst, skip=()):
    dst.mkdir(parents=True)
    for f in src.iterdir():
        if f.name not in skip and f.name not in ('.git', '.public'): (dst / f.name).symlink_to(f.resolve())
if not before:
    shutil.rmtree(R, ignore_errors=True); links(B, R, ('parts',)); links(B / 'parts', R / 'parts', ('avenida', 'avenida_water')); links(B / 'parts/avenida', R / 'parts/avenida', ('near.js',)); links(HERE, R / 'parts/avenida_water', ('ponds.glb', 'ponds_far.glb', 'west.glb', 'east.glb', 'west_far.glb', 'east_far.glb', 'cache'))
    for f in ('ponds/ponds.glb', 'ponds/ponds_far.glb', *(f'next/{n}{e}.glb' for n in ('west', 'east') for e in ('', '_far'))): (R / 'parts/avenida_water' / f.split('/')[1]).symlink_to(HERE / 'cache' / f)
    t = (B / 'parts/avenida/near.js').read_text()
    def put(a, b):
        global t; assert t.count(a) == 1, a; t = t.replace(a, b)
    # 1 the ponds are one more hand-made thing of the list, near within 60 m of their ends (`span`), else far; the grottoes near within 130 m, as they close the view along the ponds
    put("\nexport async function addAvenida(scene, kit) {", "\nimport { pondWater, pondFlow } from '../avenida_water/water.js';\nexport async function addAvenida(scene, kit) {")
    put("/^(west|east)$/.test(h.file)", "/^(west|east|ponds)$/.test(h.file)")
    put("  const reach = (h) => ", "  const reach = (h) => h.file === 'ponds' ? 60 : "); put("=== 'avenida_water' ? 65 :", "=== 'avenida_water' ? 130 :")
    put("  scene.add(light); const floors", "  T.hand.push({ file: 'ponds', s: 16, span: [-76, 109] });      // or in data/things.json\n  scene.add(light); const floors")
    put("const d = Math.abs(h.s - here);", "const d = off(h, here);"); put("Math.abs(h.s - s) > reach(h) + 4", "off(h, s) > reach(h) + 4"); put("  let loading = false, here = 0;", "  const off = (h, s) => h.span ? Math.max(h.span[0] - s, s - h.span[1], 0) : Math.abs(h.s - s);\n  let loading = false, here = 0;")
    # 2 their water
    put("joined(nameless(g)); scene.add(g); return g; }))", "joined(nameless(g)); if (h.file === 'ponds') wetted(g); scene.add(g); return g; }))")
    put("joined(nameless(g)); if (ACROSS &&", "joined(nameless(g)); if (h.file === 'ponds') wetted(g); if (ACROSS &&")
    put("  const rows = addRows(", "  const wetted = (g) => each(g, (m) => { if (m.material.name === 'pond_water') { pondWater(m.material); m.castShadow = false; } });\n  const rows = addRows(")
    put("painted.update(); fetchNext();", "for (const h of hand) if (h.file === 'ponds' && h.jets) pondFlow(h.jets, performance.now() / 1000); painted.update(); fetchNext();")
    # 3 only for the trial: takes out what avenida's own build leaves out later (rim, water, weirs, inner walls; soil and bridges stay), from the near floor and the far one
    put("  scene.add(light); const floors", """  const PONDS = await get(new URL('../avenida_water/data/ponds.json', import.meta.url)), within = (x, y) => PONDS.some(({ outline: o }) => { let odd = false; for (let i = 0, j = o.length - 1; i < o.length; j = i++) { if (o[i][1] > y !== o[j][1] > y && x < (o[j][0] - o[i][0]) * (y - o[i][1]) / (o[j][1] - o[i][1]) + o[i][0]) odd = !odd; } return odd; });
  const cleared = (g) => each(g, (m) => { const own = (m.userData.own ?? m.material).name; if (/rim/.test(own)) return void m.geometry.setIndex([]); if (/soil|asphalt|sett/.test(own)) return; const p = m.geometry.attributes.position, I = m.geometry.index?.array ?? Array.from({ length: p.count }, (_, i) => i), keep = []; for (let i = 0; i < I.length; i += 3) { const x = (p.getX(I[i]) + p.getX(I[i + 1]) + p.getX(I[i + 2])) / 3, y = -(p.getZ(I[i]) + p.getZ(I[i + 1]) + p.getZ(I[i + 2])) / 3, s = su(x, y)[0]; if (!within(x, y) || s > 65.9 && s < 68.1) keep.push(I[i], I[i + 1], I[i + 2]); } m.geometry.setIndex(keep); });
  cleared(light.getObjectByName('light_0')); scene.add(light); const floors""")
    put("q.ground = kit.floor(g,", "if (!q.i) cleared(g); q.ground = kit.floor(g,")
    (R / 'parts/avenida/near.js').write_text(t); subprocess.run(['node', '--check', R / 'parts/avenida/near.js'], check=True)
cams = json.loads((ROOT / 'parts/avenida/cams.json').read_text()) | json.loads((HERE / 'data/cams.json').read_text()); (HERE / 'cache/cams.json').write_text(json.dumps(cams)); OUT.mkdir(exist_ok=True)
sys.exit(subprocess.run([sys.executable, 'parts/avenida/real.py', *sys.argv[1:]], cwd=ROOT, env={**os.environ, 'APP': str(B if before else R), 'OUT': str(OUT), 'CAMS': str(HERE / 'cache/cams.json'), 'PAGE': os.environ.get('PAGE', 'places=avenida&nobrands'), 'SLOT_LIMIT': '300'}).returncode)
