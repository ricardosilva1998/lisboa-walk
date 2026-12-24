# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The three cars of inside.glb put behind each other as on a straight track -> cache/inside/cascais/placed.glb (check.mjs and look.py use it), then quick pictures with the ferry's look.py; faces from behind are magenta.
    uv run -q --with numpy --with pillow --with trimesh --with embreex python parts/vehicles/inside/cascais/quick.py <folder> [name,name|-] [fine] [split]      split: with the present train round it (cache/inside/cascais/split.glb), its rooms left out"""
import json, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; WORK = HERE.parents[1] / 'cache/inside/cascais'; sys.path.insert(0, str(HERE.parent / 'ferry')); I = json.loads((HERE / 'inside.json').read_text())
def place(src, dst, at, drop=()):
    """glb with the nodes `at` {name: (z, turned)} as its only top nodes; drop: nodes left out"""
    b = src.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); top = []
    for i, q in enumerate(J['nodes']):
        q['children'] = [k for k in q.get('children', []) if not J['nodes'][k]['name'].startswith(tuple(drop) or '~')]; q['children'] or q.pop('children')
        if q['name'] in at: z, t = at[q['name']]; q['translation'] = [0, 0, z]; q.pop('rotation', 0); q.pop('matrix', 0); t and q.update(rotation=[0, 1, 0, 0]); top.append(i)
    J['scenes'] = [dict(nodes=top)]; J['scene'] = 0; j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4); dst.write_bytes(struct.pack('<4sIIII', b'glTF', 2, len(b) - n + len(j), len(j), 0x4E4F534A) + j + b[20 + n:])
C = {k: (c['z'], c['turned']) for k, c in I['cars'].items()}
if __name__ == '__main__':
    place(HERE / 'inside.glb', WORK / 'placed.glb', C); F = [WORK / 'placed.glb']
    if 'split' in sys.argv: place(WORK / 'split.glb', WORK / 'outer.glb', {k.replace('body_', 'car'): v for k, v in C.items()}, ('room', 'bogie', 'brand')); F.append(WORK / 'outer.glb')
    if len(sys.argv) < 2: raise SystemExit
    import types; t = (HERE.parent / 'ferry/look.py').read_text()      # its reader, with the short numbers and scales of the packed train
    for a, b in (("5121: 'u1',", "5121: 'u1', 5122: 'i2',"), ("{'i1': 127.,", "{'i1': 127., 'i2': 32767.,"), ("        W = W @ m\n", "        m[:3, :3] = m[:3, :3] * nd.get('scale', [1, 1, 1])\n        W = W @ m\n")): assert t.count(a) == 1, a; t = t.replace(a, b)
    K = types.ModuleType('look_i'); K.__file__ = str(HERE.parent / 'ferry/look.py'); exec(compile(t, K.__file__, 'exec'), K.__dict__); out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); L = K.Look(*F); only = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] != '-' else None
    for m in L.M:
        if m['name'] == 'train_glass': m['f'] = m['f'] * (1, 1, 1, .12)
    for n, (eye, to, *more) in json.loads((HERE / 'shots.json').read_text()).items():
        if only and not any(n.startswith(k) for k in only): continue
        q = I['seats'][eye] if isinstance(eye, int) else None; im, mg = L.shot(q['eye'] if q else eye, to or [q['turn'], 4], more[0] if more else 60, S=2 if 'fine' in sys.argv else 1); im.save(out / f'{n}.jpg', quality=90); print(n, 'from behind', round(mg * 100, 3), '%', flush=True)
