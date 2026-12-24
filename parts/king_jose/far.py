# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the King José monument for views from away: writes far.bin (read by far.js).
uv run -q --python 3.13 --with fast-simplification python parts/king_jose/far.py      (numpy and openvdb come from Blender 5.3; about 10 s, no Blender run)"""
import pathlib, struct, sys
sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages'); sys.dont_write_bytecode = True
import numpy as np, fast_simplification as fs
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import figures, model
# the mean colours of the near version's pictures (tex/*_c.webp), so nothing jumps when it takes over: measure them again after painting
STONE, SHADE, IRON, GREEN, DARK = [np.array(c, float) for c in ((200, 185, 159), (125, 113, 95), (44, 62, 54), (86, 104, 94), (38, 46, 40))]
KEEP = dict(king=5200, crown=500, east=3300, west=3300, arms=2300, medal=350, wreath=200)      # triangles

def slim(v, q, n):
    q = np.asarray(q); t = q if q.shape[1] == 3 else np.vstack([q[:, :3], q[:, [0, 2, 3]]]); v, t = fs.simplify(v.astype(np.float32), t.astype(np.uint32).astype(np.int32), 1 - n / len(t), agg=7); return np.asarray(v, float), np.asarray(t, int)

def colour(name, mat, v, t):
    """One colour per triangle: tone of the material, darker where a face looks down or water runs."""
    p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; c = p.mean(1); r = np.sin(c @ np.array([[3.1, 1.7], [-2.3, 4.1], [1.9, .7]])).mean(1)[:, None]
    if mat == 'iron': return IRON * (1 + .08 * r)
    if mat == 'bronze': k = np.clip(.60 + .45 * n[:, 2:] + .18 * r, 0, 1); return DARK + (GREEN - DARK) * k
    k = np.clip(.10 - .55 * n[:, 2:] + .08 * r, 0, 1) if name not in ('step', 'kerb', 'terrace') else np.clip(.12 + .1 * r + .25 * (n[:, 2:] < .5), 0, 1); return STONE + (SHADE - STONE) * k

def main():
    P, C, I, n, count = [], [], [], 0, {}
    parts = [(a, m, v, np.array([(q[0], q[i], q[i + 1]) for q in f for i in range(1, len(q) - 1)])) for a, m, v, f in model.everything(False)]
    for a in KEEP: b = figures.bodies(a)[0]; parts.append((a, b[1], *slim(b[2], b[3], KEEP[a])))
    for a, m, v, t in parts:
        q = v[t]; e = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); assert (e * (q[:, 0] - v.mean(0))).sum() > 0, (a, 'faces point inwards')
        ok = np.linalg.norm(e, axis=1) > 1e-7; t = t[ok]; P.append(model.place(v[t].reshape(-1, 3))); C.append(np.repeat(colour(a, m, v, t), 3, 0)); count[a] = count.get(a, 0) + len(t)
    P, C = np.vstack(P), np.clip(np.vstack(C), 0, 255).round().astype(np.uint8); key = np.column_stack([(P * 500).round().astype(np.int64), C // 14]); _, first, I = np.unique(key, axis=0, return_index=True, return_inverse=True); I = I.ravel(); P, C = P[first], C[first]      # shared corners within 2 mm
    I = I.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]; rgba = np.column_stack([C, np.full(len(C), 255, np.uint8)])
    (HERE / 'far.bin').write_bytes(struct.pack('<4I', len(P), I.size, 0, 0) + np.column_stack([P[:, 0], P[:, 2], -P[:, 1]]).astype('<f4').tobytes() + rgba.tobytes() + I.astype('<u4').tobytes())
    print(len(I), 'triangles', len(P), 'corners', round((HERE / 'far.bin').stat().st_size / 1e6, 2), 'MB', P.min(0).round(2), P.max(0).round(2), count); assert len(I) <= 30000 and np.isfinite(P).all()

if __name__ == '__main__': main()
