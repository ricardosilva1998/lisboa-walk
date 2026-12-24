# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""See the shapes in seconds without Blender: runs the same shape code, draws it with sun, shadows, pictures and one-sided faces. For judging shape, texture scale and colour while building; the real picture is Blender's or the browser's.
uv run -q --with numpy --with pillow --offline --with moderngl --with mapbox-earcut --with triangle python parts/maat/quick.py [--far] [--only maat,station,quay] 092 "160,-60,5>165,20,0@28" ...     pictures: cache/look/ or the folder in LOOK_DIR, photo cameras by number or u,v,z of the eye > of the target @ lens in mm"""
import json, math, os, sys, time, types, pathlib
import numpy as np
from PIL import Image
import mapbox_earcut, triangle
class Vector(tuple):
    x, y, z = (property(lambda s, i=i: s[i]) for i in range(3))
def tessellate_polygon(rings):
    p = np.array([q[:2] if len(rings[0][0]) < 3 or not any(abs(a[2] - rings[0][0][2]) > 1e-9 for r in rings for a in r) else q for r in rings for q in r], float)
    if p.shape[1] == 3: n = sum(np.cross(p[i] - p[0], p[(i + 1) % len(p)] - p[0]) for i in range(len(p))); p = np.delete(p, np.abs(n).argmax(), 1)
    return mapbox_earcut.triangulate_float64(p, np.cumsum([len(r) for r in rings]).astype('u4')).reshape(-1, 3).tolist()
def delaunay_2d_cdt(v, e, f, kind, eps): r = triangle.triangulate(dict(vertices=np.array(v), segments=np.array(e)), 'p'); r = r if 'triangles' in r else {}; return [Vector(q) for q in r['vertices'].tolist()], None, r['triangles'].tolist(), None
for n, d in (('bpy', {}), ('mathutils', dict(Vector=Vector)), ('mathutils.geometry', dict(tessellate_polygon=tessellate_polygon, delaunay_2d_cdt=delaunay_2d_cdt))): sys.modules[n] = types.ModuleType(n); sys.modules[n].__dict__.update(d)      # Blender's own modules, as far as the shape code uses them
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import moderngl
import common, scan
SUN = np.array([-.766, -.025, .643]); _c, _s = math.cos(-scan.ANGLE), math.sin(-scan.ANGLE); SUN = np.array([SUN[0] * _c - SUN[1] * _s, SUN[0] * _s + SUN[1] * _c, SUN[2]]); SUN /= np.linalg.norm(SUN)
def corners(m):
    """Mesh -> {material: array of triangle corners (position, normal, uv, colour)}."""
    V = np.array(m.v, float); T = np.array(m.t, np.float32); cnt = np.array([len(f) for f in m.f]); P0 = np.array([f[0] for f in m.f]); N = np.zeros((len(cnt), 3)); vi = np.concatenate([np.array(f) for f in m.f]); st = np.r_[0, np.cumsum(cnt)[:-1]]; pol = np.repeat(np.arange(len(cnt)), cnt); nx = np.arange(len(vi)) + 1; nx[st + cnt - 1] = st
    c = np.cross(V[vi] - V[P0[pol]], V[vi[nx]] - V[P0[pol]]); [np.add.at(N[:, i], pol, c[:, i]) for i in range(3)]; Nv = np.zeros_like(V); [np.add.at(Nv[:, i], vi, N[pol, i]) for i in range(3)]; unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=1), 1e-12)[:, None]; N, Nv = unit(N), unit(Nv); sm = np.array(m.s)[pol]; CN = np.where(sm[:, None], Nv[vi], N[pol])
    mat = np.array(m.m); uv = np.zeros((len(vi), 2)); 
    for k in dict.fromkeys(m.m): q = mat[pol] == k; uv[q] = common.autouv(k)(V[vi[q]], N[pol[q]])
    for i, u in m.uv.items(): uv[st[i]:st[i] + cnt[i]] = u
    A = np.c_[V[vi], CN, uv, T[vi]].astype('f4'); tri, own = [], []
    for k in np.unique(cnt):
        q = np.flatnonzero(cnt == k)
        if k <= 4:
            for j in range(1, k - 1): tri.append(np.c_[st[q], st[q] + j, st[q] + j + 1]); own.append(q)
        else:
            for f in q:
                p = V[vi[st[f]:st[f] + k]]; n = N[f]
                for a, b, d in tessellate_polygon([[Vector(x) for x in p]]): tri.append([[st[f] + a, st[f] + b, st[f] + d] if np.cross(p[b] - p[a], p[d] - p[a]) @ n > 0 else [st[f] + a, st[f] + d, st[f] + b]]); own.append([f])
    tri, own = np.concatenate(tri), np.concatenate(own); return {k: A[tri[mat[own] == k].ravel()] for k in dict.fromkeys(m.m)}
VS = 'uniform mat4 M, S; in vec3 p, n, t; in vec2 uv; out vec3 P, N, C; out vec2 U; out vec4 L; void main() { P = p; N = n; C = t; U = uv; L = S * vec4(p + n * .04, 1.); gl_Position = M * vec4(p, 1.); }'
FS = '''uniform vec3 eye, sun, base; uniform float rough, metal; uniform int pic; uniform sampler2D col, nor; uniform sampler2DShadow sh; in vec3 P, N, C; in vec2 U; in vec4 L; out vec4 o;
vec3 sky(vec3 d) { float h = clamp(d.z, 0., 1.); vec3 s = mix(vec3(.62, .74, .92), vec3(.16, .33, .72), pow(h, .5)); return d.z < 0. ? vec3(.30, .28, .25) : s; }
void main() { vec3 V = normalize(eye - P), n = normalize(N), a = base * C; if (pic > 0) { a *= texture(col, U).rgb; vec3 t = texture(nor, U).rgb * 2. - 1., x = dFdx(P), y = dFdy(P); vec2 u = dFdx(U), v = dFdy(U); vec3 T = x * v.y - y * u.y, B = y * u.x - x * v.x; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-20)); float s = sign(u.x * v.y - u.y * v.x); n = normalize(T * k * t.x * s + B * k * t.y * s + n * t.z); }
  float lit = 0.; vec3 q = L.xyz / L.w * .5 + .5; for (int i = -1; i <= 1; i++) for (int j = -1; j <= 1; j++) lit += texture(sh, vec3(q.xy + vec2(i, j) * .7 / 8192., q.z - .0002)); lit /= 9.; if (any(lessThan(q, vec3(0))) || any(greaterThan(q, vec3(1)))) lit = 1.;
  float nl = max(dot(n, sun), 0.) * lit; vec3 H = normalize(V + sun); float r = rough * rough, d = max(dot(n, H), 0.); d = r / (d * d * (r * r - 1.) + 1.); float nv = max(dot(n, V), .02), F = .04 + .96 * pow(1. - nv, 5.) * (1. - rough * .7); vec3 f0 = mix(vec3(F), a, metal);
  vec3 amb = mix(vec3(.34, .31, .27), vec3(.42, .52, .70), n.z * .5 + .5) * .62; vec3 c = a * (1. - metal) * (amb + vec3(1.62, 1.45, 1.18) * nl) + f0 * (sky(reflect(-V, n)) * mix(1., .55, rough) + vec3(2.2, 2., 1.7) * nl * min(d * d * .25, 30.));
  c *= .6; c = c * (2.51 * c * .6 + .03) / (c * .6 * (2.43 * c * .6 + .59) + .14) * .98; o = vec4(pow(clamp(c, 0., 1.), vec3(1. / 2.2)), 1.); }'''
def draw(M, views, out, W=1280):
    g = moderngl.create_standalone_context(require=330); H = '#version 330\n'; prog, dark = g.program(H + VS, H + FS), g.program(H + 'uniform mat4 S; in vec3 p; void main() { gl_Position = S * vec4(p, 1.); }', H + 'void main() {}')
    def tex(f, srgb):
        a = np.asarray(Image.open(f).convert('RGB')); a = (((a / 255.) ** 2.2) * 65535).astype('u2') if srgb else a; t = g.texture((a.shape[1], a.shape[0]), 3, a[::-1].tobytes(), dtype='u2' if srgb else 'f1', alignment=1) if not srgb else g.texture((a.shape[1], a.shape[0]), 3, (a[::-1] / 65535.).astype('f2').tobytes(), dtype='f2', alignment=1); t.build_mipmaps(); t.anisotropy = 16; t.repeat_x = t.repeat_y = True; return t
    T, B = {}, []
    for k, a in M.items():
        img, col, rough, metal = common.look(k)
        if img and img not in T: T[img] = tex(common.HERE / 'tex' / f'{img}_c.webp', True), tex(common.HERE / 'tex' / f'{img}_n.webp', False)
        b = g.buffer(a.tobytes()); B.append((img, col, rough, metal, g.vertex_array(prog, [(b, '3f 3f 2f 3f', 'p', 'n', 'uv', 't')]), g.vertex_array(dark, [(b, '3f 32x', 'p')])))
    P = np.concatenate([a[:, :3] for a in M.values()]); z = SUN; x = np.cross([0, 0, 1], z); x /= np.linalg.norm(x); y = np.cross(z, x); q = P @ np.stack([x, y, z]).T; lo, hi = q.min(0) - 1, q.max(0) + 1; S = np.eye(4); S[:3, :3] = np.stack([x, y, -z]) * (2 / (hi - lo))[:, None]; S[:3, 3] = [-(hi[0] + lo[0]) / (hi[0] - lo[0]), -(hi[1] + lo[1]) / (hi[1] - lo[1]), (hi[2] + lo[2]) / (hi[2] - lo[2])]
    sh = g.depth_texture((8192, 8192)); sh.compare_func = '<='; sh.repeat_x = sh.repeat_y = False; f = g.framebuffer(depth_attachment=sh); f.use(); f.clear(); g.enable(moderngl.DEPTH_TEST); dark['S'].write(S.T.astype('f4').tobytes()); [b[5].render() for b in B]; J = json.loads((HERE / 'cams.json').read_text()); g.enable(moderngl.CULL_FACE); out.mkdir(parents=True, exist_ok=True)
    for i, v in enumerate(views):
        if v in J:
            c = J[v]; *e, h, p, r, fl = c['cam']; h, p, r = (math.radians(a) for a in (h, p, r)); F = np.array([math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p)]); Sd = np.array([math.sin(h), -math.cos(h), 0]); D = np.cross(F, Sd); R, D = Sd * math.cos(r) + D * math.sin(r), D * math.cos(r) - Sd * math.sin(r); fx = 2 * fl / c['w']; asp = c['w'] / c['h']; name = v
        else: a, t = v.split('>'); t, mm = t.split('@'); e, t = (np.array([float(q) for q in w.split(',')]) for w in (a, t)); F = t - e; F /= np.linalg.norm(F); R = np.cross(F, [0, 0, 1]); R /= np.linalg.norm(R); D = np.cross(F, R); fx = float(mm) / 18; asp = 1.6; name = f'free{i}'
        e = np.array(e, float); X = np.eye(4); X[:3, :3] = np.stack([R, -D, -F]); X[:3, 3] = -X[:3, :3] @ e; n, fa = .1, 1500.; Q = np.zeros((4, 4)); Q[0, 0], Q[1, 1], Q[2, 2], Q[2, 3], Q[3, 2] = fx, fx * asp, -(fa + n) / (fa - n), -2 * fa * n / (fa - n), -1; w, h = W, round(W / asp)
        ms = g.framebuffer([g.renderbuffer((w, h), 4, samples=4)], g.depth_renderbuffer((w, h), samples=4)); fb = g.framebuffer([g.renderbuffer((w, h), 4)]); ms.use(); ms.clear(.45, .62, .86, 1.); prog['M'].write((Q @ X).T.astype('f4').tobytes()); prog['S'].write(S.T.astype('f4').tobytes()); prog['eye'] = tuple(e); prog['sun'] = tuple(SUN); sh.use(2); prog['sh'], prog['col'], prog['nor'] = 2, 0, 1
        for img, col, rough, metal, va, _ in B:
            prog['base'], prog['rough'], prog['metal'], prog['pic'] = tuple(col), rough, metal, int(bool(img))
            if img: T[img][0].use(0); T[img][1].use(1)
            va.render()
        g.copy_framebuffer(fb, ms); Image.fromarray(np.frombuffer(fb.read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1]).save(out / f'{name}.jpg', quality=90)
if __name__ == '__main__':
    a = sys.argv[1:]; only = a.pop(a.index('--only') + 1).split(',') if '--only' in a else ['maat', 'station', 'quay']; views = [x for x in a if not x.startswith('--')]; t = time.time(); M = {}; tris = {}
    for name in only:
        mod = __import__(name); fns = [mod.all_]
        for f in fns:
            m = common.Mesh(); f(m); C = corners(m); tris[f'{name}.{f.__name__}'] = sum(len(c) // 3 for c in C.values())
            for k, c in C.items(): M.setdefault(k, []).append(c)
    OUT = pathlib.Path(os.environ.get('LOOK_DIR', HERE / 'cache/look')); OUT.mkdir(parents=True, exist_ok=True)
    print('triangles', sum(tris.values()), tris, f'{time.time() - t:.1f} s'); draw({k: np.concatenate(v) for k, v in M.items()}, views, OUT); print(f'{time.time() - t:.1f} s')
