# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rough pictures of the finished files without browser, Blender or queue (numpy only, back faces hidden as in the page; magenta = seen from behind). For shape, not for colour.
uv run -q --with numpy --with pillow python parts/restelo/draw.py [floor|part] [view ...] -> cache/d_<file>_<view>.png"""
import json, pathlib, struct, sys
import numpy as np
from PIL import Image
P = pathlib.Path(__file__).resolve().parent
VIEW = dict(name=((-6046, 640, 33), (-6048, 760, 34), 40), south=((-6060, 380, 60), (-6046, 660, 34), 60), avenue=((-5936, 555, 31.5), (-5966, 640, 38), 65), pitch=((-6046, 610, 29), (-6046, 760, 36), 75), stand=((-6046, 757, 38.), (-6046, 560, 24), 70), upper=((-5975, 640, 38.2), (-6060, 720, 34), 75), above=((-6046, 560, 330), (-6046, 660, 28), 60), gate=((-5938, 676, 41), (-5970, 676, 41), 70), padrao=((-5990, -300, 5), (-6046, 660, 40), 14), street=((-5961, 230, 3.5), (-5958, 420, 12), 60), walk=((-6120, 700, 40.1), (-6080, 770, 40), 75), southwest=((-6100, 505, 20), (-6040, 590, 28), 70), swgate=((-6118, 575, 30), (-6080, 600, 28), 75))
def load(f):
    b = (P/f).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); o = 28 + n; T, C, N, two = [], [], [], []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5126: '<f4', 5125: '<u4', 5120: 'i1', 5121: 'u1'}[a['componentType']]; w = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; s = v.get('byteStride'); w = 4 if s else w; return np.frombuffer(b, t, a['count']*w, o + v['byteOffset']).reshape(-1, w)
    mean = {'rs_floor_asphalt': (.149, .139, .12), 'rs_floor_calcada': (.349, .302, .238), 'rs_floor_kerb': (.58, .514, .445), 'rs_floor_steps': (.41, .40, .37), 'rs_floor_concrete': (.41, .40, .37)} if f == 'part.glb' else {}
    for m in J['meshes']:
        p = m['primitives'][0]; i = acc(p['indices'])[:, 0].reshape(-1, 3); q = acc(p['attributes']['POSITION']); q = np.c_[q[:, 0], -q[:, 2], q[:, 1]]; c = acc(p['attributes']['COLOR_0'])[:, :3]/255*np.array(mean.get(m['name'], 1)); a = J['materials'][p['material']]
        if a.get('alphaMode') == 'BLEND': continue
        T.append(q[i]); C.append(c[i].mean(1)); two.append(np.full(len(i), a.get('doubleSided', False)))
    return np.concatenate(T).astype(float), np.concatenate(C), np.concatenate(two)
def seats():
    A = np.frombuffer((P/'data/seats.bin').read_bytes(), '<f4').reshape(-1, 5).astype(float); x, y = A[:, 0] - 6046, A[:, 1] + 652; u = np.c_[np.cos(A[:, 3]), np.sin(A[:, 3])]; t = np.c_[-u[:, 1], u[:, 0]]; p = lambda a, b, z: np.c_[x + u[:, 0]*a + t[:, 0]*b, y + u[:, 1]*a + t[:, 1]*b, A[:, 2] + z]
    q = lambda a, b, c, d: np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); T = np.concatenate([q(p(.2, -.21, .4), p(.2, .21, .4), p(.25, .21, .8), p(.25, -.21, .8)), q(p(-.2, -.21, .42), p(-.2, .21, .42), p(.2, .21, .4), p(.2, -.21, .4))]); c = np.array([(.10, .27, .50), (.03, .10, .42), (.40, .48, .58), (.55, .56, .55)])[A[:, 4].astype(int)]; return T, np.tile(c, (4, 1)), np.ones(len(T), bool)
def draw(T, C, two, eye, to, fov, name, w=960, h=600):
    e = np.array(eye, float); f = np.subtract(to, e); f /= np.linalg.norm(f); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); k = w/2/np.tan(np.radians(fov/2)); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1) + 1e-12; n /= l[:, None]; back = ((T[:, 0] - e)*n).sum(1) > 0; sun = np.array((-.45, -.55, .70)); sun /= np.linalg.norm(sun); nn = np.where((back & two)[:, None], -n, n)
    col = C*(.42 + .25*nn[:, 2:] + .95*np.clip(nn @ sun, 0, 1)[:, None]); col = np.where((back & ~two)[:, None], (1., 0, 1.), col); V = (T - e) @ np.array([r, u, f]).T; Z = np.full((h, w), 1e9); I = np.zeros((h, w, 3)) + (.55, .70, .88); keep = (V[:, :, 2] > .25); full = keep.all(1); part = keep.any(1) & ~full; A, K = [V[full]], [col[full]]
    for t, c in zip(V[part], col[part]):          # cut at the near plane
        q = []
        for a, b in zip(t, np.roll(t, -1, 0)):
            if a[2] > .25: q.append(a)
            if (a[2] > .25) != (b[2] > .25): q.append(a + (b - a)*(.25 - a[2])/(b[2] - a[2]))
        for i in range(1, len(q) - 1): A.append(np.array([[q[0], q[i], q[i + 1]]])); K.append(c[None])
    V, col = np.concatenate(A), np.concatenate(K); s = np.stack([w/2 + V[..., 0]/V[..., 2]*k, h/2 - V[..., 1]/V[..., 2]*k], -1); lo, hi = s.min(1), s.max(1); ok = (hi[:, 0] > 0) & (lo[:, 0] < w) & (hi[:, 1] > 0) & (lo[:, 1] < h); s, V, col, lo, hi = s[ok], V[ok], col[ok], lo[ok], hi[ok]
    for q, z, c, a, b in zip(s, 1/V[..., 2], col, np.clip(np.floor(lo), 0, (w, h)).astype(int), np.clip(np.ceil(hi), 0, (w, h)).astype(int)):
        if a[0] >= b[0] or a[1] >= b[1]: continue
        X, Y = np.arange(a[0], b[0])[None] + .5, np.arange(a[1], b[1])[:, None] + .5; d = (q[1, 1] - q[2, 1])*(q[0, 0] - q[2, 0]) + (q[2, 0] - q[1, 0])*(q[0, 1] - q[2, 1])
        if abs(d) < 1e-9: continue
        g = ((q[1, 1] - q[2, 1])*(X - q[2, 0]) + (q[2, 0] - q[1, 0])*(Y - q[2, 1]))/d; j = ((q[2, 1] - q[0, 1])*(X - q[2, 0]) + (q[0, 0] - q[2, 0])*(Y - q[2, 1]))/d; m = (g >= 0) & (j >= 0) & (g + j <= 1); D = 1/np.maximum(g*z[0] + j*z[1] + (1 - g - j)*z[2], 1e-9); v = np.s_[a[1]:b[1], a[0]:b[0]]; m &= D < Z[v]; Z[v][m] = D[m]; I[v][m] = c
    bad = int((np.abs(I - (1, 0, 1)).sum(2) < .01).sum()); Image.fromarray((np.clip(I, 0, 1)**(1/2.2)*255).astype('u1')).save(P/'cache'/f'd_{name}.png'); print(name, 'seen from behind:', bad, 'pixels')
if __name__ == '__main__':
    f = sys.argv[1] if len(sys.argv) > 1 else 'part'; T, C, two = load(f + '.glb')
    if f == 'part': a = seats(); T, C, two = (np.concatenate(v) for v in zip((T, C, two), a))
    for n in sys.argv[2:] or VIEW: draw(T, C, two, *VIEW[n], f'{f}_{n}')
