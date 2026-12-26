# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of every surface at a point in city's meshes: sh r.sh at.py <piece,piece> x,y ..."""
import sys,numpy as np
for p in sys.argv[1].split(','):
    d=np.load(f'far/cache/small/{p}/far/cache/mesh.npz',allow_pickle=True); X=np.concatenate([d['X'],d['tube']]).astype(float); K=np.r_[d['K'],100+d['tube_kind']]
    for a in sys.argv[2:]:
        x,y=map(float,a.split(',')); m=(X[:,:,0].min(1)<=x)&(X[:,:,0].max(1)>=x)&(X[:,:,1].min(1)<=y)&(X[:,:,1].max(1)>=y); r=[]
        for t,k in zip(X[m],K[m]):
            A=np.c_[t[:,:2],[1,1,1]].T
            if abs(np.linalg.det(A))>1e-9 and (w:=np.linalg.solve(A,[x,y,1])).min()>-1e-6: r.append((round(float(w@t[:,2]),2),int(k)))
        print(p,a,sorted(r,reverse=True))
