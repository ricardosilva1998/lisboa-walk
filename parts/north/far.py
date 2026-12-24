# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version for more than about 130 m: python3 tools/slot.py blender -b --factory-startup -P parts/north/far.py  (after build.py, reads its part.blend)
Plain volumes with the main profiles; windows, joints, garlands and dirt are in one picture of 2048 x 2048, taken straight on from our own full model, colour only, with the dirt-dark of the hollows.
Writes part_far.glb, part_far.blend and tex/far_c.webp."""
import math, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Matrix, Vector
from mesh import Mesh, box, lathe, prism
import mats, tex, standins
from build import FRAME, doubled, export, make
from sizes import *
from front import ATT, P, flat, sweep
from portico import DEPTH
LIMIT, MB, PX, K = 25_000, 3.0, 2048, 28.0            # triangles, file, picture, pixels per metre
FRONT = ('columns', 'cap_columns', 'colblock', 'entablature', 'pediment', 'steps', 'cap_portico', 'leafspan', 'rosette', 'end_', 'ceiling', 'fig_')      # stands before the wall behind the portico
# region of the picture: (left, bottom) in pixels, pixels per metre, world range (u0, u1, z0, z1), camera matrix columns (right, up, back), place in depth, last depth, portico shown?
R = {'front': ((0, 0), K, (-36.5, 36.5, -.9, 19.1), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 40, None, False), 'west': ((0, 570), K, (-130.5, -92.5, -.9, 19.1), ((0, -1, 0), (0, 0, 1), (-1, 0, 0)), 80, None, True),
     'east': ((0, 1140), K, (92.5, 130.5, -.9, 19.1), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), 80, None, True), 'portico': ((1070, 570), K, (-15.8, 17.3, -.9, 19.1), ((1, 0, 0), (0, 0, 1), (0, -1, 0)), 40, WALL - 3.9 - 40, True),
     'back': ((1070, 1140), 13.0, (-36.5, 36.5, -.9, 25.6), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), 180, None, False), 'top': ((0, 1712), 12.0, (-36.5, 36.5, 99, 127), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 60, None, False)}
def picture():
    """Take the six views and lay them into one picture."""
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'part.blend')); s = bpy.context.scene; r = s.render; r.engine = 'CYCLES'; r.film_transparent = True; s.cycles.samples = 24; s.cycles.use_denoising = False; s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n, l = m.node_tree.nodes, m.node_tree.links; p = n.get('Principled BSDF'); c = p.inputs['Base Color']; ao = n.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .9; ao.samples = 8; k = n.new('ShaderNodeMapRange'); k.inputs[3].default_value = .35; l.new(ao.outputs['AO'], k.inputs[0]); x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        x.inputs[6].default_value = c.default_value; l.new(k.outputs[0], x.inputs[7]); e = n.new('ShaderNodeEmission'); l.new(x.outputs[2], e.inputs[0]); l.new(e.outputs[0], n['Material Output'].inputs[0])
        if c.links: l.new(c.links[0].from_socket, x.inputs[6])
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; full = np.zeros((PX, PX, 4), np.float32); file = HERE / 'cache/far.png'
    for name, ((px, pz), k, (u0, u1, z0, z1), axes, depth, last, portico) in R.items():
        for ob in bpy.data.objects:
            if ob.type == 'MESH': n = ob.name.removeprefix('north_'); f = n.startswith(FRONT) or n == 'banners'; ob.hide_render = f and not portico or ob.name in ('fig_apex', 'fig_left', 'fig_right') or n.startswith('lamps')
        w, h = round((u1 - u0) * k), round((z1 - z0) * k); r.resolution_x, r.resolution_y = w, h; cam.data.ortho_scale = max(u1 - u0, z1 - z0); at = np.array(axes[0]) * (u0 + u1) / 2 + np.array(axes[1]) * (z0 + z1) / 2
        back = {'front': (0, depth, 0), 'portico': (0, depth, 0), 'west': (-depth, 0, 0), 'east': (depth, 0, 0), 'back': (0, depth, 0), 'top': (0, 0, depth)}[name]; cam.matrix_world = Matrix.Translation(at + back) @ Matrix(axes).transposed().to_4x4(); cam.data.clip_end = last or 300; r.filepath = str(file); bpy.ops.render.render(write_still=True)
        i = bpy.data.images.load(str(file)); a = np.zeros(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); full[pz:pz + h, px:px + w] = a.reshape(h, w, 4)
    file.unlink(); c, a = full[..., :3], (full[..., 3] > .5).astype(np.float32)
    for _ in range(24):      # colours grow over the empty edges, or the sky would bleed in when the picture gets small
        t = [(np.roll(c * a[..., None], s_, x), np.roll(a, s_, x)) for s_ in (1, -1) for x in (0, 1)]; w = sum(q for _, q in t); g = sum(q for q, _ in t) / np.maximum(w, 1)[..., None]; c = np.where(a[..., None] > 0, c, g); a = np.maximum(a, w > 0)
    c[a == 0] = tex.hexc('8d867b'); tex.TEX = HERE / 'tex'; tex.save(c, 'far_c', 82)
def shape():
    """The building as plain volumes, in the frame of the front."""
    walls, port, roof = Mesh(), Mesh(), Mesh(); S = 'far'; a, b = X0, X1; side = lambda ys, x: [(WALL - y, x) for y in ys]
    plan = [(PAV, a), (PAV, PAV_L[1]), (0, PAV_L[1]), (0, PAV_R[0]), (PAV, PAV_R[0]), (PAV, b)] + side([Y1], b - SIDE) + side([Y1], a + SIDE); plan[5:6] = [(PAV, b - SIDE)]; plan[0] = (PAV, a + SIDE); n = len(plan)
    sweep(walls, plan, [(.06, FOOT), (.06, PLINTH), (0, PLINTH), (0, STRING[0]), (.10, STRING[0] + .04), (.10, STRING[1] - .02), (0, STRING[1]), (0, ARCHI + .3)], (0, n), S, ease=0)
    for p, q in PILASTERS: box(walls, 0, PIL, p + .006, q - .006, FOOT, ARCHI + .05, S)
    for x0, x1 in ((X0, X0 + SIDE + .1), (X1 - SIDE - .1, X1)): box(walls, WALL - Y1, PIL, x0, x1, 6.0, ARCHI + .05, S) if 0 else [box(walls, WALL - y - 1.02, min(0, WALL - y), x0, x1, FOOT, ARCHI + .05, S) for y in (Y0, Y1 - 1.02)]
    c = PAV; crown = [(.4, a), (.4, PAV_L[1]), (.25, PAV_L[1]), (.25, PAV_R[0]), (.4, PAV_R[0]), (.4, b), (WALL - Y1, b), (WALL - Y1, a)]
    sweep(walls, crown, [(-.4, ARCHI), (.05, ARCHI), (.09, 11.66), (.18, 11.97), (0, FRIEZE), (0, 12.93), (.10, 13.07), (.22, 13.09), (.30, 13.36), (.60, 13.38), (.62, 13.6), (PROJ, 13.70), (PROJ, LIP), (-.1, CORN_TOP + .02)], (0, 8), S, ease=0)
    sweep(walls, crown, [(.17, 13.8), (.17, 13.93), (0, 13.95), (0, SILL), (-.16, SILL + .01), (-.16, 17.12), (-.03, 17.24), (-.08, 17.3), (-.08, 17.57), (.04, 17.68), (.20, 17.87), (.20, 17.93), (0, 17.98), (0, PARAPET), (-.5, PARAPET + .03)], (0, 8), S, ease=0)
    for p, w in ATTIC_PILASTERS: box(walls, .2, .36, p - w / 2, p + w / 2, SILL, 17.2, S)
    # portico
    o1, o0, mid = PFRIEZE, PFRIEZE - DEPTH, (PF[0] + PF[1]) / 2; ent = [(.05, ARCHI), (.09, 11.66), (.18, 11.97), (0, FRIEZE), (0, 12.93), (.10, 13.07), (.22, 13.09), (.30, 13.36), (.60, 13.38), (.62, 13.6), (PROJ, 13.70), (PROJ, LIP), (-.1, CORN_TOP)]; sweep(port, [(.2, PF[0]), (o1, PF[0]), (o1, PF[1]), (.2, PF[1])], ent, None, S, ease=0)
    port.add([(.2, PF[0], ARCHI), (.2, PF[1], ARCHI), (o1 + .05, PF[1], ARCHI), (o1 + .05, PF[0], ARCHI)], [[0, 1, 2, 3]], S); e0, e1 = PF[0] - PROJ, PF[1] + PROJ; k = (APEX - LIP) / (mid - e0); up = lambda y, d: APEX - d - k * abs(y - mid)
    port.add([(o1 - .15, PF[0], CORN_TOP - .1), (o1 - .15, PF[1], CORN_TOP - .1), (o1 - .15, mid, up(mid, .6))], [[0, 1, 2]], S)
    for s in (-1, 1):
        e = mid + s * (mid - e0)
        for d0, d1, o in ((0, .37, PROJ), (.36, .62, .24)):
            q = [(e if d0 == 0 else e - s * .8, up(e if d0 == 0 else e - s * .8, d0)), (mid, up(mid, d0)), (mid, up(mid, d1)), (e if d0 == 0 else e - s * .8, up(e if d0 == 0 else e - s * .8, d1))]; prism(port, q[::s], 0 if d0 == 0 else o1 - .2, o1 + o, S)
    for x0, x1, y0, y1, z in STATUE_BLOCKS: box(port, WALL - y1, WALL - y0, x0, x1, max(LIP, up(min(max(mid, x0), x1), .5)), z, S)
    w, z0, z1 = BLOCK
    for y in COLUMNS:
        box(port, COL - w / 2, COL + w / 2, y - w / 2, y + w / 2, z0, z1, S); t = Mesh(); lathe(t, [(.66, z1), (.66, z1 + .16), (.54, z1 + .3), (.56, z1 + .42)] + [*SHAFT] + [(.47, 11.0), (.5, 11.14), (.62, 11.36), (.66, 11.4)], (0, 0, 0), S, 14); port.join(t, (COL, y, 0)); box(port, COL - .72, COL + .72, y - .72, y + .72, 11.39, 11.5, S)
    for y in COLUMNS: box(walls, 0, PIL - PAV, y - .51, y + .51, FLOOR, ARCHI, S)
    for i, y in enumerate(BAYS): port.add([(COL - .06, y - 1, 4.62), (COL - .06, y + 1, 4.62), (COL - .06, y + 1, 10.92), (COL - .06, y - 1, 10.92)], [[0, 1, 2, 3]], S)      # one sheet: a second one 2 cm behind it fought with it from 150 m
    x0, x1, ya, yb = STEPS; top = WALL - BLOCKS_Y[1]; box(port, 0, top, COLUMNS[0] - .73, COLUMNS[5] + .73, FOOT, FLOOR, S)
    for i in range(5): box(port, top - .4 * (i < 4), WALL - ya - i * (yb - ya) / 4, x0 + .01 * i, x1 - .01 * i, FOOT, G + (i + 1) * (FLOOR - G) / 5, S)
    for p, q in ((COLUMNS[0] - .75, x0), (x1, COLUMNS[5] + .75)): box(port, top - .3, WALL - BLOCKS_Y[0], p, q, FOOT, PED_TOP, S)
    ra, rb, foot, h0, h1 = RAMP
    for s, (px, py) in zip((-1, 1), PEDESTALS):
        a0, a1, end = (COLUMNS[5] + .75 if s > 0 else COLUMNS[0] - .75), px, AXIS + s * foot; box(port, WALL - py - .67, WALL - py + .67, px - .75, px + .75, FOOT, LAMP_TOP, S)
        q = [(a0, FOOT), (a1, FOOT), (a1, h1), (a0, h0)][::s]; prism(port, q, WALL - rb, WALL - ra, S); box_ = [(WALL - rb, a0, FLOOR), (WALL - rb, a1 + s * .7, G - .02), (0, end, G - .02), (0, a0, FLOOR)]; port.add(box_, [[0, 1, 2, 3][::s]], S)
    # annexes and roof
    for s, x in ((-1, ANNEX_X[0]), (1, ANNEX_X[1])):
        i, (y0, y1) = X0 + SIDE if s < 0 else X1 - SIDE, ANNEX_Y; line = [(WALL - y1, i), (WALL - y1, x), (WALL - y0, x), (WALL - y0, i)][::-s]
        sweep(walls, line, [(0, FOOT), (0, 5.75), (.08, 5.92), (.25, 6.03), (.25, 6.12), (0, 6.21), (0, 6.36), (-.06, 6.36), (-.06, 6.98), (.02, 6.98), (.02, ANNEX_TOP), (-.26, ANNEX_TOP), (-.26, 6.2)], None, S, ease=0); y = sorted((i, x)); walls.add([(WALL - y1, y[0], 6.2), (WALL - y0, y[0], 6.2), (WALL - y0, y[1], 6.2), (WALL - y1, y[1], 6.2)], [[0, 1, 2, 3][::1]], S)
    e = .5; f, g = WALL - Y0 - e, WALL - BACK_EAVE; r = WALL - 114.2; v = [(f, a + e, EAVE), (f, b - e, EAVE), (g, b - e, EAVE), (g, a + e, EAVE), (r, RIDGE_X[0], RIDGE), (r, RIDGE_X[1], RIDGE)]; roof.add(v, [[0, 1, 5, 4], [1, 2, 5], [2, 3, 4, 5], [3, 0, 4]], S)
    roof.add([(f + .6, a, EAVE - .15), (f + .6, b, EAVE - .15), (WALL - Y1, b, EAVE - .15), (WALL - Y1, a, EAVE - .15)], [[0, 1, 2, 3]], S); box(roof, WALL - 128.6, WALL - 119.3, -8.5, 1.2, 18.4, 21.8, S); return {'far_walls': walls, 'far_portico': port, 'far_roof': roof}
def look(part):
    """UVs: the view that sees a face most squarely. Ledges take the colour of the wall line they lie on."""
    def f(co, n):
        o, y, z = co.T; X, Y = y, WALL - o; nx, ny = n[:, 1], -n[:, 0]; w = np.where(np.abs(nx) > np.abs(ny), np.where(nx < 0, 1, 2), np.where(ny < 0, 0, 3)); flat_ = np.abs(n[:, 2]) > .8
        if part == 'far_roof': w = np.where(n[:, 2] > .3, 4, w)
        else: w = np.where(flat_, np.where(Y < 99.4, 0, np.where(X < X0 + 1.5, 1, np.where(X > X1 - 1.5, 2, 3))), w)
        out = np.zeros((len(o), 2))
        for i, name in enumerate(('front', 'west', 'east', 'back', 'top')):
            name = 'portico' if name == 'front' and part == 'far_portico' else name; (px, pz), k, (u0, u1, z0, z1), *_ = R[name]; u = {'west': -Y, 'east': Y, 'back': -X}.get(name, X); q = w == i; t = Y if name == 'top' else z
            out[q] = np.stack([(px + (np.clip(u, u0 + .1, u1 - .1) - u0) * k) / PX, (pz + (np.clip(t, z0 + .1, z1 - .1) - z0) * k) / PX], 1)[q]
        return out
    return lambda mat: f

if __name__ == '__main__':
    if '--shape' not in sys.argv: picture()
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('north_far'); bpy.context.scene.collection.children.link(coll); M = {'far': mats._material('far', rough=.85, img='far', tex=HERE / 'tex')}; total = 0
    for name, m in shape().items(): ob, me = make(name, m, FRAME['front'], coll, M, look(name)); ob.matrix_world = FRAME['front'].to_4x4() @ FRAME['front'].to_3x3().inverted().to_4x4(); n = sum(len(p.vertices) - 2 for p in me.polygons); total += n; print(name, n)
    F = FRAME['front']; spot = lambda p: ((1070 + (COLUMNS[0] + .22 * p[1] + 15.8) * K) / PX, (570 + (8 + .8 * p[2] + .9) * K) / PX)      # the figures borrow their stone from the first column
    for name, m, _, at in standins.build(700): m.m = ['far'] * len(m.f); m.uv = {i: [spot(m.v[a]) for a in f] for i, f in enumerate(m.f)}; ob, me = make(name, m, F, coll, M, look('far_portico')); ob.name = name + '_far'; ob.matrix_world = Matrix.Translation(F @ Vector(at[0])); total += len(m.f)
    bpy.context.view_layer.update(); print('FAR TRIANGLES', total, 'of', LIMIT); print('IN ONE PLANE', *doubled([o for o in coll.objects if 'standin' not in o.name])[:40], sep='\n  '); assert total <= LIMIT; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part_far.blend'), compress=True); export(HERE / 'part_far.glb', MB)
