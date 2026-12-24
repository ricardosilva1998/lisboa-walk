# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One-off of 23 December 2026: gave far.bin the colours of the repainted near version. It starts from the far.bin of 22 December (git show 0476a62d:parts/king_jose/far.bin > parts/king_jose/cache/kept/far.bin): far.py cannot build a new one until figures.py has a medal again."""
import struct, numpy as np
P='parts/king_jose/'; d=bytearray(open(P+'cache/kept/far.bin','rb').read()); n,i,_,_=struct.unpack('<4I',d[:16]); o=16+n*12
c=np.frombuffer(bytes(d[o:o+n*4]),'u1').reshape(-1,4).copy(); q=c[:,:3].astype(float); A=lambda *t:np.array(t,float)
old={'stone':(A(214,204,186),A(150,140,124)),'bronze':(A(66,77,71),A(138,160,149))}; new={'stone':(A(200,185,159),A(125,113,95)),'bronze':(A(38,46,40),A(86,104,94))}
R,K={},{}
for m,(a,b) in old.items(): e=b-a; k=((q-a)@e)/(e@e); K[m]=k; R[m]=np.linalg.norm(q-a-np.clip(k,-.02,1.02)[:,None]*e,axis=1)
ir=A(44,62,54); s=(q@ir)/(ir@ir); R['iron']=np.linalg.norm(q-ir*np.clip(s,.85,1.15)[:,None],axis=1)
names=list(R); w=np.argmin([R[m] for m in names],0); print({m:int((w==j).sum()) for j,m in enumerate(names)},'worst misfit',np.min([R[m] for m in names],0).max().round(2)); assert np.min([R[m] for m in names],0).max()<2
for j,m in enumerate(names):
    if m in new: a,b=new[m]; g=w==j; q[g]=a+K[m][g,None]*(b-a)
c[:,:3]=q.round().clip(0,255); d[o:o+n*4]=c.tobytes(); open(P+'far.bin','wb').write(d); print('written',len(d))
