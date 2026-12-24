# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Triangles of a built .glb, in our axes (x east, y north, z up)."""
import json,struct,numpy as np
def tris(f,pick):
    b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}[a['componentType']]; c={'SCALAR':1,'VEC3':3}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); s=v.get('byteStride') or c*np.dtype(t).itemsize
        x=np.ndarray((a['count'],c),t,B,o,(s,np.dtype(t).itemsize)).astype(float); return x/{'<i2':32767,'<u2':65535}.get(t,1) if a.get('normalized') else x
    for nd in J['nodes']:
        if 'mesh' not in nd: continue
        for p in J['meshes'][nd['mesh']]['primitives']:
            m=J['materials'][p['material']]['name'] if 'material' in p else ''
            if not pick(m): continue
            X=acc(p['attributes']['POSITION'])*np.array(nd.get('scale',[1,1,1]))+np.array(nd.get('translation',[0,0,0])); yield m,np.c_[X[:,0],-X[:,2],X[:,1]][acc(p['indices']).astype(int).ravel()].reshape(-1,3,3)
def floor_of(f): return np.concatenate([t for _, t in tris(f, lambda m: True)])
