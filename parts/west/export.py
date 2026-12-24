# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part.glb from a finished part.blend. python3 tools/slot.py blender -b --factory-startup parts/west/part.blend -P parts/west/export.py
With `-- --public` it writes part_public.glb instead, without any brand_ object: that one goes online (publish/build.py refuses brand_ names).
Written beside the old file first and swapped in only when it holds every object, so the page never meets a broken one. No meshopt here: that comes at the merge (parts/sky/NOTES.md)."""
import json, os, pathlib, struct, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PUBLIC = '--public' in sys.argv; glb = HERE / ('part_public.glb' if PUBLIC else 'part.glb'); new = glb.with_suffix('.new.glb')
def read(f):
    b = f.read_bytes(); magic, _, size = struct.unpack('<III', b[:12]); assert magic == 0x46546C67 and size == len(b); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
def shrink(f):
    """Colours and normals as 8 bit (panes keep 16, they mirror), uv inside 0..1 as 16 bit, positions as 16 bit steps of a box round each mesh (under .7 mm; the node carries place and size, one factor for all axes so normals stay right); and roughness pictures as their own small files: Blender writes them again, 15 times bigger."""
    g, data = read(f); views = [data[v.get('byteOffset', 0):][:v['byteLength']] for v in g['bufferViews']]
    for m in g['materials']:
        p = m.get('pbrMetallicRoughness', {}); t = p.get('metallicRoughnessTexture')
        if not t: continue
        tx = g['textures'][t['index']]; im = g['images'][tx.get('source', tx.get('extensions', {}).get('EXT_texture_webp', {}).get('source'))]; src = bpy.data.images.get(im['name'] + '.webp') or bpy.data.images.get(im['name'])
        if src and p.get('metallicFactor', 1) == 0: raw = pathlib.Path(bpy.path.abspath(src.filepath)).read_bytes(); assert raw[8:12] == b'WEBP'; views[im['bufferView']] = min(raw, views[im['bufferView']], key=len); im['mimeType'] = 'image/webp'
    fine = {i for m in g['meshes'] for p in m['primitives'] if 'glass' in g['materials'][p['material']]['name'] for i in p['attributes'].values()}
    for kind, k in {(kind, i) for m in g['meshes'] for p in m['primitives'] for kind, i in p['attributes'].items()}:
        a = g['accessors'][k]; v = g['bufferViews'][a['bufferView']]
        if kind == 'POSITION' or a['componentType'] != 5126: continue
        assert not a.get('byteOffset') and 'byteStride' not in v; x = np.frombuffer(views[a['bufferView']], '<f4').reshape(a['count'], -1); sign = kind == 'NORMAL'
        if not sign and (x.max() > 1 or x.min() < 0): continue
        small = kind == 'COLOR_0' or sign and k not in fine; top = {(1, 1): 127, (1, 0): 32767, (0, 1): 255, (0, 0): 65535}[sign, small]; T = '<' + 'ui'[sign] + '21'[small]
        x = np.round(np.clip(x, -1, 1) * top).astype(T); x = np.c_[x, np.zeros((len(x), -x.shape[1] % (4 if small else 2)), T)]
        v['byteStride'] = x.shape[1] * x.itemsize; a['componentType'] = {'<i1': 5120, '<u1': 5121, '<i2': 5122, '<u2': 5123}[T]; a['normalized'] = True; views[a['bufferView']] = x.tobytes(); a.pop('min', 0); a.pop('max', 0)
    for i, m in enumerate(g['meshes']):
        ks = sorted({p['attributes']['POSITION'] for p in m['primitives']}); pos = {k: np.frombuffer(views[g['accessors'][k]['bufferView']], '<f4').reshape(-1, 3).astype(float) for k in ks}; lo = np.min([x.min(0) for x in pos.values()], 0); size = float(max(np.max([x.max(0) for x in pos.values()], 0) - lo)); at = [n for n in g['nodes'] if n.get('mesh') == i]
        if size > 45 or any({'scale', 'matrix', 'children', 'skin'} & set(n) for n in at): continue
        for k, x in pos.items():
            a = g['accessors'][k]; q = np.round((x - lo) / size * 65535).astype('<u2'); assert abs(q / 65535 * size + lo - x).max() < 7e-4; v = g['bufferViews'][a['bufferView']]; assert not a.get('byteOffset') and 'byteStride' not in v
            views[a['bufferView']] = np.c_[q, np.zeros(len(q), '<u2')].tobytes(); v['byteStride'] = 8; a.update(componentType=5123, normalized=True, min=q.min(0).tolist(), max=q.max(0).tolist())
        for n in at: *u, w = n.get('rotation', [0, 0, 0, 1]); u = np.array(u); n['translation'] = (np.array(n.get('translation', [0, 0, 0])) + lo + 2 * np.cross(u, np.cross(u, lo) + w * lo)).round(6).tolist(); n['scale'] = [size] * 3
    for m in g['meshes']:                       # plain materials carry no picture, so nothing reads their uv
        for p in m['primitives']:
            if 'exture"' not in json.dumps(g['materials'][p['material']]): p['attributes'].pop('TEXCOORD_0', 0)
    used = sorted({i for m in g['meshes'] for p in m['primitives'] for i in (*p['attributes'].values(), p['indices'])}); acc = {a: i for i, a in enumerate(used)}; g['accessors'] = [g['accessors'][a] for a in used]
    for p in [p for m in g['meshes'] for p in m['primitives']]: p['attributes'] = {k: acc[a] for k, a in p['attributes'].items()}; p['indices'] = acc[p['indices']]
    held = sorted({a['bufferView'] for a in g['accessors']} | {i['bufferView'] for i in g['images']}); new_ = {v: i for i, v in enumerate(held)}; views = [views[v] for v in held]; g['bufferViews'] = [g['bufferViews'][v] for v in held]
    for q in g['accessors'] + g['images']: q['bufferView'] = new_[q['bufferView']]
    out = b''.join(d + bytes(-len(d) % 4) for d in views); at = 0
    for v, d in zip(g['bufferViews'], views): v['byteOffset'], v['byteLength'] = at, len(d); at += len(d) + -len(d) % 4
    g['buffers'][0]['byteLength'] = len(out)
    for u in ('extensionsUsed', 'extensionsRequired'): g[u] = sorted({*g.get(u, []), 'KHR_mesh_quantization'})
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(out), len(j), 0x4E4F534A) + j + struct.pack('<II', len(out), 0x004E4942) + out)
def main():
    lost = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not pathlib.Path(bpy.path.abspath(i.filepath)).exists()]; assert not lost, lost
    odd = [(i.name, *i.size) for i in bpy.data.images if i.source == 'FILE' and any(s < 1 or s & (s - 1) for s in i.size)]; assert not odd, odd      # power of two only (CONTRACT.md): the page loads big pictures in strips and drops the rest
    if PUBLIC: [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('brand_')]
    want = {o.name for o in bpy.data.collections['west'].all_objects if o.type == 'MESH'}
    bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', export_image_format='AUTO', export_vertex_color='MATERIAL', export_apply=False); shrink(new)
    g, _ = read(new); have = {n['name'] for n in g['nodes'] if 'mesh' in n}; assert have == want, want ^ have
    tris = [sum(g['accessors'][p['indices']]['count'] // 3 for p in m['primitives']) for m in g['meshes']]; mb = new.stat().st_size / 1e6
    print(f"glb {mb:.1f} MB, {sum(tris[n['mesh']] for n in g['nodes'] if 'mesh' in n)} triangles, {len(have)} objects", sorted(n for n in have if n.startswith('brand_')))
    assert not PUBLIC or b'brand_' not in new.read_bytes()
    assert mb <= 22; os.replace(new, glb); print('WROTE', glb)
main()
