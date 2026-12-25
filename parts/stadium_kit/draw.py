# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rough pictures of the finished files without browser, Blender or queue (parts/restelo/draw.py; magenta = seen from behind). For shape, not colour. Views in the stadium's own frame.
uv run -q --with numpy --with pillow python parts/stadium_kit/draw.py <place> floor|part [view ...] -> parts/<place>/cache/d_<file>_<view>.png"""
import importlib.util, json, pathlib, sys
import numpy as np
from PIL import Image
KIT = pathlib.Path(__file__).resolve().parent; A = KIT.parent; q = importlib.util.spec_from_file_location('rd', A/'restelo/draw.py'); D = importlib.util.module_from_spec(q); sys.dont_write_bytecode = True; q.loader.exec_module(D)
VIEW = dict(pitch=((0, -52, 1.7), (0, 60, 17), 88), side=((-38, 0, 1.7), (60, 0, 20), 95), top=((78, -10, 33.5), (-20, 10, 8), 85), air=((190, -260, 150), (0, 0, 15), 50), out=((-185, -120, 9), (0, 10, 24), 60), near=((-135, 40, 7.7), (-95, -20, 22), 75), tunnel=((-62, 0, 1.7), (0, 0, 8), 80), corner=((10, -20, 6), (60, 90, 30), 80), above=((0, -1, 420), (0, 0, 0), 45), walkway=((63.8, 6, 10.6), (62, 60, 10), 85))
def run(place, f, names, w=960, h=600):
    P = D.P = A/place; m = json.loads((KIT/'data/mean.json').read_text()); J = json.loads((P/'data/seats.json').read_text()); mid = np.array(J['mid']); L = __import__('math'); u = {'luz': (.0398, .9992), 'alvalade': (.3184, .9479)}[place]; own = lambda p: np.array([mid[0] + p[0]*u[1] + p[1]*u[0], mid[1] - p[0]*u[0] + p[1]*u[1], mid[2] + p[2]])
    import struct; b = (P/f'{f}.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; G = json.loads(b[20:20 + n]); T, C, two = [], [], []; o = 28 + n
    def acc(i): a = G['accessors'][i]; v = G['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5120: 'i1', 5121: 'u1'}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; k = 4 if v.get('byteStride') else k; return np.frombuffer(b, t, a['count']*k, o + v['byteOffset']).reshape(-1, k)
    for M in G['meshes']:
        p = M['primitives'][0]; mat = G['materials'][p['material']]
        if mat.get('alphaMode') == 'BLEND': continue
        pic = next((k for k in m if k in M['name'].split('_') or k == 'calcada' and 'plaza' in M['name'] or k == 'seat' and 'seat' in M['name']), None) if f == 'part' else None; i = acc(p['indices'])[:, 0].reshape(-1, 3); v = acc(p['attributes']['POSITION']); v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; c = acc(p['attributes']['COLOR_0'])[:, :3]/255*np.array(m[pic] if pic and pic != 'mosaic' else 1); c = c*(.35 if pic == 'mosaic' else 1); T.append(v[i]); C.append(c[i].mean(1)); two.append(np.full(len(i), mat.get('doubleSided', False)))
    T, C, two = np.concatenate(T).astype(float), np.concatenate(C), np.concatenate(two)
    import os
    for i, n in enumerate(names or VIEW):          # three small processes share the views
        if i % 3 == 0: kids = []
        k = os.fork()
        if not k: e, t, fov = VIEW[n]; D.draw(T, C, two, own(e), own(t), fov, f'{f}_{n}', w, h); sys.stdout.flush(); os._exit(0)
        kids.append(k)
        if i % 3 == 2 or i == len(names or VIEW) - 1: [os.waitpid(k, 0) for k in kids]
    N = names or list(VIEW); im = Image.new('RGB', (3*w, (len(N) + 2)//3*h)); [im.paste(Image.open(P/f'cache/d_{f}_{n}.png'), (i % 3*w, i//3*h)) for i, n in enumerate(N)]; im.resize((im.width*2//3, im.height*2//3)).save(P/f'cache/sheet_{f}.jpg', quality=86)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2], sys.argv[3:])
