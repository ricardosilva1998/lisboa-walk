# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws page views offline in seconds, our part.glb against the city's ground; magenta = nothing there, red = seen from behind (house rows are not loaded).   parts/bica/see.py <out prefix> <view of cache/v5/views.json> ...   (uv: numpy trimesh embreex shapely scipy pillow rasterio pyproj)"""
import sys,json,numpy as np,trimesh,shapely; sys.path.insert(0,'parts/bica'); import tiles
from trimesh.ray.ray_pyembree import RayMeshIntersector as R
from PIL import Image
g=trimesh.load('parts/bica/part.glb',process=False);T=[];N=[]
for n in g.graph.nodes_geometry:
    X,k=g.graph[n];G=g.geometry[k];t=trimesh.transform_points(G.vertices,X)[G.faces];T.append(np.stack([t[...,0],-t[...,2],t[...,1]],-1));N+=[G.visual.material.name]*len(t)
T=np.concatenate(T);N=np.array(N);P=shapely.Polygon(json.load(open('parts/bica/place.json'))['outline'])
L=np.asarray(tiles.ground()[0],float);c=L.mean(1);H=shapely.contains_xy(P,c[:,0],c[:,1]);A=np.concatenate([T,L[~H]]);N=np.r_[N,['CITY']*int((~H).sum())]
import place; F=[]          # the houses as plain blocks (grey)
for b,*_ in place.feet().values():
    for q in shapely.get_parts(shapely.orient_polygons(b)):
        for u,v in zip(np.array(q.exterior.coords),np.array(q.exterior.coords)[1:]): F+=[[[*u,-9],[*v,-9],[*v,60]],[[*u,-9],[*v,60],[*u,60]]]
A=np.concatenate([A,F]);N=np.r_[N,['HOUSE']*len(F)]
nm=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);r=R(trimesh.Trimesh(A.reshape(-1,3),np.arange(len(A)*3).reshape(-1,3),process=False))
V=json.load(open('parts/bica/cache/v5/views.json'));out=sys.argv[1]
for v in sys.argv[2:]:
    e,l,mm=V[v];e=np.array(e);f=np.subtract(l,e);f=f/np.linalg.norm(f);s=np.cross(f,(0,0,1));s/=np.linalg.norm(s);u=np.cross(s,f);W,Hh=640,426
    x,y=np.meshgrid(np.arange(W),np.arange(Hh));d=f+((x.ravel()+.5)/W*2-1)[:,None]*s*18/mm+(1-(y.ravel()+.5)/Hh*2)[:,None]*u*18/mm*Hh/W;d/=np.linalg.norm(d,axis=1)[:,None]
    loc,ir,it=r.intersects_location(np.repeat(e[None],len(d),0),d,multiple_hits=True);t=((loc-e)*d[ir]).sum(1);k=(np.einsum('ij,ij->i',nm[it],d[ir])<0)
    im=np.zeros((W*Hh,3),np.uint8);im[:]=(255,0,255);best=np.full(W*Hh,1e9);o=np.argsort(-t[k]);I,J=ir[k][o],it[k][o];sh=np.abs(nm[J]/(np.linalg.norm(nm[J],axis=1)[:,None]+1e-12)@np.array([.4,.3,.86]));base=np.array([(120,200,120) if q=='CITY' else (190,190,190) if q=='HOUSE' else (200,160,110) if 'riser' in q else (120,150,220) for q in N[J]]);im[I]=(base*(.4+.6*sh[:,None])).astype(np.uint8)
    # first hit (any side) being a back = see-through
    best=np.full(W*Hh,1e9);np.minimum.at(best,ir,t);first=np.abs(t-best[ir])<1e-6;bk=ir[first&~k];im[bk]=im[bk]//2+np.array([110,0,0],np.uint8)
    Image.fromarray(im.reshape(Hh,W,3)).resize((1280,852)).save(f'{out}_{v}.png')
    q=im.reshape(Hh,W,3);print(v,'magenta',round((im==(255,0,255)).all(1).mean()*100,2),'% through backs',round(len(set(bk))/len(im)*100,2),'%')
