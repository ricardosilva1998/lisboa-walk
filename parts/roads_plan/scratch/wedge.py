# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys,json,struct,numpy as np
# lists or lowers (3rd word: write to this file) the pavement splinter at Alecrim's corner to Chiado
A,B=np.array([-446.70,-310.93]),np.array([-447.62,-313.30]); d=(B-A)/np.hypot(*(B-A)); n=np.array([-d[1],d[0]])
CT={5120:np.int8,5121:np.uint8,5122:np.int16,5123:np.uint16,5125:np.uint32,5126:np.float32}
b=bytearray(open(sys.argv[1],'rb').read()); h=struct.unpack_from('<I',b,12)[0]; j=json.loads(b[20:20+h]); base=28+h
for nd in j['nodes']:
    if 'mesh' not in nd: continue
    sc,tr=np.array(nd.get('scale',[1,1,1])),np.array(nd.get('translation',[0,0,0]))
    for q in j['meshes'][nd['mesh']]['primitives']:
        a=j['accessors'][q['attributes']['POSITION']]; v=j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; o=base+v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0) or 3*np.dtype(t).itemsize
        V=np.lib.stride_tricks.as_strided(np.frombuffer(b,t,offset=o,count=1),(a['count'],3),(s,np.dtype(t).itemsize)); W=V*sc+tr; P=np.c_[W[:,0],-W[:,2],W[:,1]]
        u=(P[:,:2]-A)@d; w=(P[:,:2]-A)@n; m=(u>-.05)&(u<2.75)&(np.abs(w)<.35)
        if m.any():
            print(nd['name'],j['materials'][q['material']]['name'],t.__name__,m.sum()); 
            for r in np.unique(np.c_[u,w,P[:,2]][m].round(3),axis=0): print('   along %.2f across %+.2f z %.3f'%tuple(r))
if len(sys.argv)>3:
    ur=np.array([0,.27,.81,1.10,1.35,1.89,2.19,2.47,2.75]); zr=np.array([24.178,24.160,24.198,24.182,24.162,24.117,24.085,24.060,24.045]); N=0
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        sc,tr=np.array(nd.get('scale',[1,1,1])),np.array(nd.get('translation',[0,0,0]))
        if 'rotation' in nd or 'matrix' in nd: continue
        for q in j['meshes'][nd['mesh']]['primitives']:
            a=j['accessors'][q['attributes']['POSITION']]; v=j['bufferViews'][a['bufferView']]; t=CT[a['componentType']]; assert t is np.float32; o=base+v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride',0) or 12
            for i in range(a['count']):
                x,y,z=(np.array(struct.unpack_from('<3f',b,o+i*s))*sc+tr); e=np.array([x,-z])-A; u,w=e@d,e@n
                if .2<u<2.8 and w<.12 and w>-.229*min(u,.93)+.03 and y>(r:=(24.283-.0915*u if w>-.02 else np.interp(u,ur,zr)))+.03: struct.pack_into('<f',b,o+i*s+4,(r+.004-tr[1])/sc[1]); N+=1
    open(sys.argv[3],'wb').write(b); print('lowered',N,'corners ->',sys.argv[3])
