# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Border with Santos: the strip of old ground round the terminal takes the heights of their floor, metre by metre, and gets a skirt below, so that no slit shows. Run after zone.py and whenever parts/santos/floor.glb changes at the line:
uv run -q --with numpy --with shapely python parts/cais_ferry/meet.py      -> data/zone.json (strip changed, skirt new). Heights further than STEP from ours are left alone."""
import json, math, struct
import numpy as np
from shapely.geometry import Polygon,Point
T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5122:'<i2',5120:'i1'}
ROOT = __import__('pathlib').Path(__file__).resolve().parents[2]; HERE = ROOT / 'parts/cais_ferry'; STEP = .25; O = {z: Polygon(json.loads((ROOT / f'parts/{z}/place.json').read_text())['outline']) for z in ('cais_ferry', 'santos')}
def tris(f):
    b=open(f,'rb').read(); n=struct.unpack_from('<I',b,12)[0]; g=json.loads(b[20:20+n]); B=b[28+n:]; out=[]
    def acc(k,w):
        a=g['accessors'][k]; v=g['bufferViews'][a['bufferView']]; t=np.dtype(T[a['componentType']]); st=v.get('byteStride',t.itemsize*w); r=np.lib.stride_tricks.as_strided(np.frombuffer(B,'u1',offset=v.get('byteOffset',0)+a.get('byteOffset',0)),(a['count'],t.itemsize*w),(st,1)).copy().view(t).reshape(-1,w); return r/32767 if a.get('normalized') else r
    def go(k,M):
        nd=g['nodes'][k]; m=np.eye(4)
        if 'matrix' in nd: m=np.array(nd['matrix']).reshape(4,4).T
        else:
            x,y,z,w=nd.get('rotation',[0,0,0,1]); m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(nd.get('scale',[1,1,1])); m[:3,3]=nd.get('translation',[0,0,0])
        M=M@m
        if 'mesh' in nd:
            for p in g['meshes'][nd['mesh']]['primitives']:
                P=acc(p['attributes']['POSITION'],3).astype(float)@M[:3,:3].T+M[:3,3]; I=acc(p['indices'],1).ravel().astype(int) if 'indices' in p else np.arange(len(P)); out.append((nd.get('name'),g['materials'][p['material']]['name'],np.c_[P[:,0],-P[:,2],P[:,1]][I].reshape(-1,3,3)))
        for c in nd.get('children',[]): go(c,M)
    for k in g['scenes'][0]['nodes']: go(k,np.eye(4))
    return out
def at(F,x,y,lo=-9.5,hi=-5.5):
    r=[]
    for n,m,t in F:
        a,b,c=t[:,0,:2],t[:,1,:2],t[:,2,:2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
        with np.errstate(all='ignore'): u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d; v=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d
        for k in np.where((abs(d)>1e-6)&(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001))[0]:
            z=t[k,0,2]+u[k]*(t[k,1,2]-t[k,0,2])+v[k]*(t[k,2,2]-t[k,0,2])
            if lo<z<hi: r.append((round(float(z),2),n+'/'+m[-9:]))
    return max(r) if r else None
def thin(ring):
    """Triangles between the two long sides of a sliver, taken in order along it, so that the height follows the line."""
    a, b = max(((p, q) for p in ring for q in ring), key=lambda e: math.dist(e[0][:2], e[1][:2])); i, j = ring.index(a), ring.index(b); l = ring[i:] + ring[:i]; j = l.index(b); one, two = l[:j + 1], [a, *l[j:][::-1]]; one, two = one[:], two[:]
    if two[0] == two[1]: two = two[1:]
    t, x, y = [], 0, 0; far = lambda p: math.dist(p[:2], a[:2])
    while x < len(one) - 1 or y < len(two) - 1:
        if y == len(two) - 1 or x < len(one) - 1 and far(one[x + 1]) <= far(two[y + 1]): t.append((one[x], one[x + 1], two[y])); x += 1
        else: t.append((one[x], two[y + 1], two[y])); y += 1
    return [q for q in t if len(set(q)) == 3]
def main():
    F = [f for f in tris(ROOT / 'parts/santos/floor.glb')]; own, their = O['cais_ferry'].exterior, O['santos'].exterior; D = json.loads((HERE / 'data/zone.json').read_text()); on = lambda p: own.distance(Point(p[:2])) < .04 and their.distance(Point(p[:2])) < .04; z_ = {}
    def z(p):      # height on their floor, 3 cm inside it (their triangles end at the line)
        k = tuple(round(float(v), 3) for v in p)
        if k not in z_:
            q = O['santos'].buffer(-.03); c = q.exterior.interpolate(q.exterior.project(Point(p[:2]))) if q.geom_type == 'Polygon' else Point(p[:2]); h = at(F, c.x, c.y, p[2] - STEP, p[2] + STEP); z_[k] = (*k[:2], h[0] if h else k[2]); moved.append(z_[k][2] - k[2])
        return z_[k]
    moved, out, skirt = [], [], []
    for kind, *q in D['strip']:
        c = [tuple(q[i:i + 3]) for i in (0, 3, 6)]; hit = [on(p) for p in c]; e = [hit[i] and hit[(i + 1) % 3] and on([(a + b) / 2 for a, b in zip(c[i], c[(i + 1) % 3])]) and math.dist(c[i][:2], c[(i + 1) % 3][:2]) > .05 for i in range(3)]; ring = []
        for i in range(3):
            a, b = c[i], c[(i + 1) % 3]; n = max(1, math.ceil(math.dist(a, b) - .01)) if e[i] else 1; l = [tuple(u + (v - u) * k / n for u, v in zip(a, b)) for k in range(n + 1)]; l = [z(p) if on(p) else p for p in l]; ring += l[:-1]
            if e[i]: skirt += [(kind, *(p + r if O['cais_ferry'].contains(Point((p[0] + r[0]) / 2 - (r[1] - p[1]) * .03, (p[1] + r[1]) / 2 + (r[0] - p[0]) * .03)) else r + p)) for p, r in zip(l, l[1:]) if own.distance(Point((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)) < .012]      # our ground on the left, so the skirt faces Santos
        if len(ring) == 3: out.append([kind, *[v for p in ring for v in p]]); continue
        m = (*[sum(p[i] for p in c) / 3 for i in (0, 1)], sum(p[2] for p in (ring if all(hit) else c)) / (len(ring) if all(hit) else 3))      # fan from the middle: every edge that is not on the line keeps its two corners
        if all(hit): out += [[kind, *[round(v, 3) for w in t for v in w]] for t in thin(ring)]; continue      # a sliver along the line
        out += [[kind, *[round(v, 3) for w in (m, p, r) for v in w]] for p, r in zip(ring, ring[1:] + ring[:1])]
    D.update(strip=out, skirt=(skirt := [[k, *q] for k, *q in sorted({(k, *[round(v, 3) for v in q]) for k, *q in skirt})])); (HERE / 'data/zone.json').write_text(json.dumps(D, separators=(',', ':'))); print('strip', len(out), 'skirt', round(sum(math.dist(s[1:3], s[4:6]) for s in skirt), 1), 'm, points', len(moved), 'moved by', round(min(moved), 3), 'to', round(max(moved), 3))
if __name__ == '__main__': main()
