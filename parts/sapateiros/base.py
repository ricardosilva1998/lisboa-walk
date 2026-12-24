# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bridge to the shared kits (parts/south/kit.py, which bridges to parts/buildings): import only, textures and caches go to our own folders. Frames of the two rows and of the arch, clay colours, openings."""
import sys, pathlib, math, random
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'south')]
import numpy as np, kit, tex, drape
from kit import Mesh, Unit, arc, bpy, box, lantern, lathe, mould, panel, prism, reveal, room, slab, tube, turn      # single names only: with the * came kit's own HERE, and a build overwrote parts/south (22 December)
HERE = pathlib.Path(__file__).resolve().parent
tex.TEX = HERE / 'tex'; tex.PH = HERE / 'cache/ph'; drape.CACHE = HERE / 'cache'
def ours(*paths):
    """Every file or folder we write goes through here: under parts/sapateiros or nothing is written. Also the paths the kits write to."""
    root = pathlib.Path(__file__).resolve().parent; assert root.name == 'sapateiros'
    for p in (*paths, tex.TEX, tex.PH, drape.CACHE): assert pathlib.Path(p).resolve().is_relative_to(root), f'would write to {p}, outside {root}'
import street as S
from mathutils import Matrix
T, R = Matrix.Translation, lambda a: Matrix.Rotation(a, 4, 'Z')
# kit frame o = out of the wall, s = to the right, z up. West row: s = y. East row: s = -y. Arch (seen from the south): s = x
FRAME = dict(W=T((S.WX, S.Y0, 0)) @ R(-S.DW) @ T((0, -S.Y0, 0)), E=T((S.EX, S.Y0, 0)) @ R(math.pi - S.DE) @ T((0, S.Y0, 0)), A=T((0, S.Y0, 0)) @ R(-math.pi / 2), G=T((0, 0, 0)))
COL = dict(plaster=(.50, .46, .38), stone=(.46, .44, .40), field=(.55, .30, .03), clay=(.36, .15, .08), white=(.66, .66, .63), green=(.012, .035, .028), wood=(.015, .075, .050), iron=(.02, .02, .02), lead=(.10, .11, .12), pane=(.03, .035, .04), glass=(.10, .13, .15), dark=(.05, .05, .05), black=(.015, .015, .017), grey=(.42, .42, .40), cream=(.60, .55, .42), tiles=(.42, .50, .56), ragged=(.56, .54, .50), tired=(.48, .42, .32), box=(.20, .25, .29), slat=(.45, .45, .43), red=(.35, .01, .012), terracotta=(.45, .10, .04), blue=(.02, .05, .22), gilt=(.38, .22, .10), figure=(.60, .50, .34), brown=(.13, .055, .025), marble=(.27, .30, .33), vault=(.42, .39, .33), sett=(.10, .10, .105), pale=(.36, .34, .30), calcada=(.40, .38, .34), kerb=(.45, .43, .39), matte=(.10, .10, .04), polished=(.36, .34, .30), stains=(.05, .05, .05), words=(.5, .5, .5), lettering=(.5, .1, .1), goods=(.2, .15, .1), yellow=(.70, .40, .02), mesh=(.10, .085, .06), frost=(.45, .48, .44), awn=(.03, .07, .05), awnw=(.5, .46, .38), awnr=(.3, .05, .04), grime=(.1, .09, .07), lampglass=(.55, .58, .54), curtain=(.35, .01, .012), cable=(.03, .03, .03))
def clay():
    M = {}
    for k, c in COL.items(): m = M[k] = bpy.data.materials.new('clay_' + k); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF'].inputs; p['Base Color'].default_value = (*c, 1); p['Roughness'].default_value = .15 if k == 'pane' else .8
    return M
def put_unit(u, key, frame, dz, coll, M, sheets={}):
    """One house or thing into the world: merged meshes and shared instances, lifted by dz to its place on the ramp."""
    F = T((0, 0, dz)) @ FRAME[frame]
    for n, m in u.m.items():
        if m.f: ob = kit._build(m, n if n.startswith('brand_') else f'{key}_{n}', coll, M, kit.mats.autouv(sheets), lightmap=n not in ('iron', 'glass')); ob.data.transform(F)
    for n, m, (o, y, z, ang, sy, sz) in u.inst:
        if n not in _shared: ob = kit._build(m, n, coll, M, kit.mats.autouv(sheets), lightmap=False); _shared[n] = ob.data
        else: ob = bpy.data.objects.new(n, _shared[n]); coll.objects.link(ob)
        ob.matrix_world = F @ T((o, y, z)) @ R(math.radians(ang)) @ Matrix.Diagonal((1, sy, sz, 1))
_shared = {}
def tile_frame(m, y, z0, z1, w, j=.20, out=.03, mat='stone', sill=.16, head=.20, back=-.20, b=.008):
    """Plain stone frame of four pieces; its inner sides are the reveal."""
    a = w / 2
    for q in ((y - a - j, y - a, z0, z1), (y + a, y + a + j, z0, z1), (y - a - j, y + a + j, z1, z1 + head)): box(m, back, out, *q, mat, b)
    if sill: box(m, back, out + .03, y - a - j - .02, y + a + j + .02, z0 - sill, z0, mat, b)
def sash(w, h, rows=2, fan=True, foot=0, frame='green'):
    """White two-leaf window in a dark green frame, middle of its foot at (0, 0), front of the frame at o = 0. Returns mesh and panes. Boxes without backs: 200 triangles."""
    m = Mesh(); a = w / 2; g = .06; P = []; B = lambda y0, y1, z0, z1, o, mat='white', d=.05: box(m, o - d, o, y0, y1, z0, z1, mat)
    for q in ((-a, -a + g, 0, h), (a - g, a, 0, h), (-a + g, a - g, h - g, h), (-a + g, a - g, 0, .04)): B(*q, 0, frame, .09)
    e = a - g; top = h - g; t = top
    if fan: t = h * .74; B(-e, e, t, t + .06, 0, frame, .09); [B(*q, -.03) for q in ((-e, -e + .05, t + .06, top), (e - .05, e, t + .06, top), (-e + .05, e - .05, top - .05, top), (-e + .05, e - .05, t + .06, t + .11))]; B(-.03, .03, t + .06, top, 0, frame, .09); [B(q - .03, q + .03, t + .06, top, -.03) for q in (-.04, .04)]; P += [(-e + .05, -.07, t + .11, top - .05), (.07, e - .05, t + .11, top - .05)]
    for q in (-1, 1):
        c, d = sorted((q * e, 0)); i, k = c + .065, d - .065; f = .04 + .10 + foot; [B(*r, -.03) for r in ((c, i, .04, t), (k, d, .04, t), (i, k, t - .065, t), (i, k, .04, f))]; zs = np.linspace(f, t - .065, rows + 1); [B(i, k, z - .013, z + .013, -.04, 'white', .02) for z in zs[1:-1]]; P += [(i, k, u, v) for u, v in zip(zs, zs[1:])]
    return m, P
def picture(u, name, mat, o, s0, s1, z0, z1, box, size=1024):
    """Flat board that shows a piece of an atlas; box in pixels from its upper left corner."""
    a, b, c, d = box; u[name].add([(o, s0, z0), (o, s1, z0), (o, s1, z1), (o, s0, z1)], [[0, 1, 2, 3]], mat, uv=[(a / size, 1 - d / size), (c / size, 1 - d / size), (c / size, 1 - b / size), (a / size, 1 - b / size)])
def seen(u, *box): u['glass'].win = getattr(u['glass'], 'win', []) + [box]      # one whole window (s0, s1, z0, z1): skin.py puts one room behind all its panes
def rounded(y, w, z0, z1, rise, n=8): a = w / 2; return [(y - a, z0), (y + a, z0)] + arc(y - a, y + a, z1 - rise, rise, n)[::-1]          # opening with an arched head, counter-clockwise
def pierced(m, y0, y1, z0, z1, holes, mat, o=0.):
    """Flat wall with openings of any outline (counter-clockwise polygons that reach down to z0 or stand free): one strip per bay, the head follows the outline."""
    ed = [y0] + [v for h in holes for v in (min(p[0] for p in h), max(p[0] for p in h))] + [y1]
    for a, b in zip(ed[::2], ed[1::2]):
        if b - a > .002: m.add([(o, a, z0), (o, b, z0), (o, b, z1), (o, a, z1)], [[0, 1, 2, 3]], mat)
    for h in holes:
        lo = min(p[1] for p in h); a, b = min(p[0] for p in h), max(p[0] for p in h); up = sorted([p for p in h if p[1] > lo + 1e-6]); n = len(up); m.add([(o, *p) for p in up] + [(o, p[0], z1) for p in up], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], mat)
        if lo > z0 + 1e-6: m.add([(o, a, z0), (o, b, z0), (o, b, lo), (o, a, lo)], [[0, 1, 2, 3]], mat)
