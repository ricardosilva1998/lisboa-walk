# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Picture in seconds without Blender, browser or queue: sun, shadows, pictures, one-sided faces (shader of parts/maat/quick.py). For judging shape, scale and colour while building; Blender's or the browser's picture decides.
./look.sh [camera ...] [--models near,cache/rows] [--trees data/trees.json] [--width 1280] [--bare]     -> cache/q-<camera>.jpg   (camera of cams.json, or "x,y,z>x,y,z@mm"; --bare: without the simple city)"""
import io, json, math, pathlib, re, struct, sys, time
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; SUN = np.array(json.loads((ROOT / 'layout.json').read_text())['sun']['to_sun_xyz'], float); SUN /= np.linalg.norm(SUN)
src = (HERE.parent / 'maat/quick.py').read_text(); VS = re.search(r"^VS = '(.*)'$", src, re.M).group(1); FS = re.search(r"^FS = '''(.*?)'''", src, re.M | re.S).group(1)
FS = FS.replace('uniform int pic;', 'uniform int pic; uniform int rel; uniform float cut;').replace('a *= texture(col, U).rgb; vec3 t = texture(nor, U).rgb', 'vec4 k4 = texture(col, U); if (k4.a < cut) discard; a *= k4.rgb; vec3 t = rel == 0 ? vec3(.5, .5, 1.) : texture(nor, U).rgb').replace('N, C; in vec2 U', 'N, C; in vec2 U', 1).replace('n = normalize(N)', 'n = normalize(gl_FrontFacing ? N : -N)')
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def load(path, only=lambda n: True):
    """[(node name, material dict, vertices (n, 11): place, normal, uv, colour), ...] in project axes."""
    b = pathlib.Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); o = 28 + n; out = []
    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; st = v.get('byteStride', t.itemsize*k); s = o + v.get('byteOffset', 0) + a.get('byteOffset', 0); raw = np.frombuffer(b, 'u1', st*(a['count'] - 1) + t.itemsize*k, s); r = np.lib.stride_tricks.as_strided(raw, (a['count'], t.itemsize*k), (st, 1)).copy().view(t).reshape(a['count'], k)
        return r.astype('f4')/np.iinfo(t).max if a.get('normalized') and t.kind in 'iu' else r
    def image(t):
        if t is None: return None
        x = J['textures'][t['index']]; f = J['images'][x.get('extensions', {}).get('EXT_texture_webp', x).get('source')]; v = J['bufferViews'][f['bufferView']]; return (str(path), v['byteOffset']), b[o + v['byteOffset']:o + v['byteOffset'] + v['byteLength']]
    def walk(i, X):
        q = J['nodes'][i]; Y = np.array(q['matrix'], float).reshape(4, 4).T if 'matrix' in q else np.eye(4)
        if 'matrix' not in q:
            x, y, z, w = q.get('rotation', (0, 0, 0, 1)); R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); Y[:3, :3] = R*np.array(q.get('scale', (1, 1, 1))); Y[:3, 3] = q.get('translation', (0, 0, 0))
        X = X@Y
        if 'mesh' in q and only(q.get('name', '')):
            for p in J['meshes'][q['mesh']]['primitives']:
                a = p['attributes']; M = J['materials'][p['material']]; V = acc(a['POSITION'])@X[:3, :3].T + X[:3, 3]; N = acc(a['NORMAL'])[:, :3]@np.linalg.inv(X[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; U = acc(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(V), 2)); C = acc(a['COLOR_0'])[:, :3] if 'COLOR_0' in a else np.ones((len(V), 3)); r = M.get('pbrMetallicRoughness', {}); e = lambda A: np.stack([A[:, 0], -A[:, 2], A[:, 1]], 1)
                x = r.get('baseColorTexture', {}).get('extensions', {}).get('KHR_texture_transform', {}); U = U*x.get('scale', (1, 1)) + x.get('offset', (0, 0)); i = acc(p['indices']).ravel().astype(int); out.append((q.get('name', ''), dict(name=M['name'], col=r.get('baseColorFactor', [1]*4)[:3], rough=r.get('roughnessFactor', 1.), pic=image(r.get('baseColorTexture')), rel=image(M.get('normalTexture')), two=M.get('doubleSided', False), cut=M.get('alphaCutoff', .5) if M.get('alphaMode') == 'MASK' else .0), np.concatenate([e(V), e(N), U*(1, 1), C], 1)[i].astype('f4')))
        for c in q.get('children', ()): walk(c, X)
    for i in J['scenes'][0]['nodes']: walk(i, np.eye(4))
    return out
def forest(file):      # every copy written out: only for looking
    J = json.loads((HERE / file).read_text()); A = load(HERE.parent / 'cais_do_sodre/trees_near.glb', lambda n: '_mid_' in n); out = []
    for n, M, v in A:
        w = []
        for x, y, z, a, f in J.get(n.split('_')[0], ()): a = math.radians(a); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); q = v.copy(); q[:, :3] = v[:, :3]*f@R.T + (x, y, z); q[:, 3:6] = v[:, 3:6]@R.T; w.append(q)
        if w: out.append((n, M, np.concatenate(w)))
    return out
def context():
    D = np.load(HERE / 'cache/context.npz'); T, C = D['T'].astype(float), D['C']; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; v = np.concatenate([T, np.repeat(n[:, None], 3, 1), np.zeros((len(T), 3, 2)), np.repeat(C[:, None], 3, 1)], 2).reshape(-1, 11).astype('f4'); f = dict(name='context', col=(1, 1, 1), rough=.9, pic=None, rel=None, two=True, cut=0)
    w = np.array([(-5000, -6000), (6000, -6000), (6000, -540), (-5000, -6000), (6000, -540), (-5000, -300)], float); r = np.c_[w, np.full(6, -10.), np.tile((0, 0, 1, 0, 0, 1, 1, 1), (6, 1))].astype('f4'); return [('context', f, v), ('river', dict(f, name='river', col=(.03, .06, .07), rough=.25), r)]
def draw(A, views, W):
    import moderngl
    g = moderngl.create_standalone_context(require=330); H = '#version 330\n'; prog = g.program(H + VS, H + FS); dark = g.program(H + 'uniform mat4 S; in vec3 p; in vec2 uv; out vec2 U; void main() { U = uv; gl_Position = S * vec4(p, 1.); }', H + 'uniform sampler2D col; uniform float cut; in vec2 U; void main() { if (cut > 0. && texture(col, U).a < cut) discard; }')
    T, B = {}, []
    def tex(q, srgb):
        if q is None: return None
        if (q[0], srgb) not in T:
            a = np.asarray(Image.open(io.BytesIO(q[1])).convert('RGBA'))/255.; a = np.dstack([a[..., :3]**2.2, a[..., 3:]]) if srgb else a; t = g.texture(a.shape[1::-1], 4, a.astype('f2').tobytes(), dtype='f2', alignment=1); t.build_mipmaps(); t.anisotropy = 16; t.repeat_x = t.repeat_y = True; T[q[0], srgb] = t
        return T[q[0], srgb]
    for _, M, v in A: b = g.buffer(v.tobytes()); B.append((M, tex(M['pic'], True), tex(M['rel'], False), g.vertex_array(prog, [(b, '3f 3f 2f 3f', 'p', 'n', 'uv', 't')]), g.vertex_array(dark, [(b, '3f 12x 2f 12x', 'p', 'uv')])))
    J = json.loads((HERE / 'cams.json').read_text()); g.enable(moderngl.DEPTH_TEST); sh = g.depth_texture((8192, 8192)); sh.compare_func = '<='; sh.repeat_x = sh.repeat_y = False; sf = g.framebuffer(depth_attachment=sh)
    for i, name in enumerate(views or J):
        if name in J: c = J[name]; e, t, mm, ratio = np.array(c['pos'], float), np.array(c['look'], float), c.get('mm', 28), c.get('ratio', .667)
        else: a, t = name.split('>'); t, mm = t.split('@'); e, t = (np.array([float(q) for q in w.split(',')]) for w in (a, t)); mm, ratio, name = float(mm), .667, f'free{i}'
        F = (t - e)/np.linalg.norm(t - e); R = np.cross(F, (0, 0, 1)); R /= np.linalg.norm(R); D = np.cross(F, R); w, h = W, round(W*ratio); s = mm/36*max(w, h)      # like Blender's sensor on the longer side
        z = SUN; x = np.cross((0, 0, 1), z); x /= np.linalg.norm(x); y = np.cross(z, x); mid = e + F*70; r = 110.; S = np.eye(4); S[:3, :3] = np.stack([x/r, y/r, -z/600]); S[:3, 3] = -S[:3, :3]@mid
        g.disable(moderngl.CULL_FACE); sf.use(); sf.clear(); dark['S'].write(S.T.astype('f4').tobytes()); dark['col'] = 0
        for M, a, _, _, d in B:
            dark['cut'] = M['cut'] if a else 0.
            if a: a.use(0)
            d.render()
        X = np.eye(4); X[:3, :3] = np.stack([R, -D, -F]); X[:3, 3] = -X[:3, :3]@e; n, fa = .08, 6000.; Q = np.zeros((4, 4)); Q[0, 0], Q[1, 1], Q[2, 2], Q[2, 3], Q[3, 2] = 2*s/w, 2*s/h, -(fa + n)/(fa - n), -2*fa*n/(fa - n), -1
        ms = g.framebuffer([g.renderbuffer((w, h), 4, samples=4)], g.depth_renderbuffer((w, h), samples=4)); fb = g.framebuffer([g.renderbuffer((w, h), 4)]); ms.use(); ms.clear(.45, .62, .86, 1.); prog['M'].write((Q@X).T.astype('f4').tobytes()); prog['S'].write(S.T.astype('f4').tobytes()); prog['eye'] = tuple(e); prog['sun'] = tuple(SUN); sh.use(2); prog['sh'], prog['col'], prog['nor'] = 2, 0, 1
        for M, a, b, va, _ in B:
            prog['base'], prog['rough'], prog['metal'], prog['pic'], prog['rel'], prog['cut'] = tuple(M['col']), max(M['rough'], .1), 0., int(a is not None), int(b is not None), M['cut']; (g.disable if M['two'] else g.enable)(moderngl.CULL_FACE)
            if a: a.use(0)
            if b: b.use(1)
            va.render()
        g.copy_framebuffer(fb, ms); Image.fromarray(np.frombuffer(fb.read(components=3, alignment=1), 'u1').reshape(h, w, 3)[::-1]).save(HERE / f'cache/q-{name}.jpg', quality=90); print(f'cache/q-{name}.jpg')
if __name__ == '__main__':
    a = sys.argv[1:]; opt = lambda k, d: (a.pop(a.index(k) + 1), a.remove(k))[0] if k in a else d; t = time.time(); models, trees, W = opt('--models', 'floor,near'), opt('--trees', 'data/trees.json'), int(opt('--width', 1100)); bare = '--bare' in a; LIGHT = models == 'floor'; A = [q for f in models.split(',') for q in load(HERE / f'{f}.glb') if LIGHT or q[0] != 'far'] + (forest(trees) if trees else []); A += context()[1 if bare else 0:]
    print(sum(len(v) for *_, v in A)//3, 'triangles'); draw(A, [q for q in a if q != '--bare'], W); print(f'{time.time() - t:.1f} s')
