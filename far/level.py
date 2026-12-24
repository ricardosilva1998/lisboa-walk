# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Border points over 15 cm apart, split into walls and slopes (over 0.6 m within 1.2 m) and level ground, where a step would be felt:
uv run -q --with numpy --with "shapely>=2.1" python far/level.py <old far folder> <new far folder> [place ...]"""
import sys,json,pathlib,collections; sys.path.insert(0,'far'); import numpy as np; from edges import read,Ground,edge
from shapely import Polygon
O,N=map(pathlib.Path,sys.argv[1:3])
for f in sorted(pathlib.Path('parts').glob('*/place.json')):
    if sys.argv[3:] and f.parent.name not in sys.argv[3:] or f.parent.name.endswith('_next') or f.parent.name=='vehicles': continue
    P=json.load(open(f)); 
    if not P.get('outline'): continue
    o=Polygon(P['outline']); x0,y0,x1,y1=o.bounds; b=(x0-5,y0-5,x1+5,y1+5); flat,wall=[],0; tg,th=read(O,b),read(N,b)
    if tg is None or tg[0] is None if isinstance(tg,tuple) else tg is None: print(f.parent.name,'outside the map'); continue
    try: G,H=Ground(tg),Ground(th)
    except TypeError: print(f.parent.name,'outside the map'); continue
    for c,q in edge(list(o.exterior.coords)):
        a,n=G.at(*q),H.at(*q)
        if not a or not n: continue
        d=min((abs(u-v),v-u) for u in a for v in n)[1]
        if abs(d)<=.15: continue
        r=[z for g in (G,H) for t in np.arange(0,6.28,.785) for z in g.at(q[0]+1.2*np.cos(t),q[1]+1.2*np.sin(t))]
        if max(max(r)-min(a),max(a)-min(r))>.6 or min(r)<-6.5: wall+=1
        else: flat.append((round(d,2),round(float(q[0]),1),round(float(q[1]),1)))
    if flat or wall: print(f'{f.parent.name:20s} walls {wall:4d}, level {len(flat):4d}',sorted(flat,key=lambda t:-abs(t[0]))[:4])
