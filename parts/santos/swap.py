# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Takes named meshes' materials from one build into another: keeps the released ground (floor.glb), whose cache/floors.npz is lost, and brings in new houses.
python3 swap.py released.glb new.glb out.glb far:santos_plain far:santos_glass      # mesh:material
Self-check: every other primitive stays byte for byte."""
import json, struct, sys
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def read(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b[28 + n:])
def raw(j, b, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; s = v.get('byteStride', SIZE[a['componentType']] * N[a['type']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return a, v, bytes(b[o:o + s * a['count']]).ljust(s * a['count'], b'\0')      # whole strides: three.js refuses a view that ends inside the last one
prims = lambda j: {f"{m['name']}:{j['materials'][q['material']]['name']}": q for m in j['meshes'] for q in m['primitives']}
def main(old, new, out, *names):
    (j, b), (k, c) = read(old), read(new); P, Q = prims(j), prims(k); was = {n: [raw(j, b, i)[2] for i in (*q['attributes'].values(), q['indices'])] for n, q in P.items() if n not in names}
    for n in names:
        assert P[n]['attributes'].keys() == Q[n]['attributes'].keys(), n
        for t, i, set_ in [*((P[n]['attributes'], i, key) for key, i in Q[n]['attributes'].items()), (P[n], Q[n]['indices'], 'indices')]:
            a, v, d = raw(k, c, i); b += bytes(-len(b) % 4); view = {x: y for x, y in v.items() if x in ('byteStride', 'target')} | dict(buffer=0, byteOffset=len(b), byteLength=len(d)); b += d
            j['bufferViews'].append(view); j['accessors'].append({x: y for x, y in a.items() if x != 'byteOffset'} | dict(bufferView=len(j['bufferViews']) - 1)); t[set_] = len(j['accessors']) - 1
    # leave out what nothing uses any more
    use = sorted({i for q in prims(j).values() for i in (*q['attributes'].values(), q['indices'])}); at = {i: n for n, i in enumerate(use)}; j['accessors'] = [j['accessors'][i] for i in use]
    for q in prims(j).values(): q['attributes'] = {x: at[i] for x, i in q['attributes'].items()}; q['indices'] = at[q['indices']]
    holders = [*j['accessors'], *[i for i in j.get('images', []) if 'bufferView' in i]]; use = sorted({h['bufferView'] for h in holders}); at = {i: n for n, i in enumerate(use)}; new_ = bytearray(); views = []
    for i in use: v = j['bufferViews'][i]; new_ += bytes(-len(new_) % 4); o = v.get('byteOffset', 0); views.append(v | dict(byteOffset=len(new_))); new_ += b[o:o + v['byteLength']]
    for h in holders: h['bufferView'] = at[h['bufferView']]
    j['bufferViews'], b = views, new_
    b += bytes(-len(b) % 4); j['buffers'][0]['byteLength'] = len(b); t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(b)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(b), b'BIN\0') + b)
    j, b = read(out); P = prims(j); assert all([raw(j, b, i)[2] for i in (*P[n]['attributes'].values(), P[n]['indices'])] == v for n, v in was.items()); print(out, 'swapped', names, 'triangles', sum(j['accessors'][q['indices']]['count'] // 3 for q in P.values()))
if __name__ == '__main__': main(*sys.argv[1:])
