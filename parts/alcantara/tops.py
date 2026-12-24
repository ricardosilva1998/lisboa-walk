# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trees and other tall round things from the laser: local tops 2.5-16 m high, away from houses, containers, cranes, railway."""
import sys; sys.path.insert(0,'.')
import numpy as np, json
from scipy.ndimage import maximum_filter, uniform_filter
from land import *
for n in NAMES:
    d=place(n); t=np.load(f'cache/tall_{n}.npz'); s=t['s']; X,Y=np.meshgrid(t['x0']+2*np.arange(s.shape[1]),t['y0']+2*np.arange(s.shape[0])); h=s-H(X.ravel(),Y.ravel()).reshape(s.shape)
    ok=shapely.contains_xy(d['land'].buffer(-1).difference(unary_union(list(d['blocks'].values())).buffer(3)).difference(NORTH.buffer(9)),X,Y)&(Y>-630 if n!='junqueira' else True); hh=np.where(ok,h,0); sm=uniform_filter(hh,3); top=(maximum_filter(sm,5)==sm)&(sm>1.7)&(hh<17); p=[(round(float(a)),round(float(b)),round(float(c),1)) for a,b,c in zip(X[top],Y[top],hh[top])]
    print(n,len(p),p[:6]); json.dump(p,open(f'cache/tops_{n}.json','w'))
