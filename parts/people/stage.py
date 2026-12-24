# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Put people from a step's cache file on the ground as a collection `people` in a small .blend for parts/people/render.py:
blender -b --factory-startup -P parts/people/stage.py -- --out x.blend --who woman:sim:-12,-58:30 [man:sim:-11,-58.4:200] [--clay]
who = person:step:x,y:turn (degrees, 0 = facing -Y). Hidden skin is deleted; nobody is ever shown undressed."""
import argparse, math, pathlib, sys
import bmesh, bpy, numpy as np
from mathutils import Matrix
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import body as B
GROUND = 0.12


def visible_skin(me):
    """Delete body faces that clothes cover: everything but head, neck and hands (and wrists)."""
    reg = np.empty(len(me.polygons), 'i'); me.attributes['region'].data.foreach_get('value', reg)
    keep = np.isin(reg, [B.REGIONS.index(n) for n in ('head', 'hand')])
    if 'skin' in me.attributes: sk = np.empty(len(me.polygons), 'i'); me.attributes['skin'].data.foreach_get('value', sk); keep = sk > 0
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep[f.index]], context='FACES'); bm.to_mesh(me); bm.free()


def collect(path, name, at, turn, col, clay, frame=36):     # 36 = build.POSED
    with bpy.data.libraries.load(str(path)) as (src, dst): dst.objects = list(src.objects)
    sc = bpy.context.scene; tmp = bpy.data.collections.new('tmp'); sc.collection.children.link(tmp)
    for ob in dst.objects: tmp.objects.link(ob)
    sc.frame_set(frame)
    final = any(ob.get('final') for ob in dst.objects)
    body = next((ob for ob in dst.objects if ob.name.startswith('body')), None)
    for ob in dst.objects:
        if ob.modifiers.get('cloth'): ob.modifiers['cloth'].show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); out = []
    for ob in dst.objects:
        if ob.type != 'MESH' or ob.name.startswith(('body_col', 'shoes_col')): continue
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.transform(ob.matrix_world)
        if ob is body and not final: visible_skin(me)
        if clay and 'card' in me.attributes:      # alpha strand cards mean nothing as clay: show the hair's solid shape only
            cd = np.empty(len(me.polygons), 'i'); me.attributes['card'].data.foreach_get('value', cd)
            bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cd[f.index]], context='FACES'); bm.to_mesh(me); bm.free()
        new = bpy.data.objects.new(f'{name}_{ob.name.split(".0")[0]}', me); col.objects.link(new); out.append(new)
        for p in me.polygons: p.use_smooth = True
        if clay:
            old = me.materials[0] if me.materials else None; me.materials.clear(); me.materials.append(clay_mat(ob.name, old))
    zmin = min(v.co.z for o in out for v in o.data.vertices)
    M = Matrix.Translation((at[0], at[1], GROUND - zmin)) @ Matrix.Rotation(math.radians(turn), 4, 'Z')
    for o in out: o.data.transform(M)
    for ob in dst.objects: bpy.data.objects.remove(ob)
    bpy.data.collections.remove(tmp)
    return out


def clay_mat(name, old=None):
    """Plain clay in one tone per piece. A piece that already has relief in its material (cloth weave, seams, laces) keeps it."""
    key = 'skin' if name.startswith(('body', 'eye', 'brows', 'lashes')) else name.split('.')[0]
    h = (sum(map(ord, key)) % 7) / 7; col = (.52, .42, .36) if key == 'skin' else (.38 + .2 * h, .42 + .1 * h, .52 - .12 * h)
    if old and old.node_tree and old.node_tree.nodes['Principled BSDF'].inputs['Normal'].is_linked and not old.get('alpha'):
        m = old.copy(); b = m.node_tree.nodes['Principled BSDF']
        for l in list(b.inputs['Base Color'].links): m.node_tree.links.remove(l)
    else:
        m = bpy.data.materials.get('clay_' + key) or bpy.data.materials.new('clay_' + key); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = .8
    return m


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--who', nargs='+', required=True); a.add_argument('--clay', action='store_true')
    o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    col = bpy.data.collections.new('people'); bpy.context.scene.collection.children.link(col)
    for w in o.who:
        person, step, xy, turn = w.split(':')
        collect(HERE / 'cache' / f'{person}_{step}.blend', person, [float(t) for t in xy.split(',')], float(turn), col, o.clay)
    bpy.ops.wm.save_as_mainfile(filepath=o.out, compress=True)
    bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()       # pictures by relative path (tex/ when the file is people.blend)
    print('STAGED', o.out, sum(len(ob.data.polygons) for ob in col.objects), 'faces')
