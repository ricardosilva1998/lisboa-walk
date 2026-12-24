# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our floor against the drawn tiles of the simple city, along the whole outline.   uv run -q --with numpy --with shapely python parts/santa_apolonia/border.check.py [folder of a city; default the one of drawn.py]"""
import json,sys,drawn,numpy as np,shapely
from shapely import Polygon,Point
import pathlib;R=str(pathlib.Path(__file__).resolve().parents[2])+'/';F=sys.argv[1] if sys.argv[1:] else drawn.CITY
O=Polygon(json.load(open(R+'parts/santa_apolonia/place.json'))['outline']);p=shapely.get_coordinates(shapely.segmentize(O.exterior,1.));Q=[drawn.tiles(O.bounds,F)[0]]
def load(T):
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);k=np.abs(n[:,2])>.05*np.linalg.norm(n,axis=1);T,n=T[k],n[k];t=shapely.STRtree(shapely.polygons(T[...,:2]));return T,n,t
def h(S,x,y):
    T,n,t=S;return [T[k][0,2]-(n[k][0]*(x-T[k][0,0])+n[k][1]*(y-T[k][0,1]))/n[k][2] for k in t.query(Point(x,y),'dwithin',distance=.03)]
far=load(np.concatenate(Q));me=load(np.load(R+'parts/santa_apolonia/cache/floors.npz')['T'].astype(float));D=[];none=0
for x,y in p:
    a,b=h(me,x,y),h(far,x,y)
    if not(a and b): none+=1;continue
    d=min((u-w for w in b for u in [max(a)]),key=abs);D.append((round(abs(d),3),round(float(x)),round(float(y)),round(float(d),3)))
d=np.array([q[0] for q in D]);print(len(D),'compared,',none,'without a drawn face within 3 cm; median',np.median(d),'over 5 cm',(d>.05).sum(),'over 15 cm',(d>.15).sum());print(sorted(D)[::-1][:16]); sys.exit(bool([q for q in D if q[0]>.15 and not(1636<q[1]<1650 and -269<q[2]<-242)] or none))      # the raised platform ends are meant
