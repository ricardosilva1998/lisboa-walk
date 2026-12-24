# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rossio sky. blender -b --factory-startup -P parts/sky/build.py   (about 20 s; downloads one 60 MB CC0 HDRI into cache/ the first time; -- --colour makes only agx.bin)
Clear sky = the same Blender sky as tools/render.py, so the balance is identical. Clouds = lifted out of Poly Haven's CC0
"autumn_field_puresky" as (photo / its own fitted clear sky), so they are real clouds without that photo's ground, sun or exposure.
Everything is scene-linear radiance, azimuth 0 = +Y (theatre) at the image centre, +X to the right.
  sky.exr     1k, whole sphere, no sun disc, ground bounce below the horizon: for lighting, reflections and tools/bake.py (strength 1)
  clear.exr   1k, upper half, no clouds, half float (no banding)   \\ the viewer shows clear + clouds
  clouds.webp 8k x 2k, upper half: added light, sRGB coded, / CLOUD_MAX  /
  agx.bin     48^3 half-float RGBA table: log2 scene colour -> the exact display colour tools/render.py writes
"""
import json, math, pathlib, sys, tempfile, urllib.request
import bpy, numpy as np, OpenImageIO as oiio
from mathutils import Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent
L = json.loads((ROOT / 'layout.json').read_text()); SUN = Vector(L['sun']['to_sun_xyz']).normalized()
SKY_STRENGTH, SUN_E, SUN_COL = 0.10, 4.2, np.array([1, .96, .90])   # sun as in tools/render.py; the sky files keep Blender's plain sky at 0.10, SKY_FS in app/shaders.js takes 60 % of it and 40 % of its blue away, as render.py does
CLOUD_MAX = 2.0            # also in app/main.js
SRC = HERE / 'cache/autumn_field_puresky_8k.hdr'

def read(p):
    b = oiio.ImageBuf(str(p)); assert not b.has_error, b.geterror(); return b.get_pixels(oiio.FLOAT)[..., :3]
def write(p, a, half=True, q=None):
    a = np.ascontiguousarray(a); b = oiio.ImageBuf(a)
    if q: b.specmod().attribute('Compression', f'webp:{q}')
    else: b.set_write_format(oiio.HALF); b.specmod().attribute('compression', 'zip')
    assert b.write(str(p)), b.geterror()
def lerp_rows(a, h, w):                      # bilinear resize, wrapping in azimuth
    H, W = a.shape[:2]; u = (np.arange(w) + .5) * W / w - .5; v = np.clip((np.arange(h) + .5) * H / h - .5, 0, H - 1.001)
    u0 = np.floor(u).astype(int); v0 = np.floor(v).astype(int); fu = (u - u0)[None, :, None].astype('f4'); fv = (v - v0)[:, None, None].astype('f4')
    r = a[v0] * (1 - fv) + a[v0 + 1] * fv; return r[:, u0 % W] * (1 - fu) + r[:, (u0 + 1) % W] * fu
def dirs(h, w, rows):
    e = (.5 - (np.arange(rows) + .5) / h) * math.pi; a = ((np.arange(w) + .5) / w - .5) * 2 * math.pi
    return np.stack([np.cos(e)[:, None] * np.sin(a), np.cos(e)[:, None] * np.cos(a), np.repeat(np.sin(e)[:, None], w, 1)], -1)

def clear_sky():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    nt = w.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
    sky.sun_elevation = math.asin(SUN.z); sky.sun_rotation = math.atan2(SUN.x, SUN.y)
    nt.links.new(sky.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = SKY_STRENGTH
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera = c; c.rotation_euler = (math.pi / 2, 0, 0)
    c.data.type = 'PANO'; c.data.panorama_type = 'EQUIRECTANGULAR'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 64; s.cycles.use_denoising = False; r.resolution_x, r.resolution_y = 1024, 512
    r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'
    with tempfile.TemporaryDirectory() as t: r.filepath = t + '/s.exr'; bpy.ops.render.render(write_still=True); return read(r.filepath)

def cloud_ratio():
    """photo / clear sky fitted to the photo's cloudless parts, turned so its sun azimuth matches ours. 8k x 2k."""
    q = read(SRC)[:2048]; q[668:681, 5260:5273] = q[668:681, 5275:5288]      # a bird or plane in the photo, a white dot in our sky: covered with the sky beside it
    lum = q.sum(-1); j, i = np.unravel_index(lum.argmax(), lum.shape); H, W = 4096, 8192
    shift = round((math.atan2(SUN.x, SUN.y) / (2 * math.pi) + .5) * W - .5) - i; q = np.roll(q, shift, 1)
    e = (.5 - (j + .5) / H) * math.pi; a = math.atan2(SUN.x, SUN.y); psun = np.array([math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), math.sin(e)])
    def basis(d):
        z = np.clip(d[..., 2], 0, 1); g = np.arccos(np.clip(d @ psun, -1, 1)); t = [np.ones_like(z), z, z * z, np.exp(-z / .05), np.exp(-z / .15)]
        f = [np.ones_like(z), g, g * g, g ** 3, np.exp(-g / .1), np.exp(-g / .3), 1 / (g + .05)]
        return np.stack([x * y for x in t for y in f], -1), g
    small = q.reshape(256, 8, 1024, 8, 3).mean((1, 3)); B, g = basis(dirs(512, 1024, 256)); ok = (g > .12).ravel(); X = B.reshape(-1, B.shape[-1])
    sc = X[ok].std(0) + 1e-6; X = X / sc; fit = np.empty_like(small)
    for c in range(3):
        y = np.log(np.maximum(small[..., c], 1e-5)).ravel(); w = ok.astype(float)
        for _ in range(12):                   # clouds only add light: pixels above the fit lose their say
            A = X * w[:, None]; k = np.linalg.solve(A.T @ X + 1e-4 * np.eye(X.shape[1]), A.T @ y); r = y - X @ k
            w = ok * np.where(r > .01, .01 / np.maximum(r, .01) * .1, 1)
        fit[..., c] = np.exp(X @ k).reshape(256, 1024)
    fit = np.concatenate([fit, fit[-1:]]); full = lerp_rows(fit, 2056, W)[:2048]
    d = q / full; d = 1 + np.maximum(d - 1.02, 0)     # 2 % floor removes sensor noise and fit error
    gs = np.repeat(np.repeat(g, 8, 0), 8, 1)[..., None]; near = np.clip((gs - .16) / .25, 0, 1); near = near * near * (3 - 2 * near)
    return 1 + (d - 1) * near, near              # no photo sun or its glare

def agx():
    """input r,g,b = (log2(linear)+12)/18, i.e. 2^-12..2^6 before exposure. Blender itself applies the settings line of tools/render.py."""
    n = 48; x = 2.0 ** (np.linspace(0, 1, n) * 18 - 12); b, gg, r = np.meshgrid(x, x, x, indexing='ij'); a = np.stack([r, gg, b, np.ones_like(r)], -1).astype('f4').reshape(n * n, n, 4)
    s = bpy.context.scene; line, = [l for l in (ROOT / 'tools/render.py').read_text().splitlines() if l.startswith('v = s.view_settings;')]; exec(line, {'s': s})
    im = bpy.data.images.new('table', n, n * n, float_buffer=True); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(a[::-1].ravel())   # Blender counts rows from the bottom
    s.render.dither_intensity = 0; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_depth = '16'
    with tempfile.TemporaryDirectory() as t: im.save_render(t + '/t.png', scene=s); out = read(t + '/t.png').reshape(n, n, n, 3)
    assert (np.diff(out[range(n), range(n), range(n)].sum(-1)) > -.01).all() and out.max() > .95, 'table is not a grey ramp from dark to light'
    np.concatenate([out, np.ones_like(out[..., :1])], -1).astype('<f2').tofile(HERE / 'agx.bin')

if __name__ == '__main__':
    agx()
    if '--colour' in sys.argv: sys.exit()
    if not SRC.exists():
        SRC.parent.mkdir(exist_ok=True); rq = urllib.request.Request('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/' + SRC.name, headers={'User-Agent': 'Mozilla/5.0'})
        SRC.write_bytes(urllib.request.urlopen(rq).read())
    base = clear_sky(); up = base[:256]; write(HERE / 'clear.exr', up)
    ratio, _ = cloud_ratio(); add = lerp_rows(np.concatenate([up, up[-1:]]), 2056, 8192)[:2048] * (ratio - 1)
    print('cloud light max', add.max(), 'p99.9', np.percentile(add, 99.9))
    s = np.clip(add / CLOUD_MAX, 0, 1); s = np.where(s < .0031308, s * 12.92, 1.055 * s ** (1 / 2.4) - .055)
    write(HERE / 'clouds.webp', (s * 255 + np.random.default_rng(1).random(s.shape)).astype('u1'), q=92)
    env = base.copy(); env[:256] += add.reshape(256, 8, 1024, 8, 3).mean((1, 3))
    el = (.5 - (np.arange(256) + .5) / 512) * math.pi; Epi = (env[:256] * (np.sin(el) * np.cos(el))[:, None, None]).sum((0, 1)) * (math.pi / 512) * (2 * math.pi / 1024) / math.pi
    env[256:] = np.array([.30, .285, .255]) * (Epi + .6 * SUN_E * SUN_COL * SUN.z / math.pi)      # ground, about 60 % of it in the sun
    write(HERE / 'sky.exr', env.astype('f4')); print('sky E/pi', Epi, 'sun E/pi on the ground', SUN_E * SUN_COL * SUN.z / math.pi)
