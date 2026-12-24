# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does our ground come up behind a house front, where a doorway shows it? Prints every triangle more than 35 cm above the doorstep.   uv run --with shapely --with numpy --with trimesh --with pillow python parts/bica/doors.py   (after files.py)"""
import json,numpy as np,shapely
from shapely.geometry import Polygon,LineString
from shapely.ops import unary_union
import trimesh
g=trimesh.load('parts/bica/floor.glb',process=False); T=[];M=[]
for n_ in g.graph.nodes_geometry:
    X,k=g.graph[n_]; m=g.geometry[k]
    if k in('bica_far_sett','bica_far_calcada') or 'bica_floor_sett'==m.visual.material.name or 'bica_floor_calcada'==m.visual.material.name:
        t=trimesh.transform_points(m.vertices,X)[m.faces]; T.append(np.stack([t[...,0],-t[...,2],t[...,1]],-1)); M+=[k]*len(t)
T=np.concatenate(T); M=np.array(M)
h=json.load(open('parts/bica/data/houses.json'))
n=0
mid=T.mean(1); hz=np.ptp(T[:,:,2],axis=1); flat=~np.isin(M,['riser','groove','steel','edge','kerb'])
for f in h:
    a,b=np.array(f['a']),np.array(f['b']); L=np.linalg.norm(b-a); d=(b-a)/L; o=np.array([d[1],-d[0]])
    for k in np.flatnonzero(flat):
        t=T[k]; q=(t[:,:2]-a); s=q@d; u=q@o
        if (s.min()>L)|(s.max()<0)|(u.min()>.3)|(u.max()<-.05): continue
        g=np.interp(np.clip(s,0,L)/L*(len(f['z'])-1),range(len(f['z'])),f['z']); c=Polygon(np.c_[s,u]).intersection(shapely.box(.1,-.6,L-.1,-.02))
        if c.area<.01: continue
        A=np.c_[s,u,np.ones(3)]
        if abs(np.linalg.det(A))<1e-6: continue
        w=np.linalg.solve(A,t[:,2]); q_=np.array(c.exterior.coords); z_=q_@w[:2]+w[2]; gg=np.interp(q_[:,0]/L*(len(f['z'])-1),range(len(f['z'])),f['z']); r=(z_-gg).max()
        if r>.35: n+=1; print(f['id'],mid[k].round(2),'above the doorstep',r.round(2))
print(n)
assert n <= 10, "ground in the doorways"
