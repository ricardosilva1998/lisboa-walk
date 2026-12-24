# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The stairs kit for Blender builds and glb.py builds: the same shapes as in the browser, made by Node from shapes.js.

    import sys; sys.path.insert(0, '<repo>/parts/stairs'); import stairs
    s = stairs.make(('flight', dict(foot=[[0, 0], [3, 0]], head=[[0, 6], [3, 6]], z0=0, z1=2.4, sides='cheek')), ('railing', dict(kind='scrolls', line=[[0, 0, 0], [8, 0, 0]])))
    s['parts'][material] = {pos, nor, uv (metres), col, idx}; s['walls'] for near.js; stairs.walk(s) = the walking surface as (points, quads)
    stairs.blender(s, collection, {'stone': material, ...})      # one object for each material, in Blender only

Words of the calls: head of each function in shapes.js. ground and foot: a height, or a function (x, y) -> height, sampled every `step` metres round the piece. A lane from the map: lane=[[x, y], ...], width=2.4 instead of foot and head."""
import json, math, pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent

def _grid(f, o, step):
    p = [q[:2] for k in ('foot', 'head', 'line', 'lane') if isinstance(o.get(k), (list, tuple)) for q in o[k]] + [s[k][:2] for s in o.get('stations', []) for k in 'lr']; m = 2 + o.get('width', 0)
    x0, y0, x1, y1 = (g(c) + d for g, d in ((min, -m), (max, m)) for c in zip(*p)); n, k = math.ceil((x1 - x0) / step) + 1, math.ceil((y1 - y0) / step) + 1
    return dict(x0=x0, y0=y0, step=step, z=[[float(f(x0 + i * step, y0 + j * step)) for i in range(n)] for j in range(k)])
def make(*pieces, step=.5):
    todo = [[kind, {**o, **{k: _grid(o[k], o, step) for k in ('ground', 'foot') if callable(o.get(k))}}] for kind, o in pieces]; node = shutil.which('node') or next((str(p) for p in (pathlib.Path.home() / '.local/bin/node', pathlib.Path('/opt/homebrew/bin/node'), pathlib.Path('/usr/local/bin/node')) if p.exists()), None)      # Blender starts with a short PATH
    if not node: raise RuntimeError('stairs.py needs Node on this Mac')
    r = subprocess.run([node, str(HERE / 'cli.mjs')], input=json.dumps(todo), capture_output=True, text=True)
    if r.returncode: raise RuntimeError(next((q for q in r.stderr.splitlines() if 'Error:' in q), r.stderr))
    return json.loads(r.stdout)
def walk(s):
    """The slope one walks on: for a floor.glb of its own, never drawn."""
    v = [[*f[k], f[z]] for f in s['floors'] for k, z in (('ar', 'z0'), ('br', 'z1'), ('bl', 'z1'), ('al', 'z0'))]; return v, [list(range(i, i + 4)) for i in range(0, len(v), 4)]
def blender(s, collection, materials, size=dict(stone=2.4, side=2.4, wall=2.4, paving=3)):
    import bpy
    out = []
    for name, p in s['parts'].items():
        P = [p['pos'][i:i + 3] for i in range(0, len(p['pos']), 3)]; me = bpy.data.meshes.new('stairs_' + name); me.from_pydata(P, [], [p['idx'][i:i + 3] for i in range(0, len(p['idx']), 3)]); me.materials.append(materials[name]); uv, col, k = me.uv_layers.new(name='UVMap').uv, me.color_attributes.new('wear', 'FLOAT_COLOR', 'POINT').data, size.get(name, 1)
        for i, l in enumerate(me.loops): uv[i].vector = p['uv'][2 * l.vertex_index] / k, p['uv'][2 * l.vertex_index + 1] / k
        for i in range(len(P)): col[i].color = *p['col'][3 * i:3 * i + 3], 1
        o = bpy.data.objects.new('stairs_' + name, me); collection.objects.link(o); out.append(o)
    return out
if __name__ == '__main__':
    s = make(('flight', dict(foot=[[0, 0], [3, 0]], head=[[0, 6], [3, 6]], z0=0, z1=2.4, sides='cheek', ground=lambda x, y: .1 * x)), ('flight', dict(lane=[[10, 0], [14, 6], [14, 12]], width=2, ground=lambda x, y: .3 * y)), ('railing', dict(kind='scrolls', line=[[0, 0, 0], [8, 0, 0]])))
    assert set(s['parts']) >= {'stone', 'side', 'wall', 'iron', 'lace_scrolls', 'bar'} and max(s['parts']['stone']['pos'][2::3]) > 3 and len(walk(s)[1]) == len(s['floors']) >= 3
    try: make(('flight', dict(foot=[[0, 0], [3, 0]], head=[[0, 1], [3, 1]], z0=0, z1=4)))
    except RuntimeError as e: assert 'steeper than a stair' in str(e)
    else: raise AssertionError('an impossible stair was made')
    print('OK')
