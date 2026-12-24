# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Doubled faces in far.glb: rays on a 10 cm grid against each upright side (arch frame); two outward faces less than 3 cm apart draw stripes from 100 m on.  uv run -q --with numpy python parts/arch/double_check.py"""
import sys, pathlib; sys.dont_write_bytecode=True
import numpy as np
from above import read
A=np.radians(-1.0); best=None
v,f=[],[]; k=0
for name,a,c,t in read(pathlib.Path(__file__).resolve().parent/'far.glb'): v.append(a); f.append(t+k); k+=len(a); print(name,len(t),a.min(0).round(2),a.max(0).round(2))
v=np.concatenate(v); f=np.concatenate(f)
if abs(v[:,1].mean())>100: v=v-[26.37,-633.75,0]
for sg in (1,-1):      # find the turn that makes most faces square to the axes
    a=np.radians(sg); R=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]]); w=v@R.T; p=w[f]; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); ar=np.linalg.norm(n,axis=1); n/=np.maximum(ar,1e-9)[:,None]; s=ar[np.abs(n[:,1])>.99999].sum()
    if best is None or s>best[0]: best=(s,p,n,sg)
_,p,n,sg=best; print('turn',sg)
g=.1
for ax,name in ((1,'south/north'),(0,'west/east')):
    o=1-ax
    for side in (-1,1):
        m=n[:,ax]*side>.995; q=p[m]; cells={}
        for t in q:
            a0,a1=t[:,o].min(),t[:,o].max(); z0,z1=t[:,2].min(),t[:,2].max(); U,Z=np.meshgrid(np.arange(np.ceil(a0/g),np.floor(a1/g)+1),np.arange(np.ceil(z0/g),np.floor(z1/g)+1)); U=U.ravel(); Z=Z.ravel()
            x=U*g+.0137-t[0,o]; y=Z*g+.0211-t[0,2]; e=t[1,[o,2]]-t[0,[o,2]]; h=t[2,[o,2]]-t[0,[o,2]]; d=e[0]*h[1]-e[1]*h[0]
            if abs(d)<1e-9: continue
            b=(x*h[1]-y*h[0])/d; c=(e[0]*y-e[1]*x)/d; ok=(b>=0)&(c>=0)&(b+c<=1); D=t[0,ax]+b*(t[1,ax]-t[0,ax])+c*(t[2,ax]-t[0,ax])
            for i in np.flatnonzero(ok): cells.setdefault((U[i],Z[i]),[]).append(D[i]*side)
        hit={}
        for k,d in cells.items():
            d=sorted(d,reverse=True)
            if len(d)>1 and d[0]-d[1]<.03: hit.setdefault(round(d[0]*side,1),[]).append((k[0]*g,k[1]*g,d[0]-d[1]))
        for d,h in sorted(hit.items(),key=lambda x:-len(x[1]))[:6]:
            h=np.array(h); print(name,'side',side,'at',d,len(h),'points; along',h[:,0].min().round(1),'to',h[:,0].max().round(1),'height',h[:,1].min().round(1),'to',h[:,1].max().round(1),'gap mm',(h[:,2].min()*1000).round(1),'to',(h[:,2].max()*1000).round(1))
