# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# sheet of pictures: python far/look/sheet.py <out.jpg> <columns> <width of one> <view> ...  (from far/cache/look/pics-piece)
import sys
from PIL import Image,ImageDraw
out,cols,w,*n=sys.argv[1:]; cols,w=int(cols),int(w); h=w*5//8
D='far/cache/look/pics-piece/'
S=Image.new('RGB',(cols*w,-(-len(n)//cols)*h))
for i,k in enumerate(n):
    im=Image.open(D+k+'.png').convert('RGB').resize((w,h)); ImageDraw.Draw(im).text((8,6),k,fill='white',stroke_width=2,stroke_fill='black',font_size=22); S.paste(im,(i%cols*w,i//cols*h))
S.save(out,quality=86)
