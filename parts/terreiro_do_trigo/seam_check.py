# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our land border against the simple city's ground, every metre.   ./run.sh seam_check.py [far-2200: the tiles of that build]"""
import sys, numpy as np, shapely, simple
from floors import OUT, height, quay
T=simple.tiles(sys.argv[1]) if sys.argv[1:] else simple.ground()[0]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); T=T[np.abs(n[:,2])>.05*np.linalg.norm(n,axis=1)]; tr=shapely.STRtree(shapely.polygons(T[:,:,:2]))
def city(x,y):
    z=[]
    for i in tr.query(shapely.Point(x,y),'intersects'):
        t=T[i]; n=np.cross(t[1]-t[0],t[2]-t[0]); z.append(t[0,2]-(n[0]*(x-t[0,0])+n[1]*(y-t[0,1]))/n[2])
    return z
W=quay(); Q=W.buffer(3.2);      # beside the quay the paving ramps from the city's height to the river's; at the foot of the stairs (x 500) the ground team's ramp falls 2 m within 1.2 m, and we measure 2 cm inside
bad=[]; n=0; most=(0,0,0); WALL=shapely.Polygon([(497.71,-721.77),(500.2,-721.08),(501.5,-716.2),(496.0,-716.9)]);      # under house 96595169
l=OUT.exterior; I=OUT.buffer(-.02)
for s in np.arange(0,l.length,1.):
    p=l.interpolate(s)
    if Q.contains(p) or WALL.distance(p)<.5: continue
    p=I.exterior.interpolate(I.exterior.project(p)); a=height(p.x,p.y); b=city(p.x,p.y)
    if a and b: n+=1; e=min(abs(a[0]-v) for v in b); most=max(most,(round(e,3),round(p.x),round(p.y))) if W.distance(p)>10 else most; e>(.025 if W.distance(p)>10 and not (p.x<501 and -727<p.y<-720) else .08) and bad.append((round(p.x),round(p.y),round(e,2)))
print(n,'border points compared,',len(bad),'off by over 2.5 cm (8 cm beside the quay):',bad[:40],'largest on land',most)
assert not bad
# against the river's quay: straight between those corners of our outline that are corners of edge.json, not through floors.level()
from floors import EDGE
from collections import Counter
P=[p for k in EDGE.values() for p in k['border']]; c=np.array(l.coords); Z=[next((p[2] for p in P if np.hypot(p[0]-x,p[1]-y)<.06),None) for x,y in c]; worst=[]
for a,b,za,zb in zip(c,c[1:],Z,Z[1:]):
    if za is None or zb is None: continue
    for t in np.linspace(.01,.99,max(2,int(np.hypot(*(b-a))))):
        p=I.exterior.interpolate(I.exterior.project(shapely.Point(a+t*(b-a)))); h=height(p.x,p.y); worst.append((round(abs((h[0] if h else 99)-za-t*(zb-za)),3),round(p.x),round(p.y)))
worst.sort(reverse=True); print(len(worst),'quay points compared, worst:',worst[:6]); assert len(worst)>80 and worst[0][0]<.05
