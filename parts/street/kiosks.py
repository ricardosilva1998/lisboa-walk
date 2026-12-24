# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The three flower kiosks of the square and their stalls (photos 25, 1193, 82, 87, 1010, 17), in summer. Positions: layout.json `kiosks`.
From build.py: `kiosks.build()` after `kit.start()`.
Faces are modelled facing local -Y (x to the reader's right, y into the box), heights from the road. Vertex colour `wear` multiplies."""
import json, math, pathlib, random
import bpy, bmesh
from mathutils import Matrix, Vector, noise
import kit
from kit import B, T, Rx, Ry, Rz, MATS, KEYS, SIZE, material, atlas, paving, copy, flood
D = pathlib.Path(__file__).resolve().parent
L = json.loads((D.parent.parent / 'layout.json').read_text())['kiosks']
FLOOR, SILL, HEAD, BODY = .21, .325, 2.375, L['body_top']
STEPS = ((.14, .36), (.30, .74), (.48, 1.14), (.66, 1.54))          # flower steps in an open shop: (in from the front, top)
EAVE = BODY - .10                                              # foot of the chunky pale roof edge      # underside of the box, foot and head of the panels, roof top
ATLAS, PORT, FEET = {}, {}, []
PARASOL = {'k_warm': tuple((c / 255) ** 2.2 for c in (247, 192, 46)), 'k_cream': tuple((c / 255) ** 2.2 for c in (247, 232, 160))}      # one stronger yellow, the rest pale cream-yellow (1193)

def materials():
    ATLAS.update(json.loads((D / 'tex' / 'kiosk_atlas.json').read_text()))
    sheet = dict(orm='kiosk_sheet_orm', nrm='kiosk_sheet_n')
    new = {'k_steel': material('kiosk_steel', 'kiosk_steel', **sheet), 'k_turq': material('kiosk_turq', 'kiosk_turq', orm='kiosk_turq_orm', nrm='kiosk_sheet_n'),
           'k_frame': material('kiosk_frame', 'kiosk_frame', rough=.42), 'k_pail': material('kiosk_pail', 'kiosk_pail', rough=.4), 'k_tub': material('kiosk_tub', 'kiosk_tubblk', rough=.5),
           'k_pane': material('kiosk_pane', (.075, .095, .105), rough=.07), 'k_film': material('kiosk_film', 'kiosk_cloth', rough=.06),
           'k_paint': material('kiosk_paint', 'kiosk_paint', wear=False, rough=.40, blend=True), 'k_flora': material('kiosk_flora', 'kiosk_flora', wear=False, rough=.55, cut=True, emit=.10),
           'k_glass': material('kiosk_porthole', (.006, .010, .014), rough=.02),
           'k_dark': material('kiosk_dark', (.010, .009, .008), rough=.9), 'k_white': material('kiosk_white', (.62, .62, .59), rough=.38),
           'k_stem': material('kiosk_stem', (.035, .085, .018), rough=.65), 'k_wood': material('kiosk_shelf', (.055, .040, .028), rough=.8),
           'k_pot': material('kiosk_pot', (.22, .21, .19), rough=.8), 'k_kraft': material('kiosk_kraft', 'kiosk_cloth', rough=.8), 'k_paper': material('kiosk_paper', 'kiosk_cloth', rough=.35),
           'k_warm': material('kiosk_cloth_warm', 'kiosk_cloth', rough=.8), 'k_cream': material('kiosk_cloth_cream', 'kiosk_cloth', rough=.8)}
    for key in ('k_warm', 'k_cream'):                                            # thin canvas lets the sun through: a little of its own colour as glow (glTF has no translucency)
        p = new[key].node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*[c * .65 + .35 * sum(PARASOL[key]) / 3 for c in PARASOL[key]], 1); p.inputs['Emission Strength'].default_value = .22
    film = new['k_film']; film.surface_render_method = 'BLENDED'; film.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .30      # exported as alphaMode BLEND
    MATS.update(new); KEYS.extend(new); SIZE.update({'k_paint': (2048, 2048), 'k_flora': (1024, 1024)})

# ---------- mesh helpers
def mesh():
    b = B(); b.tint = b.bm.verts.layers.float_vector.new('tint'); return b
def tint(b, c):
    """Colour of everything added since the last call"""
    c = Vector((c,) * 3 if isinstance(c, float) else c)
    for v in b.bm.verts:
        if not v[b.tint].length_squared: v[b.tint] = c
def finish(b, name, M=Matrix(), lightmap=True, dirt=.5, ground=0.0):
    tint(b, 1.0); ob = b.object(name, M, lightmap=lightmap, dirt=dirt, ground=ground); me = ob.data
    for w, t in zip(me.color_attributes['wear'].data, me.attributes['tint'].data): w.color = (*[w.color[i] * t.vector[i] for i in range(3)], 1)
    me.attributes.remove(me.attributes['tint']); cols = [tuple(c.color) for c in me.color_attributes['wear'].data]; me.color_attributes.remove(me.color_attributes['wear'])
    for c, v in zip(me.color_attributes.new('wear', 'BYTE_COLOR', 'POINT').data, cols): c.color = v
    if lightmap:                                                                  # again, without the aspect of the 1 x 2 paint tiles (lesson)
        ob.select_set(True); bpy.context.view_layer.objects.active = ob; me.uv_layers.active = me.uv_layers['lightmap']; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0012, scale_to_bounds=False, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT'); me.uv_layers.active = me.uv_layers['UVMap']; ob.select_set(False)
    return ob
def face(b, pts, mat, M=Matrix(), uvs=None):
    f = b.bm.faces.new([b.bm.verts.new(p) for p in pts]); b.done([f], mat, M, uv=uvs is None)
    for l, u in zip(f.loops, uvs or ()): l[b.uv].uv = u
    return f
def rivet(b, F, x, z, y=0.0, r=.008):
    c = b.v(x, y - .0045, z); ring = [b.v(x + r * math.cos(a), y, z + r * math.sin(a)) for a in (k * math.pi / 3 for k in range(6))]
    b.done([b.bm.faces.new((ring[k], ring[(k + 1) % 6], c)) for k in range(6)], 'alu', F)

# ---------- one upright sheet panel: perforated field, plain rim, rounded edge, flange
def panel(b, F, x0, x1, z0, z1, mat, col, y=0.0, nx=3, nz=3, rim=.014):
    """Leaves the rim untinted: call tint() for it afterwards"""
    dents = [(random.uniform(x0, x1), random.uniform(z0, z1), random.uniform(.0008, .003), random.uniform(.12, .3)) for _ in range(2)]
    def depth(px, pz): return sum(a * math.exp(-((px - cx) ** 2 + (pz - cz) ** 2) / r ** 2) for cx, cz, a, r in dents)      # inwards only, so that paint never sinks under the sheet
    xs = [x0 + rim + (x1 - x0 - 2 * rim) * i / nx for i in range(nx + 1)]; zs = [z0 + rim + (z1 - z0 - 2 * rim) * (j / nz) ** 1.25 for j in range(nz + 1)]      # finer at the foot, for the dirt
    g = [[b.v(px, y + (depth(px, pz) if 0 < i < nx and 0 < j < nz else 0), pz) for i, px in enumerate(xs)] for j, pz in enumerate(zs)]
    edge = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(nx - i, nz) for i in range(nx)] + [(0, nz - j) for j in range(nz)]
    inner = [tuple(g[j][i].co) for i, j in edge]                                                                              # before done() moves them
    fs = []
    for j in range(nz):
        for i in range(nx):
            f = b.bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i])); fs.append(f)
            for l in f.loops: l[b.uv].uv = (l.vert.co.x / .24, l.vert.co.z / .24)
    ph = random.uniform(0, 6.3)
    for row in g:
        for px, v in zip(xs, row): v[b.tint] = Vector(col) * (1 + .055 * math.sin(px * 7.3 + ph))
    b.done(fs, mat, F, uv=False)
    def ring(inset, dy):
        u = [(i / nx, 0) for i in range(nx)] + [(1, j / nz) for j in range(nz)] + [(1 - i / nx, 1) for i in range(nx)] + [(0, 1 - j / nz) for j in range(nz)]
        return [(x0 + inset + (x1 - x0 - 2 * inset) * a, y + dy, z0 + inset + (z1 - z0 - 2 * inset) * c) for a, c in u]
    rings = [[b.v(*p) for p in q] for q in (inner, ring(.0035, -.0012), ring(0, .012))]; fs = []; n = len(inner)
    for a, c in zip(rings, rings[1:]):
        for k in range(n): fs.append(b.bm.faces.new((c[k], c[(k + 1) % n], a[(k + 1) % n], a[k])))
    b.done(fs, 'k_frame', F)

# ---------- paint and residue: quads just proud of the sheet
def cell(name): x, y, w, h = ATLAS[name]['px']; return (x, y, x + w, y + h)
def decal(b, F, name, x, z, w=None, h=None, y=-.0022, snap=True, turn=0.0, flip=False):
    """x, z: lower left before turning (degrees about the middle)"""
    wm, hm = ATLAS[name]['m']; w, h = w or wm, h or hm
    if snap: x, z = round(x / .012) * .012, round(z / .020) * .020       # the holes drawn in the paint fall on the sheet's
    c, s, cx, cz = math.cos(math.radians(turn)), math.sin(math.radians(turn)), x + w / 2, z + h / 2
    pts = [(cx + c * dx - s * dz, y, cz + s * dx + c * dz) for dx, dz in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    face(b, pts, 'k_paint', F, [atlas(cell(name), 'k_paint', 1 - u if flip else u, v) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))])
def drips(b, F, x0, x1, z_top, n):
    for _ in range(n):
        w, h = random.uniform(.2, .34), random.uniform(.25, .7); decal(b, F, f'drip{random.randrange(3)}', random.uniform(x0, x1 - w), z_top - h, w, h, y=-.0017, snap=False)
def marks(b, F, spots):
    """(atlas cell, x, z, width, degrees, mirrored): tags, wiped ghosts and cloths' clouds; the height follows from the cell"""
    for name, x, z, w, a, flip in spots:
        wm, hm = ATLAS[name]['m']; decal(b, F, name, x, z, w, w * hm / wm, y=-.0024 - random.random() * .0008, snap=False, turn=a, flip=flip)
def torn(b, F, x0, x1, n):
    for _ in range(n):
        w = random.uniform(.05, .11); decal(b, F, f'torn{random.randrange(4)}', random.uniform(x0, x1 - w), random.uniform(1.05, 1.85), w, w * random.uniform(.8, 1.3), y=-.0034, snap=False, turn=random.uniform(-20, 20))
def lock(b, F, x, z):
    b.box((x, -.006, z), (.034, .012, .085), 'alu', .003, F); tint(b, .75); b.lathe([(.013, 0), (.011, .011), (0, .012)], 'alu', 8, F @ T((x, -.012, z + .015)) @ Rx(90)); tint(b, .9)
def hinge(b, F, x, z):
    b.sweep([(x, -.012, z - .055), (x, -.012, z + .055)], [.011, .011], 'alu', 6, F); b.box((x, -.004, z), (.05, .006, .07), 'light', 0, F); tint(b, .30)
def handle(b, F, x, z):
    b.box((x, -.006, z), (.052, .012, .19), 'alu', .003, F); tint(b, .55); b.box((x, -.020, z + .03), (.022, .028, .022), 'alu', 0, F); b.box((x + .05, -.040, z + .03), (.125, .016, .022), 'alu', .005, F)
    b.lathe([(.016, 0), (.014, .012), (0, .012)], 'alu', 8, F @ T((x, -.012, z - .055)) @ Rx(90)); tint(b, .8)

# ---------- the box itself
def ports(k):
    """(panel 0..5 from the reader's left, shift, height, rim radius): one large and lower, then small, large, small, large; below, four small ones (1193, 25)"""
    r = random.Random(40 + k); j = lambda: r.uniform(-.025, .025)
    return [(i, dx + j(), z + j(), q) for i, dx, z, q in ((1, 0, 1.83, .172), (2, .03, 1.96, .131), (3, -.02, 1.99, .172), (4, .03, 1.94, .131), (5, 0, 2.0, .172), (2, -.07, 1.54, .115), (3, .02, 1.53, .115), (4, .03, 1.56, .115), (5, -.03, 1.55, .115))]
def porthole(r):
    b = mesh(); inner = r - .040
    b.lathe([(r, 0), (r - .004, .007), (inner + .004, .008), (inner, -.002)], 'alu', 14, Rx(90)); tint(b, .92)
    b.lathe([(inner + .001, .0015), (0, .003)], 'k_glass', 14, Rx(90))
    for k in range(4):
        a = k * math.pi / 2 + .6; rivet(b, Matrix(), (r - .020) * math.cos(a), (r - .020) * math.sin(a), y=-.0082, r=.0045)
    return finish(b, f'kiosk_port{int(r * 1000)}', lightmap=False, dirt=0)

def kiosk(k, name, box, sheet, shade, lean, yaw, opened, up):
    x0, x1, y0, y1 = box; w, d = x1 - x0, y1 - y0; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    K = T((cx, cy, .12)) @ Matrix.Rotation(math.radians(lean[0]), 4, Vector((math.cos(lean[1]), math.sin(lean[1]), 0))) @ T((0, 0, -.12)) @ Rz(yaw)
    FACE = {s: (R @ T((0, -deep / 2, 0)), wide) for s, (R, wide, deep) in {'s': (Matrix(), w, d), 'n': (Rz(180), w, d), 'e': (Rz(90), d, w), 'w': (Rz(-90), d, w)}.items()}
    b = mesh(); frame = (.47, .475, .47)
    cols = lambda f=1.0: (shade * f * random.uniform(.92, 1.0),) * 3
    seam = {}
    for s, (F, wide) in FACE.items():
        n = 6 if s in 'ns' else 5; pw = (wide - .14) / n; X = [-wide / 2 + .07 + i * pw for i in range(n + 1)]; seam[s] = X
        for i in range(n):
            if opened and s == 's' and 0 < i < 5: continue
            dark = name == 'west' and s == 'n'      # the mural side is dark sheet, only the rose side bright turquoise (1193, 25)
            panel(b, F, X[i] + .0035, X[i + 1] - .0035, SILL, HEAD, 'k_steel' if dark else sheet, cols(.55 if dark else 1.0)); tint(b, tuple(c * random.uniform(.9, 1.15) for c in frame))
            for x in (X[i] + .022, X[i + 1] - .022):
                for z in (SILL + .05, HEAD - .05): rivet(b, F, x, z, y=-.0012)
            tint(b, .55)
        b.box((0, .024, (FLOOR + .32) / 2), (wide - .139, .052, .32 - FLOOR), 'k_frame', .006, F); tint(b, tuple(c * .8 for c in frame))
        b.box((0, .022, (HEAD + .005 + EAVE - .012) / 2), (wide - .139, .048, EAVE - .012 - HEAD - .005), 'k_frame', .006, F); tint(b, frame)
        for i in range(6): rivet(b, F, -wide / 2 + .2 + i * (wide - .4) / 5, FLOOR + .055, y=-.003, r=.010)
        tint(b, .4)
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (w / 2 - .035), sy * (d / 2 - .035), (FLOOR + EAVE) / 2), (.072, .072, EAVE - FLOOR), 'k_frame', .008)
    tint(b, tuple(c * 1.15 for c in frame))
    W2, D2, cut = w / 2 + .045, d / 2 + .045, -w / 2 + 2.0      # chunky pale roof edge (1193); it stops where the map panel stands flush with the north front (25, 179)
    b.box((0, (d / 2 - .06 - D2) / 2, (EAVE + BODY) / 2), (2 * W2, D2 + d / 2 - .06, BODY - EAVE), 'k_frame', .012)
    b.box(((cut + W2) / 2, (d / 2 - .06 + D2) / 2, (EAVE + BODY) / 2), (W2 - cut, D2 - d / 2 + .06, BODY - EAVE), 'k_frame', .012); tint(b, (.93, .91, .86))
    b.box((.9, d / 2 + .004, EAVE - .045), (.13, .008, .045), 'k_frame', .002); tint(b, .9)                                    # small white plate under the roof (25)
    # inside: black behind the seams and in the gap under the roof; an open kiosk has a shallow shop on the south side
    deep = .78; X = seam['s']
    if not opened: b.box((0, 0, 1.375), (w - .075, d - .075, 2.25), 'k_dark', 0)
    else:
        b.box((0, (-d / 2 + deep + d / 2 - .0375) / 2, 1.375), (w - .075, d - deep - .0375, 2.25), 'k_dark', 0)
        for a, c in ((-w / 2 + .0375, X[1]), (X[5], w / 2 - .0375)): b.box(((a + c) / 2, -d / 2 + .03 + (deep - .03) / 2, 1.375), (c - a, deep - .034, 2.25), 'k_dark', 0)
        ya, yb, a, c = -d / 2 + .03, -d / 2 + deep - .012, X[1], X[5]
        face(b, [(a, yb, SILL), (c, yb, SILL), (c, yb, HEAD), (a, yb, HEAD)], 'k_wood')
        face(b, [(a, ya, SILL), (c, ya, SILL), (c, yb, SILL), (a, yb, SILL)], 'k_wood')
        for sy, sz in STEPS:
            b.box(((a + c) / 2, -d / 2 + sy, sz - .016), (c - a - .02, .20, .028), 'k_wood', .004)
            for x in (a + .12, (a + c) / 2, c - .12): b.box((x, -d / 2 + sy + .06, (SILL + sz) / 2), (.03, .03, sz - SILL), 'k_wood', 0)
        tint(b, 1.0)
        for sgn, hx, ang in ((1, X[1], -175.5), (-1, X[5], 176)):                   # two-part doors, folded back against the end panels: nothing shows past the corners (1193)
            F = FACE['s'][0] @ T((hx, -.035, 0)) @ Rz(ang); pw = X[2] - X[1]; a, c = sorted((sgn * .012, sgn * (pw - .004)))
            panel(b, F, a, c, SILL, HEAD, sheet, cols()); tint(b, frame)
            face(b, [(c, .032, SILL), (a, .032, SILL), (a, .032, HEAD), (c, .032, HEAD)], 'k_steel', F, [(u / .24, v / .24) for u, v in ((c, SILL), (a, SILL), (a, HEAD), (c, HEAD))]); tint(b, tuple(x * y for x, y in zip(cols(), (.84, .95, 1.19)))); b.box(((a + c) / 2, .030, (SILL + HEAD) / 2), (.03, .012, HEAD - SILL), 'k_frame', 0, F); tint(b, frame)
            for z in (.55, 1.35, 2.15): hinge(b, F, 0, z)
            handle(b, F, sgn * (pw - .09), 1.18)
    # doors on the east side, and on the south side of a closed kiosk: tall narrow leaves, small bolts, locks at 1.3 and 2 m (1193)
    for s, on in (('e', True), ('s', not opened)):
        if not on: continue
        F, wide = FACE[s]; X = seam[s]; a, m, c = (X[1], X[3], X[5]) if s == 's' else (X[0], X[2], X[4])
        for z in (.55, 1.35, 2.15): hinge(b, F, a + .006, z); hinge(b, F, c - .006, z)
        for x in (m - .05, m + .05):
            for z in (1.30, 2.00): lock(b, F, x, z)
        b.box((m, -.006, 1.35), (.02, .010, 1.95), 'k_frame', 0, F); tint(b, frame)
        if name == 'middle' or s == 's': handle(b, F, m - .11, 1.12)
    # raised map panel over the western part of the north side (western = the reader's right), one plane with the front
    F, wide = FACE['n']; a, c, z0, z1, dp = wide / 2 - 2.0, wide / 2, EAVE - .012, L['panel_top'], .30
    for q, y, wd in ((0.0, .022, .066), (.066, .054, .022)):                      # stepped frame
        for x, z, sx, sz in (((a + c) / 2, z1 - q - wd / 2, c - a - 2 * q, wd), ((a + c) / 2, z0 + q + wd / 2, c - a - 2 * q, wd), (a + q + wd / 2, (z0 + z1) / 2, wd, z1 - z0 - 2 * q - 2 * wd), (c - q - wd / 2, (z0 + z1) / 2, wd, z1 - z0 - 2 * q - 2 * wd)):
            b.box((x, y, z), (sx, .045 if q else .06, sz), 'k_frame', .007, F)
    tint(b, frame)
    pw = (c - a - .176) / 3; pl = [a + .088 + i * pw for i in range(4)]
    for i in range(3): panel(b, F, pl[i] + .004, pl[i + 1] - .004, z0 + .082, z1 - .092, 'k_steel', (.9 * shade,) * 3, y=.052, nx=1, nz=2, rim=.012); tint(b, frame)
    decal(b, F, 'map', a + .11, z0 + .10, c - a - .22, z1 - z0 - .22, y=.0498, snap=False)
    for x in (a + .006, c - .006): b.box((x, .05 + (dp - .05) / 2, (z0 + z1) / 2), (.012, dp - .05, z1 - z0 - .004), 'k_frame', .003, F)      # sheet sides (25)
    b.box(((a + c) / 2, (dp + .05) / 2, z1 - .012), (c - a - .016, dp - .05, .016), 'k_frame', .003, F); b.box(((a + c) / 2, (dp + .06) / 2, BODY + .008), (c - a - .016, dp - .06, .016), 'k_frame', 0, F)
    for q in (0, 1 / 3, 2 / 3, 1): b.box((a + .03 + q * (c - a - .06), dp - .008, (BODY + z1) / 2), (.05, .02, z1 - BODY), 'k_frame', .003, F)      # framed glazed back (17, 82)
    for z in (BODY + .03, z1 - .03): b.box(((a + c) / 2, dp - .008, z), (c - a - .02, .02, .05), 'k_frame', .003, F)
    tint(b, frame); b.box(((a + c) / 2, dp - .022, (BODY + z1) / 2), (c - a - .03, .006, z1 - BODY - .02), 'k_pane', 0, F); tint(b, 1.0)
    for x in (a + .09, c - .09): rivet(b, F, x, z1 - .10, y=-.009, r=.011)
    tint(b, .5)
    # feet: threaded studs on round plates, each to the real ground under it
    Ki = K.inverted()
    for fx in (-w / 2 + .14, -.12, w / 2 - .14):
        for fy in (-d / 2 + .12, d / 2 - .12):
            p = K @ Vector((fx, fy, FLOOR)); g = up(p.x, p.y)[0]; z = (Ki @ Vector((p.x, p.y, g))).z - .003
            b.sweep([(fx, fy, z + .008), (fx, fy, FLOOR + .02)], [.019, .019], 'alu', 6); b.lathe([(.052, 0), (.048, .012), (0, .014)], 'alu', 8, T((fx, fy, z))); b.lathe([(.030, -.012), (.030, .012)], 'alu', 6, T((fx, fy, FLOOR - .025)))
            FEET.append((p.x, p.y, g, (K @ Vector((fx, fy, z))).z))
    tint(b, (.22, .19, .16))
    # paint, tags, residue
    n, e = seam['n'], seam['e']
    holes_ = [(n[i] + (n[i + 1] - n[i]) / 2 + dx, z, q) for i, dx, z, q in ports(k)]
    if name == 'west':
        F = FACE['n'][0]; lw, lh = ATLAS['letters']['m']; lx, lz = round(-lw / 2 / .012) * .012, .60; decal(b, F, 'letters', lx, lz)
        for px, z, q in holes_:                                                   # the paint runs over the lower portholes (25)
            if z < 1.7:
                pts = [(px + (q - .038) * math.cos(t), -.0046, z + (q - .038) * math.sin(t)) for t in (j * math.pi / 10 for j in range(20))]
                face(b, pts, 'k_steel', F, [(p[0] / .24, p[2] / .24) for p in pts]); tint(b, cols())
                face(b, [(x, -.0051, z_) for x, _, z_ in pts], 'k_paint', F, [atlas(cell('letters'), 'k_paint', (p[0] - lx) / lw, (p[2] - lz) / lh) for p in pts]); tint(b, 1.0)
        marks(b, F, (('tag1', -.55, 2.02, .62, 4, False), ('tag0', -1.6, 1.82, .42, -6, False)))
        F = FACE['e'][0]; rw, rh = ATLAS['rose']['m']; decal(b, F, 'rose', d / 2 - .08 - rw, .44)
        marks(b, F, (('ghost1', -1.42, 1.4, .45, 9, True),)); marks(b, FACE['w'][0], (('cloud0', .1, .8, 1.0, 0, False), ('tag3', -.9, 1.1, .8, 5, False)))
        for n_, j in enumerate((1, 2, 4)):                                        # blue and white scrawls on three of the upper panes (25)
            px, z, q = holes_[j]; decal(b, FACE['n'][0], f'scrib{n_}', px - q * .65, z - q * .5, q * 1.3, q, y=-.0045, snap=False, turn=(-14, 5, 17)[n_])
    else:
        spots = {'east': dict(n=(('cloud1', .2, .5, 1.2, 0, False), ('ghost0', -1.5, .55, .9, 6, False), ('cloud0', -.6, 1.2, .8, 0, True)), e=(('cloud0', -1.3, .9, 1.1, 0, True), ('ghost3', .3, 1.3, .6, -9, False), ('cloud1', .1, .4, 1.1, 0, True)), w=(('ghost1', -.9, 1.2, .7, 3, False), ('tag4', .3, .85, .62, -12, False))),
                 'middle': dict(n=(('cloud0', -1.2, .7, 1.3, 0, False), ('tag5', .75, .68, .55, 7, False), ('ghost1', -.3, 1.0, .9, -3, True)), e=(('cloud1', -.2, 1.1, 1.0, 0, False), ('ghost2', -1.25, .6, .62, -4, True)), w=(('ghost3', -.4, 1.4, .6, 11, True), ('cloud0', -.6, .4, 1.2, 0, False)), s=(('tag2', -1.3, 1.30, .75, -5, False), ('ghost0', .5, .9, .7, -8, True)))}[name]
        for s, sp in spots.items(): marks(b, FACE[s][0], sp)
    for s, (F, wide) in FACE.items():
        drips(b, F, -wide / 2 + .08, wide / 2 - .08, HEAD - .005, 2)
        if s in 'en' and name != 'west': torn(b, F, -wide / 2 + .2, wide / 2 - .2, 1)
    for s in ('e', 's'):
        if s == 'e' or not opened: decal(b, FACE[s][0], 'smudge', seam[s][2 if s == 'e' else 3] - .22, 1.02, .32, .34, y=-.0019, snap=False)
    tint(b, 1.0)
    finish(b, 'kiosk_' + name, K, dirt=1.0, ground=.12)
    for j, (px, z, q) in enumerate(holes_):
        copy(PORT[q], f'kiosk_port_{name}{j}', K @ FACE['n'][0] @ T((px, -.001, z)) @ Ry(random.uniform(-40, 40)))

# ---------- flowers: a few bunch meshes, placed many times
def card(b, c, nrm, size, i, cup=.3, spin=0.0):
    """Cupped bloom card from the flora atlas"""
    q = Vector(nrm).normalized().to_track_quat('Z', 'Y').to_matrix().to_4x4(); M = T(c) @ q @ Rz(spin); h = size / 2; x, y = (i % 4) * 256, (i // 4) * 256; at = lambda u, v: atlas((x + 1, y + 1, x + 255, y + 255), 'k_flora', u, v)
    mid = b.v(0, 0, -size * cup * .5); ring = [b.v(sx * h, sy * h, size * cup * .5 * random.uniform(.2, .9)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fs = [b.bm.faces.new((ring[k], ring[(k + 1) % 4], mid)) for k in range(4)]
    for k, f in enumerate(fs):
        for l, uv in zip(f.loops, (((0, 0), (1, 0), (.5, .5)), ((1, 0), (1, 1), (.5, .5)), ((1, 1), (0, 1), (.5, .5)), ((0, 1), (0, 0), (.5, .5)))[k]): l[b.uv].uv = at(*uv)
    b.done(fs, 'k_flora', M, uv=False)
def blade(b, base, tip, width, i):
    """Leaf or spray: a card folded along its middle, from base to tip"""
    a, c = Vector(base), Vector(tip); u = c - a; side = u.cross(Vector((random.uniform(-1, 1), random.uniform(-1, 1), .2))).normalized() * width / 2; fold = u.cross(side).normalized() * width * .16
    x, y = (i % 4) * 256, (i // 4) * 256; at = lambda s, t: atlas((x + 1, y + 1, x + 255, y + 255), 'k_flora', s, t)
    p = [b.v(*v) for v in (a - side * .5 + fold, a, a + side * .5 + fold, c - side + fold, c, c + side + fold)]
    for quad, uu in (((0, 1, 4, 3), ((0, 0), (.5, 0), (.5, 1), (0, 1))), ((1, 2, 5, 4), ((.5, 0), (1, 0), (1, 1), (.5, 1)))):
        f = b.bm.faces.new([p[k] for k in quad]); b.done([f], 'k_flora', uv=False)
        for l, uv in zip(f.loops, uu): l[b.uv].uv = at(*uv)
def posy(name, heads, seed, wrap=None, head=(.075, .13), num=28, tall=1.0):
    """One kind, ragged: small heads at many heights with leaves breaking the outline, some in film or paper (17). Origin at the mouth of the bucket"""
    random.seed(seed); b = mesh(); R = .15 if wrap else .18
    for k in range(num):
        a = k * 2.4 + random.uniform(-.5, .5); q = math.sqrt(random.random()); x, y = math.cos(a) * q * R, math.sin(a) * q * R
        z = (.11 + .17 * (1 - q * q) + random.uniform(-.055, .07)) * tall
        if wrap: z = max(z, .21)                                                  # nothing pokes through the wrapping
        card(b, (x, y, z), (x / R * 1.1 + random.uniform(-.35, .35), y / R * 1.1 + random.uniform(-.35, .35), 1.25 - q + random.uniform(-.2, .2)), random.uniform(*head), heads[k % len(heads)], .42, random.uniform(0, 6.3))
    for k in range(4):
        a = k * 1.6; x, y = math.cos(a) * .08, math.sin(a) * .08; sx, sy = -math.sin(a) * .004, math.cos(a) * .004
        face(b, [(x * .15 - sx, y * .15 - sy, -.14), (x * .15 + sx, y * .15 + sy, -.14), (x + sx, y + sy, .2 * tall), (x - sx, y - sy, .2 * tall)], 'k_stem')
    for k in range(10):
        a = k * .63 + .4; r = random.uniform(.13, .17 if wrap else .28)
        blade(b, (math.cos(a) * .02, math.sin(a) * .02, -.02), (math.cos(a) * r, math.sin(a) * r, random.uniform(.12 if not wrap else .26, .37) * tall), random.uniform(.07, .11), (8, 11, 10)[k % 3])
    if wrap:                                                                     # a sheet rolled round them, its top edge a low uneven wave
        tint(b, 1.0); V = lambda r, a, z: b.v(math.cos(a) * r, math.sin(a) * r, z); ph = random.uniform(0, 6.3)
        lo = [V(.062, k * math.pi / 4, -.04) for k in range(8)]
        hi = [V(random.uniform(.150, .185), k * math.pi / 8, .185 + .032 * math.sin(k * .8 + ph) + random.uniform(-.014, .014)) for k in range(16)]
        fs = [b.bm.faces.new((lo[k], lo[(k + 1) % 8], hi[(2 * k + 2) % 16], hi[2 * k + 1], hi[2 * k])) for k in range(8)]
        b.done(fs, wrap, uv=False)
        for k, f in enumerate(fs):
            for l, uv in zip(f.loops, ((.15, 0), (.8, 0), (.85, .9), (.5, .8), (.12, .9))): l[b.uv].uv = (uv[0], uv[1] + k * .37)
        tint(b, {'k_kraft': (.45, .30, .14), 'k_paper': (.78, .77, .72), 'k_film': (.92, .97, .97)}[wrap])
    return finish(b, 'kiosk_bunch_' + name, lightmap=False, dirt=0)
def stool():
    """Low white plastic stool"""
    b = mesh(); b.box((0, 0, .25), (.34, .34, .035), 'k_white', .01)
    for sx in (-1, 1):
        for sy in (-1, 1): b.sweep([(sx * .17, sy * .17, .001), (sx * .14, sy * .14, .24)], [.016, .022], 'k_white', 5)
    return finish(b, 'kiosk_stool', lightmap=False, dirt=.4)
def bucket(name, r, h, mat, flare=1.0, sides=16):
    b = mesh(); b.lathe([(0, 0), (r * .78, 0), (r * flare, h), (r * flare * 1.07, h + .014), (r * flare * .93, h + .006), (r * .76, h * .45), (0, h * .45)], mat, sides)
    return finish(b, 'kiosk_' + name, lightmap=False, dirt=.6)
def crate():
    b = mesh(); w, d, h = .42, .32, .26
    for sx in (-1, 1):
        for sy in (-1, 1): b.box((sx * (w / 2 - .015), sy * (d / 2 - .015), h / 2), (.03, .03, h), 'black', 0)
    for z in (.015, .12, h - .02):
        for sy in (-1, 1): b.box((0, sy * (d / 2 - .008), z), (w - .02, .016, .035), 'black', 0)
        for sx in (-1, 1): b.box((sx * (w / 2 - .008), 0, z), (.016, d - .02, .035), 'black', 0)
    b.box((0, 0, .008), (w - .03, d - .03, .012), 'black', 0); return finish(b, 'kiosk_crate', lightmap=False, dirt=.5)
def chair():
    """White plastic chair, front towards -Y"""
    b = mesh(); b.box((0, 0, .435), (.46, .44, .035), 'k_white', .014)
    for sx in (-1, 1):
        for sy in (-1, 1): b.sweep([(sx * .235, sy * .235, .002), (sx * .20, sy * .19, .43)], [.017, .024], 'k_white', 7)
        b.sweep([(sx * .20, .19, .43), (sx * .21, .225, .64), (sx * .195, .265, .84)], [.024, .021, .018], 'k_white', 7); b.sweep([(sx * .235, -.19, .43), (sx * .255, -.17, .63), (sx * .25, .0, .655), (sx * .21, .22, .65)], [.019, .022, .022, .016], 'k_white', 7)
    for z, y, h in ((.80, .262, .085), (.62, .228, .04), (.53, .212, .035)): b.box((0, y, z), (.40, .018, h), 'k_white', .007)
    return finish(b, 'kiosk_chair', lightmap=False, dirt=.35)
def wheelie():
    """Green bin of 120 litres, lid hinge and handle towards +Y"""
    b = mesh()
    def shell(z0, z1, w0, d0, w1, d1, bev=.02):
        lo = [b.v(sx * w0 / 2, sy * d0 / 2, z0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; hi = [b.v(sx * w1 / 2, sy * d1 / 2, z1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        fs = [b.bm.faces.new(lo[::-1]), b.bm.faces.new(hi)] + [b.bm.faces.new((lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k])) for k in range(4)]
        rim = bmesh.ops.bevel(b.bm, geom=list({e for f in fs for e in f.edges}), offset=bev, segments=1, affect='EDGES', profile=.5)['faces']; b.done(flood(rim), 'green')
    shell(.07, .83, .37, .42, .47, .53, .035); shell(.82, .875, .50, .565, .50, .565, .012); shell(.868, .925, .495, .57, .44, .50, .022)
    b.sweep([(-.20, .315, .87), (.20, .315, .87)], [.017, .017], 'green', 6)
    for sx in (-1, 1):
        b.box((sx * .19, .29, .865), (.04, .07, .05), 'green', .006); b.lathe([(0, -.03), (.10, -.022), (.10, .022), (0, .03)], 'black', 9, T((sx * .215, .20, .10)) @ Ry(90)); b.box((sx * .10, -.245, .45), (.035, .02, .60), 'green', .006)
    tint(b, .7); return finish(b, 'kiosk_bin', lightmap=False, dirt=.7)

# ---------- parasols
def parasol(name, x, y, z, R, apex, cloth, tilt, rot):
    """A peaked canvas on ten ribs, pulled tight between them, tips drooping, a loose uneven hem (1193, 17)"""
    b = mesh(); N = 10; drop = R * random.uniform(.27, .31)
    def rib(k, s): a = rot + k * 2 * math.pi / N; return Vector((R * s * math.cos(a), R * s * math.sin(a), apex - drop * s - .055 * math.sin(math.pi * s) - .022 * max(0, s - .72) / .28))
    def pt(k, t, s, dz=0.0, out=1.0):
        p = rib(k, s).lerp(rib(k + 1, s), t); belly = math.sin(math.pi * t)
        return ((p.x * (1 - .02 * belly)) * out, (p.y * (1 - .02 * belly)) * out, p.z - .024 * s * belly + .008 * s * noise.noise(p * 3.1 + Vector((R * 7, 0, 0))) + dz)
    T_ = (0, .25, .5, .75); S_ = (.28, .55, .8, 1.0); M = 4 * N; hem = .088
    g = [[b.v(*pt(k, t, q)) for k in range(N) for t in T_] for q in S_]; top_ = b.v(0, 0, apex)
    low = [b.v(*pt(k, t, 1.0, -hem, 1.006)) for k in range(N) for t in T_]
    fs = [b.bm.faces.new((top_, g[0][i], g[0][(i + 1) % M])) for i in range(M)]
    fs += [b.bm.faces.new((a[i], c[i], c[(i + 1) % M], a[(i + 1) % M])) for a, c in zip(g, g[1:]) for i in range(M)]
    fs += [b.bm.faces.new((g[-1][i], low[i], low[(i + 1) % M], g[-1][(i + 1) % M])) for i in range(M)]
    where = [[(i % 4) / 4 + (i // 4), None] for i in range(M)]; uvs = [[(0, 0), (i / 4, .3), ((i + 1) / 4, .3)] for i in range(M)]       # u counts the panels: a seam on every rib
    uvs += [[(i / 4, va), (i / 4, vc), ((i + 1) / 4, vc), ((i + 1) / 4, va)] for va, vc in ((.3, .55), (.55, .8), (.8, 1.0)) for i in range(M)]
    uvs += [[(i / 4, 1.0), (i / 4, 1.12), ((i + 1) / 4, 1.12), ((i + 1) / 4, 1.0)] for i in range(M)]
    b.done(fs, cloth, uv=False)
    for f, uv in zip(fs, uvs):
        f.smooth = True
        for l, u in zip(f.loops, uv): l[b.uv].uv = u
    for i in range(M): b.bm.edges.get((g[-1][i], g[-1][(i + 1) % M])).smooth = False
    tint(b, tuple(c / .78 for c in PARASOL[cloth]))
    for k in range(N): b.sweep([pt(k, 0, q, -.012) for q in (.05, .28, .55, .8, .99)], [.0065] * 5, 'alu', 3)
    b.sweep([(0, 0, .02), (0, 0, apex - .02)], [.019, .019], 'alu', 7); b.lathe([(.032, -.015), (.026, .02), (0, .06)], 'alu', 8, T((0, 0, apex))); tint(b, .9)
    for k in range(N): b.sweep([(0, 0, apex - drop - .18), pt(k, 0, .55, -.016)], [.0065] * 2, 'alu', 3)
    tint(b, .8)
    b.lathe([(0, 0), (.165, 0), (.178, .245), (.158, .258), (.146, .236), (0, .236)], 'k_pail', 14); tint(b, .9); b.lathe([(.032, .23), (.030, .32), (0, .32)], 'alu', 8); tint(b, .8)
    return finish(b, 'kiosk_parasol_' + name, T((x, y, z)) @ Matrix.Rotation(math.radians(tilt[0]), 4, Vector((math.cos(tilt[1]), math.sin(tilt[1]), 0))), dirt=.35, ground=0)

# ---------- everything
def place_on(up, ob, name, x, y, heading=0.0, z=None, s=1.0, tip=0.0):
    z = up(x, y)[0] - .002 if z is None else z
    copy(ob, name, T((x, y, z)) @ Rz(heading) @ Rx(tip) @ Matrix.Scale(s, 4)); return z

def build():
    random.seed(2022); materials(); FEET.clear(); PORT.clear()
    boxes = dict(zip(('east', 'middle', 'west'), L['boxes']))
    up = paving([(x, y) for b in boxes.values() for x in (b[0] - .9, (b[0] + b[1]) / 2, b[1] + .9) for y in (b[2] - 1.6, (b[2] + b[3]) / 2)])
    PORT.update({q: porthole(q) for q in sorted({q for *_, q in ports(0)})})
    #      name, sheet, shade, lean (deg, direction), yaw, shop open (1193: parasols at the eastern one; the western is the florist, 25)
    for k, (name, sheet, shade, lean, yaw, opened) in enumerate((('east', 'k_steel', 1.0, (.28, .4), .5, True), ('middle', 'k_steel', .86, (.42, 2.3), -.6, False), ('west', 'k_turq', .95, (.2, 4.4), .25, True))):
        random.seed(300 + k); kiosk(k, name, boxes[name], sheet, shade, lean, yaw, opened, up)
    KINDS = (('yellow', (7, 7, 3)), ('sun', (3, 3, 7)), ('gold', (12, 12, 7)), ('orange', (2, 13, 2)), ('red', (0, 0, 13)), ('pink', (1, 1, 13)), ('white', (4, 4, 15)), ('purple', (5, 5, 14)), ('rose', (6, 1, 1)))
    wraps = {1: 'k_film', 3: 'k_kraft', 5: 'k_film', 6: 'k_paper', 8: 'k_film'}
    flora_ = [posy(n, h, i + 1, wraps.get(i)) for i, (n, h) in enumerate(KINDS)]
    flora_ += [posy('lily', (4, 1), 31, head=(.11, .14), num=12, tall=1.5), posy('lilypink', (13, 6), 32, head=(.10, .13), num=11, tall=1.7), posy('green', (10, 8, 11), 41, num=22, tall=1.25)]
    K = {n: i for i, n in enumerate([n for n, _ in KINDS] + ['lily', 'lilypink', 'green'])}; green = flora_[K['green']]
    bk, pot, white = bucket('bucket', .125, .27, 'k_tub', 1.08, 12), bucket('vase', .105, .46, 'k_pail', 1.25, 12), bucket('pail', .14, .24, 'k_pail', 1.04, 12)
    bki, whi = bucket('bucket_in', .125, .27, 'k_tub', 1.08, 8), bucket('pail_in', .125, .26, 'k_pail', 1.1, 8)          # on the steps, mostly hidden
    cr, ch, bin_, st = crate(), chair(), wheelie(), stool()
    for o in [*PORT.values(), *flora_, bk, pot, white, bki, whi, cr, ch, bin_, st]: kit.top.objects.unlink(o)
    random.seed(17); count = iter(range(10000))
    def flowers(x, y, z=None, holder=bk, h=.27, kind=None, s=None):
        i = next(count); s = s or random.uniform(.85, 1.15); hs = random.uniform(.85, 1.1); z = up(x, y)[0] - .002 if z is None else z
        place_on(up, holder, f'kiosk_hold{i}', x, y, random.uniform(0, 360), z, hs)
        place_on(up, flora_[random.randrange(len(flora_)) if kind is None else kind], f'kiosk_flower{i}', x, y, random.uniform(0, 360), z + h * hs - .03, s, random.uniform(-9, 9))
    def shelves(cx, y0, width, rows):                  # groups of one kind, overlapping into masses that hide the steps (17); '-' is a gap
        for (sy, sz), names in zip(STEPS, rows):
            names = names.split()
            for i, n in enumerate(names):
                if n == '-': continue
                x = cx - width / 2 + i * width / (len(names) - 1) + random.uniform(-.06, .06); w_ = random.random() < .3
                flowers(x, y0 + sy + random.uniform(-.05, .05), sz + random.uniform(-.05, .08), holder=whi if w_ else bki, h=.26 if w_ else .27, kind=K[n], s=random.uniform(1.0, 1.28))
    def stooled(x, y, kind=None):
        g_ = up(x, y)[0] - .002; place_on(up, st, f'kiosk_stool{next(count)}', x, y, random.uniform(-25, 25), g_); flowers(x, y, g_ + .266, kind=kind)
    # eastern stall (1193, 17): shop open to the south, buckets on the shelves, stools, stands and the paving, three parasols
    x0, x1, y0, _ = boxes['east']; cx = (x0 + x1) / 2
    shelves(cx, y0, 1.84, ('white pink pink green red rose green', 'red red green white purple purple lily', 'orange orange gold green - pink pink', 'sun sun yellow lily - yellow white'))
    b = mesh(); g0 = up(cx, y0 - .5)[0]
    for x, w, h in ((cx - .55, .9, .46), (cx + .5, .8, .34)):                   # two low black stands
        b.box((x, y0 - .46, g0 + h), (w, .30, .03), 'black', 0)
        for sx in (-1, 1):
            for sy in (-1, 1): b.box((x + sx * (w / 2 - .03), y0 - .46 + sy * .12, g0 + h / 2 - .004), (.028, .028, h), 'black', 0)
        for i in range(3): flowers(x - w / 2 + .14 + i * (w - .28) / 2, y0 - .46, g0 + h + .015)
    finish(b, 'kiosk_stands', dirt=.4, ground=.12)
    for x, y, kind in ((x0 + .12, -.78, 4), (x0 + .45, -.98, 0), (cx - .72, -.80, 6), (cx - .25, -.76, 8), (cx + .22, -.86, 5), (cx + .62, -.74, 3), (x1 - .42, -.90, 7), (x1 + .02, -.78, 2), (x0 + .62, -.76, 9), (cx + .92, -.90, 10), (cx - 1.0, -.96, 1), (cx + .05, -.86, 4)): flowers(x, y0 + y, kind=kind)
    for x, y, kind in ((x0 + .80, -.95, 3), (cx + .02, -1.08, 0), (x1 - .72, -1.06, 1)): stooled(x, y0 + y, kind)
    for x, y, kind in ((x0 + .25, -1.20, 3), (cx - .35, -1.12, 2), (x1 - .30, -1.24, 6)): flowers(x, y0 + y, holder=pot, h=.46, kind=kind, s=1.05)
    for x, y in ((x0 + .28, -.88), (cx - .92, -.92), (cx - .05, -.80), (cx + .42, -.96), (cx + .98, -.86), (x1 - .15, -.92)):      # foliage between and behind the flowers
        place_on(up, bk, f'kiosk_hold{next(count)}', x, y0 + y, random.uniform(0, 360)); place_on(up, green, f'kiosk_green{next(count)}', x, y0 + y, random.uniform(0, 360), up(x, y0 + y)[0] + .30, random.uniform(.9, 1.2))
    for i, (x, y, a) in enumerate(((x0 - .12, -.45, 12), (cx + 1.02, -.42, -20))): place_on(up, cr, f'kiosk_crate_e{i}', x, y0 + y, a)
    place_on(up, ch, 'kiosk_chair_e', x1 + .48, y0 - .55, 62); place_on(up, white, 'kiosk_pail_e0', x1 + .20, y0 - 1.32); flowers(cx - .75, y0 - 1.36, holder=white, h=.2, kind=4)
    for name, x, y, R, h, cloth, tilt, rot in (('e0', x0 + .15, y0 - 1.45, 1.25, 2.30, 'k_cream', (4.0, .7), .1), ('e1', cx + .30, y0 - 1.62, 1.36, 2.52, 'k_warm', (4.5, -1.3), .3), ('e2', x1 + .40, y0 - 1.15, 1.08, 2.20, 'k_cream', (6.0, 2.6), .2)):
        parasol(name, x, y, up(x, y)[0] - .002, R, h, cloth, tilt, rot)
    # western stall: the florist, smaller
    x0, x1, y0, _ = boxes['west']; cx = (x0 + x1) / 2
    shelves(cx, y0, 1.66, ('pink pink white green purple rose', 'yellow sun green red red lily', 'white orange orange gold green -'))
    for x, y, kind in ((x0 + .5, -.62, 1), (x0 + .85, -.82, 0), (cx - .1, -.60, 5), (cx + .28, -.85, 2), (x1 - .45, -.64, 4)): flowers(x, y0 + y, kind=kind)
    stooled(cx + .72, y0 - .80, 6); flowers(cx - .42, y0 - .92, holder=pot, h=.46, kind=3); place_on(up, cr, 'kiosk_crate_w0', x1 - .15, y0 - 1.0, 30)
    for name, x, y, R, h, cloth, tilt, rot in (('w0', x0 + .55, y0 - 1.45, 1.15, 2.34, 'k_cream', (4.5, 1.9), .25), ('w1', x1 - .30, y0 - 1.55, 1.05, 2.25, 'k_cream', (5.0, -.6), .0)):
        parasol(name, x, y, up(x, y)[0] - .002, R, h, cloth, tilt, rot)
    # wheeled bins between and beside the boxes (82, 1193), white pails at the foot of the middle one (82)
    for i, (x, y, a) in enumerate(((boxes['east'][1] + .36, -69.25, 90), (3.42, -68.95, 8), (-3.55, -69.15, -101))): place_on(up, bin_, f'kiosk_bin_{i}', x, y, a)
    for i, (x, y) in enumerate(((2.02, -69.55), (1.99, -69.18), (2.08, -68.78))): place_on(up, white, f'kiosk_pail_m{i}', x, y, i * 40, s=.92 + .05 * i)
    for x, y, g_, z in FEET: assert -.008 < z - g_ < .001, ('foot not on the ground', x, y, z - g_)
