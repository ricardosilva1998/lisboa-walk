# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Is there a drivable floor all along every tunnel in the mesh city really built?   sh r.sh floorcheck.py [piece ...]"""
import json,sys,pathlib,numpy as np,shapely
from shapely import LineString
R=pathlib.Path('.')
for p in sys.argv[1:] or 'saldanha campo_grande luz arroios marvila olivais oriente olivais_norte nacoes'.split():
    d=np.load(R/f"far/cache/small/{'benfica' if p=='luz' else p}/far/cache/mesh.npz",allow_pickle=True); X=np.concatenate([d['tube'][d['tube_kind']==0],d['X'][np.isin(d['K'],(0,1,2))]]).astype(float)
    n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); k=n[:,2]>1e-3; X,n=X[k],n[k]; tree=shapely.STRtree(shapely.polygons(X[:,:,:2])); bad=tot=0; worst=0
    for i,e in json.loads((R/f'parts/roads_plan/{p}.json').read_text())['ways'].items():
        if 'z' not in e: continue
        q=np.array(e['z']); g=LineString(q[:,:2]); s=np.arange(0,g.length,.5); P=shapely.get_coordinates(shapely.line_interpolate_point(g,s)); z0=np.interp(s,np.r_[0,np.cumsum(np.hypot(*np.diff(q[:,:2],axis=0).T))],q[:,2])
        a,b=tree.query(shapely.points(P),'dwithin',.03); z=X[b,0,2]-((P[a]-X[b,0,:2])*n[b,:2]).sum(1)/n[b,2]
        best=np.full(len(P),np.nan)
        for u,v in zip(a,z):
            if not abs(best[u]-z0[u])<abs(v-z0[u]): best[u]=v
        miss=~(np.abs(best-z0)<2.5); j=np.abs(np.diff(best)); step=np.nanmax(j[~(miss[1:]|miss[:-1])],initial=0); tot+=len(P); bad+=miss.sum(); worst=max(worst,step)
        if miss.any() or step>.15: print('  ',p,i,f'{miss.sum()} of {len(P)} points without floor near',P[miss][0].round(1).tolist() if miss.any() else '-',f'largest step {step*100:.0f} cm at',P[int(np.nanargmax(j))].round(1).tolist())
    print(p,tot,'points, without floor',bad,f'largest step {worst*100:.0f} cm in half a metre',flush=True)
