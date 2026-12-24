# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What the long frames of `page.sh pause` are.   python3 parts/santa_apolonia/frames.py [folder with frames-*.json]"""
import json, pathlib, statistics as st, sys
D = pathlib.Path(sys.argv[1] if sys.argv[1:] else pathlib.Path(__file__).parent / 'cache/walk')
for f in sorted(D.glob('frames-*.json'), key=lambda f: f.stem[::-1]):
    name = f.stem[7:]
    w = json.loads(f.read_text()); F = w['F']; d = sorted(q[0] for q in F); slow = [i for i, q in enumerate(F) if q[0] > 50]
    print(f"{name}: {len(F)} frames, middle {st.median(d):.1f} ms, 95 of 100 under {d[int(.95 * len(d))]:.0f} ms, over 50 ms {len(slow)}, longest {d[-1]:.0f}; in full {w['full']}")
    why = {}
    for i in slow:      # what changed in this frame or the one before it: shaders, meshes, pictures on the card; else script time; else plain drawing or a busy Mac
        q, o = F[i], F[max(0, i - 2)]; new = [n for n, k in (('shaders', 4), ('meshes', 5), ('pictures', 6)) if q[k] > o[k]]; t = q[3]; s = [l for l in w['L'] if l[0] < t and l[0] + l[1] > t - q[0]]; script = max((sum(x[0] for x in l[3]) for l in s), default=0)
        k = '+'.join(new) or ('scripts' if script > 30 else 'drawing or busy Mac'); why.setdefault(k, []).append((round(q[0]), round(q[1]), round(q[2]), round(script)))
    for k, l in sorted(why.items(), key=lambda e: -len(e[1])): print(f'   {len(l):4d} {k}: longest', sorted(l)[::-1][:5])
    for i in sorted(slow, key=lambda i: -F[i][0])[:10]:      # the ten longest: what came to the card in this frame and the one before it, and the scripts that ran in it
        q, o = F[i], F[max(0, i - 2)]; t = q[3]; s = [x for l in w['L'] if l[0] < t and l[0] + l[1] > t - q[0] for x in l[3]]
        print(f"   {q[0]:5.0f} ms at {t / 1000:5.1f} s ({q[1]:.0f},{q[2]:.0f}): shaders {q[4] - o[4]:+d}, meshes {q[5] - o[5]:+d}, pictures {q[6] - o[6]:+d}, draws {q[7]}, triangles {q[8] / 1e6:.2f} M |", '; '.join(f'{x[0]:.0f} ms {x[1]} {x[2] or x[3]}' for x in s) or 'no script')
    for a in range(0, int(F[-1][3] / 1000) + 1, 10):      # every 10 s of the walk
        g = [q for q in F if a * 1000 <= q[3] < a * 1000 + 10000]
        if g: print(f"   {a:4d} s at ({g[0][1]:.0f},{g[0][2]:.0f}): middle {st.median(q[0] for q in g):5.1f} ms, over 50 ms {sum(q[0] > 50 for q in g):3d}, draws {max(q[7] for q in g)}, triangles {max(q[8] for q in g) / 1e6:.2f} M, shaders {g[-1][4]}, meshes {g[-1][5]}, pictures {g[-1][6]}")
