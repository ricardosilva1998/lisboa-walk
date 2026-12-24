# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the shared house tool needs for the windows of glass.js: a second upstairs glass beside the old one, only for rows that ask for it. Writes patched copies of the three files beside this one (trial_*, for the test page) and rows.json for their owners. Nothing outside this folder is changed.
python3 parts/windows/patch.py; owners: python3 parts/roofs/patches/apply.py parts/windows/rows.json, before or after walls and roofs"""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; THREE = "import * as THREE from 'three';\n"; G = THREE + "import { %s } from '../parts/windows/glass.js';\n"
EDIT = {
 'city/look.js': [(THREE, G % 'paneShader'), ('export function pane() {', r"""// The other upstairs panes, for rows that ask for them (parts/windows): rooms, curtains and the houses opposite, computed. alook.w is the window's number.
export function windows(across) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: .04 }); m.defines.OPAQUE = '';
  return hook(m, s => put(UV2(s), '#include <common>', '#include <common>\nattribute vec4 acol, alook; flat varying vec2 vPane;', '#include <begin_vertex>', '#include <begin_vertex>\n vPane = vec2(acol.r, alook.w);'),
    s => paneShader(s, { at: 'vUv2 * vec2(1.25, 2.2)', size: 'vec2(1.25, 2.2)', id: 'vPane.y', pane: 'vPane.y + vPane.x * 7.' }, 'varying vec2 vUv2; flat varying vec2 vPane;'), { winAcross: { value: across } }, 'citywindows');
}
export function pane() {""")],
 'city/build.js': [(THREE, G % 'windowId'),
   ("list.push({ name, m, look: [...tint, r()], at:", "const own = r(); list.push({ name, m, look: [...tint, f.windows && WIN[name] ? windowId(f.id, y, z) : own], at:"),
   ("s = new Shape(L, f.eave), col = hex(f.plaster)", "s = new Shape(L, f.eave), wins = [], col = hex(f.plaster)"),
   ("flat(.04, y - w / 2, y + w / 2, z, z + h, dark); flat(.05, y - .05, y + .05, z, z + h, stone);", "wins.push({ at: s.pos.length / 3, from: s.idx.length, w, h, id: windowId(f.id, y, z, f.joinery) }); flat(.04, y - w / 2, y + w / 2, z, z + h, dark); flat(.05, y - .05, y + .05, z, z + h, stone);      // wins: where farMesh() of rows.js can draw rooms, without the bar\n   "),
   ("const m = s.done(); return { geometry: m, M };", "const m = s.done(); return { geometry: m, M, wins };")],
 'parts/chiado/rows.js': [("import { B, hex, random, loadPieces", "import { flatWindows } from '../windows/glass.js';\nimport { B, hex, random, loadPieces"),
   ("export function farMesh(list, defines) {", "const asked = new URLSearchParams(globalThis.location?.search ?? '').has('windows');      // ?windows: the new windows in every row, to look at\nexport function farMesh(list, defines, across = 0) {      // across: metres to the houses opposite: windows with rooms, frames and depth (parts/windows); 0: dark squares"),
   ("const pos = [], nor = [], col = [], idx = [],", "const pos = [], nor = [], col = [], idx = [], win = [], wid = [],"),
   ("const { geometry: g, M } = distant(raised(f)), b", "const { geometry: g, M, wins } = distant(raised(f)), b"),
   ("for (const i of g.index.array) idx.push(n0 + i); g.dispose(); }", """if (across) { const a = win.length; for (let i = 0; i < p.count; i++) { win.push(0, 0, 0, 0); wid.push(0); } for (const q of wins) for (let k = 0; k < 4; k++) { const i = q.at + k; win.splice(a + 4 * i, 4, k === 1 || k === 2 ? q.w : 0, k > 1 ? q.h : 0, q.w, q.h); wid[a / 4 + i] = q.id; } }
    const bars = new Set(across ? wins.map(q => q.from + 6) : []); g.index.array.forEach((v, i) => idx.push(n0 + (bars.has(i - i % 6) ? 0 : v))); g.dispose(); }      // the painted bars shrink to a point: who counts triangles per house still counts right"""),
   ("vertexColors: true, roughness: .85 })); Object.assign(m.material.defines, defines); m.name = 'rows_far';", "vertexColors: true, roughness: .85 })); Object.assign(m.material.defines, defines); if (across) { g.setAttribute('awin', new THREE.Float32BufferAttribute(win, 4)); g.setAttribute('awid', new THREE.Float32BufferAttribute(wid, 1)); flatWindows(m.material, across); } m.name = 'rows_far';"),
   ("dress = null, street = 0", "dress = null, street = 0, windows = asked ? street || 11 : 0"),
   ("street: metres to the houses opposite, which", "windows: metres to the houses opposite, for the upstairs windows of parts/windows, 0 = the old glass. street: metres to the houses opposite, which"),
   ("list = prepare(fronts), far =", "list = windows ? prepare(fronts).map(f => ({ ...f, windows })) : prepare(fronts), far ="),
   ("farMesh(list, defines), group", "farMesh(list, defines, windows), group"),
   ("h.painted = farMesh([f], defines);", "h.painted = farMesh([f], defines, windows);"),
   ("const { solid, glass, shared, sign } =", "const { solid, glass, windows, shared, sign } ="),
   ("glass: here(glass()), pane }", "glass: here(glass()), pane }, windows: across => here(windows(across))"),
   ("c = !street ? all : { ...all, looks: { ...all.looks, ...(mirrors ??=", "c = { ...all, looks: { ...all.looks, ...(windows && { glass: panes ??= all.windows(windows) }), ...(street && (mirrors ??="),
   ("import.meta.url).href)) }) } }", "import.meta.url).href)) })) } }"),
   ("mirrors = null", "mirrors = null, panes = null"),
   ("for (const m of Object.values(mirrors ?? {})) m.dispose(); }", "for (const m of Object.values(mirrors ?? {})) m.dispose(); panes?.dispose(); }")]}
for path, edits in EDIT.items():
    new = (ROOT / path).read_text()
    for a, b in edits if not (all(b in new for a, b in edits) or 'windows = asked ?' in new) else []: assert new.count(a) == 1, (path, new.count(a), a); new = new.replace(a, b)      # a file that has them all is patched already; rows.js has them since 23 December, 15:14, with one line shared with walls and roofs
    (HERE / f'trial_{pathlib.Path(path).name}').write_text(new.replace("from '../parts/windows/", "from './").replace("from '../parts/", "from '../").replace("from '../windows/", "from './").replace("'./data/rooms.webp'", "'../chiado/data/rooms.webp'"))
nxt = ROOT / 'parts/chiado/rows.next.js'
if nxt.exists():      # the version that replaces rows.js after the release: the same texts must fit there
    new = nxt.read_text()
    for a, b in EDIT['parts/chiado/rows.js']: assert new.count(a) == 1, ('rows.next.js', new.count(a), a); new = new.replace(a, b)
(HERE / 'rows.json').write_text(json.dumps(EDIT, indent=1, ensure_ascii=False))
(HERE / 'rows.chiado.json').write_text(json.dumps({'parts/chiado/rows.js': EDIT['parts/chiado/rows.js']}, indent=1, ensure_ascii=False))      # only this half: city/ has its own since 23 December, 15:05
# The test page and its camera of parts/chiado with these copies in place of the live files: --windows new glass, without it the old one; --glaze <names> gives the panes of finished models the new windows
page = (ROOT / 'parts/chiado/view.html').read_text().replace(": addRows(scene, fronts, q.has('dense') ?", ": addRows(scene, fronts, q.has('hab') ? { street: 9, dress: (await import('./haberdasher.js')).haberdasher(JSON.parse(q.get('hab'))) } : q.has('dense') ?").replace('{ "imports": { ', '{ "imports": { ' + ''.join(f'"/{p}": "/parts/windows/trial_{pathlib.Path(p).name}", ' for p in EDIT)).replace("import(`./${q.get('js') ?? 'rows.js'}`)", "import('/parts/chiado/rows.js')").replace("o.castShadow = o.receiveShadow = true; }); return g; } catch", "o.castShadow = o.receiveShadow = true; }); if (q.has('next')) console.warn('windows next', f, (await import('./trial_next.js')).next(g, f)); if (q.has('glaze')) console.warn('windows glazed', f, (await import('./glass.js')).glaze(g, { match: new RegExp(q.get('glaze')), across: +(q.get('across') ?? 11), frame: q.get('frame') ?? '', stone: +(q.get('stone') ?? 0) })); return g; } catch").replace("for (let k = 0; k < 5; k++) renderer.render(scene, camera); renderer.getContext().finish();", "const gl = renderer.getContext(), many = +(q.get('frames') ?? 5); for (let k = 0; k < many; k++) renderer.render(scene, camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(4));").replace("whole.missing = missing;", "whole.missing = missing; if (q.has('next')) (await import('./trial_next.js')).later(scene, place);").replace("performance.now() - t) / 5)", "performance.now() - t) / many)")
for a, b in (('await whole.full(camera.position)', 'await whole.full?.(camera.position)'), ('far: null', "far: q.get('place') === 'sao_carlos' ? { index: { river: -1e9 } } : null")): assert page.count(a) == 1, a; page = page.replace(a, b)      # places without full(), and one that asks for the river
assert page.count('trial_') == 5 and "import('/parts/chiado/rows.js')" in page and 'later(scene' in page and 'haberdasher' in page and 'glazed' in page and 'trial_next.js' in page and '/ many' in page and 'k < many' in page; (HERE / 'trial_view.html').write_text(page)
(HERE / 'trial_view.mjs').write_text((ROOT / 'parts/chiado/view.mjs').read_text().replace('/parts/chiado/view.html?', '/parts/windows/trial_view.html?${o.windows ? "windows&" : ""}${o.glaze ? "glaze=" + encodeURIComponent(o.glaze) + "&" : ""}${o.more ? o.more + "&" : ""}').replace("far: { type", "glaze: { type: 'string' }, more: { type: 'string' }, windows: { type: 'boolean' }, far: { type"))
