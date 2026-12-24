# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Runs a building file without Blender: catches errors, counts triangles, prints extents. cd parts/restauradores; uv run -q --with numpy --with mapbox_earcut python dry.py station
With --doubles (and --with trimesh --with embreex) it also lists faces that lie on each other and both look outwards: they flicker in the browser."""
import sys, types, time, importlib; sys.path.insert(0,__file__.rsplit("/",1)[0])
import numpy as np, mapbox_earcut as ec
bpy=types.ModuleType('bpy'); sys.modules['bpy']=bpy; sys.modules['bmesh']=types.ModuleType('bmesh')
mu=types.ModuleType('mathutils'); mu.Vector=lambda t:tuple(t); mu.Matrix=object; mu.noise=types.SimpleNamespace(noise=lambda p:0.); sys.modules['mathutils']=mu
g=types.ModuleType('mathutils.bvhtree'); g.BVHTree=object; sys.modules['mathutils.bvhtree']=g; g=types.ModuleType('mathutils.geometry')
def tess(rings):
    v=np.array([p[:2] for r in rings for p in r]); e=np.cumsum([len(r) for r in rings]).astype(np.uint32); return ec.triangulate_float64(v,e).reshape(-1,3).tolist()
g.tessellate_polygon=tess; sys.modules['mathutils.geometry']=g; mu.geometry=g
def doubles(parts, near=.0015, least=.01):
    """Visible spots where two faces of the same direction share one place. parts = {name: Mesh}. Every face is sampled about every 4 cm; from just before each sample a ray looks back at the stone: it must meet the face itself. Window iron is left out: one plain colour."""
    import trimesh; V, N, W = [], [], []
    for i, (n, q) in enumerate(parts.items()):
        v = np.array(q.v, float); t = np.array([(f[0], f[k], f[k + 1]) for f, g in zip(q.f, q.m) if g != 'wine' for k in range(1, len(f) - 1)]).reshape(-1, 3).astype(int); V.append(v[t]); W.append(np.full(len(t), i))
    V, W = np.concatenate(V), np.concatenate(W); c = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); a = np.linalg.norm(c, axis=1) / 2; ok = a > 2e-5; V, W, c, a = V[ok], W[ok], c[ok], a[ok]; N = c / a[:, None] / 2
    r = np.random.default_rng(1); k = np.ceil(a / .0016).astype(int); own = np.repeat(np.arange(len(V)), k); b = r.dirichlet((1.3, 1.3, 1.3), len(own)); inside = b.min(1) > .03; own, b = own[inside], b[inside]; P = (V[own] * b[:, :, None]).sum(1); w = (a / k)[own]
    s = trimesh.ray.ray_pyembree.RayMeshIntersector(trimesh.Trimesh(V.reshape(-1, 3), np.arange(len(V) * 3).reshape(-1, 3), process=False), scale_to_box=False); h = s.intersects_first(P + N[own] * near, -N[own]); q = np.maximum(h, 0)
    bad = (h >= 0) & (h != own) & ((N[q] * N[own]).sum(1) > .999) & (abs(((V[q, 0] - P) * N[own]).sum(1)) < near); i = np.flatnonzero(bad & (P[:, 2] > -.6)); i = i[s.intersects_first(P[i] + N[own[i]] * .004, N[own[i]]) < 0]; names, got = list(parts), {}
    for j in i: got.setdefault((*sorted((names[W[own[j]]], names[W[q[j]]])), *np.round(P[j] / 1.5).astype(int), *np.round(N[own[j]], 1)), []).append((w[j], *P[j]))
    got = sorted(((sum(p[0] for p in g), k[:2], [*np.mean([p[1:] for p in g], 0), *k[-3:]]) for k, g in got.items()), key=lambda g: -g[0]); print('DOUBLE FACES %.3f m2' % sum(g[0] for g in got)); [print('  %-24s %-24s %.3f m2 at o %.2f y %.2f z %.2f, facing %.1f %.1f %.1f' % (*k, g, *p)) for g, k, p in got if g >= least]; return got
if __name__=='__main__':
    look='--doubles' in sys.argv; look and sys.argv.remove('--doubles'); parts={}
    mod=importlib.import_module(sys.argv[1]); K=mod.work.K; tot=[0]
    K.text=lambda m,s,y,z,size,o,mat,*a,**k:m.add([(0,0,0),(.0,.3,0),(0,.3,.4),(0,0,.4)],[[0,1,2,3]],mat); K.fuse=lambda m,*a:m
    def build(q,name,*a,**k):
        n=sum(len(f)-2 for f in q.f); tot[0]+=n; parts[name]=q; v=np.array(q.v); assert np.isfinite(v).all(),name; assert all(0<=i<len(q.v) for f in q.f for i in f); print(f'{name:26s}{n:8d}  o {v[:,0].min():6.2f}..{v[:,0].max():5.2f}  y {v[:,1].min():6.2f}..{v[:,1].max():6.2f}  z {v[:,2].min():6.2f}..{v[:,2].max():6.2f}'); return None
    K.build=build
    mod.HOUSE.dry(); print('TOTAL',tot[0]); look and doubles(parts)
