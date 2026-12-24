# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Half-size copies of the corner's textures, and 'field': the laid stones of 'plain' without the black dashes, with wider and darker joints. Called by build.py when tex/ is empty; -- --tex remakes them."""
import bpy, numpy as np
import base


def pixels(p):
    im = bpy.data.images.load(str(p)); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., :3]


def small(a, k, kind):
    lin = lambda c: np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); st = small.stones
    a = lin(a) if kind == 'color' else a * 2 - 1 if kind == 'normal' else a; h, w = a.shape[:2]; a = a.reshape(h // k, k, w // k, k, 3).mean((1, 3), dtype=np.float64)
    return st.srgb(a) if kind == 'color' else a / np.linalg.norm(a, axis=2, keepdims=True) * .5 + .5 if kind == 'normal' else a


def main(stones):
    small.stones = stones; stones.HERE = base.HERE; tmp = base.HERE / 'cache'; tmp.mkdir(exist_ok=True)
    if not (tmp / 'field_normal.webp').exists():      # delete cache/field_* to lay them again
        dash, stones.DASH_X = stones.DASH_X, (); real = stones.save
        def keep(name, rgb, q): real(name, rgb, 95); (base.HERE / 'tex' / f'{name}.webp').replace(tmp / f'{name}.webp')
        stones.save = keep; stones.cobbles('field', stones.plain_seeds, 4096, 3, 1.6, .75, .09); stones.save, stones.DASH_X = real, dash
    for t, px in (('wave', 2048), ('plain', 2048), ('field', 2048), ('lioz', 1024), ('kerb', 1024)):
        for kind, q in (('color', 72), ('normal', 66), ('rough', 55)):
            a = pixels((tmp if t == 'field' else base.CORNER / 'tex') / f'{t}_{kind}.webp'); want = px // 2 if kind == 'rough' else px; stones.save(f'{t}_{kind}', small(a, a.shape[1] // want, kind).astype(np.float32), q)
    # walk-on steel grating before the monument (179, 219): bars every 33 mm, a pale crossbar every 20 cm, panels 1 by 2 m. Worn, so in the sun it is as light as the dark stones
    x, y = np.meshgrid((np.arange(512) + .5) / 512, (np.arange(1024) + .5) / 512); sm = stones.smooth; slot = np.minimum(.0115 - np.abs(x % (1 / 30) - 1 / 60), .096 - np.abs(y % .2 - .1)); rim = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 2 - y))
    hole = sm(-.001, .001, slot) * sm(.012, .014, rim); gap = 1 - sm(.0015, .003, rim); e = stones.noise(x.shape, 60, 91); c = np.array([.245, .24, .23]) * ((1 + .18 * e + .25 * sm(.094, .097, np.abs(y % .2 - .1))) * (1 - .93 * hole) * (1 - .8 * gap))[..., None]
    stones.save('steel_color', stones.srgb(c), 74); stones.save('steel_normal', stones.normal(-.008 * hole - .004 * gap, (1., 2.)), 70); stones.save('steel_rough', stones.orm(np.clip(.5 + .08 * e + .4 * hole, .3, .95), 0 * hole), 62)
    for f in ('grate_color', 'grate_normal', 'grate_rough', 'decals_color'): (base.HERE / 'tex' / f'{f}.webp').write_bytes((base.CORNER / 'tex' / f'{f}.webp').read_bytes())
