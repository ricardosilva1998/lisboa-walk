# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The statues session's figures (parts/statues/cache/arch_set_<n>/arch_*.npz: v, f, col sRGB, n) -> parts/arch/figs.glb and figs_far.glb, each figure at its own origin; far.js puts them on their seats. No Blender, seconds:
   /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 parts/arch/figs.py"""
import json, pathlib, struct, sys, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; NAMES = 'glory wreaths valour genius river_w river_e'.split(); SET = HERE.parent / 'statues/cache/arch_set_3'      # frozen by the statues session; its colours carry shade and dirt, so far.js adds none
def glb(path, figures):
    data, views, acc, meshes, nodes = b'', [], [], [], []
    def put(a, kind, ctype, **more):
        nonlocal data
        data += b'\0' * (-len(data) % 4); b = a.tobytes(); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(b))); data += b
        acc.append(dict(bufferView=len(views) - 1, componentType=ctype, count=len(a) if kind != 'SCALAR' else a.size, type=kind, **more)); return len(acc) - 1
    for name, d in figures:
        turn = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype(np.float32)      # u, v, z up -> glTF, y up
        v, n = turn(d['v'].astype(float)), turn(d['n'] / 127.); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
        c = d['col'] / 255.; c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)      # glTF colours are linear
        a = dict(POSITION=put(v, 'VEC3', 5126, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(n, 'VEC3', 5126), COLOR_0=put((c * 65535 + .5).astype(np.uint16), 'VEC3', 5123, normalized=True))
        meshes.append(dict(primitives=[dict(attributes=a, indices=put(d['f'].astype(np.uint32).ravel(), 'SCALAR', 5125), material=0)])); nodes.append(dict(name=name, mesh=len(meshes) - 1))
    data += b'\0' * (-len(data) % 4)
    j = json.dumps(dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))], materials=[dict(pbrMetallicRoughness=dict(roughnessFactor=.85, metallicFactor=0))])).encode(); j += b' ' * (-len(j) % 4)
    path.write_bytes(b'glTF' + struct.pack('<II', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data)
    print(path.name, len(nodes), 'figures', sum(len(d['f']) for _, d in figures), 'triangles', round(path.stat().st_size / 1e6, 2), 'MB')
if __name__ == '__main__':
    TO = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE      # another folder: to look at them first
    for out, end in (('figs.glb', ''), ('figs_far.glb', '_far')):
        got = [(n, np.load(p)) for n in NAMES if (p := SET / f'arch_{n}{end}.npz').exists()]
        assert len(got) == len(NAMES), f'{out}: only {[n for n, _ in got]}'; glb(TO / out, got)
