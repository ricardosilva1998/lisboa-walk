# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws the palace without Blender and lays it beside the photos: python3 tools/slot.py uv run -q --with numpy --with pillow python parts/principe_real/palace_test.py [--views 24,1,73,67,win] [--scale .75] [--paint [folder of pictures, tex]] [--far: the light version, needs --paint]
Pictures: cache/palace/. Cameras of the photos: cache/palace/cams.json (fitted, see palace.md)."""
import sys; sys.path.insert(0, 'tools'); import guard
import argparse, json, math, pathlib, time, numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; OUT = HERE / 'cache/palace'; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import palace_shape as S, palace_draw as D
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--views', default='24'); a.add_argument('--scale', type=float, default=.75); a.add_argument('--paint', nargs='?', const='tex'); a.add_argument('--far', action='store_true'); o = a.parse_args(); t0 = time.time()
    so = D.soup(S.build() + [('street', S.street(), [(0, 0, 0, 0)])]); print('triangles', len(so['p']), round(time.time() - t0, 1), 's'); cams = json.loads((OUT / 'cams.json').read_text()); maps = normals = {}
    if o.paint: import palace_paint as K; maps, normals = K.arrays(OUT / o.paint)
    if o.far: K.far(OUT / o.paint, S.build(), maps); maps, normals = {'far': np.asarray(Image.open(OUT / o.paint / 'far_c.webp').convert('RGB'), np.float32)[::-1] / 255}, {}; so = D.soup([('far', S.light(), [(0, 0, 0, 0)]), ('street', S.street(), [(0, 0, 0, 0)])])
    for v in o.views.split(','):
        cam, size = S.VIEWS[v] if v in S.VIEWS else ((*D.axes(cams[v]), 1000 * cams[v][6], 1000 * cams[v][7], 1000 * cams[v][8]), S.PHOTOS[v]); im, who = D.picture(so, cam, size, o.scale, maps, normals=normals); im = Image.fromarray(im); im.save(OUT / f"{v}{'-far' if o.far else ''}.jpg", quality=92)
        if v in cams and not o.far:
            p = Image.open(HERE / f'cache/ref/principe-real-{v}.jpg').convert('RGB').resize(im.size, Image.LANCZOS); both = Image.new('RGB', (im.width * 2, im.height)); both.paste(p, (0, 0)); both.paste(im, (im.width, 0)); both.save(OUT / f'{v}-beside.jpg', quality=90); Image.blend(p, im, .5).save(OUT / f'{v}-over.jpg', quality=90)
        print(v, round(time.time() - t0, 1), 's', flush=True)
