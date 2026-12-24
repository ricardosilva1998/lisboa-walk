# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""uv run -q --with numpy --with scipy --with pillow python parts/torre_belem/glb.py <far|part> <view> ... : the finished glb through a solved photo camera (number, photo beside it) or u,v,z,u,v,z,f(px at 1200). Colours, pictures, sun with simple shade, sky, water. Saves cache/glb-<n>.png in about 3 s each, no Blender, no browser, no queue. Faces that pass behind the camera are left out, so ground close by can be missing."""
import sys, json, struct, io, time
from unittest.mock import MagicMock
sys.dont_write_bytecode=True; sys.path.insert(0,'parts/torre_belem')
import numpy as np; from PIL import Image
import solve, place
which,*views=sys.argv[1:]
b=open('parts/torre_belem/'+('cache/part-raw' if which=='part' else which)+'.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; G=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=G['accessors'][i]; v=G['bufferViews'][a['bufferView']]; t={5126:'f4',5123:'u2',5125:'u4',5121:'u1'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; x=np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k); return x/ (65535 if t=='u2' else 255) if a.get('normalized') else x
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def image(t):
    i=G['images'][G['textures'][t].get('source',G['textures'][t].get('extensions',{}).get('EXT_texture_webp',{}).get('source'))]; v=G['bufferViews'][i['bufferView']]; o=v.get('byteOffset',0); return np.asarray(Image.open(io.BytesIO(B[o:o+v['byteLength']])).convert('RGB'))/255.
IM={}; P,F,C,U,W2,M=[],[],[],[],[],[]; n=0
for m in G['meshes']:
    for p in m['primitives']:
        A=p['attributes']; x=acc(A['POSITION']); P.append(np.c_[x[:,0],-x[:,2],x[:,1]]); c=acc(A['COLOR_0'])[:,:3] if 'COLOR_0' in A else np.ones((len(x),3)); mt=G['materials'][p['material']]['pbrMetallicRoughness']; C.append(c*np.array(mt.get('baseColorFactor',[1,1,1,1]))[:3]); U.append(acc(A['TEXCOORD_0']) if 'TEXCOORD_0' in A else np.zeros((len(x),2))); W2.append(acc(A['TEXCOORD_2']) if 'TEXCOORD_2' in A else np.zeros((len(x),2)))
        f=acc(p['indices']).astype(int).reshape(-1,3); F.append(f+n); k=p['material']; M.append(np.full(len(f),k)); n+=len(x)
        if k not in IM: IM[k]=lin(image(mt['baseColorTexture']['index'])) if 'baseColorTexture' in mt else None
P,F,C,U,W2,M=map(np.concatenate,(P,F,C,U,W2,M)); print(len(F),'triangles')
NAME=[m['name'] for m in G['materials']]; IDS={k:np.fromfile(f'parts/torre_belem/tex/{n[6:]}_id.bin','u1').reshape(256,256,2) for k,n in enumerate(NAME) if which=='part' and n in ('belem_steps','belem_floor')}
for _ in range(6):      # large slabs in pieces, or the ground at one's feet is left out
    e=np.linalg.norm(P[F]-P[np.roll(F,-1,1)],axis=2).max(1); big=np.isin(M,list(IDS))&(e>1.5)
    if not big.any(): break
    a,b,c=F[big].T; k=len(P); m=len(a); half=lambda Q:np.concatenate([Q,(Q[a]+Q[b])/2,(Q[b]+Q[c])/2,(Q[c]+Q[a])/2]); P,C,U,W2=map(half,(P,C,U,W2)); ab,bc,ca=(k+q*m+np.arange(m) for q in range(3))
    F=np.concatenate([F[~big],np.c_[a,ab,ca],np.c_[ab,b,bc],np.c_[ca,bc,c],np.c_[ab,bc,ca]]); M=np.concatenate([M[~big],np.tile(M[big],4)])
def pave(col,uv,pt,slab,w):      # the same sums as pave() in near.js: change both
    fr=lambda x:x-np.floor(x); mix=lambda a,b,t:a+(b-a)*t; st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); V=np.array
    def hsh(p): q=fr(p[:,[0,1,0]]*.1031); q=q+(q*(q[:,[1,2,0]]+33.33)).sum(1)[:,None]; return fr((q[:,0]+q[:,1])*q[:,2])
    def noise(p): i=np.floor(p); f=p-i; f=f*f*(3-2*f); return mix(mix(hsh(i),hsh(i+[1,0]),f[:,0]),mix(hsh(i+[0,1]),hsh(i+1.),f[:,0]),f[:,1])
    at,h=pt[:,:2],pt[:,2]; cell=np.floor(uv)+np.c_[np.round(slab[:,1]),0*h]; id_=slab[:,:1]; one,two,three=hsh(cell*7.3+id_),hsh(cell*3.1+id_+40),hsh(cell+id_*1.7); close=1-st(.10,.45,w)
    tone=(.90+.20*two)[:,None]*mix(V((1.02,.99,.95)),V((.97,1,1.03)),three[:,None])*np.where((one<.12)[:,None],V((.70,.71,.72)),np.where(one>.93,1.16,1.)[:,None]); col=col*mix(V((.98,)*3),tone,close[:,None])
    big,mid,fine,grit=noise(at*.22),noise(at*1.1),noise(at*5),noise(at*38); low=1-st(-8.1,-6.9,h); dirt=st(.50,.82,.55*big+.35*mid+.22*fine); col=col*mix(V((1.,)*3),V((.70,.67,.60)),dirt[:,None]*.8)
    hollow=1-st(.05,.13,col.sum(1)*.33); sand=st(.77,.91,.45*noise(at*.31+17)+.30*mid+.16*fine+.10*grit+.06*low+.22*hollow*close); col=mix(col,V((.40,.315,.215))*(.62+.22*grit+.20*fine+.34*mix(.5,noise(at*170),1-st(.002,.006,w)))[:,None],sand[:,None]*.85)
    green=(1-st(-8.35,-7.86,h+.35*(mid-.5)))*st(.30,.65,.6*big+.5*mid); return col*mix(V((1.,)*3),V((.62,.72,.40)),(.75*green*(1-.6*sand))[:,None])
WE=np.asarray(Image.open('parts/torre_belem/tex/weather.webp'))/255. if which=='part' else None; wall=[i for i,m in enumerate(G['materials']) if m['name']=='belem_wall']
N=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
s=np.array([-.766,-.025,.643]); a=place.TURN; s=np.array([s[0]*np.cos(a)+s[1]*np.sin(a),-s[0]*np.sin(a)+s[1]*np.cos(a),s[2]])
def raster(q,D,w,h,ok):
    Z=np.zeros((h,w),'f4'); T=np.full((h,w),-1); t=q[F]; lo,hi=t.min(1),t.max(1); ok=ok&(hi[:,0]>0)&(lo[:,0]<w)&(hi[:,1]>0)&(lo[:,1]<h); iv=D[F]
    for j in np.nonzero(ok)[0]:
        a,b,c=t[j]; x0,x1=max(int(lo[j,0]),0),min(int(hi[j,0])+2,w); y0,y1=max(int(lo[j,1]),0),min(int(hi[j,1])+2,h); A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(A)<1e-9: continue
        X,Y=np.arange(x0,x1)+.5,(np.arange(y0,y1)+.5)[:,None]; u=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/A; v=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/A; z=iv[j,0]+u*(iv[j,1]-iv[j,0])+v*(iv[j,2]-iv[j,0]); g=(u>=0)&(v>=0)&(u+v<=1)&(z>Z[y0:y1,x0:x1]); Z[y0:y1,x0:x1][g]=z[g]; T[y0:y1,x0:x1][g]=j
    return Z,T
# sun's own picture for shade
e1=np.cross(s,(0,0,1)); e1/=np.linalg.norm(e1); e2=np.cross(e1,s); PX=9; near=(np.abs(P[:,:2]).max(1)<75); sp=np.stack([P@e1,-(P@e2)],1); o=sp[near].min(0); sq=(sp-o)*PX; sw,sh=(np.ceil(sq[near].max(0))+1).astype(int); SZ,_=raster(sq,(P@s)+500,sw,sh,np.ones(len(F),bool))
for i,v in enumerate(views):
    t0=time.time(); W=1200; photo=None
    if ',' in v: e=[float(q) for q in v.split(',')]; d=np.subtract(e[3:6],e[:3]); cam=np.array([*e[:3],np.arctan2(d[1],d[0]),np.arctan2(d[2],np.hypot(d[0],d[1])),0,np.log(e[6]),0,0,0]); wh=(1200,800)
    else: c=json.load(open('parts/torre_belem/cams.json'))['cams'][v]; cam=np.array(c['cam']); wh=c['wh']; photo=f'reference/refs/torre_belem-{int(v):03d}.jpg'
    k=W/wh[0]; H=round(wh[1]*k); cy,sy,ct,st,cr,sr=np.cos(cam[3]),np.sin(cam[3]),np.cos(cam[4]),np.sin(cam[4]),np.cos(cam[5]),np.sin(cam[5]); fw=np.array([cy*ct,sy*ct,st]); D=(P-cam[:3])@fw; ok=(D[F]>.25).all(1)&(((P[F[:,0]]-cam[:3])*N).sum(1)<0); Dd=np.maximum(D,.01)
    Z,T=raster(solve.project(cam,P,wh)*k,1/Dd,W,H,ok)
    R=np.array([sy,-cy,0]); Up=np.array([-cy*st,-sy*st,ct]); R,Up=R*cr+Up*sr,Up*cr-R*sr
    X,Y=np.meshgrid((np.arange(W)+.5)/k,(np.arange(H)+.5)/k); f=np.exp(cam[6]); ray=fw+((X-wh[0]/2-cam[7])/f)[...,None]*R-((Y-wh[1]/2-cam[8])/f)[...,None]*Up
    I=np.ones((H,W,3))*(.16,.30,.62); wd=np.where(ray[...,2]<-1e-4,(-10-cam[2])/np.minimum(ray[...,2],-1e-4),np.inf); I[np.isfinite(wd)]=(.06,.13,.17); g=(T>=0)&(1/np.maximum(Z,1e-9)<wd)
    j=T[g]; pt=cam[:3]+ray[g]/np.maximum(Z[g],1e-9)[:,None]; a,b,c=(P[F[j,q]] for q in range(3)); e0,e1_,e2_=b-a,c-a,pt-a; d00,d01,d11,d20,d21=[(p*q).sum(1) for p,q in ((e0,e0),(e0,e1_),(e1_,e1_),(e2_,e0),(e2_,e1_))]; den=d00*d11-d01*d01+1e-15; vv,ww=(d11*d20-d01*d21)/den,(d00*d21-d01*d20)/den; w=np.stack([1-vv-ww,vv,ww],1)
    col=(C[F[j]]*w[...,None]).sum(1); uv=(U[F[j]]*w[...,None]).sum(1); u2=(W2[F[j]]*w[...,None]).sum(1)
    def tap(t,q): h,wi=t.shape[:2]; return t[(np.floor(q[:,1]*h).astype(int)%h),(np.floor(q[:,0]*wi).astype(int)%wi)]
    for m in IM:
        if IM[m] is not None: q=M[j]==m; col[q]*=tap(IM[m],uv[q])
    dist=1/np.maximum(Z[g],1e-9)
    for m,ids in IDS.items():
        q=M[j]==m; id_=tap(ids,uv[q]).astype(float); x,y=place.world(pt[q][:,0],pt[q][:,1]); px=dist[q]/(f*k)/np.maximum(np.abs((ray[g][q]*N[j][q]).sum(1)),.02)
        if q.any(): col[q]=pave(col[q],uv[q],np.c_[x%1000,(-y)%1000,pt[q][:,2]],id_,px)
    if WE is not None: q=np.isin(M[j],wall); col[q]*=2*tap(WE,u2[q])
    nn=N[j]; S=(np.stack([pt@e1,-(pt@e2)],1)+0-o)*PX; six,siy=np.clip(S.astype(int),0,[sw-1,sh-1]).T; sun=(SZ[siy,six]<(pt@s)+500+.12+.25*(1-np.abs(nn@s)))*np.clip(nn@s,0,1); I[g]=col*(2.6*sun[:,None]*(1,.90,.74)+(.55+.25*nn[:,2:])*(.75,.88,1.05))
    im=Image.fromarray((np.clip(np.where(I<=.0031308,I*12.92,1.055*np.clip(I,1e-6,1)**(1/2.4)-.055),0,1)*255).astype(np.uint8)); ph=Image.open(photo).resize((W,H)) if photo else None; out=Image.new('RGB',(W*2 if ph else W,H)); out.paste(im,(0,0)); ph and out.paste(ph,(W,0)); out.save(f'parts/torre_belem/cache/glb-{i}.png'); print(v,'pos',cam[:3].round(1),round(time.time()-t0,1),'s',flush=True)
