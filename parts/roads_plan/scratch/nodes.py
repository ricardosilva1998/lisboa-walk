# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys; sys.path[:0]=['parts/roads_plan']
from plan import *
Z={}
for k in PIECES:
    d=json.loads((HERE/f'{k}.json').read_text())
    for i,e in d['ways'].items():
        if 'z' in e:
            i=int(i)
            if i in Z and Z[i][1]!=e['z']: print('two pieces differ',k,Z[i][0],i,max(abs(a[2]-b[2]) for a,b in zip(Z[i][1],e['z'])))
            Z[i]=(k,e['z'])
at=collections.defaultdict(list)
for i in Z:
    for m,n in enumerate(W[i][1]):
        if n in P:
            q=P[n]; z=min(Z[i][1],key=lambda v:(v[0]-q[0])**2+(v[1]-q[1])**2)[2]; at[n].append((i,z))
for n,l in at.items():
    if np.ptp([z for _,z in l])>.25: print('node',n,[round(v) for v in P[n]],Z[l[0][0]][0],l)
out=collections.defaultdict(list)
for i in Z:
    for e in (0,-1):
        n=W[i][1][e]
        o=[j for j in CARS if n in W[j][1] and j not in Z]
        if o:
            g=float(height(*P[n])[0][0]); 
        s=np.diff([v[2] for v in Z[i][1]]); 
    if len(s) and np.abs(s).max()>.35: print('steep',i,Z[i][0],W[i][0].get('name'),round(float(np.abs(s).max()),2),'m a step')
for i in (46278119,771804450,1245349664): print(i,W[i][0],W[i][1][:1],W[i][1][-1:],[round(v) for v in W[i][2].bounds],round(W[i][2].length))
