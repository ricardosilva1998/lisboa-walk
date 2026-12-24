# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of each reference photo, solved from docs/square/south.md, and the measured outline drawn over the photo.
uv run --with numpy --with pillow python parts/south/cameras.py <out folder> [photo numbers]
Prints tools/render.py arguments (that script has no roll). Looking south: +x is left in the picture."""
import pathlib, sys, numpy as np
from PIL import Image, ImageDraw
REFS = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs'
wy=lambda x:-101.8-(x-.64)*.0172 if x>-40 else -101.1   # wall line
W=lambda x,z,o=0.:(x,wy(x)+o,z)
T,F2,F1=14.75,9.10,5.29
def cr(ox,oy,s,L): return [(p,(ox+s*u,oy+s*v)) for p,(u,v) in L]
S1,S2,S3,S4=(27.05,23.26,19.51),(15.19,11.53,7.85),(-6.58,-10.31,-14.03),(-18.53,-22.20,-25.83)
D={}
D[41]=((1920,1277),(-16,15,1.7),48,cr(192,281,.864,[(W(S4[0],T),(1683,250)),(W(S4[1],T),(1784,247)),(W(S4[2],T),(1888,243)),(W(S4[0],F2),(1688,399)),(W(S4[1],F2),(1790,397)),(W(S4[2],F2),(1893,394)),
 (W(S3[0],T),(1358,262)),(W(S3[1],T),(1457,259)),(W(S3[2],T),(1558,256)),(W(S3[0],F2),(1362,408)),(W(S3[1],F2),(1461,405)),(W(S3[2],F2),(1562,402)),(W(-2.48,13.6),(1252,297)),(W(3.74,13.6),(1095,303)),
 (W(.64,18.35,.8),(1168,180)),(W(S1[0],T),(537,297)),(W(S1[1],T),(623,292)),(W(S1[2],T),(710,289)),(W(S1[0],F2),(536,429)),(W(S1[1],F2),(622,426))]))
D[179]=((1280,852),(8,-20,1.7),31,cr(0,255.6,.3968,[(W(S4[0],T),(1051,384)),(W(S4[1],T),(1160,387)),(W(S4[2],T),(1268,391)),(W(S4[0],F2),(1052,559)),(W(S4[1],F2),(1162,560)),(W(S4[2],F2),(1270,560)),
 (W(S3[0],T),(671,369)),(W(S3[1],T),(792,374)),(W(S3[0],F2),(669,555)),(W(S3[1],F2),(792,556)),(W(.64,18.35,.8),(424,240)),(W(-2.48,13.6),(531,403)),(W(3.74,13.6),(309,397)),(W(S2[2],T),(154,347)),(W(S2[2],F2),(151,546))]))
D[183]=((1280,731),(-14,-23,1.7),26,cr(640,146.2,.32,[(W(S2[0],T),(1484,446)),(W(S2[1],T),(1636,420)),(W(S2[2],T),(1794,393)),(W(S2[0],F2),(1497,665)),(W(S2[1],F2),(1645,648)),(W(S2[2],F2),(1805,630)),
 (W(S1[1],T),(1191,487)),(W(S1[2],T),(1327,465)),(W(S1[1],F2),(1201,697)),(W(S1[2],F2),(1337,681))]))
D[184]=((1280,852),(-28,-20,1.7),40,cr(0,85.2,.527,[(W(S4[2],T),(727,511)),(W(S4[0],F2),(459,692)),(W(S4[1],F2),(593,696)),(W(S4[2],F2),(724,700)),(W(S3[1],T),(155,482)),(W(S3[1],F2),(146,680)),
 (W(-44.7,9.32),(1318,711)),(W(-44.7,13.16),(1316,597)),(W(-48.3,13.16),(1412,599))]))
D[1000]=((1920,2560),(3,-80,1.7),26,cr(0,512,1,[(W(S3[0],T),(1447,452)),(W(S3[0],F2),(1464,882)),(W(S3[0],F1),(1478,1207)),(W(S3[1],T),(1736,468)),(W(S3[1],F2),(1768,895)),(W(S2[2],T),(283,390)),(W(S2[2],F2),(237,838)),(W(S2[2],F1),(201,1173)),
 (W(3.74,13.6),(615,494)),(W(-2.48,13.6),(1124,515)),(W(-1.05,.12),(985,1690)),(W(.64,18.35,.8),(884,135))]))
N=lambda x,z:(x,-102.6-(x-43.2)*.012,z)            # hotel, front on the square
A=lambda y,z:(43.3+(102.6+y)*.0227,y,z)             # hotel, front on Rua Augusta
D[1139]=((1920,1502),(25,-75,1.7),40,[(N(44.7,10.93),(868,680)),(N(47.15,10.93),(735,708)),(N(44.7,14.95),(867,407)),(N(47.15,14.95),(736,443)),(A(-105.1,10.93),(1075,688)),(A(-107.9,10.93),(1192,712)),
 (A(-105.1,14.95),(1075,410)),(A(-107.9,14.95),(1188,452)),(N(43.2,4.41),(1000,1148)),(N(45.92,7.23),(805,952)),(A(-106.5,7.23),(1137,952)),(A(-114.15,7.23),(1418,1000))])
FU={41:192+.864*873,179:.3968*871,183:640+.32*1056}  # fountain axis, image x only
def proj(q,P,wh):
    h,p,r=q[3:6];f=q[6]*max(wh)/36;fw=np.array([np.sin(h)*np.cos(p),-np.cos(h)*np.cos(p),np.sin(p)]);rt=np.array([-np.cos(h),-np.sin(h),0]);up=np.cross(rt,fw)
    rt,up=rt*np.cos(r)+up*np.sin(r),up*np.cos(r)-rt*np.sin(r);d=np.asarray(P,float)-q[:3];z=d@fw
    return np.c_[wh[0]/2+f*(d@rt)/z,wh[1]/2-f*(d@up)/z]
def solve(n):
    wh,pos,mm,L=D[n];P=np.array([a for a,_ in L]);u=np.array([b for _,b in L]);c=P.mean(0)-pos;q=np.array([*pos,np.arctan2(c[0],-c[1]),np.arctan2(c[2],np.hypot(c[0],c[1])),0,mm],float)
    st=np.array([1e-3,1e-3,1e-3,1e-5,1e-5,1e-5,1e-3]);prior=np.array([0,0,1/.35,0,0,1/.03,0])*2  # eye height 1.7+-.35, roll +-1.7 deg, weighted against ~2 px noise
    def res(q): return np.r_[(proj(q,P,wh)-u).ravel(),prior*(q-[0,0,1.7,0,0,0,0]),*([[proj(q,[(.1,-50.5,3.)],wh)[0,0]-FU[n]]] if n in FU else [])]
    lam=1e-2;r=res(q)
    for _ in range(800):
        J=np.array([(res(q+e)-res(q-e))/(2*s) for s,e in zip(st,np.diag(st))]).T;A=J.T@J;n_=q-np.linalg.solve(A+lam*np.diag(np.diag(A)),J.T@r);rn=res(n_)
        if rn@rn<r@r: q,r,lam=n_,rn,lam*.4
        else: lam=min(lam*4,1e8)
    e=proj(q,P,wh)-u;m=len(P)*2;sig=np.sqrt((e**2).sum()/max(1,m-7));sd=np.sqrt(np.diag(np.linalg.inv(A)))*max(sig,1);k=np.array([np.sin(q[3])*np.cos(q[4]),-np.cos(q[3])*np.cos(q[4]),np.sin(q[4])]);l=q[:3]+40*k
    print(f'{n}: --pos={q[0]:.2f},{q[1]:.2f},{q[2]:.2f} --look={l[0]:.2f},{l[1]:.2f},{l[2]:.2f} --mm {q[6]:.1f}  roll {np.degrees(q[5]):.1f}  rms {np.sqrt((e**2).sum(1).mean()):.1f} px max {np.hypot(*e.T).max():.1f}  sd xyz {np.round(sd[:3],1)} mm {sd[6]:.1f}')
    return q,wh
def lines():
    L=[]
    for a,b,zs in ((29.66,16.7,(7.94,15.26,15.6)),(16.7,6.2,(7.94,15.26,15.6)),(-5.05,-15.65,(7.94,15.26,19.79)),(-15.65,-28.65,(7.94,15.26,15.6)),(-41.9,-51.1,(8.3,15.33,15.85))):
        L+=[(W(a,z),W(b,z)) for z in zs]+[(W(a,.12),W(a,zs[-1])),(W(b,.12),W(b,zs[-1]))]
    for ax in (S1,S2,S3,S4):
        for x in ax:
            for z0,z1 in ((5.29,7.42),(9.1,11.18),(12.9,14.75)):
                if ax is S1 and z0<6: continue
                c=[W(x-.63,z0),W(x+.63,z0),W(x+.63,z1),W(x-.63,z1)];L+=list(zip(c,c[1:]+c[:1]))
    L+=[(W(6.23,15.5,.8),W(.64,18.35,.8)),(W(.64,18.35,.8),W(-4.98,15.5,.8))]
    c=[W(3.74,7.2),W(-2.48,7.2),W(-2.48,13.6),W(3.74,13.6)];L+=list(zip(c,c[1:]+c[:1]));L+=[(W(2.19,.12),W(2.19,3.4)),(W(-1.05,.12),W(-1.05,3.4))]
    H=[(43.2,-102.6),(53.6,-102.6)];L+=[((*H[0],z),(*H[1],z)) for z in (4.41,15.6,19.55)]+[((43.2,-102.6,z),(43.2,-124.6,z)) for z in (4.41,15.6,19.55)]+[((43.2,-102.6,.12),(43.2,-102.6,19.55))]
    return L
if __name__=='__main__':
    for n in map(int, sys.argv[2:] or D):
        q,wh=solve(n);im=Image.open(REFS / f'{n:03d}.jpg').convert('RGB');d=ImageDraw.Draw(im)
        for a,b in lines():
            t=np.linspace(0,1,9)[:,None];P=np.array(a)*(1-t)+np.array(b)*t;k=np.array([np.sin(q[3]),-np.cos(q[3]),0])
            if ((P-q[:3])@k).min()<2: continue
            p=proj(q,P,wh);d.line([tuple(v) for v in p],fill=(255,0,60),width=2)
        im.save(pathlib.Path(sys.argv[1]) / f'outline-{n:03d}.jpg')
