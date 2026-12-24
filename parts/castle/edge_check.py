# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Check of the paving behind the terrace wall: parapet height over it and the biggest jump in 25 cm.   uv run -q --with trimesh --with numpy --with scipy --with pillow python parts/castle/edge_check.py"""
import sys, numpy as np, trimesh; sys.path.insert(0,'parts/castle')
import plan
R='parts/castle/'; T=[];K=[]
for g in ('part.glb','patch.glb'):
    s=trimesh.load(R+g)
    for n in s.graph.nodes_geometry:
        if any(w in n for w in ('rail','plants')): continue
        M,k=s.graph[n]; m=s.geometry[k]; p=trimesh.transform_points(m.vertices,M)[:,[0,2,1]]*[1,-1,1]; T.append(p[m.faces]); K+=['terrace' in n]*len(m.faces)
T=np.concatenate(T); K=np.array(K); lo,hi=T[:,:,:2].min(1),T[:,:,:2].max(1)
def top(x,y,wall=None):
    i=np.where((lo[:,0]<=x)&(hi[:,0]>=x)&(lo[:,1]<=y)&(hi[:,1]>=y)&(K if wall else ~K))[0]; a,b,c=T[i,0],T[i,1],T[i,2]; D=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]); ok=abs(D)>1e-9; a,b,c,D=a[ok],b[ok],c[ok],D[ok]
    u=((x-a[:,0])*(c[:,1]-a[:,1])-(y-a[:,1])*(c[:,0]-a[:,0]))/D; v=((b[:,0]-a[:,0])*(y-a[:,1])-(b[:,1]-a[:,1])*(x-a[:,0]))/D; z=(a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2]))[(u>=0)&(v>=0)&(u+v<=1)]; return z.max() if len(z) else np.nan
for name in ('west','park','square'):
    line=plan.TERRACES[name][0]
    for a,b in zip(line,line[1:]):
        A,B,L,t,m=plan.unit(a,b); low=[];jump=[]
        for c in np.arange(.5,L-.4,.5):
            w=top(*(A+t*c),True); z=[top(*(A+t*c+m*d)) for d in np.arange(.6,4.6,.25)]; low.append((round(w-z[0],2),tuple((A+t*c).round(1)))); d=np.abs(np.diff(z)); jump.append((round(float(np.nanmax(d)),2),tuple((A+t*c+m*(.6+.25*np.nanargmax(d))).round(1)), int(np.isnan(z).sum())))
        print(name,A.round(0),'parapet min',min(low),'max',max(low)[0],'| worst jump',max(jump),'holes',sum(j[2] for j in jump))
