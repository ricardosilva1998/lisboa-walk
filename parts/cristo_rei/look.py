# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# /// script
# dependencies = ["pillow"]
# ///
"""Pictures of the near version in the real page of the simple city. uv run parts/cristo_rei/look.py [--out folder] [--far] [view ...]
Cameras are in the monument's own frame (metres from its middle, +Y north). Goes through the browser queue by itself."""
import base64, json, math, pathlib, subprocess, sys
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent
c, s = math.cos(math.radians(-18.1)), math.sin(math.radians(-18.1))
P = lambda p: [round(-3853.1 + c * p[0] - s * p[1], 2), round(-2850.9 + s * p[0] + c * p[1], 2), p[2]]
V = dict(   # name = (eye, target, vertical field of view); p<nr> stands where that Commons photo was taken, see NOTES.md
    p66=((0, 27, 105.1), (0, 12, 107.2), 42), p291=((-1.2, -19, 105.7), (0, -11.7, 106.5), 45), door=((.6, 28, 105.2), (.2, 12, 108.5), 50),
    ground=((30, 45, 103.2), (0, 0, 120), 70), arch=((0, 30, 105), (0, 0, 165), 60), up=((14, -13.5, 105.1), (5, -5, 140), 70), north=((9, 75, 102.5), (0, 0, 158), 72),
    south=((-4, -52, 105.6), (-1, 0, 128), 80), sdoor=((-.4, -21, 105.6), (0, -11, 106.6), 45), side=((-16, 18, 105.1), (-9, 9, 112), 60), west=((-58, 14, 103.6), (0, 0, 140), 75),
    wall=((6, 16, 105.2), (4, 11, 107), 55), leaf=((0, -14, 105.6), (0, -11, 105.6), 60), plaq=((3.2, 15.5, 105.8), (2.2, 11.7, 106.2), 45),
    path=((0, 52, 103.3), (0, 20, 105), 60), steps=((-6, -42, 104), (0, -20, 105), 70), lawn=((-30, -52, 103.4), (0, -20, 104), 60),
    table=((-7.2, 7.2, 181.5), (0, 0, 181.6), 65), deckn=((0, 7.6, 181.5), (0, 1, 192), 80), dview=((3, 5.5, 181.5), (8, 8, 181.3), 70),
    head=((3, 30, 204), (0, 0, 204), 38), front=((0, 54, 192.2), (0, 0, 192), 44), figs=((40, 40, 196), (0, 0, 196), 36), swest=((-60, -30, 185), (0, 0, 190), 42), air=((40, 75, 150), (0, 0, 125), 60),
    lucas=((15.8, 17.4, 105.1), (12.9, 12.9, 105.9), 55), saints=((19, 34, 105), (3, 11, 106.5), 50), marcos=((-16.2, 16.6, 105.1), (-12.9, 12.9, 106.2), 50), joao=((16.4, -16.2, 105.1), (12.9, -12.9, 106.2), 50), mateus=((-16.4, -16.2, 105.1), (-12.9, -12.9, 106.2), 50),
    outn=((0, 8, 181.6), (0, 200, 90), 70), oute=((8, 0, 181.6), (220, 0, 80), 70), outs=((0, -8, 181.6), (0, -260, 80), 70), outw=((-8, 0, 181.6), (-220, 0, 80), 70), se=((8, -8, 181.6), (200, -230, 95), 50), down=((8, 3, 181.6), (70, 10, 100), 60),
    # the solved cameras of photos (c<nr>, full height of the photo), and the shore at Alcântara
    c28=((1.06, 54.10, 192.20), (-0.02, -5.87, 193.62), 38.2), c33=((0.67, -144.35, 103.16), (0.21, -84.35, 103.22), 56.2), c35=((6.07, 95.18, 104.15), (1.6, 37.89, 121.4), 50.2), c276=((-11.10, 69.47, 126.15), (-1.75, 15.69, 151.04), 67.6), c278=((-61.35, 55.58, 104.67), (-20.46, 22.4, 133.44), 52.7), c325=((-170.85, 567.36, -6.96), (-154.33, 512.28, 10.18), 11.4),
    trees=((-40, 36, 104.2), (0, 0, 112), 50), olive=((-24, 40, 104.4), (-31, 26, 104.5), 50), house=((14, -118, 102.2), (4, -168, 106), 60), outh=((0, -8, 181.6), (0, -170, 100), 40), tower=((-45, -215, 100.5), (0, -170, 108), 60), cross=((-6, 92, 103.1), (0, 62, 105), 60), cross70=((9, 82, 103), (-2, 60, 105), 60),
    htop=((1, -105, 145), (1, -165, 100), 55),
    cliff=((-150, 560, -4), (-60, 330, 38), 42), cliffw=((-330, 420, 20), (-150, 250, 60), 45), edge=((5.5, 41, 103.9), (2.6, 30, 103.1), 50), gravel=((-20, -56, 103.0), (-45, -95, 100), 55),
    shore=((-365, 1932, -6), (0, 0, 135), 9), river=((-365, 1932, -6), (-250, 0, 60), 40))
JS = """(async()=>{const nap=ms=>new Promise(r=>setTimeout(r,ms)), {scene,camera,renderer}=far, out=[]; for(let i=0;i<100&&!scene.getObjectByName('cristo rei far');i++) await nap(100); let n;
if(!%s){const m=await import('/parts/cristo_rei/near.js'); n=m.addNearCristoRei(scene,scene.getObjectByName('cristo rei far')); n.follow(camera.position.clone().set(-3853,182,2851)); n.follow(camera.position.clone().set(-3853,105,2851)); await Promise.all([n.ready,n.deckReady,n.saintsReady])}
for(const c of %s){far.go(c); await nap(300); for(let i=0;i<100&&far.stats().missing;i++) await nap(200); camera.fov=c.fov; camera.updateProjectionMatrix(); n?.follow(camera.position); renderer.shadowMap.needsUpdate=true; await nap(700); const s=far.stats(); await new Promise(requestAnimationFrame); renderer.shadowMap.needsUpdate=true; camera.fov=c.fov; camera.updateProjectionMatrix(); renderer.render(scene,camera); out.push([renderer.domElement.toDataURL('image/jpeg',.92),Math.round(s.fps),s.triangles,s.calls])} return out})()"""
a = sys.argv[1:]; far = '--far' in a; far and a.remove('--far')
out = pathlib.Path(a.pop(a.index('--out') + 1)) if '--out' in a else HERE / 'cache/look'; '--out' in a and a.remove('--out')
want = a or list(V); out.mkdir(parents=True, exist_ok=True)
cams = json.dumps([dict(pos=P(V[v][0]), look=P(V[v][1]), fov=V[v][2]) for v in want])
page = ['node', 'far/check.mjs', '--res', '1280x800', '--streets', '--cams=', '--js', JS % (str(far).lower(), cams)]      # without the city's houses
r = subprocess.run([sys.executable, 'tools/slot.py', '--pics', 'sh', '-c', 'for i in 1 2 3; do "$@" && exit; done; exit 1', 'sh', *page], cwd=ROOT, capture_output=True, text=True)
lines = r.stdout.split('\n'); got = next((json.loads(l) for l in lines if l.startswith('[["data:')), [])
print('\n'.join(l[:600] for l in lines if not l.startswith('[["data:')), r.stderr[-1500:])
for v, (url, fps, tri, calls) in zip(want, got): (out / f'{v}.jpg').write_bytes(base64.b64decode(url.split(',')[1])); print(f'{v:8} {fps} fps, {tri / 1e6:.2f} M triangles, {calls} calls')
if len(got) < len(want): sys.exit(1)
for k in range(0, len(want), 6):
    sheet = Image.new('RGB', (2580, 1080))
    for i, v in enumerate(want[k:k + 6]): sheet.paste(Image.open(out / f'{v}.jpg').resize((856, 535)), (i % 3 * 860, i // 3 * 540))
    sheet.save(out / f'sheet{k // 6}.png')
