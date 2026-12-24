# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Runs all shape code without Blender in about 10 s (stand-ins for bpy and mathutils): errors, broken numbers, triangles per function. Flat walls with holes are only roughly cut here.
uv run -q --with numpy --with scipy python parts/torre_belem/dry.py [--far]"""
import sys, types, math, time, traceback
from unittest.mock import MagicMock
import numpy as np
sys.dont_write_bytecode=True
class V(tuple):
    def __new__(c,p=(0,0,0)): return super().__new__(c,(float(q) for q in p))
    def __sub__(a,b): return V(x-y for x,y in zip(a,b))
    def __add__(a,b): return V(x+y for x,y in zip(a,b))
    def cross(a,b): return a[0]*b[1]-a[1]*b[0] if len(a)==2 else V(np.cross(a,b))
    x=property(lambda s:s[0]); y=property(lambda s:s[1]); z=property(lambda s:s[2])
def tess(rings):
    n=sum(len(r) for r in rings)+2*(len(rings)-1); return [(0,1,2)]*max(1,n-2)
def cdt(p,e,f,t,eps):
    from scipy.spatial import Delaunay
    q=np.array(p); D=Delaunay(q); c=q[D.simplices].mean(1)
    def ins(poly,x):
        r=False
        for (a,b),(d,g) in zip(poly,np.roll(poly,-1,0)):
            if (b>x[1])!=(g>x[1]) and x[0]<(d-a)*(x[1]-b)/(g-b)+a: r=not r
        return r
    of=[[k for k,h in enumerate(f) if ins(q[h],x)] for x in c]; return [V(x) for x in p],[],[list(map(int,s)) for s in D.simplices],[],[],of
bpy=MagicMock(); mu=types.ModuleType('mathutils'); mu.Vector=V; mu.Matrix=MagicMock(); mu.noise=MagicMock(); g=types.ModuleType('mathutils.geometry'); g.tessellate_polygon=tess; g.delaunay_2d_cdt=cdt; mu.geometry=g
sys.modules.update({'bpy':bpy,'bmesh':MagicMock(),'mathutils':mu,'mathutils.geometry':g})
sys.path[:0]=['parts/torre_belem','parts/buildings']; import mesh
def fuse(m,voxel,faces,hollow=.5,smooth=2): o=mesh.Mesh(); o.add([(0,0,0)]*3,[[0,1,2]]*faces,m.m[0]); return o
mesh.fuse=fuse; import place; import shapes,tower,bastion,shore          # replaced at its source, so a forgotten import still fails here
T={}; box=[]
def piece(name,*fns,**k):
    m=mesh.Mesh(); t=time.time()
    for f in fns:
        b=len(m.f)
        try: f(m)
        except Exception: traceback.print_exc(); print('FAILED',name,f.__name__)
        T[f.__name__]=sum(len(x)-2 for x in m.f[b:]); 
    v=np.array(m.v,float); print(name,round(time.time()-t,1),'s',sorted(set(m.m)),'finite',np.isfinite(v).all(), v.min(0).round(1), v.max(0).round(1), 'tint max',round(max(max(x) for x in m.t),2), 'bad faces', sum(max(f)>=len(m.v) or len(set(f))<len(f) for f in m.f))
for q in (tower,bastion,shore): q.pieces(piece)
print(sum(T.values()),T)
