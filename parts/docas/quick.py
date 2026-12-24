# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick check without Blender and without the queue: far.glb through the solved photo cameras, flat colours, below the photo. About 1 second per picture.
uv run -q --with numpy --with pillow python parts/docas/quick.py 5 21 28 30        writes parts/docas/cache/quick-<n>.jpg"""
import pathlib,sys; sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'statues')); import cap   # stops above 1 GB of memory
import json,struct,sys,math,numpy as np
from PIL import Image
R=str(pathlib.Path(__file__).resolve().parent)+'/'; (pathlib.Path(R)/'cache').mkdir(exist_ok=True); b=open(R+'far.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC3':3}[a['type']]; return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
T,C=[],[]
for nd in J['nodes']:
    if 'mesh' not in nd: continue
    q=nd.get('rotation',[0,0,0,1]); x,y,z,w=q; M=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); t=np.array(nd.get('translation',[0,0,0]))
    for p in J['meshes'][nd['mesh']]['primitives']:
        P=acc(p['attributes']['POSITION'])@M.T+t; P=np.c_[P[:,0],-P[:,2],P[:,1]]; f=P[acc(p['indices']).ravel().reshape(-1,3)]; c=J['materials'][p['material']]['pbrMetallicRoughness'].get('baseColorFactor',[1,1,1,1])[:3]; T.append(f); C.append(np.tile(c,(len(f),1)))
T=np.concatenate(T).astype(float); C=np.concatenate(C)
q=lambda pts,z:[np.array([[*pts[0],z],[*pts[i],z],[*pts[i+1],z]],float) for i in range(1,len(pts)-1)]
g=[(q([(-3789,-568),(-3694,-577),(-3684,-571),(-3682,-562),(-3688,-554),(-3757,-543)],-7),(.3,.27,.23))]
a=math.radians(5.7248); O=np.array((-3778.63,-436.114)); U=np.array((math.cos(a),math.sin(a))); V=np.array((-U[1],U[0]))
g.append((q([O+U*x+V*y for x,y in ((-300,-10.5),(500,-10.5),(500,60),(-300,60))],-6.75),(.3,.27,.23)))
xs=np.arange(-4000,-3300,20); ys=np.arange(-800,-420,20); g.append(([t for x in xs for y in ys for t in q([(x,y),(x+20,y),(x+20,y+20),(x,y+20)],-10)],(.05,.1,.1)))
for f,c in g: T=np.concatenate([T,np.array(f)]); C=np.concatenate([C,np.tile(c,(len(f),1))])
N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
K=json.load(open(R+'cameras.json'))['cameras']; W=960
for k in sys.argv[1:]:
    x,y,z,yaw,pit,roll,f=K[k]['cam']; w,h=K[k]['size']; H=round(W*h/w); o=np.array([*(O+U*x+V*y),z])
    fw=np.array([math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),math.sin(pit)]); rt=np.array([math.cos(yaw),-math.sin(yaw),0]); up=np.cross(rt,fw); r2=rt*math.cos(roll)+up*math.sin(roll); u2=-rt*math.sin(roll)+up*math.cos(roll)
    L=np.array([[U[0],V[0],0],[U[1],V[1],0],[0,0,1]]); fw,r2,u2=L@fw,L@r2,L@u2
    D=T-o; sun=np.array([-.766,-.3,.643]); s=np.where((N*D[:,0]).sum(1)>0,-1,1); sh=.45+.6*np.clip((N*s[:,None])@sun,0,1); col=np.clip((C*sh[:,None]),0,1)**(1/2.2)*255
    d=D@fw; X=(.5+f*(D@r2)/np.where(d>.05,d,1))*W; Y=H/2-f*(D@u2)/np.where(d>.05,d,1)*W; im=np.full((H,W,3),(150,185,220),np.uint8); zb=np.zeros((H,W))
    for i in np.flatnonzero((d>.05).all(1)):
        x0,x1=max(int(X[i].min()),0),min(int(X[i].max())+2,W); y0,y1=max(int(Y[i].min()),0),min(int(Y[i].max())+2,H)
        if x0>=x1 or y0>=y1: continue
        xx,yy=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); (ax,bx,cx),(ay,by,cy)=X[i],Y[i]; A=(bx-ax)*(cy-ay)-(cx-ax)*(by-ay)
        if abs(A)<1e-6: continue
        l1=((xx-ax)*(cy-ay)-(cx-ax)*(yy-ay))/A; l2=((bx-ax)*(yy-ay)-(xx-ax)*(by-ay))/A; l0=1-l1-l2; iz=l0/d[i,0]+l1/d[i,1]+l2/d[i,2]; m=(l0>=0)&(l1>=0)&(l2>=0)&(iz>zb[y0:y1,x0:x1]); zb[y0:y1,x0:x1][m]=iz[m]; im[y0:y1,x0:x1][m]=col[i]
    ph=Image.open(R+f'../../reference/refs/docas-{int(k):03d}.jpg').resize((W,H)); c=Image.new('RGB',(W,H*2)); c.paste(ph,(0,0)); c.paste(Image.fromarray(im),(0,H)); c.save(R+f'cache/quick-{k}.jpg')
