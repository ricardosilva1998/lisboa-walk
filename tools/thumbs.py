# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Download thumbnails (3 at a time) and build numbered contact sheets."""
import concurrent.futures as cf, json, pathlib, sys, time, urllib.error, urllib.request
from PIL import Image, ImageDraw
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
idx=json.loads(pathlib.Path('reference/index.json').read_text())
items=[(i,t,e) for i,(t,e) in enumerate(idx.items()) if (e['date'][:4]>='2010' or not e['date'][:4].isdigit()) and (e['w'] or 0)>=1200]
def dl(it):
    i,t,e=it; p=pathlib.Path(f'reference/thumbs/{i:03d}.jpg')
    for _ in range(4):
        if p.exists(): return True
        try: p.write_bytes(urllib.request.urlopen(urllib.request.Request(e['thumb'],headers={'User-Agent':'reference-photo-lister/1.0'}),timeout=20).read())
        except urllib.error.HTTPError as x: time.sleep(min(int(x.headers.get('retry-after') or 3)+1,15))
        except Exception: time.sleep(1)
    return p.exists()
with cf.ThreadPoolExecutor(3) as ex: ok=list(ex.map(dl,items))
print(sum(ok),'of',len(items))
good=[it for it,o in zip(items,ok) if o]
for s in range(0,len(good),48):
    sh=Image.new('RGB',(8*240,6*190)); d=ImageDraw.Draw(sh)
    for k,(i,t,e) in enumerate(good[s:s+48]):
        im=Image.open(f'reference/thumbs/{i:03d}.jpg').convert('RGB'); im.thumbnail((238,188)); x,y=k%8*240,k//8*190
        sh.paste(im,(x,y)); d.rectangle((x,y,x+26,y+12),fill='black'); d.text((x+2,y),str(i),fill='yellow')
    sh.save(out/f'sheet{s//48}.jpg',quality=85)
