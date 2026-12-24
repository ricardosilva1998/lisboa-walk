# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The former bank w97035329: carved fronts of parts/carved/bank.py in its two lighter levels (the finest is 9 MB for one house) -> bank.glb; the plainest level also for floor.glb (glb.py adds it); and its roof behind the iron cresting -> data/roofs.json.
uv run -q --with numpy --with pillow --with shapely --with scipy python parts/crucifixo/bankhouse.py      after parts/roofs/make.py. near.js leaves the two plain rows out (BANK there)"""
import json, sys
import numpy as np
import glb, place
sys.path.insert(0, str(place.R / 'parts/carved'))
ROUGH = dict(plaster=.86, paint=.5, glass=.06)
def dirt():      # 6 x 6 m of rain marks, blotches and grain, repeats without a seam -> tex/bank_b.webp; multiplies the stone's own colour
    from PIL import Image
    N = 1024; r = np.random.default_rng(97); f = np.hypot(np.fft.fftfreq(N)[:, None]*N, np.fft.fftfreq(N)[None]*N)
    def soft(fy, fx): n = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N)))*np.exp(-(np.fft.fftfreq(N)[:, None]*N/fy)**2 - (np.fft.fftfreq(N)[None]*N/fx)**2)).real; return n/n.std()
    v = .86 + .035*soft(5, 5) + .03*soft(22, 22) + .025*soft(300, 300) - .085*np.clip(soft(2.5, 55), 0, 2.5)*np.clip(.6 + .5*soft(4, 3), 0, 1.4); c = np.clip(v, .35, 1)[..., None]**np.array((1., 1.06, 1.2)); Image.fromarray((np.clip(c, 0, 1)**(1/2.2)*255).astype('u1')).save(place.H / 'tex/bank_b.webp', quality=85)
def aged(T, col):      # the street's stone tones instead of white, damp foot; mint plaster keeps its colour (main, 20:35: one flat white beside weathered neighbours)
    c = col.copy(); stone = c[..., 1] < c[..., 0]*1.02; pale = c.max(-1) > .60; c = np.where(stone[..., None], c*np.where(pale[..., None], (.82, .77, .68), (.78, .71, .60)), c*.95)
    x, y, z = T[..., 0], T[..., 1], T[..., 2]; foot = np.where(x < -86.2, -4.87, np.interp(y, (-494.37, -469.67), (-4.78, -3.42))); return c*(1 - .42*np.exp(-np.clip(z - foot, 0, 30)/.45))[..., None]
def level(g, lod):
    import bank as K
    n = 0
    for mat, (T, uv, col, N) in K.world(lod, normals=True).items():
        T, col = np.asarray(T, float), np.asarray(col, float); wall = mat == 'plaster'; n += g.mesh(f'crucifixo_bank_{lod}_{mat}', T, aged(T, col) if wall else col, f'crucifixo_bank_{mat}', ROUGH[mat], np.asarray(uv, float)/6 if wall and lod < 2 else None, normals=np.asarray(N, float))
        if wall and lod < 2: g.J['materials'][-1]['pbrMetallicRoughness']['baseColorTexture'] = dict(index=g.picture(str(place.H / 'tex/bank_b')))
    return n
def roof():      # .62 m behind the front: its walls go down to the ground and must stay behind the gates (.42). Laser: 18.7 at 1.4 m behind the front, rising inwards; the carved wall ends at 14.55
    p = place.H / 'data/roofs.json'; R = json.loads(p.read_text()); r = next(r for r in R if r['id'] == 'w97035329'); a, b, c, *rest = r['ring']; assert abs(a[1] + 494.14) < .2 and abs(c[0] + 85.52) < .2, 'other outline'
    r.update(z=14.55, ring=[[a[0], round(a[1] + .62, 2)], [round(b[0] - .62, 2), round(b[1] + .62, 2)], [round(c[0] - .62, 2), c[1]], *rest], sides='bb' + r['sides'][2:], mansard=[3.6, 1.], dorm=[]); p.write_text(json.dumps(R))
if __name__ == '__main__':
    dirt(); g = glb.Glb(); print('bank triangles', [level(g, l) for l in (1, 2)]); g.save(place.H / 'bank.glb'); roof(); print(f"bank.glb {(place.H / 'bank.glb').stat().st_size/1e6:.2f} MB")
