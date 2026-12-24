# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Several test renders of the pool figures in one Blender job, each through tools/render.py (the shared light), from the test scene parts/statues/test/part.blend:
blender -b --factory-startup -P parts/statues/shots.py -- <out prefix> <shot>[,<shot>...] [seconds each] [build:<figure>,repaint:<figure>,...]
(one place in the queue for a build, a repaint and all pictures)
Shots (SHOTS below): m3, m8 the mermaid at 3 and 8 m (the sunlit copy, lit from 15 degrees to her right as in photo 231, seen from 13 degrees to her left; the triton from 12 to his right, the sun 30 to his left), m231 that copy through the camera of 231,
m048 the north one through the camera of 048, m177 the south one through that of 177, m230; t3, t8 the west triton in sun, t177 and t231 the east one through those cameras.
Writes <prefix><shot>.png, 1280 px wide. No photo pixels: a prefix inside parts/statues/cache/ lets the job run on the MacBook."""
import gc, math, pathlib, runpy, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import quick
TOP = quick.TOP; SUN = (-20., -70., 287.)      # the sunlit third mermaid of build.py

def at(place): t = math.radians(dict(E=0, N=90, W=180, S=270)[place]); return quick.CX + quick.RAD * math.cos(t), quick.CY + quick.RAD * math.sin(t)
def front(xy, deg, dist, side=0., z=1.7):
    """A camera `dist` metres in front of a figure standing at xy and turned by deg, `side` degrees round to its left."""
    r = math.radians(deg + side); return xy[0] + math.sin(r) * dist, xy[1] - math.cos(r) * dist, z
def turned(cam, frm, to, deg):
    """A photo's camera for a figure at `frm`, moved to the copy at `to` that is turned by deg more."""
    r = math.radians(deg); dx, dy = cam[0] - frm[0], cam[1] - frm[1]; return to[0] + dx * math.cos(r) - dy * math.sin(r), to[1] + dx * math.sin(r) + dy * math.cos(r), cam[2]
def photo(name, key): c = quick.PHOTO[name][key]; return c[3:6]
S, N, E, W = at('S'), at('N'), at('E'), at('W'); mer = lambda p: 270 - 90 + 205 if p == 'S' else 90 - 90 + 205      # turn of the mermaid at that place (build.py)
SHOTS = {      # name: (camera position, the point it looks at, focal length in mm, resolution, exposure)
    'm3': (front(SUN, SUN[2], 3.0, 13), (*SUN[:2], TOP + .86), 40, '1280x1600', 0), 'm8': (front(SUN, SUN[2], 8.0, 13), (*SUN[:2], TOP + .80), 85, '1280x1600', 0),
    'm231': (turned(photo('mermaid', '231S'), S, SUN, SUN[2] - mer('S')), (*SUN[:2], TOP + .80), 190, '1280x1600', 0),
    'm230': (photo('mermaid', '230S'), (*S, TOP + .80), 190, '1280x1600', .8), 'm048': (photo('mermaid', '48N'), (*N, TOP + .80), 75, '1280x1600', .8), 'm177': (photo('triton', '177E'), (*S, TOP + .80), 160, '1280x1600', .8),
    't3': (front(W, 240, 3.0, -12), (*W, TOP + .86), 40, '1280x1600', 0), 't8': (front(W, 240, 8.0, -12), (*W, TOP + .80), 85, '1280x1600', 0),
    't177': (photo('triton', '177E'), (*E, TOP + .80), 100, '1280x1600', .8), 't231': (photo('triton', '231E'), (*E, TOP + .80), 220, '1280x1600', .8)}

STALE = ()      # names of figures whose clay changed after their last build: the job builds them first, whatever its steps say (a way to change a job that already waits in line)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; keep = list(sys.argv)
    todo = [x.split(':') for x in a[3].split(',')] if len(a) > 3 else []; todo = [(kind, n) for kind, n in todo if n not in STALE] + [('build', n) for n in STALE]
    if todo:      # steps before the pictures, in order: build:<figure> (sculpt, bake, paint: as build.py), repaint:<figure> (tex.py again from the masks in cache/masks/); then the test scene anew
        import build, figures, sculpt
        for kind, n in todo: sculpt.run(n, *getattr(figures.module(n), 'SIZE', {}).get(n, ())) if kind == 'build' else sculpt.repaint(n)
        build.test()
    for k in a[1].split(','):
        pos, look, mm, res, ev = SHOTS[k]; sys.argv = keep[:keep.index('--') + 1] + ['--out', f'{a[0]}{k}.png', '--parts', 'statues/test', f'--pos={",".join(f"{x:.3f}" for x in pos)}', f'--look={",".join(f"{x:.3f}" for x in look)}', '--mm', str(mm), '--res', res, '--ev', str(ev), '--seconds', a[2] if len(a) > 2 else '40']
        try: runpy.run_path(str(HERE.parents[1] / 'tools' / 'render.py'), run_name='__main__')['lock'].close(); print('SHOT', k, flush=True)      # render.py holds the render lock in an open file: close it, or the next render waits for this one for ever
        except Exception as e: print('SHOT FAILED', k, repr(e), flush=True)      # the other pictures still get made
        gc.collect()
