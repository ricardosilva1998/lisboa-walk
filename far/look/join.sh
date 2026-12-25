# pictures side by side, for looking: sh far/look/join.sh <out.jpg> <a.png> <b.png> ...   (ffmpeg if there, else Pillow through uv)
out=$1; shift; exec uv run -q --with pillow python - "$out" "$@" <<'P'
import sys
from PIL import Image
out, *names = sys.argv[1:]; ims = [Image.open(n).convert('RGB') for n in names]; h = min(i.height for i in ims); ims = [i.resize((round(i.width * h / i.height), h)) for i in ims]
w = ims[0].width; cols = min(2, len(ims)); rows = -(-len(ims) // cols); o = Image.new('RGB', (w * cols, h * rows))
for k, i in enumerate(ims): o.paste(i, (w * (k % cols), h * (k // cols)))
o.save(out, quality=88)
P
