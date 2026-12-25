# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import numpy as np
R='far/cache/small/'
for p in 'saldanha campo_grande benfica arroios sete_rios roma beato marvila olivais oriente olivais_norte nacoes trancao'.split():
    d=np.load(R+p+'/far/cache/mesh.npz',allow_pickle=True)
    for k in ('X','tube'):
        if k in d.files:
            m=np.isnan(d[k]).any((1,2)); 
            if m.any():
                K=d['K' if k=='X' else 'tube_kind'][m]; c=np.nanmean(d[k][m],(0,1)); print(p,k,m.sum(),'triangles with NaN, kinds',np.unique(K,return_counts=True),'around',c.round(1), d['names'][d['O'][m]][:3] if k=='X' and len(d['names'])>d['O'][m].max() else '', d[k][m][:3].round(1).tolist())
    g=next(iter(np.load(R+p+'/far/cache/graded.npz').values())); 
    if np.isnan(g).any(): print(p,'graded has',np.isnan(g).sum(),'NaN of',g.size)
