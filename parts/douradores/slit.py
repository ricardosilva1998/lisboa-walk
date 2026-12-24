# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Is the white paving level across our lane at both crossings? uv run -q --with numpy --with shapely python parts/douradores/slit.py      prints the largest steps in 2 cm and stops above 1 cm: a slit of 3 cm showed as a dark line"""
import numpy as np, shapely
from shapely.geometry import Point
for p, (y0, y1) in (('north', (-188.8, -173.0)), ('mid', (-343.4, -334.8))):
    Z=np.load(f'parts/douradores_{p}/cache/floors.npz'); T=Z['T'].astype(float); M=Z['M']; k=np.abs(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])[:,2])>1e-6; T=T[k&(M=='cubes')]; t=shapely.STRtree(shapely.polygons(T[:,:,:2]))
    def h(x,y):
        o=[]
        for i in t.query(Point(x,y),'intersects'): a,b,c=T[i]; q=np.linalg.solve(np.array([b[:2]-a[:2],c[:2]-a[:2]]).T,[x-a[0],y-a[1]]); o.append(a[2]+q@[b[2]-a[2],c[2]-a[2]])
        return max(o) if o else np.nan
    e=Z['T'].astype(float); up=np.abs(np.cross(e[:,1]-e[:,0],e[:,2]-e[:,0])[:,2])<1e-6; e=e[up]; bad=(e[:,:,1].min(1)<y1)&(e[:,:,1].max(1)>y0)&(np.abs(e[:,:,0].mean(1)-143.5)<8)&(np.ptp(e[:,:,2],axis=1)>.02); assert not bad.any(), (p, 'kerb fronts cross the white', e[bad][:2].round(2).tolist())
    J=[]
    for y in np.arange(y0,y1,.4):
        xs=np.arange(138,150,.02); z=np.array([h(x,y) for x in xs]); d=np.abs(np.diff(z)); i=np.nanargmax(d); J.append((round(float(d[i]),3),round(float(xs[i]),2),round(float(y),1),int(np.isnan(z).sum())))
    print(p,'largest steps',sorted(J)[-4:],'points without floor',sum(j[3] for j in J))
    assert max(j[0] for j in J) < .01, p
