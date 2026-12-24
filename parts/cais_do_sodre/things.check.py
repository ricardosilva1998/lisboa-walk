# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Objects delivered as parts/trees_lamps/cais_things.glb: height over our ground, distance to the terminal's columns and to the ways to its doors."""
import sys,json,struct,numpy as np,shapely
sys.path.insert(0,'parts/cais_do_sodre'); import plan
from shapely.geometry import Point,LineString
b=open('parts/trees_lamps/cais_things.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]
def acc(i):
    a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5126:'<f4',5122:'<i2',5120:'i1',5123:'<u2',5121:'u1'}[a['componentType']]; c={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]; s=v.get('byteStride') or c*np.dtype(t).itemsize
    return np.ndarray((a['count'],c),t,B,v.get('byteOffset',0)+a.get('byteOffset',0),(s,np.dtype(t).itemsize)).astype(float)
G=np.load('parts/cais_do_sodre/cache/ground.npz'); F=plan.Floor(G['T'].astype(float)); N=[str(k) for k in G['kinds']]; tr=shapely.STRtree(shapely.polygons(G['T'][:,:,:2].astype(float))); o,r=plan.rooms()
way=[LineString([(-745,-730),(-760,-742),(-762,-757)]),LineString([(-738,-742),(-760,-742)])]; cols=[q for q in json.load(open('parts/cais_ferry/data/walk.json'))['posts'] if q[2]>.2]
out=[]
for nd in J['nodes']:
    a=nd['extensions']['EXT_mesh_gpu_instancing']['attributes']; p=J['meshes'][nd['mesh']]['primitives'][0]['attributes']['POSITION']; m=J['accessors'][p]; print(nd['name'],'box',m.get('min'),m.get('max'))
    for x,h,z in acc(a['TRANSLATION']):
        x,y=x,-z; pt=Point(x,y); g=F.at(np.array((x,y))); out.append([nd['name'],round(x,2),round(y,2),round(h,2)])
        print('  %.1f %.1f z %.2f ground %s %s col %.1f ways %s %s'%(x,y,h,['%.2f'%q for q in g],[N[G['K'][i]] for i in tr.query(pt,predicate='intersects')],min(np.hypot(q[0]-x,q[1]-y) for q in cols),['%.1f'%w.distance(pt) for w in way],'IN THE TERMINAL' if r.contains(pt) else ''))
