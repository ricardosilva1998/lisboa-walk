# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Photo 295 beside our render: pictures.py photo at 1920x1285 to cache/photo.png, then: uv run -q --with pillow python parts/props/compare.py"""
import pathlib
from PIL import Image
D=pathlib.Path(__file__).resolve().parent
S=str(D)+'/cache/'; P=D/'shots/01-family-vs-295.jpg'
p=Image.open(D.parent.parent/'reference/refs/295.jpg').convert('RGB'); r=Image.open(S+'photo.png').convert('RGB').resize(p.size,3); s=Image.new('RGB',(1280,1010),(255,255,255))
for y,b,h in ((0,(590,455,1690,1285),480),(486,(1010,830,1700,1285),0)):
    w=638; hh=round(w*(b[3]-b[1])/(b[2]-b[0]))
    for x,i in ((0,p),(642,r)): s.paste(i.crop(b).resize((w,hh),3),(x,y))
s=s.crop((0,0,1280,486+hh)); s.save(P,quality=91); print(s.size)
