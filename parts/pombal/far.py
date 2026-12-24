# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the figures for views from over 110 m: far.glb, names as in the near files with _far, colours of the painted sheets on the corners.
After paint.py: python3 tools/slot.py uv run -q --python 3.13 --with fast-simplification --with pillow python parts/pombal/far.py      (numpy and openvdb come from Blender 5.3)
Each shape is taken coarse from its own distance field: the near mesh has touching skins that no simplifier gets through."""
import importlib, json, math, pathlib, re, struct, sys
sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages')
import numpy as np, fast_simplification as fs
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True; import model as M
# piece: (object, true height already, triangles)
KEEP = dict(marques=('fig_marques', 0, 1700), men=('fig_group_west', 0, 850), horse=('fig_group_west', 0, 350), cart=('fig_group_west', 0, 500), woman=('fig_woman', 1, 250), hull=('fig_ship', 1, 550), gods=('fig_ship', 1, 400), ruin=('fig_ship', 1, 250),
            ox=('fig_group_east', 1, 350), reapers=('fig_group_east', 1, 450), north_end=('fig_group_east', 1, 450), minerva=('fig_minerva', 0, 250))
FROM = {k: (m, fn) for k, m, fn in re.findall(r"(\w+)=\('(\w+)', '(\w+)'", (HERE / 'sculpt.py').read_text())}

def light(name, n):
    z = np.load(HERE / f'cache/{name}.npz'); v, t, uv = z['v'].astype('f4'), z['f'].astype('i4'), z['uv'].reshape(-1, 3, 2).mean(1); im = np.asarray(Image.open(HERE / f'tex/{name}_c.webp').convert('RGB'), 'f4') / 255; R = len(im)
    c = im[np.clip(((1 - uv[:, 1]) * R).astype(int), 0, R - 1), np.clip((uv[:, 0] * R).astype(int), 0, R - 1)]; c = np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); mid = v[t].mean(1)
    m, fn = FROM[name]; p, f = map(np.asarray, getattr(importlib.import_module(m), fn)(.05).mesh()); p = p.astype('f4'); f = f.astype('i4'); f = f if f.shape[1] == 3 else np.vstack([f[:, :3], f[:, [0, 2, 3]]])
    p, f = fs.simplify(p, f, 1 - n / len(f), agg=5); near = np.stack([c[np.argpartition(((mid - q) ** 2).sum(1), 24)[:12]].mean(0) for q in p]); near = np.clip(near.mean(0) + 1.5 * (near - near.mean(0)), .01, 1) * (.6 if name in ('marques', 'minerva') else 1); return p, f, near      # corners average the hollows away, and bare colour lacks the dark mirror of the bronze

def main():
    out, count = {}, {}
    for k, (name, true, n) in KEEP.items():
        if not (HERE / f'cache/{k}.npz').exists() or not (HERE / f'tex/{k}_c.webp').exists(): print('MISSING', k); continue
        p, f, c = light(k, n); p = p + (M.MINERVA if k == 'minerva' else (0, 0, 0 if true else M.ZERO['top' if k == 'marques' else 'groups'])); a = math.radians(M.TURN); x, y = p[:, 0] * math.cos(a) - p[:, 1] * math.sin(a) + M.AT[0], p[:, 0] * math.sin(a) + p[:, 1] * math.cos(a) + M.AT[1]
        p = np.column_stack([x, p[:, 2], -y]).astype('<f4'); q = p[f]; e = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); N = np.zeros_like(p); [np.add.at(N, f[:, i], e) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        o = out.setdefault(name, [[], [], [], []]); base = sum(map(len, o[0])); [o[i].append(w) for i, w in enumerate((p, N.astype('<f4'), np.column_stack([c, np.ones(len(c))]), f + base))]; count[k] = len(f)
    J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[dict(name='pombal_far', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.8))], accessors=[], bufferViews=[], buffers=[]); B = b''
    def put(a, kind, comp, **kw):
        nonlocal B; J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=a.nbytes)); B += a.tobytes() + b'\0' * (-a.nbytes % 4); J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=comp, count=a.size if kind == 'SCALAR' else len(a), type=kind, **kw)); return len(J['accessors']) - 1
    for name, o in out.items():
        p, N, c, f = map(np.vstack, o); at = dict(POSITION=put(p, 'VEC3', 5126, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=put(N, 'VEC3', 5126), COLOR_0=put((np.clip(c, 0, 1) * 65535).round().astype('<u2'), 'VEC4', 5123, normalized=True))
        J['scenes'][0]['nodes'].append(len(J['nodes'])); J['nodes'].append(dict(name=name + '_far', mesh=len(J['meshes']))); J['meshes'].append(dict(name=name + '_far', primitives=[dict(attributes=at, indices=put(f.astype('<u4').ravel(), 'SCALAR', 5125), material=0)]))
    J['buffers'].append(dict(byteLength=len(B))); s = json.dumps(J, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4); (HERE / 'far.glb').write_bytes(struct.pack('<3I', 0x46546C67, 2, 28 + len(s) + len(B)) + struct.pack('<2I', len(s), 0x4E4F534A) + s + struct.pack('<2I', len(B), 0x004E4942) + B)
    print('far.glb', sum(count.values()), 'triangles', round((HERE / 'far.glb').stat().st_size / 1e3), 'kB', count); assert sum(count.values()) <= 7000
if __name__ == '__main__': main()
